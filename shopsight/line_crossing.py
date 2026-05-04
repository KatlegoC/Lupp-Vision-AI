from __future__ import annotations

import logging
import math
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional

from shopsight.config import LineConfig
from shopsight.tracks import PersonDetection
from shopsight.geometry import line_side

logger = logging.getLogger(__name__)


@dataclass
class CrossingEvent:
    timestamp_iso: str
    event_type: str  # "entry" | "exit"
    person_id: str
    duration_sec: Optional[float] = None
    store_slug: str = "default"
    auth_user_id: Optional[str] = None


@dataclass
class _TrackState:
    last_nonzero_side: Optional[int] = None
    inside: bool = False
    entered_at_mono: Optional[float] = None
    missed_frames: int = 0


@dataclass
class LineCrossingCounter:
    """
    Counts **entry** and **exit** when a tracked person's foot point crosses the virtual line.

    Semantics (with default ``entry_on_positive_cross=True`` from calibration):

    - **Entry**: foot moves from the negative side of directed segment A→B to the positive side,
      and we were not already ``inside`` for that track → one **visitor / entry** event.
    - **Exit**: foot moves from positive back to negative while ``inside`` → **exit** event and
      dwell time since that entry.

    So one walk **in** counts one entry; walking **back out** counts one exit (and enables another
    entry on a later crossing). Without stable identity across frames, the dashboard also shows
    **paired_round_trips** = min(entries, exits) as a conservative "full crossing" count.
    """

    line: LineConfig
    entry_on_positive_cross: bool
    track_ttl_frames: int
    store_slug: str = "default"
    auth_user_id: Optional[str] = None
    _tracks: Dict[int, _TrackState] = field(default_factory=dict)

    def update(
        self,
        detections: List[PersonDetection],
        wall_time: datetime,
        mono_time: float,
    ) -> List[CrossingEvent]:
        events: List[CrossingEvent] = []
        seen: set = set()
        lc = self.line

        seg_len = max(1.0, math.hypot(lc.bx - lc.ax, lc.by - lc.ay))
        raw_eps = os.environ.get("SHOPSIGHT_LINE_SIDE_EPS", "").strip()
        if raw_eps:
            try:
                side_eps = max(1e-9, float(raw_eps))
            except ValueError:
                side_eps = max(2.0, seg_len * 0.015)
        else:
            # Slightly wider than 1e-6 so brief "on the line" frames still allow a side transition.
            side_eps = max(2.0, seg_len * 0.015)

        for d in detections:
            seen.add(d.track_id)
            st = self._tracks.setdefault(d.track_id, _TrackState())
            st.missed_frames = 0

            curr = line_side(
                d.foot_x, d.foot_y, lc.ax, lc.ay, lc.bx, lc.by, eps=side_eps
            )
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

                ts = wall_time.astimezone(timezone.utc).isoformat(timespec="seconds")
                pid = str(d.track_id)

                if entered and not st.inside:
                    st.inside = True
                    st.entered_at_mono = mono_time
                    events.append(
                        CrossingEvent(
                            timestamp_iso=ts,
                            event_type="entry",
                            person_id=pid,
                            duration_sec=None,
                            store_slug=self.store_slug,
                            auth_user_id=self.auth_user_id,
                        )
                    )
                    logger.info("entry track=%s", pid)
                elif exited and st.inside:
                    dwell: Optional[float] = None
                    if st.entered_at_mono is not None:
                        dwell = max(0.0, mono_time - st.entered_at_mono)
                    st.inside = False
                    st.entered_at_mono = None
                    events.append(
                        CrossingEvent(
                            timestamp_iso=ts,
                            event_type="exit",
                            person_id=pid,
                            duration_sec=dwell,
                            store_slug=self.store_slug,
                            auth_user_id=self.auth_user_id,
                        )
                    )
                    logger.info("exit track=%s dwell=%.1fs", pid, dwell or -1.0)

            st.last_nonzero_side = curr

        dead: List[int] = []
        lost_inside_exits: List[CrossingEvent] = []
        for tid, st in self._tracks.items():
            if tid in seen:
                continue
            st.missed_frames += 1
            if st.missed_frames >= self.track_ttl_frames:
                dead.append(tid)
                # If we lose the bbox before a real exit crossing is seen, ``inside`` would stick
                # true forever for that id — the next visit often never produces a second entry.
                if st.inside:
                    ts = wall_time.astimezone(timezone.utc).isoformat(timespec="seconds")
                    dwell: Optional[float] = None
                    if st.entered_at_mono is not None:
                        dwell = max(0.0, mono_time - st.entered_at_mono)
                    lost_inside_exits.append(
                        CrossingEvent(
                            timestamp_iso=ts,
                            event_type="exit",
                            person_id=str(tid),
                            duration_sec=dwell,
                            store_slug=self.store_slug,
                            auth_user_id=self.auth_user_id,
                        )
                    )
                    logger.info("exit(track_lost) track=%s dwell=%.1fs", tid, dwell or -1.0)

        for tid in dead:
            del self._tracks[tid]

        return events + lost_inside_exits
