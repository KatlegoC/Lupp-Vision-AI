from __future__ import annotations

import logging
from typing import Optional, Tuple

import cv2
import numpy as np

logger = logging.getLogger(__name__)

_reader = None


def estimate_vehicle_color(frame_bgr: np.ndarray, bbox: Tuple[float, float, float, float]) -> str:
    """Rough dominant colour label from the vehicle body (not reliable in poor light)."""
    x1, y1, x2, y2 = bbox
    h, w = frame_bgr.shape[:2]
    xi1, yi1 = max(0, int(x1)), max(0, int(y1))
    xi2, yi2 = min(w, int(x2)), min(h, int(y2))
    rw, rh = xi2 - xi1, yi2 - yi1
    if rw < 4 or rh < 4:
        return "unknown"

    cx1 = xi1 + int(0.22 * rw)
    cx2 = xi1 + int(0.78 * rw)
    cy1 = yi1 + int(0.18 * rh)
    cy2 = yi1 + int(0.62 * rh)
    roi = frame_bgr[cy1:cy2, cx1:cx2]
    if roi.size == 0:
        return "unknown"

    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    flat = hsv.reshape(-1, 3).astype(np.float32)
    mean = np.mean(flat, axis=0)
    H, S, V = float(mean[0]), float(mean[1]), float(mean[2])

    if V < 45:
        return "black/dark"
    if S < 40 and V > 150:
        return "white/light"
    if S < 55:
        return "silver/gray"
    if H < 12 or H > 168:
        return "red"
    if H < 28:
        return "orange/yellow"
    if H < 45:
        return "yellow/gold"
    if H < 95:
        return "green"
    if H < 132:
        return "blue"
    return "purple/other"


def _plate_roi(frame_bgr: np.ndarray, bbox: Tuple[float, float, float, float]) -> np.ndarray:
    x1, y1, x2, y2 = bbox
    h, w = frame_bgr.shape[:2]
    xi1, yi1 = max(0, int(x1)), max(0, int(y1))
    xi2, yi2 = min(w, int(x2)), min(h, int(y2))
    rh = yi2 - yi1
    if rh < 8:
        return frame_bgr[yi1:yi2, xi1:xi2]
    y_lo = yi1 + int(0.52 * rh)
    return frame_bgr[y_lo:yi2, xi1:xi2]


def read_plate_text(
    frame_bgr: np.ndarray,
    bbox: Tuple[float, float, float, float],
) -> Optional[str]:
    """
    Attempt plate OCR on the lower part of the vehicle bbox.
    Often fails at distance / angle — treat as best-effort only.
    """
    global _reader
    roi = _plate_roi(frame_bgr, bbox)
    if roi.size == 0 or roi.shape[0] < 8 or roi.shape[1] < 24:
        return None

    try:
        import easyocr
    except ImportError:
        logger.warning("easyocr not installed; skip plate OCR (pip install easyocr)")
        return None

    if _reader is None:
        _reader = easyocr.Reader(["en"], gpu=False, verbose=False)

    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    gray = cv2.resize(gray, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
    thr = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 9
    )
    texts = _reader.readtext(thr, detail=0, paragraph=False)
    if not texts:
        texts = _reader.readtext(roi, detail=0, paragraph=False)
    if not texts:
        return None

    raw = " ".join(str(t) for t in texts if t)
    cleaned = "".join(c for c in raw.upper() if c.isalnum() or c in " -")
    cleaned = " ".join(cleaned.split())
    return cleaned[:32] if cleaned else None
