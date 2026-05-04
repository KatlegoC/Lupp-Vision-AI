"""Per-industry dashboard configurations for ShopSight."""

from __future__ import annotations
from typing import Any, Dict, List

DashboardConfig = Dict[str, Any]

# Each config drives labels, colors, zones, and AI insight logic in the frontend.
DASHBOARD_CONFIGS: Dict[str, DashboardConfig] = {
    "retail": {
        "id": "retail",
        "name": "Retail Store",
        "subtitle": "Footfall & conversion intelligence",
        "accent": "#e53e3e",
        "accent2": "#36c96d",
        "accent3": "#d4a017",
        "accent4": "#3b9ede",
        "kpis": [
            {"id": "k0", "label": "Today's\nVisitors",     "color": "text"},
            {"id": "k1", "label": "Currently\nIn-Store",   "color": "red"},
            {"id": "k2", "label": "Avg. Dwell\nTime",      "color": "green"},
            {"id": "k3", "label": "Conversion\nRate",      "color": "gold"},
        ],
        "conv_label": "Conversion Metric",
        "conv_unit": "sales",
        "conv_sub": "visitors today",
        "zones": [
            {"id": "z0", "name": "Entrance",  "color": "#e53e3e"},
            {"id": "z1", "name": "Aisle B",   "color": "#36c96d"},
            {"id": "z2", "name": "Checkout",  "color": "#3b9ede"},
            {"id": "z3", "name": "Stockroom", "color": "#d4a017"},
        ],
        "monitors": [
            {
                "id": "entrance",
                "name": "Entrance counting",
                "hint": "Entries/exits at the doorway (line crossing).",
                "primary_zone": "z0",
            },
            {
                "id": "queue",
                "name": "Queue monitoring",
                "hint": "Detect when queue builds near the counter.",
                "primary_zone": "z2",
            },
            {
                "id": "checkout",
                "name": "Checkout pressure",
                "hint": "Busy checkout periods and congestion risk.",
                "primary_zone": "z2",
            },
            {
                "id": "stockroom",
                "name": "Stockroom access",
                "hint": "Movement into back-of-house areas.",
                "primary_zone": "z3",
            },
        ],
        "default_monitor": "entrance",
        "insight_alert_fn": "crossingInsight",
        "insight_trend": "Compare today vs yesterday once the line is tuned.",
    },

    "restaurant": {
        "id": "restaurant",
        "name": "Restaurant / Café",
        "subtitle": "Table occupancy & service flow",
        "accent": "#f59e0b",
        "accent2": "#fb923c",
        "accent3": "#e53e3e",
        "accent4": "#a78bfa",
        "kpis": [
            {"id": "k0", "label": "Covers\nToday",          "color": "text"},
            {"id": "k1", "label": "Tables\nOccupied",        "color": "amber"},
            {"id": "k2", "label": "Avg. Table\nTime",        "color": "orange"},
            {"id": "k3", "label": "Turnover\nRate",          "color": "purple"},
        ],
        "conv_label": "Service Metric",
        "conv_unit": "orders",
        "conv_sub": "covers today",
        "zones": [
            {"id": "z0", "name": "Dining Area", "color": "#f59e0b"},
            {"id": "z1", "name": "Bar",         "color": "#fb923c"},
            {"id": "z2", "name": "Takeaway",    "color": "#e53e3e"},
            {"id": "z3", "name": "Outdoor",     "color": "#a78bfa"},
        ],
        "monitors": [
            {
                "id": "entrance",
                "name": "Covers (walk-ins)",
                "hint": "Count arrivals at the entrance (doorway line).",
                "primary_zone": "z0",
            },
            {
                "id": "dining",
                "name": "Dining occupancy",
                "hint": "How busy the dining area is (best-effort).",
                "primary_zone": "z0",
            },
            {
                "id": "takeaway",
                "name": "Takeaway rush",
                "hint": "Rush windows for takeaway pickups.",
                "primary_zone": "z2",
            },
        ],
        "default_monitor": "entrance",
        "insight_alert_fn": "restaurantInsight",
        "insight_trend": "Peak dining 13:00–14:00. Consider faster table turns at lunch.",
    },

    "coffee_shop": {
        "id": "coffee_shop",
        "name": "Coffee Shop",
        "subtitle": "Queue flow & peak rush windows",
        "accent": "#d97706",
        "accent2": "#22c55e",
        "accent3": "#f59e0b",
        "accent4": "#60a5fa",
        "kpis": [
            {"id": "k0", "label": "Walk-ins\nToday",        "color": "text"},
            {"id": "k1", "label": "Queue\nNow",            "color": "amber"},
            {"id": "k2", "label": "Avg. Wait\nTime",       "color": "green"},
            {"id": "k3", "label": "Rush\nIntensity",       "color": "gold"},
        ],
        "conv_label": "Order Flow",
        "conv_unit": "orders",
        "conv_sub": "walk-ins today",
        "zones": [
            {"id": "z0", "name": "Door",       "color": "#d97706"},
            {"id": "z1", "name": "Queue",      "color": "#f59e0b"},
            {"id": "z2", "name": "Counter",    "color": "#60a5fa"},
            {"id": "z3", "name": "Seating",    "color": "#22c55e"},
        ],
        "monitors": [
            {
                "id": "door",
                "name": "Walk-ins at door",
                "hint": "Count people entering (doorway line).",
                "primary_zone": "z0",
            },
            {
                "id": "queue",
                "name": "Queue length",
                "hint": "Track congestion in the ordering queue.",
                "primary_zone": "z1",
            },
            {
                "id": "counter",
                "name": "Counter throughput",
                "hint": "Rush intensity at the counter.",
                "primary_zone": "z2",
            },
            {
                "id": "seating",
                "name": "Seating utilisation",
                "hint": "Busy seating periods (best-effort).",
                "primary_zone": "z3",
            },
        ],
        "default_monitor": "queue",
        "insight_alert_fn": "coffeeInsight",
        "insight_trend": "Track rush periods to staff the counter before queues form.",
    },

    "salon": {
        "id": "salon",
        "name": "Salon / Barber",
        "subtitle": "Appointments, waiting area & chair usage",
        "accent": "#ec4899",
        "accent2": "#22c55e",
        "accent3": "#a78bfa",
        "accent4": "#60a5fa",
        "kpis": [
            {"id": "k0", "label": "Clients\nToday",         "color": "text"},
            {"id": "k1", "label": "Waiting\nNow",          "color": "amber"},
            {"id": "k2", "label": "Avg. Service\nTime",    "color": "green"},
            {"id": "k3", "label": "Chair\nUtilisation",    "color": "purple"},
        ],
        "conv_label": "Service Metric",
        "conv_unit": "clients",
        "conv_sub": "clients today",
        "zones": [
            {"id": "z0", "name": "Reception",  "color": "#ec4899"},
            {"id": "z1", "name": "Waiting",    "color": "#60a5fa"},
            {"id": "z2", "name": "Chairs",     "color": "#a78bfa"},
            {"id": "z3", "name": "Backroom",   "color": "#22c55e"},
        ],
        "monitors": [
            {
                "id": "reception",
                "name": "Reception arrivals",
                "hint": "Client arrivals at the entrance/front desk.",
                "primary_zone": "z0",
            },
            {
                "id": "waiting",
                "name": "Waiting area",
                "hint": "Detect when waiting area is busy.",
                "primary_zone": "z1",
            },
            {
                "id": "chairs",
                "name": "Chair utilisation",
                "hint": "Busy periods at service chairs (best-effort).",
                "primary_zone": "z2",
            },
        ],
        "default_monitor": "waiting",
        "insight_alert_fn": "salonInsight",
        "insight_trend": "Use peak hours to stagger staff breaks and reduce waiting time.",
    },

    "carwash": {
        "id": "carwash",
        "name": "Carwash",
        "subtitle": "Vehicle throughput & bay utilisation",
        "accent": "#0ea5e9",
        "accent2": "#22c55e",
        "accent3": "#f59e0b",
        "accent4": "#e53e3e",
        "kpis": [
            {"id": "k0", "label": "Cars\nToday",            "color": "text"},
            {"id": "k1", "label": "In Queue\nNow",         "color": "blue"},
            {"id": "k2", "label": "Avg. Wash\nTime",       "color": "green"},
            {"id": "k3", "label": "Bay\nUtilisation",      "color": "gold"},
        ],
        "conv_label": "Throughput",
        "conv_unit": "cars",
        "conv_sub": "cars today",
        "zones": [
            {"id": "z0", "name": "Entrance",   "color": "#0ea5e9"},
            {"id": "z1", "name": "Queue",      "color": "#f59e0b"},
            {"id": "z2", "name": "Bay",        "color": "#22c55e"},
            {"id": "z3", "name": "Exit",       "color": "#e53e3e"},
        ],
        "monitors": [
            {
                "id": "entrance",
                "name": "Cars entering",
                "hint": "Count cars entering the site (line crossing).",
                "primary_zone": "z0",
            },
            {
                "id": "queue",
                "name": "Queue build-up",
                "hint": "Watch queue length before the bay.",
                "primary_zone": "z1",
            },
            {
                "id": "bay",
                "name": "Bay utilisation",
                "hint": "How busy the wash bay is (best-effort).",
                "primary_zone": "z2",
            },
            {
                "id": "exit",
                "name": "Cars exiting",
                "hint": "Count cars leaving after service.",
                "primary_zone": "z3",
            },
        ],
        "default_monitor": "queue",
        "insight_alert_fn": "carwashInsight",
        "insight_trend": "Measure cars per hour to justify adding a second bay or staff.",
    },

    "home": {
        "id": "home",
        "name": "Home Security",
        "subtitle": "Motion events & zone monitoring",
        "accent": "#10b981",
        "accent2": "#3b9ede",
        "accent3": "#f59e0b",
        "accent4": "#a78bfa",
        "kpis": [
            {"id": "k0", "label": "Events\nToday",           "color": "text"},
            {"id": "k1", "label": "Zones\nActive",            "color": "green"},
            {"id": "k2", "label": "Last\nMotion",             "color": "blue"},
            {"id": "k3", "label": "Alerts\nToday",            "color": "amber"},
        ],
        "conv_label": "Security Score",
        "conv_unit": "zones clear",
        "conv_sub": "events today",
        "zones": [
            {"id": "z0", "name": "Front Door", "color": "#10b981"},
            {"id": "z1", "name": "Back Yard",  "color": "#3b9ede"},
            {"id": "z2", "name": "Lounge",     "color": "#f59e0b"},
            {"id": "z3", "name": "Garage",     "color": "#a78bfa"},
        ],
        "monitors": [
            {
                "id": "front_door",
                "name": "Front door",
                "hint": "Approach/entry monitoring at the front.",
                "primary_zone": "z0",
            },
            {
                "id": "driveway",
                "name": "Driveway / gate",
                "hint": "Movement near gate/driveway.",
                "primary_zone": "z3",
            },
            {
                "id": "back_yard",
                "name": "Back yard",
                "hint": "Perimeter monitoring at the back.",
                "primary_zone": "z1",
            },
        ],
        "default_monitor": "front_door",
        "insight_alert_fn": "homeInsight",
        "insight_trend": "No unusual activity detected overnight.",
    },
}

DEFAULT_TYPE = "retail"

ORDERED: List[DashboardConfig] = [
    DASHBOARD_CONFIGS["retail"],
    DASHBOARD_CONFIGS["coffee_shop"],
    DASHBOARD_CONFIGS["salon"],
    DASHBOARD_CONFIGS["carwash"],
    DASHBOARD_CONFIGS["restaurant"],
    DASHBOARD_CONFIGS["home"],
]


def get_config(dashboard_type: str) -> DashboardConfig:
    return DASHBOARD_CONFIGS.get(dashboard_type, DASHBOARD_CONFIGS[DEFAULT_TYPE])
