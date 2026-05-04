from __future__ import annotations

import json
import logging
import sqlite3
from pathlib import Path
from typing import List, Optional

from shopsight.config import resolved_shopsight_db_path
from shopsight.line_crossing import CrossingEvent
from shopsight.vehicle_pass import VehiclePass

logger = logging.getLogger(__name__)


class EventStore:
    def __init__(self, db_path: str) -> None:
        # Same absolute resolution as /api/status so workers never write a different file.
        self._path = resolved_shopsight_db_path(db_path if (db_path or "").strip() else None)
        self._conn = sqlite3.connect(self._path, check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._ensure_schema()

    def _table_has_column(self, table: str, column: str) -> bool:
        cur = self._conn.execute(f"PRAGMA table_info({table})")
        return any(row[1] == column for row in cur.fetchall())

    def _ensure_schema(self) -> None:
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL,
                event_type TEXT NOT NULL,
                person_id TEXT NOT NULL,
                duration_sec REAL
            )
            """
        )
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS vehicle_passes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL,
                track_id INTEGER NOT NULL,
                label TEXT NOT NULL,
                color_guess TEXT NOT NULL,
                plate_text TEXT
            )
            """
        )
        if not self._table_has_column("events", "store_slug"):
            self._conn.execute("ALTER TABLE events ADD COLUMN store_slug TEXT")
        if not self._table_has_column("vehicle_passes", "store_slug"):
            self._conn.execute("ALTER TABLE vehicle_passes ADD COLUMN store_slug TEXT")
        if not self._table_has_column("events", "auth_user_id"):
            self._conn.execute("ALTER TABLE events ADD COLUMN auth_user_id TEXT")
        if not self._table_has_column("vehicle_passes", "auth_user_id"):
            self._conn.execute("ALTER TABLE vehicle_passes ADD COLUMN auth_user_id TEXT")
        self._conn.commit()

    def append(self, event: CrossingEvent) -> None:
        self._conn.execute(
            "INSERT INTO events (ts, event_type, person_id, duration_sec, store_slug, auth_user_id) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                event.timestamp_iso,
                event.event_type,
                event.person_id,
                event.duration_sec,
                event.store_slug,
                event.auth_user_id,
            ),
        )
        self._conn.commit()
        print(
            json.dumps(
                {
                    "timestamp": event.timestamp_iso,
                    "event_type": event.event_type,
                    "person_id": event.person_id,
                    "duration": event.duration_sec,
                    "store_slug": event.store_slug,
                    "auth_user_id": event.auth_user_id,
                },
                ensure_ascii=False,
            )
        )
        try:
            from shopsight.supabase_line_sync import sync_crossing_event

            sync_crossing_event(event)
        except Exception as e:
            logger.warning("Supabase crossing sync error: %s", e)

    def append_vehicle(self, vp: VehiclePass) -> None:
        self._conn.execute(
            """
            INSERT INTO vehicle_passes (ts, track_id, label, color_guess, plate_text, store_slug, auth_user_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                vp.timestamp_iso,
                vp.track_id,
                vp.label,
                vp.color_guess,
                vp.plate_text,
                vp.store_slug,
                vp.auth_user_id,
            ),
        )
        self._conn.commit()
        print(
            json.dumps(
                {
                    "timestamp": vp.timestamp_iso,
                    "event_type": "vehicle_pass",
                    "track_id": vp.track_id,
                    "label": vp.label,
                    "color_guess": vp.color_guess,
                    "plate_text": vp.plate_text,
                    "store_slug": vp.store_slug,
                    "auth_user_id": vp.auth_user_id,
                },
                ensure_ascii=False,
            )
        )
        try:
            from shopsight.supabase_line_sync import sync_vehicle_line_event

            sync_vehicle_line_event(vp)
        except Exception as e:
            logger.warning("Supabase vehicle sync error: %s", e)

    def close(self) -> None:
        self._conn.close()

    def fetch_day_rows(
        self, date_prefix: str, store_slug: str = "default", auth_user_id: Optional[str] = None
    ) -> List[tuple]:
        """date_prefix like '2026-04-27' (UTC date from iso timestamps)."""
        slug = (store_slug or "").strip() or "default"
        uid = (auth_user_id or "").strip() or None
        if uid:
            cur = self._conn.execute(
                "SELECT ts, event_type, person_id, duration_sec FROM events "
                "WHERE ts LIKE ? AND COALESCE(store_slug, 'default') = ? "
                "AND auth_user_id = ? ORDER BY ts",
                (date_prefix + "%", slug, uid),
            )
        else:
            cur = self._conn.execute(
                "SELECT ts, event_type, person_id, duration_sec FROM events "
                "WHERE ts LIKE ? AND COALESCE(store_slug, 'default') = ? "
                "AND (auth_user_id IS NULL OR TRIM(auth_user_id) = '') ORDER BY ts",
                (date_prefix + "%", slug),
            )
        return list(cur.fetchall())

    def count_vehicle_passes_for_day(
        self, date_prefix: str, store_slug: str = "default", auth_user_id: Optional[str] = None
    ) -> int:
        """date_prefix like '2026-04-27' (UTC prefix match on ts column)."""
        slug = (store_slug or "").strip() or "default"
        uid = (auth_user_id or "").strip() or None
        if uid:
            cur = self._conn.execute(
                "SELECT COUNT(*) FROM vehicle_passes WHERE ts LIKE ? "
                "AND COALESCE(store_slug, 'default') = ? AND auth_user_id = ?",
                (date_prefix + "%", slug, uid),
            )
        else:
            cur = self._conn.execute(
                "SELECT COUNT(*) FROM vehicle_passes WHERE ts LIKE ? "
                "AND COALESCE(store_slug, 'default') = ? "
                "AND (auth_user_id IS NULL OR TRIM(auth_user_id) = '')",
                (date_prefix + "%", slug),
            )
        row = cur.fetchone()
        return int(row[0]) if row else 0
