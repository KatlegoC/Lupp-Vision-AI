"""Quick smoke test: detector tracker config + optional one-frame track (downloads weights once)."""
from __future__ import annotations

import os
import sys

# Repo root on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shopsight.detector import SceneTracker, ultralytics_tracker_yaml, _track_conf  # noqa: E402


def main() -> None:
    print("ultralytics_tracker_yaml():", ultralytics_tracker_yaml())
    print("_track_conf():", _track_conf())
    st = SceneTracker("yolov8n.pt")
    print("SceneTracker.tracker_yaml:", st.tracker_yaml)
    import numpy as np

    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    people, vehicles = st.track(frame)
    print("track(empty frame): people=", len(people), "vehicles=", len(vehicles))
    print("OK")


if __name__ == "__main__":
    main()
