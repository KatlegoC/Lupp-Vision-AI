from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional

import numpy as np

from shopsight.config import LineConfig
from shopsight.geometry import line_side
from shopsight.tracks import VehicleDetection
from shopsight.vehicle_intel import estimate_vehicle_color, read_plate_text

logger = logging.getLogger(__name__)


@dataclass
class VehiclePass:
    timestamp_iso: str
    track_id: int
    label: str
    color_guess: str
    plate_text: Optional[str]
    store_slug: str = "default"
    auth_user_id: Optional[str] = None


@dataclass
class _VState:
    last_nonzero_side: Optional[int] = None
    inside: bool = False
    missed_frames: int = 0


@dataclass
class VehiclePassCounter:
    """
    Fires once when a tracked vehicle crosses the line in the "entry" direction
    (same convention as people: SHOPSIGHT_ENTRY_ON_POSITIVE_CROSS).
    """

    line: LineConfig
    entry_on_positive_cross: bool
    track_ttl_frames: int
    store_slug: str = "default"
    auth_user_id: Optional[str] = None
    _tracks: Dict[int, _VState] = field(default_factory=dict)

    def update(
        self,
        vehicles: List[VehicleDetection],
        wall_time: datetime,
        frame_bgr: np.ndarray,
    ) -> List[VehiclePass]:
        out: List[VehiclePass] = []
        seen: set = set()
        lc = self.line

        for v in vehicles:
            seen.add(v.track_id)
            st = self._tracks.setdefault(v.track_id, _VState())
            st.missed_frames = 0

            curr = line_side(v.foot_x, v.foot_y, lc.ax, lc.ay, lc.bx, lc.by)
            if curr == 0:
                continue

            prev = st.last_nonzero_side
            if prev is not None and curr != prev:
                if self.entry_on_positive_cross:
                    entered = prev < 0 and curr > 0
                    exited = prev > 0 and curr < 0
                else:
                    entered = prev > 0 and curr < 0
                    exited = prev < 0 and curr > 0

                if entered and not st.inside:
                    st.inside = True
                    ts = wall_time.astimezone(timezone.utc).isoformat(timespec="seconds")
                    color = estimate_vehicle_color(frame_bgr, v.bbox_xyxy)
                    plate = read_plate_text(frame_bgr, v.bbox_xyxy)
                    out.append(
                        VehiclePass(
                            timestamp_iso=ts,
                            track_id=v.track_id,
                            label=v.label,
                            color_guess=color,
                            plate_text=plate,
                            store_slug=self.store_slug,
                            auth_user_id=self.auth_user_id,
                        )
                    )
                    logger.info(
                        "vehicle_pass id=%s %s color=%s plate=%s",
                        v.track_id,
                        v.label,
                        color,
                        plate or "?",
                    )
                elif exited and st.inside:
                    st.inside = False

            st.last_nonzero_side = curr

        dead = []
        for tid, st in self._tracks.items():
            if tid in seen:
                continue
            st.missed_frames += 1
            if st.missed_frames >= self.track_ttl_frames:
                dead.append(tid)
        for tid in dead:
            del self._tracks[tid]

        return out
