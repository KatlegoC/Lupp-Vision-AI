"""Rolling window stats for periodic WhatsApp summaries."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone

from shopsight.line_crossing import CrossingEvent
from shopsight.vehicle_pass import VehiclePass


def _utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


@dataclass
class PeriodSummary:
    window_start: datetime
    people_entries: int = 0
    people_exits: int = 0
    vehicles_by_label: Counter[str] = field(default_factory=Counter)
    max_people_in_frame: int = 0

    def observe_people_count(self, n: int) -> None:
        self.max_people_in_frame = max(self.max_people_in_frame, int(n))

    def add_crossing(self, ev: CrossingEvent) -> None:
        if ev.event_type == "entry":
            self.people_entries += 1
        elif ev.event_type == "exit":
            self.people_exits += 1

    def add_vehicle(self, vp: VehiclePass) -> None:
        self.vehicles_by_label[vp.label] += 1

    def reset(self, now: datetime) -> PeriodSummary:
        return PeriodSummary(window_start=now)

    def format_whatsapp(self, window_end: datetime, *, title: str = "5‑min summary") -> str:
        ws = _utc(self.window_start)
        we = _utc(window_end)
        vb = dict(self.vehicles_by_label)
        vehicles_total = sum(vb.values())
        lines = [
            f"ShopSight — {title}",
            f"UTC {ws.strftime('%Y-%m-%d %H:%M')} – {we.strftime('%H:%M')}",
            f"People (line crossings): {self.people_entries} in, {self.people_exits} out",
            f"Peak people in frame: {self.max_people_in_frame}",
            f"Vehicles (line crossings): {vehicles_total} total",
        ]
        if vb:
            lines.append("  " + ", ".join(f"{k}: {v}" for k, v in sorted(vb.items())))
        else:
            lines.append("  (none)")
        lines.append("")
        lines.append("Tune SHOPSIGHT_LINE_* if counts look wrong.")
        return "\n".join(lines)
