#!/usr/bin/env python3
"""
RTSP stream + YOLOv8 tracking: people + vehicles (same as main pipeline).

Uses .env for URL / line / model if you omit flags.

Examples:
  python scripts/detect_rtsp.py
  python scripts/detect_rtsp.py --opencv-overlay    # plain green/orange rects
  python scripts/detect_rtsp.py --url 'rtsp://...'
  python scripts/detect_rtsp.py --no-show
"""

from __future__ import annotations

import argparse
import logging
import os
import signal
import sys
from pathlib import Path
from typing import Optional

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from shopsight.config import LineConfig, Settings, _load_dotenv_file

_load_dotenv_file()

# Import ingestion before detector/preview_render so OpenCV loads after OPENCV_FFMPEG_CAPTURE_OPTIONS.
from shopsight.ingestion import RTSPSource
from shopsight.detector import SceneTracker, _infer_imgsz
from shopsight.preview_render import compose_preview_overlay


def _line_from_env() -> tuple[float, float, float, float] | None:
    try:
        return (
            float(os.environ["SHOPSIGHT_LINE_AX"]),
            float(os.environ["SHOPSIGHT_LINE_AY"]),
            float(os.environ["SHOPSIGHT_LINE_BX"]),
            float(os.environ["SHOPSIGHT_LINE_BY"]),
        )
    except KeyError:
        return None


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    _load_dotenv_file()

    p = argparse.ArgumentParser(description="RTSP + YOLOv8 people & vehicles (preview)")
    p.add_argument("--url", default=None, help="RTSP URL (default: SHOPSIGHT_RTSP_URL from .env)")
    p.add_argument("--fps", type=float, default=None, help="Target FPS (default: .env or 8)")
    p.add_argument("--model", default=None, help="YOLO weights (default: .env or yolov8n.pt)")
    p.add_argument(
        "--show",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Open window with boxes (default: on; use --no-show for headless)",
    )
    p.add_argument(
        "--opencv-overlay",
        action="store_true",
        help="Simple green/orange rects; default is Ultralytics native plot() (coloured labels like YOLO demos).",
    )
    p.add_argument(
        "--quit-after",
        type=float,
        default=120.0,
        metavar="SEC",
        help="Exit if no decoded frame after SEC seconds (PyAV retry loop). Use 0 to retry forever.",
    )
    args = p.parse_args()

    if args.quit_after > 0:
        os.environ["SHOPSIGHT_PYAV_GIVE_UP_SEC"] = str(args.quit_after)
    else:
        os.environ["SHOPSIGHT_PYAV_GIVE_UP_SEC"] = "0"

    url = (args.url or os.environ.get("SHOPSIGHT_RTSP_URL", "")).strip()
    if not url:
        sys.exit("Set SHOPSIGHT_RTSP_URL in .env or pass --url")

    fps = args.fps if args.fps is not None else float(os.environ.get("SHOPSIGHT_TARGET_FPS", "8"))
    model = (args.model or os.environ.get("SHOPSIGHT_YOLO_MODEL", "yolov8n.pt")).strip()

    print(
        "ShopSight preview: Ultralytics YOLOv8 on your RTSP stream + native plot() overlays "
        "(use --opencv-overlay for plain rectangles).\n"
        "Stop anytime: Ctrl+C in this window or press Q in the video window.\n"
        f"If the stream never connects, this process exits after ~{args.quit_after:.0f}s (use --quit-after 0 only if you mean it).\n",
        file=sys.stderr,
    )

    import cv2

    win_name = "ShopSight – YOLOv8 (q to quit)"
    if args.show:
        cv2.namedWindow(win_name, cv2.WINDOW_NORMAL)

    stream_settings = Settings.for_rtsp_stream(url, target_fps=fps)
    source = RTSPSource(stream_settings)
    tracker = SceneTracker(model)

    line_pts = _line_from_env()
    line_cfg: Optional[LineConfig] = None
    if line_pts is not None:
        ax_, ay_, bx_, by_ = line_pts
        ep_cross = (
            os.environ.get("SHOPSIGHT_ENTRY_ON_POSITIVE_CROSS", "1").strip()
            not in ("0", "false", "False")
        )
        line_cfg = LineConfig(ax_, ay_, bx_, by_, ep_cross)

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
            people, vehicles = tracker.track(frame)
            n += 1
            if n == 1:
                h0, w0 = frame.shape[:2]
                logging.info(
                    "Preview: frame %dx%d, YOLO imgsz=%s, conf=0.2",
                    w0,
                    h0,
                    _infer_imgsz(frame),
                )
                if args.show:
                    logging.info(
                        "Video window: look for '%s' — if missing, check Mission Control "
                        "or Cmd+Tab (Python); it may open behind this terminal.",
                        win_name,
                    )
            if n % 30 == 0:
                logging.info(
                    "frame=%s people=%s vehicles=%s",
                    n,
                    len(people),
                    len(vehicles),
                )

            if args.show:
                vis = compose_preview_overlay(
                    frame,
                    tracker,
                    people,
                    vehicles,
                    line_cfg,
                    opencv_overlay=args.opencv_overlay,
                    corner_label=None,
                )
                cv2.imshow(win_name, vis)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    except RuntimeError as exc:
        logging.error("%s", exc)
        sys.exit(2)
    finally:
        source.close()
        if args.show:
            cv2.destroyAllWindows()

    logging.info("Stopped after %s frames", n)


if __name__ == "__main__":
    main()
