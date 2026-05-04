"""ShopSight web UI: optional MJPEG + SQLite dashboard on :8844."""

from __future__ import annotations

import logging
import os
import re
import socket
import threading
import time
from urllib.parse import urlparse, quote
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, Optional, Union

import secrets

from fastapi import Body, FastAPI, Form, HTTPException, Request, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, StreamingResponse
from starlette.responses import Response
from starlette.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware
from pydantic import BaseModel

from shopsight.bi.http import optional_session_factory
from shopsight.web.site_pages import (
    account_html,
    landing_html,
    login_html,
    setup_html,
    setup_type_html,
)

from shopsight.web.stream_worker import (
    MJPEG_BOUNDARY,
    PreviewState,
    run_rtsp_preview,
)

logger = logging.getLogger(__name__)

class CameraTestIn(BaseModel):
    rtsp_url: str


class PreviewConfigIn(BaseModel):
    rtsp_url: str
    store_name: Optional[str] = None
    setup_type: Optional[str] = None
    # Supabase auth.users.id — set on worker so SQLite rows are scoped to this account.
    auth_user_id: Optional[str] = None


class LineCalibrationIn(BaseModel):
    """Line endpoints in snapshot pixel space (ref_width × ref_height)."""

    rtsp_url: str
    ax: float
    ay: float
    bx: float
    by: float
    ref_width: int
    ref_height: int
    entry_on_positive_cross: Optional[bool] = True


def _grab_rtsp_snapshot_jpeg(rtsp_url: str) -> tuple[bytes, int, int]:
    """Single JPEG frame + dimensions for calibration UI."""
    import cv2

    from shopsight.config import merge_mobile_preview_settings
    from shopsight.ingestion import RTSPSource

    url = rtsp_url.strip()
    settings = merge_mobile_preview_settings(url, target_fps=12.0)
    source = RTSPSource(settings)
    source.low_latency = True
    try:
        for frame_bgr, _mono in source.frames():
            hh, ww = frame_bgr.shape[:2]
            w, h = int(ww), int(hh)
            ok, buf = cv2.imencode(
                ".jpg",
                frame_bgr,
                [int(cv2.IMWRITE_JPEG_QUALITY), 82],
            )
            if not ok:
                raise RuntimeError("jpeg encode failed")
            return buf.tobytes(), w, h
        raise RuntimeError("no frame from RTSP")
    finally:
        source.close()


def _slug_label(s: str) -> str:
    raw = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return raw[:48] or "default"


def _status_store_slug(query_slug: Optional[str] = None) -> str:
    """Slug for /api/status SQLite slice: query wins, else SHOPSIGHT_STORE_SLUG, else default."""
    q = (query_slug or "").strip()
    if q:
        return q[:48]
    return (os.environ.get("SHOPSIGHT_STORE_SLUG", "") or "default").strip() or "default"


def _status_auth_user_id(query_uid: Optional[str] = None) -> Optional[str]:
    """Tenant id for SQLite: explicit query (incl. empty = anonymous) wins; else SHOPSIGHT_AUTH_USER_ID."""
    if query_uid is not None:
        q = (query_uid or "").strip()
        return q[:128] if q else None
    v = (os.environ.get("SHOPSIGHT_AUTH_USER_ID", "") or "").strip()
    return v if v else None


def _load_env_first() -> None:
    from shopsight.config import _load_dotenv_file

    _load_dotenv_file()


def _truthy_stream() -> bool:
    return os.environ.get("SHOPSIGHT_UI_STREAM", "0").strip().lower() in (
        "1",
        "true",
        "yes",
        "on",
    )


def _db_path_resolved() -> Path:
    from shopsight.config import resolved_shopsight_db_path

    return resolved_shopsight_db_path()


def _today_utc_prefix() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def dashboard_payload_sqlite_only(
    store_slug: str = "default", auth_user_id: Optional[str] = None
) -> Dict[str, Any]:
    today = _today_utc_prefix()
    db_file = _db_path_resolved()
    slug = (store_slug or "").strip() or "default"
    out: Dict[str, Any] = {
        "date_utc": today,
        "database_path": str(db_file),
        "database_found": db_file.is_file(),
        "people": None,
        "vehicle_passes_today": None,
        "error": None,
        "store_slug": slug,
        "auth_user_id": auth_user_id,
    }

    if not db_file.is_file():
        out["error"] = (
            "Database file not found — run ShopSight ingestion first (`python -m shopsight.main`)."
        )
        return out

    try:
        from shopsight.events import EventStore
        from shopsight.metrics import aggregate_day

        store = EventStore(str(db_file))
        try:
            rows = store.fetch_day_rows(today, slug, auth_user_id)
            out["people"] = aggregate_day(today, rows)
            out["vehicle_passes_today"] = store.count_vehicle_passes_for_day(
                today, slug, auth_user_id
            )
        finally:
            store.close()
    except Exception as e:
        logger.exception("Dashboard DB read failed")
        out["error"] = str(e)

    return out


