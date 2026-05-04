"""Background RTSP + YOLO for browser MJPEG (uses preview_render.compose_preview_overlay incl. colour labels)."""

from __future__ import annotations

import logging
import os
import time
from dataclasses import dataclass, field
from threading import Event, Lock
from datetime import datetime, timezone
from typing import Callable, Optional

MJPEG_BOUNDARY = b"shopsightframe"


def maybe_downscale_bgr(frame_bgr: object, max_width: int) -> object:
    import cv2

    fh, fw = frame_bgr.shape[:2]
    if fw <= max_width or max_width <= 0:
        return frame_bgr
    nw = max_width
    nh = max(1, int(round(fh * (nw / fw))))
    return cv2.resize(frame_bgr, (nw, nh), interpolation=cv2.INTER_AREA)


def _truthy_preview_env() -> bool:
    return os.environ.get("SHOPSIGHT_UI_OPENCV_OVERLAY", "").strip().lower() in (
        "1",
        "true",
        "yes",
        "on",
    )


@dataclass
class PreviewState:
    lock: Lock = field(default_factory=Lock)
    jpeg: bytes = field(default=b"")
    connected: bool = False
    frame_no: int = 0
    people_in_frame: int = 0
    vehicles_in_frame: int = 0
    width: int = 0
    height: int = 0
    error: Optional[str] = None
    model_name: str = ""
    target_fps: float = 8.0
    fps_smooth: float = 0.0
    # Rolling mean person confidence (not ground-truth “accuracy” — see /api/status detection_signal).
    person_conf_ema: float = 0.0
    ultralytics_tracker: str = ""


def run_rtsp_preview(
    state: PreviewState,
    stop: Event,
    settings_factory: Callable[[], object],
) -> None:
    from shopsight.config import Settings
    from shopsight.detector import SceneTracker
    from shopsight.ingestion import RTSPSource
    from shopsight.preview_render import compose_preview_overlay

    source = None
    try:
        settings: Settings = settings_factory()
    except Exception as e:
        logging.getLogger(__name__).error("UI stream: invalid settings (%s)", e)
        with state.lock:
            state.error = str(e)
        return

    state.model_name = settings.model_name
    state.target_fps = settings.target_fps
    max_w = max(640, int(os.environ.get("SHOPSIGHT_UI_STREAM_MAX_WIDTH", "1400")))
    op_overlay = _truthy_preview_env()
    prev_wall = time.monotonic()
    smooth = float(settings.target_fps)
    n_frames = 0

    store = None
    person_counter = None
    calib = None
    try:
        from shopsight.calibration_store import load_calibration

        calib = load_calibration(settings.rtsp_url.strip())
    except Exception:
        pass

    try:
        from shopsight.events import EventStore

        db_path = (settings.db_path or "").strip() or "shopsight_events.sqlite"
        store = EventStore(db_path)
    except Exception as e:
        logging.getLogger(__name__).warning("Preview worker: SQLite counting disabled (%s)", e)

    from shopsight.calibration_store import scale_calibrated_line_to_frame
    from shopsight.line_crossing import LineCrossingCounter

    overlay_line = settings.line
    overlay_ready = False

    try:
        source = RTSPSource(settings)
        tracker = SceneTracker(settings.model_name)
        for frame_bgr, mono in source.frames():
            if stop.is_set():
                break
            n_frames += 1
            try:
                if not overlay_ready:
                    fh, fw = frame_bgr.shape[:2]
                    if calib is not None:
                        overlay_line = scale_calibrated_line_to_frame(
                            calib, int(fw), int(fh)
                        )
                    overlay_ready = True
                    if store is not None and person_counter is None:
                        person_counter = LineCrossingCounter(
                            line=overlay_line,
                            entry_on_positive_cross=overlay_line.entry_on_positive_cross,
                            track_ttl_frames=settings.track_ttl_frames,
                            store_slug=settings.store_slug,
                            auth_user_id=settings.auth_user_id,
                        )

                people, vehicles = tracker.track(frame_bgr)
                if people:
                    mconf = sum(p.confidence for p in people) / len(people)
                    conf_ema = mconf if conf_ema <= 0 else conf_ema * 0.88 + mconf * 0.12
                else:
                    conf_ema *= 0.985
                    if conf_ema < 1e-4:
                        conf_ema = 0.0

                if store is not None and person_counter is not None:
                    wall = datetime.now(timezone.utc)
                    for ev in person_counter.update(people, wall, mono):
                        store.append(ev)
                vis = compose_preview_overlay(
                    frame_bgr,
                    tracker,
                    people,
                    vehicles,
                    overlay_line,
                    opencv_overlay=op_overlay,
                    corner_label="Lupp Vision AI",
                )
                scaled = maybe_downscale_bgr(vis, max_w)
                import cv2

                ok, buf = cv2.imencode(
                    ".jpg", scaled, [int(cv2.IMWRITE_JPEG_QUALITY), 82]
                )
                if not ok:
                    continue
                now = time.monotonic()
                dt = max(1e-4, now - prev_wall)
                prev_wall = now
                inst = 1.0 / dt
                smooth = smooth * 0.87 + inst * 0.13

                hh, ww = scaled.shape[:2]
                with state.lock:
                    state.jpeg = buf.tobytes()
                    state.connected = True
                    state.frame_no = n_frames
                    state.error = None
                    state.people_in_frame = len(people)
                    state.vehicles_in_frame = len(vehicles)
                    state.width = ww
                    state.height = hh
                    state.fps_smooth = smooth
                    state.person_conf_ema = round(conf_ema, 4)
                    state.ultralytics_tracker = getattr(tracker, "tracker_yaml", "") or ""
            except Exception as e:
                logging.getLogger(__name__).warning("UI stream frame error: %s", e)
                with state.lock:
                    state.error = str(e)
    except Exception as e:
        logging.getLogger(__name__).exception("UI stream RTSP ended: %s", e)
        with state.lock:
            state.error = str(e)
            state.connected = False
    finally:
        if source is not None:
            source.close()
        if store is not None:
            try:
                store.close()
            except Exception:
                pass
