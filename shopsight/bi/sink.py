"""Append foot-traffic events to PostgreSQL alongside SQLite."""

from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from shopsight.bi.models import DailyMetric, FootTrafficEvent
from shopsight.bi.repo import fetch_day_rows_pg
from shopsight.line_crossing import CrossingEvent
from shopsight.metrics import aggregate_day

if TYPE_CHECKING:
    from sqlalchemy.orm import sessionmaker

logger = logging.getLogger(__name__)


def _parse_ts(iso: str) -> datetime:
    s = iso.replace("Z", "+00:00") if iso.endswith("Z") else iso
    return datetime.fromisoformat(s)


class PostgresTrafficSink:
    """Records crossing events for BI (SQLite remains the local fallback MVP)."""

    def __init__(
        self,
        session_factory: "sessionmaker[Session]",
        store_id: uuid.UUID,
        camera_id: uuid.UUID,
    ) -> None:
        self._sf = session_factory
        self._store_id = store_id
        self._camera_id = camera_id

    def record(self, ev: CrossingEvent) -> None:
        session = self._sf()
        try:
            occurred = _parse_ts(ev.timestamp_iso)
            if occurred.tzinfo is None:
                occurred = occurred.replace(tzinfo=timezone.utc)

            session.add(
                FootTrafficEvent(
                    occurred_at=occurred.astimezone(timezone.utc),
                    event_type=ev.event_type,
                    person_track_id=str(ev.person_id),
                    dwell_sec=ev.duration_sec,
                    camera_id=self._camera_id,
                    store_id=self._store_id,
                )
            )
            session.flush()

            day = occurred.astimezone(timezone.utc).strftime("%Y-%m-%d")
            dm = session.execute(
                select(DailyMetric).where(
                    DailyMetric.store_id == self._store_id,
                    DailyMetric.metric_date == day,
                )
            ).scalar_one_or_none()
            if dm is None:
                dm = DailyMetric(
                    store_id=self._store_id,
                    metric_date=day,
                    total_entries=0,
                    total_exits=0,
                )
                session.add(dm)

            if ev.event_type == "entry":
                dm.total_entries += 1
            elif ev.event_type == "exit":
                dm.total_exits += 1

            rows = fetch_day_rows_pg(session, self._store_id, day)
            summary = aggregate_day(day, rows)
            dm.peak_hour_label = summary.get("peak_hour")
            dm.hourly_json = json.dumps(summary.get("entries_by_hour", {}))

            session.commit()
        except Exception as e:
            session.rollback()
            logger.warning("Postgres BI write failed (continuing): %s", e)
        finally:
            session.close()


def make_sink(
    database_url: str,
    *,
    store_slug: str,
    store_name: str,
    camera_name: str,
    rtsp_note: str | None,
) -> Optional[PostgresTrafficSink]:
    if not database_url.strip():
        return None

    import shopsight.bi.models  # noqa: F401
    from shopsight.bi.bootstrap import ensure_default_store_and_camera
    from shopsight.bi.session import init_tables

    SessionLocal = init_tables(database_url)
    sess = SessionLocal()
    try:
        sid, cid = ensure_default_store_and_camera(
            sess,
            store_name=store_name,
            store_slug=store_slug,
            camera_name=camera_name,
            rtsp_note=rtsp_note,
        )
        return PostgresTrafficSink(SessionLocal, sid, cid)
    finally:
        sess.close()
