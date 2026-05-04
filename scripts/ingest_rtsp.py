#!/usr/bin/env python3
"""
RTSP video ingestion using OpenCV (via shopsight.ingestion.RTSPSource).

Example:
  python scripts/ingest_rtsp.py --url 'rtsp://user:pass@192.168.1.50:554/stream1'
  python scripts/ingest_rtsp.py --url "$SHOPSIGHT_RTSP_URL" --show
"""

from __future__ import annotations

import argparse
import logging
import signal
import sys
from pathlib import Path

# Allow running from repo root without installing the package
_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from shopsight.config import Settings, _load_dotenv_file

_load_dotenv_file()

from shopsight.ingestion import RTSPSource


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    p = argparse.ArgumentParser(description="RTSP ingestion (OpenCV)")
    p.add_argument("--url", required=True, help="RTSP URL, e.g. rtsp://user:pass@ip:554/stream1")
    p.add_argument("--fps", type=float, default=8.0, help="Target processing FPS (default 8)")
    p.add_argument("--show", action="store_true", help="Show frames in a window")
    args = p.parse_args()

    try:
        import cv2
    except ImportError as e:
        raise SystemExit("Install opencv-python: pip install opencv-python") from e

    settings = Settings.for_rtsp_stream(args.url, target_fps=args.fps)
    source = RTSPSource(settings)
    stop = False

    def _sig(_s, _f) -> None:  # noqa: ANN001
        nonlocal stop
        stop = True

    signal.signal(signal.SIGINT, _sig)
    signal.signal(signal.SIGTERM, _sig)

    n = 0
    try:
        for frame, _mono in source.frames():
            if stop:
                break
            n += 1
            if n % 30 == 0:
                logging.info("Frames read: %s (shape=%s)", n, frame.shape)
            if args.show:
                cv2.imshow("ShopSight RTSP", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    finally:
        source.close()
        if args.show:
            cv2.destroyAllWindows()

    logging.info("Stopped after %s frames", n)


if __name__ == "__main__":
    main()
