"""Query helpers for FastAPI BI routes."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from shopsight.bi.models import DailyMetric, FootTrafficEvent, Store
from shopsight.metrics import aggregate_day


def store_id_for_slug(session: Session, slug: str) -> Optional[uuid.UUID]:
    row = session.execute(select(Store).where(Store.slug == slug)).scalar_one_or_none()
    return row.id if row else None


def fetch_day_rows_pg(session: Session, store_id: uuid.UUID, date_prefix: str):
    """Match EventStore.fetch_day_rows tuple shape for aggregate_day."""
    d0 = datetime.fromisoformat(date_prefix + "T00:00:00+00:00").astimezone(timezone.utc)
    d1 = datetime.fromisoformat((d0.date() + timedelta(days=1)).isoformat() + "T00:00:00+00:00").astimezone(timezone.utc)

    q = (
        select(FootTrafficEvent)
        .where(
            FootTrafficEvent.store_id == store_id,
            FootTrafficEvent.occurred_at >= d0,
            FootTrafficEvent.occurred_at < d1,
        )
        .order_by(FootTrafficEvent.occurred_at)
    )
    out = []
    for r in session.execute(q).scalars():
        ts = r.occurred_at.astimezone(timezone.utc).isoformat(timespec="seconds")
        out.append((ts, r.event_type, r.person_track_id, r.dwell_sec))
    return out


def aggregate_store_day(session: Session, store_id: uuid.UUID, date_utc: str) -> Dict[str, Any]:
    rows = fetch_day_rows_pg(session, store_id, date_utc)
    return aggregate_day(date_utc, rows)


def get_daily_metric_row(session: Session, store_id: uuid.UUID, day: str) -> Optional[DailyMetric]:
    return session.execute(
        select(DailyMetric).where(
            DailyMetric.store_id == store_id,
            DailyMetric.metric_date == day,
        )
    ).scalar_one_or_none()
