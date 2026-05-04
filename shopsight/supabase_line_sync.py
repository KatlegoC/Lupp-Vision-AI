"""Post each crossing to Supabase REST when service credentials are set (mirrors SQLite)."""

from __future__ import annotations

import logging
import os
import uuid as uuid_std
import requests

from shopsight.line_crossing import CrossingEvent
from shopsight.vehicle_pass import VehiclePass

logger = logging.getLogger(__name__)


def _supabase_url() -> str:
    return os.environ.get("SHOPSIGHT_SUPABASE_URL", "").strip().rstrip("/")


def _service_role_key() -> str:
    return os.environ.get("SHOPSIGHT_SUPABASE_SERVICE_ROLE_KEY", "").strip()


def supabase_line_sync_enabled() -> bool:
    if not (_supabase_url() and _service_role_key()):
        return False
    raw = os.environ.get("SHOPSIGHT_SUPABASE_SYNC", "1").strip().lower()
    return raw not in ("0", "false", "no", "off")


def _headers() -> dict:
    key = _service_role_key()
    return {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
        "Prefer": "return=minimal",
    }


def _valid_user_uuid(uid: str) -> bool:
    try:
        uuid_std.UUID(uid)
    except ValueError:
        return False
    return True


def sync_crossing_event(ev: CrossingEvent) -> None:
    if not supabase_line_sync_enabled():
        return
    uid = (ev.auth_user_id or "").strip()
    if not uid or not _valid_user_uuid(uid):
        return
    url = f"{_supabase_url()}/rest/v1/line_events"
    body = {
        "user_id": uid,
        "store_slug": (ev.store_slug or "default").strip() or "default",
        "occurred_at": ev.timestamp_iso,
        "event_type": ev.event_type,
        "person_id": ev.person_id,
        "duration_sec": ev.duration_sec,
    }
    try:
        r = requests.post(url, json=body, headers=_headers(), timeout=8)
        r.raise_for_status()
    except Exception as e:
        logger.warning("Supabase line_events insert failed: %s", e)


def sync_vehicle_line_event(vp: VehiclePass) -> None:
    if not supabase_line_sync_enabled():
        return
    uid = (vp.auth_user_id or "").strip()
    if not uid or not _valid_user_uuid(uid):
        return
    url = f"{_supabase_url()}/rest/v1/vehicle_line_events"
    body = {
        "user_id": uid,
        "store_slug": (vp.store_slug or "default").strip() or "default",
        "occurred_at": vp.timestamp_iso,
        "track_id": int(vp.track_id),
        "label": vp.label,
        "color_guess": vp.color_guess,
        "plate_text": vp.plate_text,
    }
    try:
        r = requests.post(url, json=body, headers=_headers(), timeout=8)
        r.raise_for_status()
    except Exception as e:
        logger.warning("Supabase vehicle_line_events insert failed: %s", e)
