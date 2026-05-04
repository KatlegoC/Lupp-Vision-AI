from __future__ import annotations

from typing import Tuple

import numpy as np


def foot_point_from_bbox(xyxy: np.ndarray) -> Tuple[float, float]:
    """Bottom-centre of axis-aligned box [x1, y1, x2, y2]."""
    x1, y1, x2, y2 = map(float, xyxy)
    return (0.5 * (x1 + x2), y2)


def line_side(
    px: float,
    py: float,
    ax: float,
    ay: float,
    bx: float,
    by: float,
    eps: float = 1e-6,
) -> int:
    """
    Which side of directed segment A→B is point P on?
    Returns +1, -1, or 0 if numerically on the line.
    """
    cross = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
    if cross > eps:
        return 1
    if cross < -eps:
        return -1
    return 0
