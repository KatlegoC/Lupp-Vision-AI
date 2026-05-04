from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass
class PersonDetection:
    track_id: int
    foot_x: float
    foot_y: float
    confidence: float
    bbox_xyxy: Optional[Tuple[float, float, float, float]] = None


@dataclass
class VehicleDetection:
    track_id: int
    foot_x: float
    foot_y: float
    confidence: float
    label: str
    coco_class_id: int
    bbox_xyxy: Tuple[float, float, float, float]
