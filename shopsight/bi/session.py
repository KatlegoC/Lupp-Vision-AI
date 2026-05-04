"""Engine + sessions for PostgreSQL BI."""

from __future__ import annotations

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker


def create_session_factory(database_url: str) -> sessionmaker[Session]:
    engine = create_engine(
        database_url,
        pool_pre_ping=True,
        pool_size=3,
        max_overflow=4,
        future=True,
    )
    return sessionmaker(bind=engine, expire_on_commit=False, future=True)


def init_tables(database_url: str) -> sessionmaker:
    """Create tables idempotently; return Session factory."""
    import shopsight.bi.models  # noqa: F401 — register models with metadata

    from shopsight.bi.orm import Base

    engine = create_engine(
        database_url,
        pool_pre_ping=True,
        pool_size=3,
        max_overflow=4,
        future=True,
    )
    Base.metadata.create_all(bind=engine)
    return sessionmaker(bind=engine, expire_on_commit=False, future=True)
