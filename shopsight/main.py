from __future__ import annotations

import argparse
import logging
import os
import signal
import time
from datetime import datetime, timezone
from typing import Optional
from shopsight.config import Settings
from shopsight.events import EventStore
from shopsight.line_crossing import LineCrossingCounter
from shopsight.metrics import aggregate_day, print_daily_summary
from shopsight.notify import build_notifier_from_settings
from shopsight.period_summary import PeriodSummary
from shopsight.vehicle_pass import VehiclePassCounter


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    parser = argparse.ArgumentParser(description="ShopSight – RTSP people counting MVP")
    parser.add_argument(
        "--summary-date",
        default=None,
        help="Print JSON summary for UTC date YYYY-MM-DD from DB and exit",
    )
    args = parser.parse_args()

    settings = Settings.from_env()

    store = EventStore(settings.db_path)
    pg_sink = None
    if settings.database_url:
        try:
            from shopsight.bi.sink import make_sink

            note = settings.rtsp_url
            if len(note) > 2000:
                note = note[:2000] + "…"
            pg_sink = make_sink(
                settings.database_url,
                store_slug=settings.store_slug,
                store_name=settings.store_name,
                camera_name=settings.camera_name,
                rtsp_note=note,
            )
            if pg_sink is not None:
                logging.info(
                    "PostgreSQL BI on (slug=%s, camera=%s)",
                    settings.store_slug,
                    settings.camera_name,
                )
        except Exception as e:
            logging.warning(
                "PostgreSQL BI unavailable (SQLite only): %s",
                e,
            )

    source = None
    try:
        if args.summary_date:
            rows = store.fetch_day_rows(
                args.summary_date, settings.store_slug, settings.auth_user_id
            )
            summary = aggregate_day(args.summary_date, rows)
            print_daily_summary(summary)
            return

        from shopsight.ingestion import RTSPSource
        from shopsight.detector import SceneTracker

        notifier = build_notifier_from_settings(settings)
        if notifier:
            logging.info("WhatsApp/webhook notifications enabled")
            si = settings.whatsapp_summary_interval_sec
            if si > 0:
                logging.info(
                    "WhatsApp summary every %.0f min (set SHOPSIGHT_WHATSAPP_SUMMARY_INTERVAL_MIN=0 to disable)",
                    si / 60.0,
                )
                if settings.whatsapp_summary_dry_run:
                    logging.info(
                        "Summary dry-run: SHOPSIGHT_WHATSAPP_SUMMARY_DRY_RUN=1 — "
                        "period text is logged, not sent"
                    )
                if settings.notify_whatsapp_per_event:
                    logging.info("Per-event WhatsApp also enabled (SHOPSIGHT_WHATSAPP_PER_EVENT=1)")
            elif settings.notify_whatsapp_per_event:
                logging.info("Per-event WhatsApp only (SHOPSIGHT_WHATSAPP_PER_EVENT)")
        else:
            if settings.notify_whatsapp_phone and not settings.notify_callmebot_api_key.strip():
                logging.error(
                    "NOTIFICATIONS OFF: SHOPSIGHT_NOTIFY_WHATSAPP_PHONE is set but "
                    "SHOPSIGHT_NOTIFY_CALLMEBOT_APIKEY is empty — add your key from "
                    "https://www.callmebot.com/blog/free-api-whatsapp-messages/"
                )
            elif settings.notify_callmebot_api_key.strip() and not settings.notify_whatsapp_phone:
                logging.error(
                    "NOTIFICATIONS OFF: API key set but SHOPSIGHT_NOTIFY_WHATSAPP_PHONE is empty"
                )
            elif (
                not settings.notify_webhook_url.strip()
                and not settings.notify_whatsapp_phone
                and not settings.notify_callmebot_api_key.strip()
            ):
                logging.warning(
                    "No notifications configured (optional: phone + CallMeBot key, or webhook URL)"
                )
            else:
                logging.warning(
                    "Set both SHOPSIGHT_NOTIFY_WHATSAPP_PHONE and "
                    "SHOPSIGHT_NOTIFY_CALLMEBOT_APIKEY (or SHOPSIGHT_NOTIFY_WEBHOOK_URL only)"
                )
        if (
            not notifier
            and settings.whatsapp_summary_interval_sec > 0
            and settings.whatsapp_summary_dry_run
        ):
            logging.info(
                "Summary dry-run only (no CallMeBot key): "
                "SHOPSIGHT_WHATSAPP_SUMMARY_DRY_RUN=1 — period text logged every %.0f min",
                settings.whatsapp_summary_interval_sec / 60.0,
            )

        tracker = SceneTracker(settings.model_name)
        person_counter = LineCrossingCounter(
            line=settings.line,
            entry_on_positive_cross=settings.line.entry_on_positive_cross,
            track_ttl_frames=settings.track_ttl_frames,
            store_slug=settings.store_slug,
            auth_user_id=settings.auth_user_id,
        )
        vehicle_counter: Optional[VehiclePassCounter] = None
        if settings.vehicles_enabled:
            vehicle_counter = VehiclePassCounter(
                line=settings.line,
                entry_on_positive_cross=settings.line.entry_on_positive_cross,
                track_ttl_frames=settings.track_ttl_frames,
                store_slug=settings.store_slug,
                auth_user_id=settings.auth_user_id,
            )
            logging.info("Vehicle pass detection enabled (car/bus/truck/motorcycle)")
        source = RTSPSource(settings)

        stop = False

        def _handle_sig(_sig, _frame) -> None:  # noqa: ANN001
            nonlocal stop
            stop = True

        signal.signal(signal.SIGINT, _handle_sig)
        signal.signal(signal.SIGTERM, _handle_sig)

        logging.info(
            "ShopSight running (fps=%s model=%s)",
            settings.target_fps,
            settings.model_name,
        )
        lc = settings.line
        logging.info(
            "Virtual line (pixels): (%.0f,%.0f) → (%.0f,%.0f); entry_on_positive_cross=%s",
            lc.ax,
            lc.ay,
            lc.bx,
            lc.by,
            settings.line.entry_on_positive_cross,
        )
        if vehicle_counter is not None:
            logging.info(
                "Vehicle alerts only when a car’s foot point (bottom of box) crosses that line. "
                "If cars never cross it, move SHOPSIGHT_LINE_* across the road in your frame."
            )

        frame_i = 0
        wall = datetime.now(timezone.utc)
        period = PeriodSummary(window_start=wall)
        summary_interval = settings.whatsapp_summary_interval_sec
        summary_deadline = (
            time.monotonic() + summary_interval if summary_interval > 0 else float("inf")
        )
        summary_skip_warned = False

        for frame, mono in source.frames():
            if stop:
                break
            wall = datetime.now(timezone.utc)
            people, vehicles = tracker.track(frame)
            period.observe_people_count(len(people))
            frame_i += 1
            if frame_i == 1 and vehicle_counter is not None:
                h, w = frame.shape[:2]
                logging.info("First frame size: %dx%d — tune LINE_* to this resolution", w, h)
            if (
                vehicle_counter is not None
                and vehicles
                and frame_i % 240 == 0
                and os.environ.get("SHOPSIGHT_DIAG", "").strip() in ("1", "true", "True")
            ):
                logging.info(
                    "diag: %s vehicle(s) in frame (need line crossing for WhatsApp)",
                    len(vehicles),
                )

            for ev in person_counter.update(people, wall, mono):
                store.append(ev)
                if pg_sink is not None:
                    pg_sink.record(ev)
                period.add_crossing(ev)
                if notifier and settings.notify_whatsapp_per_event:
                    notifier.person_entry(ev)
            if vehicle_counter is not None:
                for vp in vehicle_counter.update(vehicles, wall, frame):
                    store.append_vehicle(vp)
                    period.add_vehicle(vp)
                    if notifier and settings.notify_whatsapp_per_event:
                        notifier.vehicle(vp)

            if summary_interval > 0 and time.monotonic() >= summary_deadline:
                flush_at = datetime.now(timezone.utc)
                msg = period.format_whatsapp(flush_at)
                if settings.whatsapp_summary_dry_run:
                    logging.info("WhatsApp summary (dry-run, not sent):\n%s", msg)
                elif notifier is not None:
                    notifier.send_period_summary(msg)
                elif not summary_skip_warned:
                    summary_skip_warned = True
                    logging.warning(
                        "Periodic summary elapsed but notifications are off "
                        "(add CallMeBot keys or set SHOPSIGHT_WHATSAPP_SUMMARY_DRY_RUN=1 to log summaries)"
                    )
                period = period.reset(flush_at)
                summary_deadline = time.monotonic() + summary_interval

        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        rows = store.fetch_day_rows(today, settings.store_slug, settings.auth_user_id)
        summary = aggregate_day(today, rows)
        print("\n--- Daily summary (UTC) ---")
        print_daily_summary(summary)
    finally:
        store.close()
        if source is not None:
            source.close()


if __name__ == "__main__":
    main()
