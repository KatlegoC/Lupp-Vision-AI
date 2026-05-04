"""Create schema + default store / camera for single-store MVP."""

from __future__ import annotations

import logging
import uuid
from typing import Tuple

from sqlalchemy import select
from sqlalchemy.orm import Session

from shopsight.bi.models import Camera, Store

logger = logging.getLogger(__name__)


def ensure_default_store_and_camera(
    session: Session,
    *,
    store_name: str,
    store_slug: str,
    camera_name: str,
    rtsp_note: str | None = None,
) -> Tuple[uuid.UUID, uuid.UUID]:
    st = session.execute(select(Store).where(Store.slug == store_slug)).scalar_one_or_none()
    if st is None:
        st = Store(name=store_name, slug=store_slug)
        session.add(st)
        session.flush()
        logger.info("BI: created store slug=%s id=%s", store_slug, st.id)

    cam = session.execute(
        select(Camera).where(
            Camera.store_id == st.id,
            Camera.name == camera_name,
        )
    ).scalar_one_or_none()

    if cam is None:
        cam = Camera(
            store_id=st.id,
            name=camera_name,
            rtsp_note=rtsp_note,
        )
        session.add(cam)
        session.flush()
        logger.info("BI: created camera %s id=%s", camera_name, cam.id)

    session.commit()
    return st.id, cam.id
