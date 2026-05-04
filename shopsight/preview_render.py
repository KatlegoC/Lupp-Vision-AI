"""Shared RTSP overlay: Ultralytics plot + magenta counting line + HUD (YOLO demo style)."""

from __future__ import annotations

import cv2
import numpy as np

from shopsight.config import LineConfig
from shopsight.detector import SceneTracker
from shopsight.tracks import PersonDetection, VehicleDetection
from typing import List, Optional


def _draw_vehicle_color_labels(
    frame_bgr: np.ndarray,
    vis: np.ndarray,
    vehicles: List[VehicleDetection],
    font: float,
    fh: int,
    fw: int,
) -> None:
    """Draw estimated body colour (same heuristic as VehiclePass).

    Placed inside the lower portion of each vehicle box — high contrast for road scenes.
    """
    from shopsight.vehicle_intel import estimate_vehicle_color

    sub_font = max(0.48, min(1.0, font * 0.95))
    thickness = max(2, int(round(sub_font)))

    for v in vehicles:
        cguess = estimate_vehicle_color(frame_bgr, v.bbox_xyxy)
        line = f"colour ~{cguess}"
        x1i, y1i, x2i, y2i = map(int, v.bbox_xyxy)
        rh = max(14, y2i - y1i)

        (tw, th_txt), baseline = cv2.getTextSize(
            line,
            cv2.FONT_HERSHEY_SIMPLEX,
            sub_font,
            thickness,
        )
        margin = baseline + thickness + 2
        anchor_y = y2i - max(24, rh // 5)
        anchor_y = max(anchor_y, y1i + rh // 4 + margin)
        anchor_y = min(anchor_y, fh - margin - 4, y2i - baseline - 2)
        xx = min(max(0, x1i + 4), fw - tw - 6)

        fg = (0, 255, 240)
        outline = (0, 0, 0)

        cv2.putText(
            vis,
            line,
            (xx, anchor_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            sub_font,
            outline,
            thickness + 2,
            cv2.LINE_AA,
        )
        cv2.putText(
            vis,
            line,
            (xx, anchor_y),
            cv2.FONT_HERSHEY_SIMPLEX,
            sub_font,
            fg,
            thickness,
            cv2.LINE_AA,
        )


def compose_preview_overlay(
    frame_bgr: np.ndarray,
    tracker: SceneTracker,
    people: List[PersonDetection],
    vehicles: List[VehicleDetection],
    line: Optional[LineConfig] = None,
    *,
    opencv_overlay: bool = False,
    corner_label: Optional[str] = None,
) -> np.ndarray:
    fh, fw = frame_bgr.shape[:2]
    th = max(2, min(6, fw // 400))
    font = max(0.45, min(1.1, fw / 1400.0))

    if opencv_overlay:
        vis = frame_bgr.copy()
        for d in people:
            if d.bbox_xyxy is None:
                continue
            x1, y1, x2, y2 = map(int, d.bbox_xyxy)
            cv2.rectangle(vis, (x1, y1), (x2, y2), (60, 255, 60), th)
            lab = f"person id={d.track_id} {d.confidence:.2f}"
            cv2.putText(
                vis,
                lab,
                (x1, max(28, y1 - 8)),
                cv2.FONT_HERSHEY_SIMPLEX,
                font,
                (60, 255, 60),
                th,
                cv2.LINE_AA,
            )
        for v in vehicles:
            x1, y1, x2, y2 = map(int, v.bbox_xyxy)
            cv2.rectangle(vis, (x1, y1), (x2, y2), (0, 200, 255), th)
            lab = f"{v.label} id={v.track_id} {v.confidence:.2f}"
            cv2.putText(
                vis,
                lab,
                (x1, max(28, y1 - 8)),
                cv2.FONT_HERSHEY_SIMPLEX,
                font,
                (0, 200, 255),
                th,
                cv2.LINE_AA,
            )
    else:
        plotted = tracker.annotate_last_ultralytics()
        vis = plotted.copy() if plotted is not None else frame_bgr.copy()

    _draw_vehicle_color_labels(frame_bgr, vis, vehicles, font, fh, fw)

    if line is not None:
        ax, ay, bx, by = (
            int(line.ax),
            int(line.ay),
            int(line.bx),
            int(line.by),
        )
        cv2.line(vis, (ax, ay), (bx, by), (255, 0, 255), th)
        cv2.putText(
            vis,
            "counting line",
            (ax, max(24, ay - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            font,
            (255, 0, 255),
            th,
            cv2.LINE_AA,
        )

    hud = f"people:{len(people)}  vehicles:{len(vehicles)}"
    cv2.putText(
        vis,
        hud,
        (16, int(36 * font * 1.2)),
        cv2.FONT_HERSHEY_SIMPLEX,
        font * 1.1,
        (255, 255, 255),
        th + 1,
        cv2.LINE_AA,
    )
    if not people and not vehicles:
        msg = "No person detected — step fully into view or improve lighting"
        cv2.putText(
            vis,
            msg,
            (16, fh // 2),
            cv2.FONT_HERSHEY_SIMPLEX,
            font,
            (0, 0, 255),
            th + 1,
            cv2.LINE_AA,
        )

    if corner_label:
        lw = cv2.getTextSize(corner_label, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 1)[0][0]
        cv2.putText(
            vis,
            corner_label,
            (fw - lw - 12, 28),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (200, 200, 200),
            1,
            cv2.LINE_AA,
        )
    return vis
