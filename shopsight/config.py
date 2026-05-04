from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


def _load_dotenv_file() -> None:
    """Load repo-root `.env` into the process environment (does not override existing vars)."""
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    root = Path(__file__).resolve().parent.parent
    env_path = root / ".env"
    if env_path.is_file():
        load_dotenv(env_path, override=False)


def resolved_shopsight_db_path(explicit: Optional[str] = None) -> Path:
    """Absolute path to the events SQLite file.

    Preview worker, ``python -m shopsight.main``, and ``/api/status`` must all use the same
    resolved path — otherwise counts write to one file and the dashboard reads another.

    Relative ``SHOPSIGHT_DB_PATH`` values are anchored to the **repo root** (parent of the
    ``shopsight`` package), not ``os.getcwd()``, so starting uvicorn from another directory cannot
    split readers and writers.
    """
    _load_dotenv_file()
    repo_root = Path(__file__).resolve().parent.parent
    raw = (explicit or os.environ.get("SHOPSIGHT_DB_PATH", "shopsight_events.sqlite")).strip()
    if not raw:
        raw = "shopsight_events.sqlite"
    p = Path(raw)
    return p.resolve() if p.is_absolute() else (repo_root / p).resolve()


def _env_float(key: str, default: float) -> float:
    raw = os.environ.get(key)
    if raw is None or raw == "":
        return default
    return float(raw)


def _env_int(key: str, default: int) -> int:
    raw = os.environ.get(key)
    if raw is None or raw == "":
        return default
    return int(raw)


def _env_auth_user_id() -> Optional[str]:
    v = os.environ.get("SHOPSIGHT_AUTH_USER_ID", "").strip()
    return v if v else None


def _env_bool(key: str, default: bool = False) -> bool:
    raw = os.environ.get(key)
    if raw is None or raw == "":
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


@dataclass(frozen=True)
class LineConfig:
    """Virtual line from point a to point b (pixel coordinates in frame space)."""

    ax: float
    ay: float
    bx: float
    by: float
    # If True: crossing from negative side → positive side counts as entry; reverse = exit.
    entry_on_positive_cross: bool = True


@dataclass(frozen=True)
class Settings:
    rtsp_url: str
    line: LineConfig
    target_fps: float
    model_name: str
    db_path: str
    reconnect_delay_sec: float
    max_read_failures: int
    # Drop track state after this many frames without a detection
    track_ttl_frames: int
    vehicles_enabled: bool
    notify_whatsapp_phone: str
    notify_callmebot_api_key: str
    notify_webhook_url: str
    notify_cooldown_person_sec: float
    notify_cooldown_vehicle_sec: float
    notify_whatsapp_per_event: bool
    whatsapp_summary_interval_sec: float
    # If True: print each period summary to logs only (no CallMeBot / webhook for summaries).
    whatsapp_summary_dry_run: bool
    # Optional PostgreSQL BI (foot traffic tables + REST + /insights UI)
    database_url: str
    store_slug: str
    store_name: str
    camera_name: str
    # Supabase auth.users.id (UUID) — scopes SQLite events to this account when set.
    auth_user_id: Optional[str] = None

    @staticmethod
    def for_rtsp_stream(
        rtsp_url: str,
        *,
        target_fps: float = 8.0,
        reconnect_delay_sec: float = 2.0,
        max_read_failures: int = 15,
    ) -> "Settings":
        """Minimal settings for video ingestion only (line/model/db unused by RTSPSource)."""
        return Settings(
            rtsp_url=rtsp_url.strip(),
            line=LineConfig(0.0, 0.0, 1.0, 0.0),
            target_fps=max(1.0, float(target_fps)),
            model_name="yolov8n.pt",
            db_path="",
            reconnect_delay_sec=max(0.5, float(reconnect_delay_sec)),
            max_read_failures=max(1, int(max_read_failures)),
            track_ttl_frames=45,
            vehicles_enabled=False,
            notify_whatsapp_phone="",
            notify_callmebot_api_key="",
            notify_webhook_url="",
            notify_cooldown_person_sec=20.0,
            notify_cooldown_vehicle_sec=25.0,
            notify_whatsapp_per_event=False,
            whatsapp_summary_interval_sec=0.0,
            whatsapp_summary_dry_run=False,
            database_url="",
            store_slug="default",
            store_name="My store",
            camera_name="Entrance",
            auth_user_id=None,
        )

    @staticmethod
    def from_env() -> "Settings":
        _load_dotenv_file()
        url = os.environ.get("SHOPSIGHT_RTSP_URL", "").strip()
        if not url:
            raise RuntimeError(
                "Set SHOPSIGHT_RTSP_URL, e.g. "
                "rtsp://user:pass@192.168.1.50:554/stream1"
            )

        line = LineConfig(
            ax=_env_float("SHOPSIGHT_LINE_AX", 100),
            ay=_env_float("SHOPSIGHT_LINE_AY", 400),
            bx=_env_float("SHOPSIGHT_LINE_BX", 540),
            by=_env_float("SHOPSIGHT_LINE_BY", 400),
            entry_on_positive_cross=os.environ.get(
                "SHOPSIGHT_ENTRY_ON_POSITIVE_CROSS", "1"
            ).strip()
            not in ("0", "false", "False"),
        )

        return Settings(
            rtsp_url=url,
            line=line,
            target_fps=max(1.0, _env_float("SHOPSIGHT_TARGET_FPS", 8.0)),
            model_name=os.environ.get("SHOPSIGHT_YOLO_MODEL", "yolov8n.pt").strip(),
            db_path=str(resolved_shopsight_db_path()),
            reconnect_delay_sec=max(0.5, _env_float("SHOPSIGHT_RECONNECT_DELAY", 2.0)),
            max_read_failures=max(1, _env_int("SHOPSIGHT_MAX_READ_FAILURES", 15)),
            track_ttl_frames=max(5, _env_int("SHOPSIGHT_TRACK_TTL_FRAMES", 45)),
            vehicles_enabled=os.environ.get("SHOPSIGHT_VEHICLES_ENABLED", "1").strip()
            not in ("0", "false", "False"),
            notify_whatsapp_phone=os.environ.get(
                "SHOPSIGHT_NOTIFY_WHATSAPP_PHONE", ""
            ).strip(),
            notify_callmebot_api_key=os.environ.get(
                "SHOPSIGHT_NOTIFY_CALLMEBOT_APIKEY", ""
            ).strip(),
            notify_webhook_url=os.environ.get("SHOPSIGHT_NOTIFY_WEBHOOK_URL", "").strip(),
            notify_cooldown_person_sec=max(
                1.0, _env_float("SHOPSIGHT_NOTIFY_COOLDOWN_PERSON_SEC", 20.0)
            ),
            notify_cooldown_vehicle_sec=max(
                1.0, _env_float("SHOPSIGHT_NOTIFY_COOLDOWN_VEHICLE_SEC", 25.0)
            ),
            notify_whatsapp_per_event=_env_bool(
                "SHOPSIGHT_WHATSAPP_PER_EVENT", False
            ),
            whatsapp_summary_interval_sec=max(
                0.0,
                _env_float(
                    "SHOPSIGHT_WHATSAPP_SUMMARY_INTERVAL_MIN", 5.0
                )
                * 60.0,
            ),
            whatsapp_summary_dry_run=_env_bool(
                "SHOPSIGHT_WHATSAPP_SUMMARY_DRY_RUN", False
            ),
            database_url=os.environ.get("SHOPSIGHT_DATABASE_URL", "").strip(),
            store_slug=os.environ.get("SHOPSIGHT_STORE_SLUG", "default").strip()
            or "default",
            store_name=os.environ.get("SHOPSIGHT_STORE_NAME", "My store").strip()
            or "My store",
            camera_name=os.environ.get("SHOPSIGHT_CAMERA_NAME", "Entrance").strip()
            or "Entrance",
            auth_user_id=_env_auth_user_id(),
        )


