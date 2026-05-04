"""Persist user-drawn counting lines per RTSP stream (+ legacy single-file fallback)."""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from shopsight.config import LineConfig, _load_dotenv_file


def calibration_file_path() -> Path:
    """Legacy global calibration JSON (single camera installs)."""
    _load_dotenv_file()
    raw = os.environ.get("SHOPSIGHT_CALIBRATION_PATH", "").strip()
    if raw:
        p = Path(raw)
        return p.resolve() if p.is_absolute() else (Path.cwd() / p).resolve()
    return (Path.cwd() / "shopsight_line_calibration.json").resolve()


def multi_calibration_path() -> Path:
    _load_dotenv_file()
    raw = os.environ.get("SHOPSIGHT_CALIBRATIONS_PATH", "").strip()
    if raw:
        p = Path(raw)
        return p.resolve() if p.is_absolute() else (Path.cwd() / p).resolve()
    return (Path.cwd() / "shopsight_calibrations.json").resolve()


def rtsp_calibration_key(rtsp_url: str) -> str:
    return hashlib.sha256(rtsp_url.strip().encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class CalibratedLine:
    ax: float
    ay: float
    bx: float
    by: float
    entry_on_positive_cross: bool
    ref_width: int
    ref_height: int


def _calibrated_from_dict(raw: dict[str, Any]) -> Optional[CalibratedLine]:
    try:
        rw = int(raw["ref_width"])
        rh = int(raw["ref_height"])
        if rw < 1 or rh < 1:
            return None
        return CalibratedLine(
            ax=float(raw["ax"]),
            ay=float(raw["ay"]),
            bx=float(raw["bx"]),
            by=float(raw["by"]),
            entry_on_positive_cross=bool(raw.get("entry_on_positive_cross", True)),
            ref_width=rw,
            ref_height=rh,
        )
    except (KeyError, TypeError, ValueError):
        return None


def _load_legacy_calibration() -> Optional[CalibratedLine]:
    path = calibration_file_path()
    if not path.is_file():
        return None
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return _calibrated_from_dict(raw)
    except Exception:
        return None


def load_calibration(rtsp_url: Optional[str] = None) -> Optional[CalibratedLine]:
    """Resolve calibration for this stream key; fall back to legacy global file."""
    url = (rtsp_url or "").strip()
    if url:
        mp = multi_calibration_path()
        if mp.is_file():
            try:
                data = json.loads(mp.read_text(encoding="utf-8"))
                raw_line = data.get("lines", {}).get(rtsp_calibration_key(url))
                if isinstance(raw_line, dict):
                    hit = _calibrated_from_dict(raw_line)
                    if hit is not None:
                        return hit
            except Exception:
                pass
    return _load_legacy_calibration()


def save_calibration(c: CalibratedLine, rtsp_url: Optional[str] = None) -> None:
    """Writes keyed calibration when rtsp_url is set; always mirrors to legacy path for tooling."""
    payload: dict[str, Any] = {
        "ax": c.ax,
        "ay": c.ay,
        "bx": c.bx,
        "by": c.by,
        "entry_on_positive_cross": c.entry_on_positive_cross,
        "ref_width": int(c.ref_width),
        "ref_height": int(c.ref_height),
    }

    url = (rtsp_url or "").strip()
    if url:
        mp = multi_calibration_path()
        mp.parent.mkdir(parents=True, exist_ok=True)
        data: dict[str, Any] = {"version": 1, "lines": {}}
        if mp.is_file():
            try:
                parsed = json.loads(mp.read_text(encoding="utf-8"))
                if isinstance(parsed, dict):
                    data.update(parsed)
                    if not isinstance(data.get("lines"), dict):
                        data["lines"] = {}
            except Exception:
                pass
        lines = data.setdefault("lines", {})
        assert isinstance(lines, dict)
        lines[rtsp_calibration_key(url)] = payload
        mp.write_text(json.dumps(data, indent=2), encoding="utf-8")

    legacy = calibration_file_path()
    legacy.parent.mkdir(parents=True, exist_ok=True)
    legacy.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def scale_calibrated_line_to_frame(calib: CalibratedLine, frame_w: int, frame_h: int) -> LineConfig:
    rw = max(1, calib.ref_width)
    rh = max(1, calib.ref_height)
    sx = float(frame_w) / float(rw)
    sy = float(frame_h) / float(rh)
    return LineConfig(
        ax=calib.ax * sx,
        ay=calib.ay * sy,
        bx=calib.bx * sx,
        by=calib.by * sy,
        entry_on_positive_cross=calib.entry_on_positive_cross,
    )
