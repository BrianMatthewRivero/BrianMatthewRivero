"""
Shared calendar holiday detection & theme palette config used across all 4
profile SVGs (banner.svg, garden.svg, stats.svg, footer.svg) so the entire
GitHub profile shifts cohesively for Philippine & global holidays.
"""
import datetime
import json
import os
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE_PATH = os.path.join(ROOT, "garden_state.json")

HOLIDAY_META = {
    "christmas": {
        "tag": "PASKO 🎄",
        "short": "PASKO",
        "border": "#2ea043",
        "corner": "#f85149",
        "accent": "#f85149",
        "tag_color": "#facc15",
        "pill_bg": "#1f2d1f",
    },
    "new_year": {
        "tag": "NEW YEAR 🎆",
        "short": "NEW YEAR",
        "border": "#eab308",
        "corner": "#818cf8",
        "accent": "#818cf8",
        "tag_color": "#fef08a",
        "pill_bg": "#242116",
    },
    "valentines": {
        "tag": "VALENTINES ♥",
        "short": "HEARTS",
        "border": "#ec4899",
        "corner": "#fb7185",
        "accent": "#fb7185",
        "tag_color": "#fda4af",
        "pill_bg": "#2b1623",
    },
    "independence": {
        "tag": "KALAYAAN PH",
        "short": "KALAYAAN",
        "border": "#2563eb",
        "corner": "#facc15",
        "accent": "#e11d48",
        "tag_color": "#facc15",
        "pill_bg": "#142038",
    },
    "penafrancia": {
        "tag": "PEÑAFRANCIA",
        "short": "FIESTA",
        "border": "#eab308",
        "corner": "#38bdf8",
        "accent": "#38bdf8",
        "tag_color": "#facc15",
        "pill_bg": "#262214",
    },
    "halloween": {
        "tag": "SPOOKY SZN 🎃",
        "short": "SPOOKY",
        "border": "#f97316",
        "corner": "#a855f7",
        "accent": "#a855f7",
        "tag_color": "#fb923c",
        "pill_bg": "#2a1912",
    },
    "regular": {
        "tag": "TROPICAL",
        "short": "AdNU // ABB",
        "border": "#2ea043",
        "corner": "#39d353",
        "accent": "#39d353",
        "tag_color": "#39d353",
        "pill_bg": "#1f2d1f",
    },
}


def detect_holiday(now_pht: datetime.datetime | None = None) -> str:
    if now_pht is None:
        now_pht = datetime.datetime.now(ZoneInfo("Asia/Manila"))
    m, d = now_pht.month, now_pht.day
    if (m == 12 and d == 31) or (m == 1 and d <= 3):
        return "new_year"
    if m == 12 and d <= 30:
        return "christmas"
    if m == 2 and 12 <= d <= 15:
        return "valentines"
    if m == 6 and 10 <= d <= 13:
        return "independence"
    if m == 9 and 1 <= d <= 21:
        return "penafrancia"
    if (m == 10 and d >= 25) or (m == 11 and d <= 2):
        return "halloween"
    return "regular"


def resolve_holiday(explicit: str | None = None) -> str:
    if explicit and explicit in HOLIDAY_META:
        return explicit
    if os.path.exists(STATE_PATH):
        try:
            with open(STATE_PATH, "r", encoding="utf-8") as f:
                st = json.load(f)
            h = st.get("weather", {}).get("holiday")
            if h == "holiday":
                h = "christmas"
            if h in HOLIDAY_META:
                return h
        except Exception:
            pass
    return detect_holiday()


def get_theme(holiday: str | None = None) -> tuple[str, dict]:
    h = resolve_holiday(holiday)
    return h, HOLIDAY_META.get(h, HOLIDAY_META["regular"])