def _password_configured() -> bool:
    _load_env_first()
    return bool(os.environ.get("SHOPSIGHT_ACCOUNT_PASSWORD", "").strip())


def account_allowed(request: Request) -> bool:
    """If SHOPSIGHT_ACCOUNT_PASSWORD is unset, console is open (dev)."""
    if not _password_configured():
        return True
    return bool(request.session.get("account"))


def _session_secret_key() -> str:
    _load_env_first()
    raw = os.environ.get("SHOPSIGHT_SESSION_SECRET", "").strip()
    return raw or "shopsight-dev-session-secret-change-in-production"


def _password_chars_match(given: str, expected: str) -> bool:
    ga = given.encode("utf-8")
    ex = expected.encode("utf-8")
    if len(ga) != len(ex):
        return False
    return secrets.compare_digest(ga, ex)


def merge_api_status(
    preview_state: Optional[PreviewState],
    store_slug: str = "default",
    auth_user_id: Optional[str] = None,
) -> Dict[str, Any]:
    out = dashboard_payload_sqlite_only(store_slug, auth_user_id)
    if preview_state is None:
        out["streaming_ui"] = False
        return out

    out["streaming_ui"] = True
    with preview_state.lock:
        ema = float(getattr(preview_state, "person_conf_ema", 0.0) or 0.0)
        tr = str(getattr(preview_state, "ultralytics_tracker", "") or "")
        out.update(
            {
                "preview_connected": preview_state.connected,
                "preview_error": preview_state.error,
                "target_fps_config": round(preview_state.target_fps, 2),
                "fps_smooth": round(preview_state.fps_smooth, 1),
                "frame_no": preview_state.frame_no,
                "people_in_frame": preview_state.people_in_frame,
                "vehicles_in_frame": preview_state.vehicles_in_frame,
                "stream_resolution": {
                    "width": preview_state.width,
                    "height": preview_state.height,
                },
                "model": preview_state.model_name,
                # Honest UX: signal strength from the detector, not labelled benchmark accuracy.
                "detection_signal": {
                    "person_confidence_ema": round(ema, 3) if ema > 1e-6 else None,
                    "ultralytics_tracker": tr or None,
                    "note": (
                        "EMA of person-box confidence only — not ground-truth counting accuracy. "
                        "For audit-grade metrics you need labelled video or a controlled test harness."
                    ),
                },
            }
        )
    return out


