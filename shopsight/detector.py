"""Vision stack: YOLOv8 + Ultralytics multi-object tracker.

Default **BoT-SORT** (``botsort.yaml``) fuses motion with light appearance cues — the practical
step-up from plain ByteTrack for **stabler track IDs** across the line without a separate
FastReID/torchreid service. Override with ``SHOPSIGHT_ULTRALYTICS_TRACKER=bytetrack.yaml`` for
maximum speed. Full ReID (StrongSORT-style) is still a larger integration (BoxMOT / custom).
"""

from __future__ import annotations

import math
import os
from typing import List, Optional

import numpy as np
from ultralytics import YOLO

from shopsight.tracks import PersonDetection, VehicleDetection

# COCO indices (YOLOv8)
_COCO_PERSON = 0
_COCO_VEHICLE = {
    2: "car",
    3: "motorcycle",
    5: "bus",
    7: "truck",
}

_SCENE_CLASSES = [_COCO_PERSON] + list(_COCO_VEHICLE.keys())


def _infer_imgsz(frame_bgr: np.ndarray) -> int:
    """Ultralytics ``imgsz`` for ``track()`` / ``predict()``.

    Optional override: ``SHOPSIGHT_TRACK_IMGSZ`` (320–1280). Otherwise HD uses 960 instead of
    1280 so preview + counting keep higher FPS on CPU; set ``SHOPSIGHT_TRACK_IMGSZ=1280`` if you
    need maximum small-object recall at the cost of speed.
    """
    raw = os.environ.get("SHOPSIGHT_TRACK_IMGSZ", "").strip()
    if raw.isdigit():
        v = int(raw)
        if 320 <= v <= 1280:
            return v
    long_side = max(frame_bgr.shape[0], frame_bgr.shape[1])
    if long_side <= 960:
        return 640
    return 960


def _track_conf() -> float:
    raw = os.environ.get("SHOPSIGHT_TRACK_CONF", "").strip()
    if raw:
        try:
            v = float(raw)
            return min(0.95, max(0.05, v))
        except ValueError:
            pass
    return 0.15


def ultralytics_tracker_yaml() -> str:
    """Tracker config passed to ``YOLO.track`` (bundled or absolute path to a custom YAML).

    Default ``botsort.yaml`` (BoT-SORT). Set ``SHOPSIGHT_ULTRALYTICS_TRACKER=bytetrack.yaml``
    for a lighter motion-only tracker.
    """
    raw = os.environ.get("SHOPSIGHT_ULTRALYTICS_TRACKER", "").strip()
    return raw or "botsort.yaml"


def _stable_track_id(ids: Optional[np.ndarray], index: int) -> int:
    """Ultralytics sometimes omits boxes.id; without an id we still need boxes for preview/counting."""
    if ids is None or index >= len(ids):
        return index
    try:
        v = float(ids[index])
    except (TypeError, ValueError):
        return index
    if math.isnan(v):
        return index
    i = int(v)
    return i if i >= 0 else index


class PersonDetector:
    """YOLOv8: person class only, per frame (no multi-frame tracking IDs)."""

    COCO_PERSON = _COCO_PERSON

    def __init__(self, model_name: str) -> None:
        self._model = YOLO(model_name)

    def detect(self, frame_bgr: np.ndarray) -> List[PersonDetection]:
        results = self._model.predict(
            frame_bgr,
            classes=[_COCO_PERSON],
            verbose=False,
            conf=_track_conf(),
            imgsz=_infer_imgsz(frame_bgr),
        )
        if not results:
            return []

        r0 = results[0]
        boxes = r0.boxes
        if boxes is None or boxes.xyxy is None:
            return []

        xyxy = boxes.xyxy.cpu().numpy()
        conf = boxes.conf.cpu().numpy() if boxes.conf is not None else np.ones(len(xyxy))

        out: List[PersonDetection] = []
        for i in range(len(xyxy)):
            x1, y1, x2, y2 = map(float, xyxy[i])
            foot_x = 0.5 * (x1 + x2)
            foot_y = y2
            out.append(
                PersonDetection(
                    track_id=i,
                    foot_x=foot_x,
                    foot_y=foot_y,
                    confidence=float(conf[i]) if i < len(conf) else 1.0,
                    bbox_xyxy=(x1, y1, x2, y2),
                )
            )
        return out


