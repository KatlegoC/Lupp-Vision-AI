"""SQLAlchemy models for stores, cameras, foot traffic, daily roll-ups."""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from shopsight.bi.orm import Base


class Store(Base):
    __tablename__ = "stores"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)

    cameras: Mapped[List["Camera"]] = relationship(back_populates="store")
    events: Mapped[List["FootTrafficEvent"]] = relationship(back_populates="store")


class Camera(Base):
    __tablename__ = "cameras"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    store_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("stores.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    rtsp_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    store: Mapped[Store] = relationship(back_populates="cameras")
    events: Mapped[List["FootTrafficEvent"]] = relationship(back_populates="camera")


class FootTrafficEvent(Base):
    """Entry / exit events (same semantics as CrossingEvent → SQLite MVP)."""

    __tablename__ = "foot_traffic_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )
    event_type: Mapped[str] = mapped_column(String(16), nullable=False)
    person_track_id: Mapped[str] = mapped_column(String(64), nullable=False)
    dwell_sec: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    camera_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("cameras.id", ondelete="CASCADE"),
        index=True,
    )
    store_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("stores.id", ondelete="CASCADE"),
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    store: Mapped[Store] = relationship(back_populates="events")
    camera: Mapped[Camera] = relationship(back_populates="events")


class DailyMetric(Base):
    __tablename__ = "daily_metrics"
    __table_args__ = (
        UniqueConstraint("store_id", "metric_date", name="uq_daily_metric_store_day"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    store_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("stores.id", ondelete="CASCADE"),
        index=True,
    )
    metric_date: Mapped[str] = mapped_column(String(10), nullable=False)
    total_entries: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_exits: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    peak_hour_label: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    hourly_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