def create_app() -> FastAPI:
    _load_env_first()
    stream_on = _truthy_stream()
    preview_state: Optional[PreviewState] = PreviewState() if stream_on else None
    stop_evt = threading.Event()  # app shutdown
    worker_stop_evt = threading.Event()  # current stream worker
    worker_thr: Optional[threading.Thread] = None
    worker_lock = threading.Lock()
    preview_rtsp_url: Optional[str] = None

    def _start_worker() -> None:
        """(Re)start the background YOLO+MJPEG worker for /stream.mjpeg."""
        nonlocal worker_thr
        if preview_state is None:
            return

        # Fresh stop event for the new worker.
        worker_stop_evt.clear()

        def _factory() -> Any:
            from shopsight.config import Settings, merge_mobile_preview_settings

            # Prefer the dynamically configured RTSP URL if set; else fall back to env.
            if preview_rtsp_url:
                fps = float(os.environ.get("SHOPSIGHT_TARGET_FPS", "12"))
                return merge_mobile_preview_settings(preview_rtsp_url, target_fps=fps)
            return Settings.from_env()

        worker_thr = threading.Thread(
            target=run_rtsp_preview,
            args=(preview_state, worker_stop_evt, _factory),
            name="ShopSightWebStream",
            daemon=True,
        )
        worker_thr.start()

    def _stop_worker() -> None:
        """Stop current worker if running."""
        nonlocal worker_thr
        if worker_thr is None:
            return
        worker_stop_evt.set()
        worker_thr.join(timeout=6.0)
        worker_thr = None

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        if preview_state is not None:
            with worker_lock:
                _start_worker()
            logger.info(
                "Browser MJPEG on (colour labels on boxes). SQLite + stream at "
                "http://%s:%s (set SHOPSIGHT_UI_STREAM=0 to disable stream).",
                os.environ.get("SHOPSIGHT_UI_HOST", "127.0.0.1"),
                os.environ.get("SHOPSIGHT_UI_PORT", "8844"),
            )
        yield
        stop_evt.set()
        with worker_lock:
            _stop_worker()

    app = FastAPI(title="ShopSight", lifespan=lifespan)
    app.add_middleware(SessionMiddleware, secret_key=_session_secret_key(), session_cookie="shopsight_sess")
    # Allow the Expo web app (localhost:8083) to call backend APIs during testing.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:8083",
            "http://127.0.0.1:8083",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Frame-Width", "X-Frame-Height"],
    )

    _pg_url = os.environ.get("SHOPSIGHT_DATABASE_URL", "").strip()
    _sf_bi = optional_session_factory(_pg_url)
    if _sf_bi is not None:
        from shopsight.bi.http import build_bi_router, insights_bundle_html

        app.include_router(build_bi_router(_sf_bi))

        @app.get("/insights", response_class=HTMLResponse)
        def insights() -> str:
            return insights_bundle_html()

    _store_slug = os.environ.get("SHOPSIGHT_STORE_SLUG", "default").strip() or "default"
    _store_display = os.environ.get("SHOPSIGHT_STORE_NAME", "My store").strip() or "My store"

    _landing_dir = Path(__file__).resolve().parent / "static" / "landing"
    _landing_index = _landing_dir / "index.html"
    _landing_assets = _landing_dir / "assets"

    @app.get("/", response_model=None)
    def landing() -> Union[FileResponse, HTMLResponse]:
        """React landing from `web/` build (`npm run build`); fallback to inline HTML if missing."""
        if _landing_index.is_file():
            return FileResponse(_landing_index)
        return HTMLResponse(landing_html())

    @app.get("/marketing-classic", response_class=HTMLResponse)
    def landing_classic() -> str:
        """Previous inline marketing page (no npm build)."""
        return landing_html()

    if _landing_assets.is_dir():
        app.mount(
            "/assets",
            StaticFiles(directory=str(_landing_assets)),
            name="landing_assets",
        )

    @app.get("/stats", response_class=HTMLResponse)
    def stats_legacy() -> str:
        return STREAM_INDEX_HTML if stream_on else SQLITE_INDEX_HTML

    DOWNLOAD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>Lupp Vision AI — Download</title>
  <style>
    :root { --bg:#070707; --card:#0f0f10; --border:rgba(255,255,255,.10); --muted:rgba(255,255,255,.62); --text:#fff;}
    body{ margin:0; font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial; background:var(--bg); color:var(--text);}
    main{ max-width: 980px; margin:0 auto; padding: 64px 20px 72px;}
    h1{ margin:0; font-size: 40px; letter-spacing:-.03em; line-height:1.06;}
    p{ margin: 14px 0 0; color: var(--muted); font-size: 16px; line-height: 1.55; max-width: 60ch;}
    .grid{ margin-top: 26px; display:grid; grid-template-columns: 1fr; gap: 14px;}
    @media (min-width: 760px){ .grid{ grid-template-columns: 1fr 1fr; gap: 16px; } }
    .card{ border: 1px solid var(--border); background: rgba(255,255,255,.03); border-radius: 16px; padding: 18px 18px;}
    .card h2{ margin:0; font-size: 14px; letter-spacing:.08em; text-transform:uppercase; color: rgba(255,255,255,.72); }
    .btnrow{ display:flex; flex-wrap:wrap; gap: 10px; margin-top: 14px;}
    a.btn{ display:inline-flex; align-items:center; justify-content:center; height: 44px; padding: 0 16px; border-radius: 10px; text-decoration:none; font-weight: 600; font-size: 14px;}
    a.primary{ background:#fff; color:#0b0b0b;}
    a.ghost{ border:1px solid rgba(255,255,255,.18); color:#fff; background: transparent;}
    .fine{ margin-top: 22px; font-size: 12px; color: rgba(255,255,255,.55);}
    code{ background: rgba(255,255,255,.08); padding: .12em .4em; border-radius: 6px;}
  </style>
</head>
<body>
  <main>
    <h1>Lupp Vision AI mobile app</h1>
    <p>Onboarding, camera setup, and the dashboard now live in the app. Use the links below to install (placeholders until your store links are ready).</p>
    <div class="grid">
      <div class="card">
        <h2>iPhone</h2>
        <div class="btnrow">
          <a class="btn primary" href="#" aria-label="Download on the App Store">App Store (coming soon)</a>
          <a class="btn ghost" href="#" aria-label="Request an iOS install link">Request link</a>
        </div>
        <div class="fine">When available, we’ll replace this with your App Store URL.</div>
      </div>
      <div class="card">
        <h2>Android</h2>
        <div class="btnrow">
          <a class="btn primary" href="#" aria-label="Get it on Google Play">Google Play (coming soon)</a>
          <a class="btn ghost" href="#" aria-label="Request an Android install link">Request link</a>
        </div>
        <div class="fine">When available, we’ll replace this with your Play Store URL.</div>
      </div>
    </div>
    <p class="fine">Developer note: this website remains marketing-only. Existing console routes now redirect here.</p>
  </main>
</body>
</html>"""

    @app.get("/download", response_class=HTMLResponse)
    def download() -> str:
        return DOWNLOAD_HTML

    @app.get("/login", response_model=None)
    def login_get(request: Request) -> Union[HTMLResponse, RedirectResponse]:
        return RedirectResponse("/download", status_code=303)

    @app.post("/login", response_model=None)
    def login_post(request: Request, password: str = Form("")) -> Union[RedirectResponse, HTMLResponse]:
        return RedirectResponse("/download", status_code=303)

    @app.get("/logout")
    def logout(request: Request) -> RedirectResponse:
        request.session.clear()
        return RedirectResponse("/", status_code=303)

    @app.get("/setup", response_model=None)
    def setup_page(request: Request) -> Union[HTMLResponse, RedirectResponse]:
        return RedirectResponse("/download", status_code=303)

    @app.get("/setup/{dtype}", response_model=None)
    def setup_type_page(dtype: str, request: Request) -> Union[HTMLResponse, RedirectResponse]:
        return RedirectResponse("/download", status_code=303)

    @app.get("/app", response_model=None)
    def app_console(
        request: Request, type: str = "", monitor: str = ""
    ) -> Union[HTMLResponse, RedirectResponse]:
        return RedirectResponse("/download", status_code=303)

    @app.get("/api/app/bootstrap")
    def app_bootstrap(request: Request) -> JSONResponse:
        return JSONResponse(
            {
                "streaming_ui": preview_state is not None,
                "store_slug": _store_slug,
                "store_name": _store_display,
            }
        )

    @app.get("/api/status")
    def api_status(
        store_slug: Optional[str] = Query(None),
        auth_user_id: Optional[str] = Query(
            None,
            description="Supabase auth user id; when present (incl. empty), syncs worker SHOPSIGHT_AUTH_USER_ID.",
        ),
    ) -> JSONResponse:
        slug = _status_store_slug(store_slug)
        uid = _status_auth_user_id(auth_user_id)
        # Keep the MJPEG worker aligned with the polling client (single-tenant demo per process).
        if auth_user_id is not None:
            if uid:
                os.environ["SHOPSIGHT_AUTH_USER_ID"] = uid
            else:
                os.environ.pop("SHOPSIGHT_AUTH_USER_ID", None)
        return JSONResponse(merge_api_status(preview_state, store_slug=slug, auth_user_id=uid))

    @app.post("/api/preview/config")
    def api_preview_config(payload: PreviewConfigIn = Body(...)) -> JSONResponse:
        """Set the RTSP URL used by the YOLO+MJPEG preview worker (/stream.mjpeg)."""
        if preview_state is None:
            raise HTTPException(status_code=400, detail="streaming_ui disabled (set SHOPSIGHT_UI_STREAM=1)")
        url = (payload.rtsp_url or "").strip()
        if not url:
            raise HTTPException(status_code=400, detail="rtsp_url required")
        if payload.setup_type and payload.setup_type.strip():
            os.environ["SHOPSIGHT_SETUP_TYPE"] = payload.setup_type.strip()
        if payload.store_name and payload.store_name.strip():
            os.environ["SHOPSIGHT_STORE_NAME"] = payload.store_name.strip()
            os.environ["SHOPSIGHT_STORE_SLUG"] = _slug_label(payload.store_name.strip())
        if payload.auth_user_id is not None:
            aid = (payload.auth_user_id or "").strip()
            if aid:
                os.environ["SHOPSIGHT_AUTH_USER_ID"] = aid
            else:
                os.environ.pop("SHOPSIGHT_AUTH_USER_ID", None)
        nonlocal preview_rtsp_url
        with worker_lock:
            preview_rtsp_url = url
            # Reset visible state so UI doesn't show stale data.
            with preview_state.lock:
                preview_state.connected = False
                preview_state.frame_no = 0
                preview_state.people_in_frame = 0
                preview_state.vehicles_in_frame = 0
                preview_state.width = 0
                preview_state.height = 0
                preview_state.error = None
                preview_state.jpeg = b""
            _stop_worker()
            _start_worker()
        return JSONResponse({"ok": True})

    @app.post("/api/camera/test")
    def api_camera_test(payload: CameraTestIn = Body(...)) -> JSONResponse:
        """Try opening RTSP and reading a few frames. Returns ok/error for mobile app testing."""
        url = (payload.rtsp_url or "").strip()
        if not url:
            raise HTTPException(status_code=400, detail="rtsp_url required")

        # Preflight: parse + TCP connect to host:port for fast diagnostics.
        host = None
        port = None
        tcp_ok = None
        tcp_error = None
        try:
            p = urlparse(url)
            host = p.hostname
            port = int(p.port or 554)
            if host:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(2.0)
                try:
                    s.connect((host, port))
                    tcp_ok = True
                finally:
                    s.close()
        except Exception as e:
            tcp_ok = False
            tcp_error = str(e)

        # Use the exact same RTSP stack as the web MJPEG worker (RTSPSource: TCP + PyAV fallback).
        try:
            from shopsight.config import Settings
            from shopsight.ingestion import RTSPSource

            # For a "test" endpoint we want a fast answer (no 30s OpenCV RTSP hangs).
            # We still use RTSPSource (same stack as web), but force the PyAV backend
            # and a short give-up window for "no frames" during initial connect.
            import os
            import concurrent.futures
            prev_backend = os.environ.get("SHOPSIGHT_RTSP_BACKEND")
            prev_give_up = os.environ.get("SHOPSIGHT_PYAV_GIVE_UP_SEC")
            os.environ["SHOPSIGHT_RTSP_BACKEND"] = "av"
            os.environ["SHOPSIGHT_PYAV_GIVE_UP_SEC"] = "6"

            def _attempt() -> tuple[int, int | None, int | None]:
                settings = Settings.for_rtsp_stream(url, target_fps=8.0)
                source = RTSPSource(settings)
                frames = 0
                w = h = None
                try:
                    for frame_bgr, _mono in source.frames():
                        frames += 1
                        if frame_bgr is not None and (w is None or h is None):
                            hh, ww = frame_bgr.shape[:2]
                            w, h = int(ww), int(hh)
                        if frames >= 6:
                            break
                finally:
                    source.close()
                return frames, w, h

            ex = concurrent.futures.ThreadPoolExecutor(max_workers=1)
            fut = ex.submit(_attempt)
            try:
                frames, w, h = fut.result(timeout=8.0)
            except concurrent.futures.TimeoutError as te:
                # Don't block waiting for a potentially-stuck native RTSP open.
                raise TimeoutError("timeout opening RTSP stream") from te
            finally:
                ex.shutdown(wait=False, cancel_futures=True)
                # Restore env to avoid affecting the rest of the app.
                if prev_backend is None:
                    os.environ.pop("SHOPSIGHT_RTSP_BACKEND", None)
                else:
                    os.environ["SHOPSIGHT_RTSP_BACKEND"] = prev_backend
                if prev_give_up is None:
                    os.environ.pop("SHOPSIGHT_PYAV_GIVE_UP_SEC", None)
                else:
                    os.environ["SHOPSIGHT_PYAV_GIVE_UP_SEC"] = prev_give_up

            return JSONResponse(
                {
                    "ok": frames > 0,
                    "frames_read": frames,
                    "width": w,
                    "height": h,
                    "target": {"host": host, "port": port},
                    "tcp_connect": {"ok": tcp_ok, "error": tcp_error},
                }
            )
        except Exception as e:
            msg = str(e)
            low = msg.lower()
            hint = None
            if "operation not permitted" in low or "not permitted" in low:
                hint = (
                    "macOS blocked local network access for the backend process. "
                    "Enable Local Network for Terminal and python: System Settings → "
                    "Privacy & Security → Local Network."
                )
            elif "timeout" in low:
                hint = (
                    "Timed out trying to open the RTSP stream. "
                    "Check the RTSP path, credentials, and that this backend machine can reach the camera "
                    "(usually port 554). If your password contains '@', encode it as %40."
                )
            return JSONResponse(
                {
                    "ok": False,
                    "error": msg,
                    "hint": hint,
                    "target": {"host": host, "port": port},
                    "tcp_connect": {"ok": tcp_ok, "error": tcp_error},
                }
            )

    @app.get("/api/camera/snapshot.jpg")
    def api_camera_snapshot(rtsp_url: str = Query(..., description="RTSP URL")) -> Response:
        """One still frame from the stream for drawing the counting line."""
        url = (rtsp_url or "").strip()
        if not url:
            raise HTTPException(status_code=400, detail="rtsp_url required")
        import concurrent.futures

        ex = concurrent.futures.ThreadPoolExecutor(max_workers=1)
        try:
            fut = ex.submit(_grab_rtsp_snapshot_jpeg, url)
            jpeg, w, h = fut.result(timeout=18.0)
        except concurrent.futures.TimeoutError:
            raise HTTPException(
                status_code=504,
                detail="Timed out grabbing snapshot — check RTSP URL and network.",
            ) from None
        except Exception as e:
            logger.warning("snapshot failed: %s", e)
            raise HTTPException(status_code=502, detail=str(e)) from e
        finally:
            ex.shutdown(wait=False)

        return Response(
            content=jpeg,
            media_type="image/jpeg",
            headers={
                "Cache-Control": "no-store",
                "X-Frame-Width": str(w),
                "X-Frame-Height": str(h),
            },
        )

    @app.get("/api/camera/line")
    def api_camera_line_get(rtsp_url: Optional[str] = Query(None)) -> JSONResponse:
        """Saved calibration vs defaults from env (.env)."""
        _load_env_first()
        from shopsight.calibration_store import load_calibration
        from shopsight.config import _env_float

        entry_pos = os.environ.get(
            "SHOPSIGHT_ENTRY_ON_POSITIVE_CROSS", "1"
        ).strip() not in ("0", "false", "False")
        defaults = {
            "ax": _env_float("SHOPSIGHT_LINE_AX", 100),
            "ay": _env_float("SHOPSIGHT_LINE_AY", 400),
            "bx": _env_float("SHOPSIGHT_LINE_BX", 540),
            "by": _env_float("SHOPSIGHT_LINE_BY", 400),
            "entry_on_positive_cross": entry_pos,
        }
        cam = (rtsp_url or "").strip()
        c = load_calibration(cam if cam else None)
        saved = None
        if c is not None:
            saved = {
                "ax": c.ax,
                "ay": c.ay,
                "bx": c.bx,
                "by": c.by,
                "entry_on_positive_cross": c.entry_on_positive_cross,
                "ref_width": c.ref_width,
                "ref_height": c.ref_height,
            }
        return JSONResponse({"defaults": defaults, "saved": saved})

    @app.post("/api/camera/line")
    def api_camera_line_save(payload: LineCalibrationIn = Body(...)) -> JSONResponse:
        """Persist counting line and reload the preview worker if streaming is on."""
        cam = (payload.rtsp_url or "").strip()
        if not cam:
            raise HTTPException(status_code=400, detail="rtsp_url required")

        rw = int(payload.ref_width)
        rh = int(payload.ref_height)
        if rw < 1 or rh < 1:
            raise HTTPException(
                status_code=400,
                detail="ref_width and ref_height must be positive",
            )

        from shopsight.calibration_store import CalibratedLine, save_calibration

        ep = (
            payload.entry_on_positive_cross
            if payload.entry_on_positive_cross is not None
            else True
        )
        save_calibration(
            CalibratedLine(
                ax=float(payload.ax),
                ay=float(payload.ay),
                bx=float(payload.bx),
                by=float(payload.by),
                entry_on_positive_cross=bool(ep),
                ref_width=rw,
                ref_height=rh,
            ),
            cam,
        )

        if preview_state is not None:
            nonlocal preview_rtsp_url
            with worker_lock:
                preview_rtsp_url = cam
                with preview_state.lock:
                    preview_state.connected = False
                    preview_state.frame_no = 0
                    preview_state.people_in_frame = 0
                    preview_state.vehicles_in_frame = 0
                    preview_state.width = 0
                    preview_state.height = 0
                    preview_state.error = None
                    preview_state.jpeg = b""
                _stop_worker()
                _start_worker()

        return JSONResponse({"ok": True})

    @app.get("/api/camera/preview.mjpeg")
    def api_camera_preview_mjpeg(
        rtsp_url: str = Query(..., description="RTSP URL to preview"),
        fps: float = Query(18.0, ge=4.0, le=30.0),
    ) -> StreamingResponse:
        """Proxy RTSP → MJPEG so mobile/web can render a live preview.

        Low-latency: flush RTSP buffers + minimal throttling (see RTSPSource.low_latency).
        """
        url = (rtsp_url or "").strip()
        if not url:
            raise HTTPException(status_code=400, detail="rtsp_url required")

        from shopsight.config import merge_mobile_preview_settings
        from shopsight.ingestion import RTSPSource

        # Encode with OpenCV for simplicity.
        try:
            import cv2  # type: ignore
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"cv2 required for MJPEG encoding: {e}")

        settings = merge_mobile_preview_settings(url, target_fps=min(float(fps), 30.0))
        source = RTSPSource(settings)
        source.low_latency = True

        def chunks() -> Iterator[bytes]:
            try:
                for frame_bgr, _mono in source.frames():
                    ok, buf = cv2.imencode(".jpg", frame_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 72])
                    if not ok:
                        continue
                    blob = bytes(buf)
                    yield (
                        b"--"
                        + MJPEG_BOUNDARY
                        + b"\r\nContent-Type: image/jpeg\r\n"
                        + f"Content-Length: {len(blob)}\r\n\r\n".encode("ascii")
                        + blob
                        + b"\r\n"
                    )
            except GeneratorExit:
                raise
            except Exception:
                # Client disconnects or RTSP errors should just end the stream.
                return
            finally:
                source.close()

        # Some clients are picky; include boundary + disable caching.
        headers = {
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0",
            "X-RTSP-URL": quote(url[:200], safe=":/@?=&%._-"),
        }
        return StreamingResponse(
            chunks(),
            media_type=f"multipart/x-mixed-replace; boundary={MJPEG_BOUNDARY.decode('ascii')}",
            headers=headers,
        )

    if stream_on:

        def mjpeg_chunks() -> Iterator[bytes]:
            assert preview_state is not None
            while True:
                with preview_state.lock:
                    blob = preview_state.jpeg
                    tfps = float(preview_state.target_fps or 8.0)
                if len(blob) < 200:
                    time.sleep(0.06)
                    continue
                yield (
                    b"--"
                    + MJPEG_BOUNDARY
                    + b"\r\nContent-Type: image/jpeg\r\n\r\n"
                    + blob
                    + b"\r\n"
                )
                time.sleep(min(1.0 / max(tfps, 1.0), 0.45))

        @app.get("/stream.mjpeg")
        def stream_mjpeg() -> StreamingResponse:
            return StreamingResponse(
                mjpeg_chunks(),
                media_type="multipart/x-mixed-replace; boundary=shopsightframe",
            )

    return app


app = create_app()


SQLITE_INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>ShopSight — Dashboard</title>
  <style>
    :root { --bg:#0d1117; --card:#161b22; --border:#30363d; --muted:#8b949e; --text:#e6edf3; --accent:#58a6ff;}
    body { margin:0; font-family:system-ui,sans-serif; background:var(--bg); color:var(--text);}
    header { padding:1.25rem 1.75rem; border-bottom:1px solid var(--border);}
    h1 { margin:0; font-size:1.2rem; font-weight:600;}
    p.desc { margin:0.4rem 0 0; color:var(--muted); font-size:0.9rem; max-width:52rem;}
    main { padding:1.25rem 1.75rem 2rem; max-width:900px; margin:0 auto;}
    .stats { display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr)); gap:0.85rem; margin-top:1rem;}
    .stat { background:var(--card); border:1px solid var(--border); border-radius:10px; padding:1rem 1.15rem;}
    .stat .lbl { font-size:0.72rem; text-transform:uppercase; letter-spacing:.06em; color:var(--muted);}
    .stat .num { font-size:1.65rem; font-weight:600; margin-top:0.35rem; color:var(--accent);}
    .stat .extra { margin-top:0.35rem; font-size:0.78rem; color:var(--muted); word-break:break-all;}
    .err-box { margin-top:1rem; padding:.9rem 1rem; border-radius:10px; background:rgba(248,81,73,.12);
      border:1px solid rgba(248,81,73,.4); color:#ffa198; font-size:0.88rem;}
    .err-box.none { display:none;}
    footer { padding:1rem 1.75rem 2rem; font-size:0.82rem; color:var(--muted);}
    code { background:rgba(110,118,129,.2); padding:0.1em 0.35em; border-radius:4px; font-size:0.88em;}
  </style>
</head>
<body>
  <header>
    <h1>ShopSight</h1>
    <p class="desc">SQLite-only mode. Enable live video + colour overlays with <code>SHOPSIGHT_UI_STREAM=1</code> in <code>.env</code>.</p>
  </header>
  <main>
    <div id="err" class="err-box none"></div>
    <div class="stats" id="stats"></div>
  </main>
  <footer>Reads <code>SHOPSIGHT_DB_PATH</code> (usually <code>shopsight_events.sqlite</code>).</footer>
  <script>
    function row(l, v, e) {
      return '<div class="stat"><div class="lbl">' + l + '</div><div class="num">' + v + '</div>' + (e?'<div class="extra">' + e + '</div>':'') + '</div>';
    }
    async function tick(){
      try {
        var r = await fetch('/api/status'); var j = await r.json();
        var e = document.getElementById('err');
        if (j.error) { e.textContent = j.error; e.classList.remove('none'); }
        else { e.textContent=''; e.classList.add('none'); }
        var pp = j.people;
        var html='';
        html+=row('Date (UTC)', j.date_utc||'','');
        html+=row('People (today)', pp? String(pp.total_people||0) : '–', pp?'peak '+ (pp.peak_hour||'–'):'');
        html+=row('Vehicles (today)', j.vehicle_passes_today!=null? String(j.vehicle_passes_today): '–','');
        html+=row('Database', j.database_found?'found':'missing', String(j.database_path||''));
        document.getElementById('stats').innerHTML=html;
      } catch(x) {
        var e=document.getElementById('err'); e.textContent='Failed to load'; e.classList.remove('none');
      }
    }
    setInterval(tick, 5000); tick();
  </script>
</body>
</html>
"""


STREAM_INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>ShopSight — Live + stats</title>
  <style>
    :root { --bg:#0d1117; --card:#161b22; --border:#30363d; --muted:#8b949e; --text:#e6edf3; --accent:#58a6ff;}
    body { margin:0; font-family:system-ui,sans-serif; background:var(--bg); color:var(--text);}
    header { padding:1.25rem 1.75rem; border-bottom:1px solid var(--border);}
    h1 { margin:0; font-size:1.2rem; font-weight:600;}
    p.desc { margin:0.4rem 0 0; color:var(--muted); font-size:0.88rem; max-width:54rem;}
    main { padding:1.25rem 1.75rem 2rem; max-width:1280px; margin:0 auto;}
    .feed { border:1px solid var(--border); border-radius:12px; overflow:hidden; background:#000; line-height:0;}
    .feed img { width:100%; height:auto; display:block; min-height:200px;}
    .stats { display:grid; grid-template-columns:repeat(auto-fit,minmax(140px,1fr)); gap:0.85rem; margin-top:1.25rem;}
    .stat { background:var(--card); border:1px solid var(--border); border-radius:10px; padding:1rem;}
    .stat .lbl { font-size:0.68rem; text-transform:uppercase; letter-spacing:.06em; color:var(--muted);}
    .stat .num { font-size:1.55rem; font-weight:600; margin-top:0.35rem; color:var(--accent);}
    .stat .extra { margin-top:0.35rem; font-size:0.74rem; color:var(--muted); word-break:break-all;}
    .err-box { margin-top:1rem; padding:.85rem 1rem; border-radius:10px; background:rgba(248,81,73,.15);
      border:1px solid rgba(248,81,73,.35); color:#ffa198; font-size:0.86rem;}
    .err-box.none{display:none;}
    footer { padding:1rem 0 2rem; font-size:0.8rem; color:var(--muted);}
    code { background:rgba(110,118,129,.22); padding:0.08em .32em; border-radius:4px;}
  </style>
</head>
<body>
  <header>
    <h1>ShopSight</h1>
    <p class="desc">MJPEG preview uses YOLO + magenta counting line — <strong>bright “colour ~…” labels</strong> sit inside each car box (rough HSV). Daily totals below come from SQLite if <code>shopsight_events.sqlite</code> exists.</p>
  </header>
  <main>
    <div class="feed"><img src="/stream.mjpeg" alt="MJPEG"/></div>
    <div id="err" class="err-box none"></div>
    <div class="stats" id="stats"></div>
  </main>
  <footer>Set <code>SHOPSIGHT_UI_STREAM=0</code> for DB-only dashboard. Do not run <code>detect_rtsp</code> simultaneously on the same RTSP URL.</footer>
  <script>
    function row(l,v,e){return '<div class="stat"><div class="lbl">'+l+'</div><div class="num">'+v+'</div>'+(e?'<div class="extra">'+e+'</div>':'')+'</div>';}
    async function tick(){
      try {
        var r=await fetch('/api/status'); var j=await r.json();
        var E=document.getElementById('err');
        var pe=[j.preview_error,j.error].filter(Boolean).join(' · ');
        if(pe){ E.textContent=pe; E.classList.remove('none');} else { E.classList.add('none'); E.textContent=''; }
        var html='', pp=j.people;
        if(j.streaming_ui){
          html+=row('Frames', String(j.frame_no||0), j.preview_connected?'stream':'…');
          html+=row('People (frame)', String(j.people_in_frame ?? 0), '');
          html+=row('Vehicles (frame)', String(j.vehicles_in_frame ?? 0), '');
          html+=row('MJPEG FPS ~', (j.fps_smooth!=null? Number(j.fps_smooth).toFixed(1): '?'),
            ((j.stream_resolution||{}).width||'')+'×'+((j.stream_resolution||{}).height||''));
          html+=row('Model', (j.model||'–').replace(/</g,''), 'YOLO');
        }
        html+= row('Date (UTC)', j.date_utc||'', '');
        html+= row('People today', pp? String(pp.total_people||0) : '–', pp?'peak '+ (pp.peak_hour||'–'): '');
        html+= row('Vehicle passes today', j.vehicle_passes_today!=null? String(j.vehicle_passes_today): '–','');
        html+= row('Database', j.database_found?'found':'missing', String(j.database_path||''));
        document.getElementById('stats').innerHTML=html;
      }catch(x){ document.getElementById('err').textContent='API error'; document.getElementById('err').classList.remove('none');}
    }
    setInterval(tick,1600); tick();
  </script>
</body>
</html>
"""
