from __future__ import annotations

import logging
import os
import time
from typing import Generator, Optional

# FFmpeg must see these before cv2 is imported (OpenCV 4.x on macOS RTSP).
if os.environ.get("SHOPSIGHT_RTSP_TCP", "1").strip() not in ("0", "false", "False"):
    os.environ.setdefault(
        "OPENCV_FFMPEG_CAPTURE_OPTIONS",
        "rtsp_transport;tcp|stimeout;5000000",
    )

import cv2

from shopsight.config import Settings

logger = logging.getLogger(__name__)


class RTSPSource:
    """RTSP capture with reconnect and FPS throttling (OpenCV and/or PyAV fallback)."""

    def __init__(self, settings: Settings) -> None:
        self._s = settings
        self._cap: Optional[cv2.VideoCapture] = None
        self._backend: Optional[str] = None
        self._av_container = None
        self._last_av_perm_hint: float = 0.0
        self._av_connect_attempts: int = 0
        # Drop buffered frames + skip FPS sleeps — use for mobile MJPEG preview only.
        self.low_latency: bool = False

    def _pick_backend(self) -> str:
        pref = os.environ.get("SHOPSIGHT_RTSP_BACKEND", "auto").strip().lower()
        if pref == "cv2":
            return "cv2"
        if pref == "av":
            try:
                import av  # noqa: F401
            except ImportError:
                logger.error("SHOPSIGHT_RTSP_BACKEND=av requires: pip install av")
                return "cv2"
            return "av"
        cap = cv2.VideoCapture(self._s.rtsp_url, cv2.CAP_FFMPEG)
        ok = cap.isOpened()
        cap.release()
        if ok:
            logger.info("RTSP backend: OpenCV")
            return "cv2"
        try:
            import av  # noqa: F401
        except ImportError:
            logger.warning(
                "OpenCV cannot open this RTSP URL. Install PyAV for a working backend: pip install av"
            )
            return "cv2"
        logger.info("RTSP backend: PyAV (OpenCV could not open stream)")
        return "av"

    def _open(self) -> cv2.VideoCapture:
        cap = cv2.VideoCapture(self._s.rtsp_url, cv2.CAP_FFMPEG)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        if not cap.isOpened():
            raise RuntimeError("Failed to open RTSP stream")
        return cap

    def _ensure_cap(self) -> cv2.VideoCapture:
        if self._cap is not None and self._cap.isOpened():
            return self._cap
        if self._cap is not None:
            self._cap.release()
            self._cap = None
        logger.warning("Connecting to RTSP…")
        self._cap = self._open()
        logger.info("RTSP connected")
        return self._cap

    def frames(self) -> Generator[tuple, None, None]:
        """Yields (frame_bgr, monotonic_time) at roughly target_fps."""
        if self._backend is None:
            self._backend = self._pick_backend()
        if self._backend == "av":
            yield from self._frames_av()
        else:
            yield from self._frames_cv2()

    def _frames_cv2(self) -> Generator[tuple, None, None]:
        frame_interval = 1.0 / self._s.target_fps
        failures = 0
        next_t = time.monotonic()

        flush_n = max(1, int(os.environ.get("SHOPSIGHT_RTSP_FLUSH_FRAMES", "12")))

        while True:
            cap = self._ensure_cap()
            if self.low_latency:
                for _ in range(flush_n):
                    cap.grab()
                ok, frame = cap.retrieve()
                if not ok or frame is None:
                    ok, frame = cap.read()
            else:
                ok, frame = cap.read()
            if not ok or frame is None:
                failures += 1
                logger.warning("Frame read failed (%s/%s)", failures, self._s.max_read_failures)
                if failures >= self._s.max_read_failures:
                    failures = 0
                    cap.release()
                    self._cap = None
                    time.sleep(self._s.reconnect_delay_sec)
                continue

            failures = 0
            now = time.monotonic()
            if not self.low_latency:
                if now < next_t:
                    time.sleep(next_t - now)
                next_t = max(next_t + frame_interval, time.monotonic())
            yield frame, time.monotonic()

    def _frames_av(self) -> Generator[tuple, None, None]:
        import av

        frame_interval = 1.0 / self._s.target_fps
        failures = 0
        consecutive_frames = 0
        next_t = time.monotonic()
        stream = None
        t_started = time.monotonic()
        got_frame = False
        give_up_sec = float(os.environ.get("SHOPSIGHT_PYAV_GIVE_UP_SEC", "0") or "0")

        while True:
            try:
                if self._av_container is None:
                    if give_up_sec > 0 and not got_frame:
                        if time.monotonic() - t_started > give_up_sec:
                            raise RuntimeError(
                                f"No RTSP frames after {give_up_sec:.0f}s. Press Ctrl+C to stop sooner. "
                                "Allow Local Network for Terminal: System Settings → Privacy & Security → "
                                "Local Network."
                            )
                    self._av_connect_attempts += 1
                    if self._av_connect_attempts == 1:
                        logger.warning("Connecting to RTSP (PyAV)…")
                    else:
                        logger.info(
                            "Reconnecting to RTSP (PyAV), attempt %s…",
                            self._av_connect_attempts,
                        )
                    self._av_container = av.open(
                        self._s.rtsp_url,
                        options={
                            "rtsp_transport": "tcp",
                            "stimeout": "5000000",
                        },
                    )
                    stream = self._av_container.streams.video[0]
                    consecutive_frames = 0
                    logger.info("RTSP stream open (PyAV); receiving video…")

                for packet in self._av_container.demux(stream):
                    imgs = []
                    for frame in packet.decode():
                        imgs.append(frame.to_ndarray(format="bgr24"))
                    if not imgs:
                        continue
                    img = imgs[-1]
                    got_frame = True
                    consecutive_frames += 1
                    if consecutive_frames == 1:
                        self._av_connect_attempts = 0  # stable; reconnect counter reset
                        logger.info(
                            "Receiving frames (%sx%s)",
                            img.shape[1],
                            img.shape[0],
                        )
                    now = time.monotonic()
                    if not self.low_latency:
                        if now < next_t:
                            time.sleep(next_t - now)
                        next_t = max(next_t + frame_interval, time.monotonic())
                    yield img, time.monotonic()
            except GeneratorExit:
                raise
            except Exception as e:
                failures += 1
                err = str(e).lower()
                if "not permitted" in err or "operation not permitted" in err:
                    now = time.monotonic()
                    if now - self._last_av_perm_hint > 45:
                        self._last_av_perm_hint = now
                        logger.error(
                            "LAN RTSP was blocked once (macOS privacy). If the video window "
                            "still updates, you can ignore this. Otherwise: System Settings → "
                            "Privacy & Security → Local Network → enable Terminal and python3."
                        )
                    time.sleep(5.0)
                else:
                    logger.warning(
                        "PyAV RTSP error (%s/%s): %s",
                        failures,
                        self._s.max_read_failures,
                        e,
                    )
                if self._av_container is not None:
                    try:
                        self._av_container.close()
                    except Exception:
                        pass
                    self._av_container = None
                    stream = None
                if failures >= self._s.max_read_failures and "not permitted" not in err:
                    failures = 0
                    time.sleep(self._s.reconnect_delay_sec)

    def close(self) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None
        if self._av_container is not None:
            try:
                self._av_container.close()
            except Exception:
                pass
            self._av_container = None