class SceneTracker:
    """Single YOLOv8 ``track()`` pass: people + vehicles; tracker from ``ultralytics_tracker_yaml()``."""

    def __init__(self, model_name: str) -> None:
        self._model = YOLO(model_name)
        self._last_r0: Optional[object] = None
        self.tracker_yaml = ultralytics_tracker_yaml()

    def track(
        self, frame_bgr: np.ndarray
    ) -> tuple[List[PersonDetection], List[VehicleDetection]]:
        imgsz = _infer_imgsz(frame_bgr)
        results = self._model.track(
            frame_bgr,
            persist=True,
            classes=_SCENE_CLASSES,
            verbose=False,
            conf=_track_conf(),
            imgsz=imgsz,
            tracker=self.tracker_yaml,
        )
        if not results:
            self._last_r0 = None
            return [], []

        r0 = results[0]
        self._last_r0 = r0
        boxes = r0.boxes
        if boxes is None or boxes.xyxy is None:
            return [], []

        xyxy = boxes.xyxy.cpu().numpy()
        conf = boxes.conf.cpu().numpy() if boxes.conf is not None else np.ones(len(xyxy))
        cls = boxes.cls.cpu().numpy().astype(int) if boxes.cls is not None else np.zeros(len(xyxy))
        ids: Optional[np.ndarray] = None
        if boxes.id is not None:
            ids = boxes.id.cpu().numpy()

        people: List[PersonDetection] = []
        vehicles: List[VehicleDetection] = []
        for i in range(len(xyxy)):
            tid = _stable_track_id(ids, i)
            c = int(cls[i])
            x1, y1, x2, y2 = map(float, xyxy[i])
            foot_x = 0.5 * (x1 + x2)
            foot_y = y2
            cf = float(conf[i]) if i < len(conf) else 1.0
            bbox = (x1, y1, x2, y2)
            if c == _COCO_PERSON:
                people.append(
                    PersonDetection(
                        track_id=tid,
                        foot_x=foot_x,
                        foot_y=foot_y,
                        confidence=cf,
                        bbox_xyxy=bbox,
                    )
                )
            elif c in _COCO_VEHICLE:
                vehicles.append(
                    VehicleDetection(
                        track_id=tid,
                        foot_x=foot_x,
                        foot_y=foot_y,
                        confidence=cf,
                        label=_COCO_VEHICLE[c],
                        coco_class_id=c,
                        bbox_xyxy=bbox,
                    )
                )
        return people, vehicles

    def annotate_last_ultralytics(self) -> Optional[np.ndarray]:
        """BGR image with YOLOv8-style boxes/labels like ``Results.plot()`` (same classes as ``track()``)."""
        r0 = self._last_r0
        if r0 is None:
            return None
        out = r0.plot()
        arr = np.asarray(out)
        if arr.ndim != 3 or arr.shape[2] not in (3, 4):
            return None
        if arr.dtype != np.uint8:
            arr = np.clip(arr, 0, 255).astype(np.uint8)
        return arr


class PersonTracker:
    """YOLOv8 person-only tracking (same tracker YAML as ``SceneTracker``)."""

    COCO_PERSON = _COCO_PERSON

    def __init__(self, model_name: str) -> None:
        self._model = YOLO(model_name)
        self.tracker_yaml = ultralytics_tracker_yaml()

    def track(self, frame_bgr: np.ndarray) -> List[PersonDetection]:
        imgsz = _infer_imgsz(frame_bgr)
        results = self._model.track(
            frame_bgr,
            persist=True,
            classes=[_COCO_PERSON],
            verbose=False,
            conf=_track_conf(),
            imgsz=imgsz,
            tracker=self.tracker_yaml,
        )
        if not results:
            return []

        r0 = results[0]
        boxes = r0.boxes
        if boxes is None or boxes.xyxy is None:
            return []

        xyxy = boxes.xyxy.cpu().numpy()
        conf = boxes.conf.cpu().numpy() if boxes.conf is not None else np.ones(len(xyxy))
        ids: Optional[np.ndarray] = None
        if boxes.id is not None:
            ids = boxes.id.cpu().numpy()

        out: List[PersonDetection] = []
        for i in range(len(xyxy)):
            tid = _stable_track_id(ids, i)
            x1, y1, x2, y2 = map(float, xyxy[i])
            foot_x = 0.5 * (x1 + x2)
            foot_y = y2
            out.append(
                PersonDetection(
                    track_id=tid,
                    foot_x=foot_x,
                    foot_y=foot_y,
                    confidence=float(conf[i]) if i < len(conf) else 1.0,
                    bbox_xyxy=(x1, y1, x2, y2),
                )
            )
        return out
