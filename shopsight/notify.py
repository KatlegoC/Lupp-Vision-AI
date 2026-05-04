from __future__ import annotations

import logging
import time
from typing import Optional

import requests

from shopsight.config import Settings
from shopsight.line_crossing import CrossingEvent
from shopsight.vehicle_pass import VehiclePass

logger = logging.getLogger(__name__)


class Notifier:
    """
    WhatsApp via CallMeBot (free tier: user activates API key on callmebot.com),
    plus optional HTTP webhook (POST JSON) for Zapier/n8n etc.
    """

    def __init__(
        self,
        *,
        whatsapp_phone: str,
        callmebot_api_key: str,
        webhook_url: str,
        cooldown_person_sec: float,
        cooldown_vehicle_sec: float,
    ) -> None:
        self._phone = whatsapp_phone.strip()
        self._apikey = callmebot_api_key.strip()
        self._webhook = webhook_url.strip()
        self._cd_person = max(1.0, float(cooldown_person_sec))
        self._cd_vehicle = max(1.0, float(cooldown_vehicle_sec))
        self._last_person = 0.0
        self._last_vehicle = 0.0

    @property
    def enabled(self) -> bool:
        return bool((self._phone and self._apikey) or self._webhook)

    def _cooldown_ok(self, kind: str) -> bool:
        now = time.monotonic()
        if kind == "person":
            if now - self._last_person < self._cd_person:
                return False
            self._last_person = now
            return True
        if kind == "vehicle":
            if now - self._last_vehicle < self._cd_vehicle:
                return False
            self._last_vehicle = now
            return True
        return True

    def send_raw(self, text: str, *, kind: str = "person") -> None:
        if not self.enabled:
            return
        if not self._cooldown_ok(kind):
            logger.debug("notify skipped (cooldown) kind=%s", kind)
            return
        if self._phone and self._apikey:
            try:
                r = requests.get(
                    "https://api.callmebot.com/whatsapp.php",
                    params={"phone": self._phone, "text": text, "apikey": self._apikey},
                    timeout=20,
                )
                body = (r.text or "").strip()
                if r.status_code != 200:
                    logger.warning("CallMeBot HTTP %s: %s", r.status_code, body[:300])
                elif "ERROR" in body.upper() or "NOT" in body.upper() and "ALLOW" in body.upper():
                    logger.warning("CallMeBot response: %s", body[:300])
                else:
                    logger.info("CallMeBot ok: %s", body[:120] if body else "sent")
            except requests.RequestException as e:
                logger.warning("CallMeBot failed: %s", e)
        if self._webhook:
            try:
                requests.post(
                    self._webhook,
                    json={"text": text, "kind": kind},
                    timeout=15,
                )
            except requests.RequestException as e:
                logger.warning("Webhook failed: %s", e)

    def person_entry(self, ev: CrossingEvent) -> None:
        if ev.event_type != "entry":
            return
        msg = (
            f"ShopSight: person entered (track {ev.person_id}) at {ev.timestamp_iso} UTC"
        )
        logger.info("notify: %s", msg)
        self.send_raw(msg, kind="person")

    def vehicle(self, vp: VehiclePass) -> None:
        plate = vp.plate_text or "unreadable"
        msg = (
            f"ShopSight: {vp.label} passed — colour ~{vp.color_guess}, plate: {plate} "
            f"(track {vp.track_id}, {vp.timestamp_iso} UTC)"
        )
        logger.info("notify: %s", msg)
        self.send_raw(msg, kind="vehicle")

    def send_period_summary(self, text: str) -> None:
        """Periodic rollup (never mixed with person/vehicle per-event cooldowns)."""
        if not self.enabled:
            return
        logger.info("WhatsApp period summary (%s chars)", len(text))
        self.send_raw(text, kind="summary")


def build_notifier_from_settings(settings: Settings) -> Optional[Notifier]:
    n = Notifier(
        whatsapp_phone=settings.notify_whatsapp_phone,
        callmebot_api_key=settings.notify_callmebot_api_key,
        webhook_url=settings.notify_webhook_url,
        cooldown_person_sec=settings.notify_cooldown_person_sec,
        cooldown_vehicle_sec=settings.notify_cooldown_vehicle_sec,
    )
    return n if n.enabled else None
