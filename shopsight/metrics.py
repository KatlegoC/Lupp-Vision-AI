from __future__ import annotations

import json
from collections import defaultdict
from typing import Any, Dict, List, Tuple


def _hour_bucket(ts_iso: str) -> str:
    try:
        if "T" in ts_iso:
            h = ts_iso.split("T", 1)[1]
            return h.split(":", 1)[0]
    except Exception:
        pass
    return "unknown"


def aggregate_day(date: str, rows: List[Tuple]) -> Dict[str, Any]:
    """
    rows: list of (ts, event_type, person_id, duration_sec)
    date: 'YYYY-MM-DD' (matches prefix of stored UTC iso strings)
    """
    entries = [r for r in rows if r[1] == "entry"]
    exits = [r for r in rows if r[1] == "exit"]

    total_visitors = len(entries)
    by_hour: Dict[str, int] = defaultdict(int)
    for r in entries:
        by_hour[_hour_bucket(r[0])] += 1

    peak_hour = None
    peak_count = -1
    for hour, c in sorted(by_hour.items(), key=lambda x: x[0]):
        if hour == "unknown":
            continue
        if c > peak_count:
            peak_count = c
            peak_hour = hour

    dwell_values = [float(r[3]) for r in exits if r[3] is not None]
    avg_dwell = sum(dwell_values) / len(dwell_values) if dwell_values else None

    low_activity: List[str] = []
    for h in range(24):
        key = f"{h:02d}"
        if by_hour.get(key, 0) == 0:
            low_activity.append(f"{key}:00–{(h + 1) % 24:02d}:00")

    peak_label = None
    if peak_hour is not None:
        hi = int(peak_hour)
        hnext = (hi + 1) % 24
        peak_label = f"{hi:02d}:00–{hnext:02d}:00"

    n_exits = len(exits)
    # Without re-ID, this is the conservative "full crossing" count: each exit closes at most
    # one entry in chronological order only if you process FIFO; min(entries, exits) is a simple
    # proxy for "how many in↔out pairs the log can support" (underestimates if exits > entries).
    paired_round_trips = min(total_visitors, n_exits)

    return {
        "date": date,
        # Same counts as SQLite `events` rows for this UTC day (entry / exit).
        "total_people": total_visitors,
        "total_exits": n_exits,
        "paired_round_trips": paired_round_trips,
        "unpaired_entries": max(0, total_visitors - n_exits),
        # Explicit aliases for dashboards (identical to the fields above).
        "entries_today": total_visitors,
        "exits_today": n_exits,
        "visits_today": paired_round_trips,
        "peak_hour": peak_label,
        "entries_by_hour": dict(sorted(by_hour.items())),
        "average_dwell_time_sec": round(avg_dwell, 2) if avg_dwell is not None else None,
        "low_activity_periods": low_activity,
    }


def print_daily_summary(summary: Dict[str, Any]) -> None:
    slim = {
        "date": summary["date"],
        "total_people": summary["total_people"],
        "total_exits": summary.get("total_exits"),
        "paired_round_trips": summary.get("paired_round_trips"),
        "entries_today": summary.get("entries_today"),
        "exits_today": summary.get("exits_today"),
        "visits_today": summary.get("visits_today"),
        "peak_hour": summary["peak_hour"],
        "average_dwell_time_sec": summary.get("average_dwell_time_sec"),
    }
    print(json.dumps(slim, ensure_ascii=False, indent=2))