def merge_mobile_preview_settings(rtsp_url: str, *, target_fps: float = 10.0) -> "Settings":
    """RTSP URL from the mobile app + counting line / DB / store labels from env (.env).

    Use this for the FastAPI preview worker and low-latency MJPEG proxy so entries are
    counted against SHOPSIGHT_LINE_* on the actual camera resolution (tune LINE_* if needed).
    """
    from dataclasses import replace

    _load_dotenv_file()
    url = rtsp_url.strip()
    base = Settings.for_rtsp_stream(url, target_fps=max(1.0, float(target_fps)))
    entry_pos = (
        os.environ.get("SHOPSIGHT_ENTRY_ON_POSITIVE_CROSS", "1").strip()
        not in ("0", "false", "False")
    )
    line = LineConfig(
        ax=_env_float("SHOPSIGHT_LINE_AX", 100),
        ay=_env_float("SHOPSIGHT_LINE_AY", 400),
        bx=_env_float("SHOPSIGHT_LINE_BX", 540),
        by=_env_float("SHOPSIGHT_LINE_BY", 400),
        entry_on_positive_cross=entry_pos,
    )
    db_path = str(resolved_shopsight_db_path())
    store_slug = os.environ.get("SHOPSIGHT_STORE_SLUG", "default").strip() or "default"
    store_name = os.environ.get("SHOPSIGHT_STORE_NAME", "My store").strip() or "My store"
    camera_name = os.environ.get("SHOPSIGHT_CAMERA_NAME", "Entrance").strip() or "Entrance"
    model_name = os.environ.get("SHOPSIGHT_YOLO_MODEL", "yolov8n.pt").strip() or "yolov8n.pt"
    track_ttl_frames = max(5, _env_int("SHOPSIGHT_TRACK_TTL_FRAMES", 45))
    auth_uid = _env_auth_user_id()

    return replace(
        base,
        line=line,
        db_path=db_path,
        store_slug=store_slug,
        store_name=store_name,
        camera_name=camera_name,
        model_name=model_name,
        track_ttl_frames=track_ttl_frames,
        database_url=os.environ.get("SHOPSIGHT_DATABASE_URL", "").strip(),
        auth_user_id=auth_uid,
    )
