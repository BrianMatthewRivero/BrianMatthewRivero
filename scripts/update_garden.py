#!/usr/bin/env python3
"""
High-detail 16-bit pixel-art GitHub Profile Garden generator (assets/garden.svg).

Features:
  - Pixel-art Mt. Isarog horizon silhouette (Naga City's iconic volcano) with time-of-day shading
  - High-resolution 24x26 pixel-art plants with 4 evolution stages (Sprout -> Growing -> Bloom -> ★ Harvest)
  - Weather- & time-reactive mascots:
      * Ginger Tabby Cat prowls by day, curls up sleeping with floating "Zzz" at night!
      * Walking Saba Banana Buddy pops open a pixel umbrella during rain/storm/typhoon!
  - Daytime fluttering pixel butterflies during clear/cloudy/rainbow days
  - Live Naga City, PH weather via Open-Meteo + 6 Automatic Calendar Holiday Themes
  - Light-mode friendly crisp outer contrast rim
"""
import argparse
import datetime
import json
import os
import sys
import urllib.request
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, detect_holiday

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE_PATH = os.path.join(ROOT, "garden_state.json")
GARDEN_SVG_PATH = os.path.join(ROOT, "assets", "garden.svg")


def grid_to_rects(grid, palette, ox, oy, px, indent="      "):
    rects = []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in palette:
                x = ox + c * px
                y = oy + r * px
                rects.append(
                    f'{indent}<rect x="{x}" y="{y}" width="{px}" height="{px}" fill="{palette[ch]}" />'
                )
    return "\n".join(rects)


def wmo_to_condition(code: int, wind_kmh: float, prev_condition: str, tod: str) -> str:
    if wind_kmh >= 50 or (code in (95, 96, 99) and wind_kmh >= 35):
        return "typhoon"
    if code in (95, 96, 99):
        return "storm"
    if code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
        return "rain"
    if prev_condition in ("rain", "storm", "typhoon") and tod in ("dawn", "day", "sunset"):
        return "rainbow"
    if wind_kmh >= 24:
        return "windy"
    if code in (1, 2, 3, 45, 48):
        return "cloudy"
    return "clear"


def hour_to_time_of_day(hour: int) -> str:
    if 5 <= hour < 8:
        return "dawn"
    if 8 <= hour < 17:
        return "day"
    if 17 <= hour < 19:
        return "sunset"
    return "night"


def fetch_naga_weather(state: dict) -> None:
    loc = state["location"]
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={loc['latitude']}&longitude={loc['longitude']}"
        f"&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m"
        f"&timezone=Asia%2FManila"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "pinakro-garden-bot/4.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    cur = data.get("current", {})
    temp_c = round(float(cur.get("temperature_2m", 28)))
    humidity = round(float(cur.get("relative_humidity_2m", 75)))
    wind_kmh = round(float(cur.get("wind_speed_10m", 10)))
    wmo = int(cur.get("weather_code", 0))

    now_pht = datetime.datetime.now(ZoneInfo("Asia/Manila"))
    tod = hour_to_time_of_day(now_pht.hour)
    prev_cond = state.get("weather", {}).get("condition", "clear")
    condition = wmo_to_condition(wmo, wind_kmh, prev_cond, tod)
    holiday = detect_holiday(now_pht)

    state["weather"] = {
        "condition": condition,
        "prev_condition": prev_cond,
        "time_of_day": tod,
        "temp_c": temp_c,
        "wind_kmh": wind_kmh,
        "humidity": humidity,
        "holiday": holiday,
        "updated_pht": now_pht.strftime("%H:%M PHT"),
    }

    if condition in ("rain", "storm", "typhoon"):
        g = state.setdefault("garden", {"last_gardener": "naga-rain", "last_watered_plant": "all", "total_waters": 0})
        for p in state["plants"].values():
            if p["waters"] < p["max_waters"]:
                p["waters"] = min(p["max_waters"], p["waters"] + 1)
                g["total_waters"] = int(g.get("total_waters", 0)) + 1


# =============================================================================
# HIGH-RESOLUTION 24x26 PIXEL-ART SPRITES (px=4 -> 96x104px)
# =============================================================================
POT_PALETTE = {
    "K": "#05070b", "l": "#e08e5a", "p": "#c87143", "P": "#a0522d",
    "r": "#6d3318", "s": "#3b281c", "S": "#523828",
}
POT_GRID = [
    "....KKKKsSSssSSsKKKK....",
    "...KlllpppppppppppppK...",
    "...KlpPPPPPPPPPPPPPrrK..",
    "....KKKKKKKKKKKKKKKK....",
    "....KPPllPPPPPPPPrrK....",
    ".....KPPllPPPPPPrrK.....",
    ".....KPPPllPPPPrrrK.....",
    "......KKKKKKKKKKKK......",
]

STAGE1_GRID = [
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    ".......KKKK..KKKK.......",
    "......KGGGGKKGGGGK......",
    ".....KGGgGGKKGGgGGK.....",
    "......KKKggKKggKKK......",
    ".........KKgGKK.........",
    ".........KAgAgK.........",
    "........KKAgAgKK........",
    ".........KKggKK.........",
]

STAGE2_GRID = [
    "........................",
    "........................",
    "........................",
    "........................",
    "........................",
    ".........KKKKKK.........",
    "........KAAaAAAK........",
    ".......KAAaAAaAAK.......",
    ".......KAGAAAAgAK.......",
    "......KKGGgGGgGGKK......",
    "....KKGGGdKggKdGGGKK....",
    "...KGGGddKKggKKddGGGK...",
    "....KKKK..KggK..KKKK....",
    ".......KK.KggK.KK.......",
    "......KGGKKggKKGGK......",
    "......KddgKggKgddK......",
    ".......KKKKggKKKK.......",
    "..........KggK..........",
]

STAR_PALETTE = {"K": "#05070b", "Y": "#facc15", "H": "#fef08a", "W": "#ffffff", "D": "#ca8a04"}
STAR_GRID = [
    ".....K.....",
    "....KHK....",
    "....KWHK...",
    "KKKKHWHKKKK",
    ".KYHHWHHYK.",
    "..KYHHHHK..",
    "..KYHYYDK..",
    ".KYYK.KDDK.",
    ".KK.....KK.",
]

# Mascot 1A: Alert Prowling Ginger Tabby Cat (Day/Dawn/Sunset, 20x15 at px=2)
CAT_PALETTE = {
    "K": "#05070b", "O": "#f59e0b", "D": "#b45309", "L": "#fde68a",
    "W": "#f8fafc", "E": "#39d353", "P": "#fb7185",
}
CAT_AWAKE_GRID = [
    "..KK....KK..........",
    ".KOPK..KPOK.....KK..",
    ".KOPKKKKPOK....KODK.",
    ".KODODOODOK....KOOK.",
    ".KOLLLLLLOK.....KOK.",
    ".KOLKEKLKEK.....KDK.",
    ".KOLLPLLLOK.....KOK.",
    ".KOOLWWLOOK....KODK.",
    "..KKKWWKKKKKK..KOOK.",
    "..KODWWOOODOKKKOOK..",
    "..KOOOWWOODOOOOOK...",
    "..KOOOWWOOOOOOOK....",
    "..KWWWWWOOOWWWK.....",
    "..KWWKKWWWKKWWK.....",
    "..KK...KK...KK......",
]

# Mascot 1B: Curled-Up Sleeping Ginger Tabby Catloaf (Nighttime, 20x11 at px=2)
CAT_SLEEP_GRID = [
    "....................",
    "....................",
    "....................",
    "....................",
    "..KK...KK...........",
    ".KOPK.KPOK..KKKKKK..",
    ".KODKKKDOKKOOODDOOK.",
    ".KOLLLLLLOOOOOODDOOK",
    ".KOLKKLKKOOOODDOOOOK",
    ".KOOLLPLOOOOOOODDOOK",
    "..KWWWWWOOOOOOOKWOK.",
    "...KKKKKKKKKKKKKKKK.",
]

# Mascot 2: Detailed Walking Saba Banana Buddy (16x18 at px=2)
BUDDY_PALETTE = {
    "K": "#05070b", "b": "#6b4423", "g": "#4d7c0f", "G": "#84cc16",
    "W": "#fefce8", "H": "#fef08a", "Y": "#facc15", "S": "#eab308",
    "D": "#ca8a04", "E": "#05070b", "P": "#fb7185", "R": "#e11d48",
}
BUDDY_GRID = [
    "........KK......",
    ".......KbBK.....",
    "......KgGGK.....",
    ".....KgWHYYK....",
    "....KWHYYYYSK...",
    "...KWHYYYYSSK...",
    "..KWHYEWYYEWYK..",
    "..KWHYYYYYYSDK..",
    ".KKWPPYYYYPPDK..",
    "KYYKYYYYYYSSDK..",
    ".KK.KYYYYSSDK...",
    "....KYYYSSDDK...",
    ".....KYYSDDK....",
    "......KKKKK.....",
    ".....KK...KK....",
    ".....K.....K....",
    "....KRRK..KRRK..",
    "....KKKK..KKKK..",
]

# Pixel Umbrella held by Banana Buddy during Rain / Storm / Typhoon (18x14 at px=2)
UMBRELLA_PALETTE = {
    "K": "#05070b", "R": "#f43f5e", "r": "#be123c", "W": "#ffffff",
    "C": "#38bdf8", "H": "#94a3b8", "Y": "#facc15",
}
UMBRELLA_GRID = [
    "........KK........",
    ".....KKKYYKKK.....",
    "...KKRRWWCCRRKK...",
    "..KRRRWWWCCCRRRK..",
    ".KRRRRWWWCCCRRRrK.",
    "KRRRRRWWWCCCRRRrrK",
    "KKKKKKKKKKKKKKKKKK",
    "........KH........",
    "........KH........",
    "........KH........",
    "........KH........",
    "........KH........",
    "........KH........",
    ".......KKH........",
]

# Daytime Pixel Butterflies (7x5 at px=2)
BFLY1_PALETTE = {"K": "#05070b", "A": "#facc15", "B": "#fb923c", "W": "#fef08a"}
BFLY2_PALETTE = {"K": "#05070b", "A": "#38bdf8", "B": "#c084fc", "W": "#e0f2fe"}
BFLY_GRID = [
    "KK...KK",
    "KAW.WAK",
    "KBAKABK",
    ".KB.BK.",
    "..K.K..",
]

PLANT_SPECS = [
    {
        "id": "framesight",
        "subtitle": "Aperture Bloom",
        "color": "#facc15",
        "pcls": "plant1",
        "palette": {
            **POT_PALETTE,
            "g": "#2ea043", "G": "#39d353", "d": "#1b5e20", "A": "#facc15", "a": "#fef08a",
            "Y": "#facc15", "H": "#fef08a", "O": "#ca8a04",
            "C": "#0f172a", "B": "#1e3a5f", "L": "#38bdf8", "I": "#bae6fd", "W": "#ffffff",
        },
        "top": [
            ".......KKKKKKKKKK.......",
            ".....KKHHYYYYYYHHKK.....",
            "....KHHYYOOOOOOYYHHK....",
            "...KHYOOKKCCCCKKOOYHK...",
            "..KHYOKCCBBBBBBCCKOYHK..",
            "..KYYKCBLLIIIILLBCKYYK..",
            "..KHYKCBLIWWCCILBCKYHK..",
            "..KYYKCBLIWCBCILBCKYYK..",
            "..KHYKCBBLLIILLBBCKYHK..",
            "..KHYOKCCBBBBBBCCKOYHK..",
            "...KHYOOKKCCCCKKOOYHK...",
            "....KHHYYOOOOOOYYHHK....",
            ".....KKHHYYYYYYHHKK.....",
            ".......KKKKggKKKK.......",
            "....KKKGGGKgGKGGGKKK....",
            "...KGGGdddKggKdddGGGK...",
            "....KKKKddKggKddKKKK....",
            "..........KggK..........",
        ],
    },
    {
        "id": "meridian",
        "subtitle": "Quant Cactus",
        "color": "#39d353",
        "pcls": "plant2",
        "palette": {
            **POT_PALETTE,
            "G": "#39d353", "g": "#238636", "L": "#86efac", "d": "#14532d",
            "A": "#39d353", "a": "#86efac",
            "Y": "#facc15", "H": "#fef08a", "R": "#f85149", "P": "#fda4af",
        },
        "top": [
            "................KKKK....",
            "...............KHHYYK...",
            "...............KYYYYK...",
            "..........KKKK.KGLGgK...",
            ".........KHHYYKKGLGgK...",
            ".........KYYYYKKGLGgdK..",
            ".........KGLGgKKGLGgdK..",
            "....KKKK.KGLGgKKGLGgdK..",
            "...KPPRRKKGLGgdKGLGgdK..",
            "...KRRRRKKGLGgdKGLGgdK..",
            "...KGLGgKKGLGgdKGLGgdK..",
            "...KGLGgKKGLGgdKGLGgdK..",
            "...KGLGgdKGLGgdKGLGgdK..",
            "...KGLGgdKGLGgdKGLGgdK..",
            "...KGLGgdKGLGgdKGLGgdK..",
            "...KGggddKGggddKGggddK..",
            "...KdddddKdddddKdddddK..",
            "...KKKKKKKKKKKKKKKKKKK..",
        ],
    },
    {
        "id": "vantageBase",
        "subtitle": "Kotlin Bonsai",
        "color": "#c084fc",
        "pcls": "plant3",
        "palette": {
            **POT_PALETTE,
            "T": "#6b4423", "t": "#9c663a", "b": "#472a14",
            "V": "#a855f7", "v": "#d8b4fe", "W": "#f3e8ff",
            "A": "#c084fc", "a": "#f3e8ff",
            "G": "#39d353", "g": "#2ea043", "L": "#86efac", "d": "#1b5e20",
        },
        "top": [
            "......KKKKKKKKKKKK......",
            "....KKLLGGvVVvGGLLKK....",
            "...KLLGGGVvWWvVGGGLLK...",
            "..KGGgGGVVvvvvVVGGgGGK..",
            ".KGGgGggGGVVVVGGggGgGGK.",
            "KGGgGGvVggGGGGggVvGGgGGK",
            "KddgggVVggGGGGggVVgggddK",
            "KdddggggGGGGGGGGggggdddK",
            ".KKddddggggggggggddddKK.",
            "...KKKKKddTTTTddKKKKK...",
            ".......KKKtTTbKKK.......",
            "........KKtTTbKK........",
            ".......KKtTTTbbKK.......",
            "......KKtTTTTTbbKK......",
            "......KtTTTTTTTbbK......",
            ".....KKtTTTTTTTTbKK.....",
            "....KKttTTTTTTTTbbKK....",
            "....KKKKKKKKKKKKKKKK....",
        ],
    },
    {
        "id": "acousticmanifold",
        "subtitle": "Harmonic Fern",
        "color": "#38bdf8",
        "pcls": "plant4",
        "palette": {
            **POT_PALETTE,
            "W": "#e0f2fe", "c": "#7dd3fc", "C": "#38bdf8",
            "M": "#2dd4bf", "m": "#14b8a6",
            "A": "#38bdf8", "a": "#bae6fd",
            "G": "#39d353", "g": "#238636", "d": "#14532d",
        },
        "top": [
            ".........KK..KK.........",
            "....KK..KcWKKWcK..KK....",
            "...KcWK.KCCKKCCK.KWcK...",
            "..KcCCK.KMCKKCMK.KCCcK..",
            "..KCMCK.KmCKKCmK.KCMCK..",
            "...KmCKKmGCKCGmKKCmK....",
            ".KK.KmCKmGMKKMGmKCmK.KK.",
            "KcWK.KmKmGGKKGGmKmK.KWcK",
            "KCCKK.KmGGGKKGGGmK.KKCCK",
            ".KCMGK.KGGgKKgGGK.KGMCK.",
            "..KGGgKKGGgKKgGGKKgGGK..",
            "...KGGGgGGgKKgGGgGGGK...",
            "....KKGGggGGGGggGGKK....",
            "......KKgGGGGGGgKK......",
            "........KGGGGGGK........",
            "........KKgGGgKK........",
            ".........KggggK.........",
            ".........KKddKK.........",
        ],
    },
    {
        "id": "col_lab4",
        "subtitle": "Ruby Rose · AdNU",
        "color": "#fb7185",
        "pcls": "plant5",
        "palette": {
            **POT_PALETTE,
            "W": "#fff1f2", "H": "#fda4af", "R": "#fb7185", "M": "#e11d48", "r": "#9f1239",
            "A": "#fb7185", "a": "#fff1f2",
            "G": "#39d353", "g": "#2ea043", "L": "#86efac", "d": "#1b5e20",
        },
        "top": [
            ".......KKKKKKKKKK.......",
            ".....KKHHHMMMMHHHKK.....",
            "....KHWWRRMMMMRRWWHK....",
            "...KHWWRMMHHHMMRRWWHK...",
            "...KRRMMHHRRRHHMMRRK....",
            "...KMMHHRMMMMMRRHHMK....",
            "...KMMRRMMrrrMMRRMMK....",
            "....KMMrMMrrrMMrMMK.....",
            ".....KMMrrrrrrrMMK......",
            "......KKrrrrrrrKK.......",
            "........KKKgKKK.........",
            ".......KKKgGKggK........",
            "....KKLLGGKggKGGLLKK....",
            "...KLLGGddKggKddGGLLK...",
            "....KKKdddKggKdddKKK....",
            "..........KggK..........",
            ".........KKggKK.........",
            "..........KggK..........",
        ],
    },
]

CLOUD_GRID = [
    ".....CCCCCC.......",
    "...CCccccccCC.....",
    ".CCcchhhhhhccCC...",
    "CccchhhhhhhhcccCC.",
    "CccccccccccccccccC",
    ".CCCCCCCCCCCCCCCC.",
]

# Holiday Decor Sprites
PAROL_PALETTE = {
    "K": "#05070b", "Y": "#facc15", "H": "#fef08a", "W": "#ffffff",
    "R": "#f85149", "G": "#39d353", "C": "#38bdf8",
}
PAROL_GRID = [
    "........K........",
    ".......KYK.......",
    "......KYHYK......",
    ".....KYHWHY......",
    ".KKKKYHRRHYKKKK..",
    "..KYHHRWWWHHHYK..",
    "...KYHRWWWRHYK...",
    "....KYHWWWHYK....",
    "...KYHHRRRHHYK...",
    "..KYHYK...KYHYK..",
    ".KYK..K...K..KYK.",
    ".K....R...R....K.",
    "......G...G......",
    "......Y...Y......",
    "......C...C......",
    "......R...R......",
]

PUMPKIN_PALETTE = {
    "K": "#05070b", "G": "#39d353", "g": "#1b5e20",
    "O": "#f97316", "L": "#fb923c", "D": "#c2410c", "Y": "#fef08a", "H": "#facc15",
}
PUMPKIN_GRID = [
    "......KK......",
    ".....KGGK.....",
    "...KKKggKKK...",
    "..KLLOOOODDK..",
    ".KLLOOOOOODDK.",
    ".KLOYYOOYYODK.",
    ".KLOYYOOYYODK.",
    ".KLOOOYYOODDK.",
    ".KLOYOYOYODDK.",
    ".KLLYYYYYYDDK.",
    "..KDDDOOODDK..",
    "...KKKKKKKK...",
]

GHOST_PALETTE = {"K": "#334155", "W": "#f8fafc", "S": "#cbd5e1", "E": "#0f172a", "P": "#f472b6"}
GHOST_GRID = [
    "....KKKK....",
    "..KKWWWWKK..",
    ".KWWWWWWWWK.",
    ".KWWWWWWWWK.",
    "KWWWEWWWEWWK",
    "KWWPWWWWPWWK",
    "KWWWWWWWWWSK",
    "KWWWWWWWWWSK",
    "KWWWWWWWWWSK",
    "KWWKWWWWKWKK",
    "KWK.KWWK.KWK",
    ".K...KK...K.",
]

HEART_PALETTE = {"K": "#4c0519", "R": "#f43f5e", "P": "#fb7185", "W": "#fff1f2"}
HEART_GRID = [
    ".KK...KK.",
    "KPPK.KPPK",
    "KPWPKPRPK",
    "KPRRRRPPK",
    ".KRRRRPK.",
    "..KRRPK..",
    "...KPK...",
    "....K....",
]

PHSUN_PALETTE = {"Y": "#facc15", "H": "#fef08a", "W": "#ffffff"}
PHSUN_GRID = [
    ".......Y.......",
    "..Y....H....Y..",
    "...Y...H...Y...",
    "....Y.HHH.Y....",
    ".....HWWWH.....",
    "....HWWWWWH....",
    "YHHHWYYYYYWHHHY",
    "....HWWWWWH....",
    ".....HWWWH.....",
    "....Y.HHH.Y....",
    "...Y...H...Y...",
    "..Y....H....Y..",
    ".......Y.......",
]

SKY_THEMES = {
    "dawn": ("#1b1d36", "#58355e", "#c96c5b"),
    "day": ("#0c2a4d", "#184e77", "#1e6078"),
    "sunset": ("#1a1438", "#6d2e46", "#d97742"),
    "night": ("#070d16", "#0d1924", "#11221d"),
}

# Mt. Isarog Horizon Palettes (far peak ridge, mid slope, near lush foothills)
MT_ISAROG_PALETTES = {
    "dawn": ("#3a2748", "#2d203d", "#1e1a2e"),
    "day": ("#143d59", "#113347", "#112d2d"),
    "sunset": ("#4a233d", "#361b30", "#221626"),
    "night": ("#0f1c2e", "#0c1724", "#0c1a1c"),
}

WEATHER_LABELS = {
    "clear": ("CLEAR", "#facc15"),
    "cloudy": ("CLOUDY", "#94a3b8"),
    "rain": ("RAINY", "#38bdf8"),
    "storm": ("STORM", "#f85149"),
    "typhoon": ("TYPHOON SIGNAL", "#ff4d4f"),
    "rainbow": ("RAINBOW", "#f472b6"),
    "windy": ("BREEZY", "#2dd4bf"),
}


def stage_for_waters(waters: int, max_w: int):
    if waters >= max_w:
        return 4, "★ HARVEST"
    if waters >= 12:
        return 3, "BLOOM"
    if waters >= 5:
        return 2, "GROWING"
    return 1, "SPROUT"


def build_mt_isarog_horizon(tod: str, condition: str) -> str:
    """Renders Naga City's iconic Mt. Isarog stratovolcano silhouette in crisp stepped pixels."""
    far, mid, near = MT_ISAROG_PALETTES.get(tod, MT_ISAROG_PALETTES["night"])
    if condition in ("storm", "typhoon"):
        far, mid, near = ("#0d1524", "#0a111d", "#091217")

    # Stepped pixel mountain silhouette (4px vertical steps, ending cleanly at bench y=210)
    lines = ['    <!-- Naga City Horizon: Pixel-Art Mt. Isarog Stratovolcano -->']

    # Far Mt. Isarog cone centered around x=660 (classic broad notched volcanic peak!)
    isarog_layers = [
        (648, 126, 20), (674, 126, 16),          # twin crater shoulders
        (632, 130, 68),
        (612, 134, 108),
        (590, 138, 152),
        (566, 142, 200),
        (540, 146, 250),
        (512, 150, 304),
        (482, 154, 360),
        (448, 158, 424),
        (410, 162, 464),
        (368, 166, 506),
    ]
    for rx, ry, rw in isarog_layers:
        lines.append(f'    <rect x="{rx}" y="{ry}" width="{min(rw, 875 - rx)}" height="4" fill="{far}" />')

    # Distant western Bicol ridge (left side behind framesight & meridian)
    west_ridge = [
        (110, 154, 84),
        (82, 158, 148),
        (48, 162, 224),
        (16, 166, 292),
    ]
    for rx, ry, rw in west_ridge:
        lines.append(f'    <rect x="{rx}" y="{ry}" width="{rw}" height="4" fill="{far}" />')

    # Mid slope shadow band spanning full width
    mid_layers = [
        (5, 170, 870),
        (5, 174, 870),
        (5, 178, 870),
    ]
    for rx, ry, rw in mid_layers:
        lines.append(f'    <rect x="{rx}" y="{ry}" width="{rw}" height="4" fill="{mid}" />')

    # Near lush Naga foothills + tiny distant pixel silhouette trees
    lines.append(f'    <rect x="5" y="182" width="870" height="28" fill="{near}" />')
    for tx in [26, 184, 358, 520, 704, 844]:
        lines.append(f'    <rect x="{tx}" y="176" width="8" height="6" fill="{near}" />')
        lines.append(f'    <rect x="{tx + 2}" y="172" width="4" height="4" fill="{near}" />')

    return "\n".join(lines)


def build_holiday_decor(holiday: str) -> str:
    if holiday == "christmas":
        colors = ["#f85149", "#facc15", "#39d353", "#38bdf8", "#fb7185"]
        lines = ['    <!-- Holiday Theme: Pasko Fairy Lights + Filipino Parol + Snow Sparkles -->']
        lines.append('    <rect x="8" y="42" width="864" height="2" fill="#30363d" />')
        for i, bx in enumerate(range(24, 860, 44)):
            col = colors[i % len(colors)]
            cls = "bulbA" if i % 2 == 0 else "bulbB"
            drop = 44 if i % 2 == 0 else 46
            lines.append(f'    <rect x="{bx + 2}" y="42" width="2" height="{drop - 42}" fill="#484f58" />')
            lines.append(f'    <rect x="{bx}" y="{drop}" width="6" height="6" fill="{col}" class="{cls}" />')
        parol_svg = grid_to_rects(PAROL_GRID, PAROL_PALETTE, ox=32, oy=52, px=3)
        lines.append('    <g class="parolGlow">')
        lines.append('      <rect x="56" y="42" width="2" height="12" fill="#facc15" />')
        lines.append(parol_svg)
        lines.append('    </g>')
        for i, sx in enumerate([160, 310, 465, 620, 740]):
            lines.append(f'    <rect x="{sx}" y="{62 + (i % 3) * 14}" width="3" height="3" fill="#e2e8f0" class="snow{(i % 2) + 1}" />')
        return "\n".join(lines)

    if holiday == "new_year":
        lines = ['    <!-- Holiday Theme: New Year Pixel Fireworks -->']
        bursts = [
            (190, 74, "#facc15", "#fef08a", "fw1"),
            (460, 68, "#fb7185", "#fff1f2", "fw2"),
            (690, 76, "#38bdf8", "#bae6fd", "fw3"),
        ]
        for bx, by, c1, c2, cls in bursts:
            lines.append(f'    <g class="{cls}">')
            lines.append(f'      <rect x="{bx - 2}" y="{by - 2}" width="4" height="4" fill="#ffffff" />')
            for dx, dy in [(-16, 0), (14, 0), (0, -16), (0, 14), (-12, -12), (10, -12), (-12, 10), (10, 10)]:
                lines.append(f'      <rect x="{bx + dx}" y="{by + dy}" width="4" height="4" fill="{c1}" />')
            for dx, dy in [(-8, 0), (6, 0), (0, -8), (0, 6), (-6, -6), (4, -6), (-6, 4), (4, 4)]:
                lines.append(f'      <rect x="{bx + dx}" y="{by + dy}" width="3" height="3" fill="{c2}" />')
            lines.append('    </g>')
        return "\n".join(lines)

    if holiday == "valentines":
        lines = ['    <!-- Holiday Theme: Floating Pixel Hearts -->']
        for hx, hy, cls in [(165, 86, "heart1"), (360, 72, "heart2"), (545, 92, "heart1"), (715, 76, "heart2")]:
            lines.append(f'    <g class="{cls}">')
            lines.append(grid_to_rects(HEART_GRID, HEART_PALETTE, ox=hx, oy=hy, px=2))
            lines.append('    </g>')
        return "\n".join(lines)

    if holiday == "independence":
        colors = ["#2563eb", "#e11d48", "#facc15"]
        lines = ['    <!-- Holiday Theme: Philippine Independence Day Bunting & 8-Ray Sun -->']
        lines.append('    <rect x="8" y="42" width="864" height="2" fill="#484f58" />')
        for i, bx in enumerate(range(20, 860, 36)):
            col = colors[i % 3]
            lines.append(f'    <rect x="{bx}" y="44" width="16" height="4" fill="{col}" />')
            lines.append(f'    <rect x="{bx + 4}" y="48" width="8" height="4" fill="{col}" />')
            lines.append(f'    <rect x="{bx + 6}" y="52" width="4" height="4" fill="{col}" />')
        lines.append('    <g class="sunPulse">')
        lines.append(grid_to_rects(PHSUN_GRID, PHSUN_PALETTE, ox=42, oy=62, px=2))
        lines.append('      <rect x="26" y="62" width="4" height="4" fill="#facc15" class="star1" />')
        lines.append('      <rect x="82" y="62" width="4" height="4" fill="#facc15" class="star2" />')
        lines.append('      <rect x="54" y="96" width="4" height="4" fill="#facc15" class="star1" />')
        lines.append('    </g>')
        return "\n".join(lines)

    if holiday == "penafrancia":
        colors = ["#facc15", "#38bdf8", "#f85149", "#39d353", "#c084fc"]
        lines = ['    <!-- Holiday Theme: Naga City Peñafrancia Fiesta Banderitas & Fluvial Lanterns -->']
        lines.append('    <rect x="8" y="42" width="864" height="2" fill="#484f58" />')
        for i, bx in enumerate(range(20, 860, 36)):
            col = colors[i % len(colors)]
            lines.append(f'    <rect x="{bx}" y="44" width="16" height="4" fill="{col}" />')
            lines.append(f'    <rect x="{bx + 4}" y="48" width="8" height="4" fill="{col}" />')
            lines.append(f'    <rect x="{bx + 6}" y="52" width="4" height="4" fill="{col}" />')
        for lx, ly, cls in [(185, 92, "heart1"), (495, 84, "heart2"), (680, 96, "heart1")]:
            lines.append(f'    <g class="{cls}">')
            lines.append(f'      <rect x="{lx}" y="{ly}" width="10" height="12" fill="#f59e0b" />')
            lines.append(f'      <rect x="{lx + 2}" y="{ly + 2}" width="6" height="8" fill="#fef08a" />')
            lines.append(f'      <rect x="{lx + 2}" y="{ly - 2}" width="6" height="2" fill="#b45309" />')
            lines.append('    </g>')
        return "\n".join(lines)

    if holiday == "halloween":
        lines = ['    <!-- Holiday Theme: Halloween Jack-o-Lantern & Drifting Pixel Ghost -->']
        lines.append('    <g class="ghostFloat">')
        lines.append(grid_to_rects(GHOST_GRID, GHOST_PALETTE, ox=344, oy=74, px=2))
        lines.append('    </g>')
        lines.append('    <g class="parolGlow">')
        lines.append(grid_to_rects(PUMPKIN_GRID, PUMPKIN_PALETTE, ox=340, oy=186, px=2))
        lines.append('    </g>')
        return "\n".join(lines)

    return ""


def build_sky_elements(condition: str, tod: str) -> str:
    parts = []
    is_stormy = condition in ("rain", "storm", "typhoon")
    is_night = tod == "night"

    if condition == "rainbow":
        bands = [
            ("#f85149", 0), ("#fb923c", 6), ("#facc15", 12),
            ("#39d353", 18), ("#38bdf8", 24), ("#a855f7", 30),
        ]
        rb = ['    <!-- Pixel Rainbow After Rain -->', '    <g opacity="0.56">']
        for col, off in bands:
            rb.append(f'      <rect x="{260 + off}" y="{66 + off}" width="{360 - off * 2}" height="6" fill="{col}" />')
            rb.append(f'      <rect x="{220 + off}" y="{72 + off}" width="46" height="6" fill="{col}" />')
            rb.append(f'      <rect x="{614 - off}" y="{72 + off}" width="46" height="6" fill="{col}" />')
            rb.append(f'      <rect x="{194 + off}" y="{78 + off}" width="32" height="10" fill="{col}" />')
            rb.append(f'      <rect x="{654 - off}" y="{78 + off}" width="32" height="10" fill="{col}" />')
            rb.append(f'      <rect x="{178 + off}" y="{88 + off}" width="22" height="28" fill="{col}" />')
            rb.append(f'      <rect x="{680 - off}" y="{88 + off}" width="22" height="28" fill="{col}" />')
        rb.append("    </g>")
        parts.append("\n".join(rb))

    if is_night:
        parts.append('''    <!-- High-Detail Pixel Crescent Moon -->
    <rect x="822" y="54" width="16" height="4" fill="#fef08a" />
    <rect x="818" y="58" width="12" height="4" fill="#fef08a" />
    <rect x="814" y="62" width="12" height="12" fill="#fef08a" />
    <rect x="818" y="74" width="12" height="4" fill="#fef08a" />
    <rect x="822" y="78" width="16" height="4" fill="#fef08a" />
    <rect x="816" y="64" width="4" height="8" fill="#ffffff" />
    <rect x="834" y="58" width="4" height="4" fill="#fde047" />
    <rect x="834" y="74" width="4" height="4" fill="#fde047" />''')
        if not is_stormy:
            parts.append('''    <!-- Twinkling Night Stars -->
    <rect x="148" y="60" width="3" height="3" fill="#fef08a" class="star1" />
    <rect x="276" y="74" width="3" height="3" fill="#58a6ff" class="star2" />
    <rect x="410" y="56" width="3" height="3" fill="#fef08a" class="star2" />
    <rect x="640" y="64" width="3" height="3" fill="#39d353" class="star1" />
    <rect x="742" y="56" width="3" height="3" fill="#fb7185" class="star1" />''')
    else:
        sun_core = "#fef08a" if tod == "day" else "#fdba74"
        sun_rim = "#facc15" if tod == "day" else "#fb923c"
        parts.append(f'''    <!-- High-Detail Pixel Sun -->
    <g class="sunPulse">
      <rect x="814" y="58" width="20" height="20" fill="{sun_rim}" />
      <rect x="818" y="54" width="12" height="28" fill="{sun_rim}" />
      <rect x="810" y="62" width="28" height="12" fill="{sun_rim}" />
      <rect x="818" y="62" width="12" height="12" fill="{sun_core}" />
      <rect x="820" y="64" width="6" height="6" fill="#ffffff" />
      <rect x="822" y="46" width="4" height="5" fill="{sun_core}" />
      <rect x="822" y="85" width="4" height="5" fill="{sun_core}" />
      <rect x="801" y="66" width="5" height="4" fill="{sun_core}" />
      <rect x="842" y="66" width="5" height="4" fill="{sun_core}" />
    </g>''')

    if is_stormy:
        cpal = {"C": "#1e293b", "c": "#334155", "h": "#475569"}
    elif tod == "day":
        cpal = {"C": "#94a3b8", "c": "#cbd5e1", "h": "#f1f5f9"}
    elif tod in ("dawn", "sunset"):
        cpal = {"C": "#6b4c6e", "c": "#b5767e", "h": "#f2b8a2"}
    else:
        cpal = {"C": "#1e293b", "c": "#334155", "h": "#475569"}

    cloud_specs = [(104, 56, 4, "cloudA"), (480, 62, 3, "cloudB")]
    if condition in ("cloudy", "rain", "storm", "typhoon"):
        cloud_specs.extend([(250, 52, 4, "cloudB"), (635, 54, 4, "cloudA"), (370, 72, 3, "cloudA")])
    for cx, cy, cpx, ccls in cloud_specs:
        parts.append(f'    <g class="{ccls}">\n{grid_to_rects(CLOUD_GRID, cpal, cx, cy, cpx)}\n    </g>')

    # Daytime Butterflies fluttering peacefully in pleasant weather!
    if tod in ("dawn", "day") and not is_stormy and condition != "windy":
        bf1 = grid_to_rects(BFLY_GRID, BFLY1_PALETTE, ox=188, oy=106, px=2)
        bf2 = grid_to_rects(BFLY_GRID, BFLY2_PALETTE, ox=516, oy=96, px=2)
        parts.append(f'''    <!-- Daytime Pixel Butterflies -->
    <g class="bfly1">
{bf1}
    </g>
    <g class="bfly2">
{bf2}
    </g>''')

    if is_stormy:
        rain_xs = [44, 96, 152, 206, 264, 326, 386, 446, 506, 566, 626, 686, 746, 806, 848]
        if condition == "rain":
            rain_xs = rain_xs[::2] + [132, 338, 558, 776]
        rain_lines = []
        for i, rx in enumerate(rain_xs):
            rcls = f"rain{(i % 3) + 1}"
            ry = 58 + (i % 3) * 14
            rain_lines.append(f'      <rect x="{rx}" y="{ry}" width="2" height="12" fill="#38bdf8" class="{rcls}" />')
            rain_lines.append(f'      <rect x="{rx - 3}" y="{ry + 12}" width="2" height="8" fill="#7dd3fc" class="{rcls}" />')
        parts.append("    <!-- Pixel Rain Streaks -->\n" + "\n".join(rain_lines))

    if condition in ("storm", "typhoon"):
        parts.append('''    <!-- Pixel Lightning Bolt -->
    <g class="lightning">
      <rect x="444" y="66" width="10" height="7" fill="#fef08a" />
      <rect x="437" y="73" width="10" height="7" fill="#ffffff" />
      <rect x="430" y="80" width="14" height="7" fill="#fef08a" />
      <rect x="440" y="87" width="14" height="7" fill="#ffffff" />
      <rect x="436" y="94" width="10" height="7" fill="#facc15" />
      <rect x="429" y="101" width="10" height="7" fill="#fef08a" />
      <rect x="425" y="108" width="7" height="7" fill="#facc15" />
    </g>''')
    if condition == "typhoon":
        parts.append('''    <!-- Secondary Typhoon Lightning -->
    <g class="lightning2">
      <rect x="692" y="62" width="8" height="7" fill="#fef08a" />
      <rect x="685" y="69" width="8" height="7" fill="#ffffff" />
      <rect x="690" y="76" width="10" height="7" fill="#facc15" />
      <rect x="683" y="83" width="8" height="7" fill="#ffffff" />
    </g>''')

    if condition in ("windy", "typhoon"):
        parts.append('''    <!-- Pixel Wind Gusts & Drifting Leaves -->
    <g class="wind1">
      <rect x="60" y="88" width="44" height="2" fill="#7dd3fc" fill-opacity="0.75" />
      <rect x="104" y="86" width="10" height="2" fill="#7dd3fc" fill-opacity="0.75" />
      <rect x="180" y="120" width="5" height="3" fill="#39d353" />
      <rect x="184" y="118" width="3" height="3" fill="#84cc16" />
    </g>
    <g class="wind2">
      <rect x="340" y="100" width="56" height="2" fill="#2dd4bf" fill-opacity="0.7" />
      <rect x="520" y="136" width="5" height="3" fill="#39d353" />
      <rect x="524" y="134" width="3" height="3" fill="#facc15" />
    </g>''')

    return "\n".join(parts)


def render_garden_svg(state: dict) -> str:
    w = state["weather"]
    g = state.get("garden", {})
    cond = w["condition"]
    tod = w["time_of_day"]
    temp_c = w["temp_c"]
    holiday = w.get("holiday") or w.get("season") or "regular"
    if holiday == "holiday":
        holiday = "christmas"
    updated_pht = w.get("updated_pht", "LIVE")

    last_gardener = g.get("last_gardener", "pinakro")
    last_plant = g.get("last_watered_plant", "col_lab4")
    total_waters = g.get("total_waters", sum(p["waters"] for p in state["plants"].values()))

    hmeta = HOLIDAY_META.get(holiday, HOLIDAY_META["regular"])
    border_col_main = hmeta["border"]
    corner_col_main = hmeta["corner"]

    s0, s1, s2 = SKY_THEMES.get(tod, SKY_THEMES["night"])
    if holiday == "halloween" and tod == "night":
        s0, s1, s2 = ("#12081c", "#241136", "#2c1824")
    elif holiday == "valentines" and tod in ("night", "sunset"):
        s0, s1, s2 = ("#1b0b1e", "#3b1433", "#4c1d3d")
    if cond in ("storm", "typhoon"):
        s0, s1, s2 = ("#05080f", "#0d1526", "#161d29")
    elif cond == "rain" and tod == "day":
        s0, s1, s2 = ("#162638", "#243b53", "#234048")

    w_label, w_color = WEATHER_LABELS.get(cond, ("CLEAR", "#facc15"))
    sway_mult = 0.4 if cond == "typhoon" else (0.55 if cond == "windy" else (0.75 if cond == "storm" else 1.0))

    plot_centers = [96, 268, 440, 612, 784]
    card_w = 158
    px = 4
    sprite_w = 24 * px
    top_y = 109
    pot_y = top_y + 18 * px

    plant_blocks = []
    card_rects = []
    card_labels = []

    for idx, spec in enumerate(PLANT_SPECS):
        pid = spec["id"]
        pstate = state["plants"].get(pid, {"waters": 10, "max_waters": 20})
        waters = int(pstate["waters"])
        max_w = max(1, int(pstate["max_waters"]))
        stage, stage_label = stage_for_waters(waters, max_w)
        bar_w = round(134 * min(1.0, waters / max_w))

        cx = plot_centers[idx]
        ox = cx - sprite_w // 2
        card_x = cx - card_w // 2

        if stage == 1:
            grid = STAGE1_GRID
        elif stage == 2:
            grid = STAGE2_GRID
        else:
            grid = spec["top"]

        top_svg = grid_to_rects(grid, spec["palette"], ox=ox, oy=top_y, px=px)
        pot_svg = grid_to_rects(POT_GRID, POT_PALETTE, ox=ox, oy=pot_y, px=px)

        crown_svg = ""
        if stage == 4:
            star_svg = grid_to_rects(STAR_GRID, STAR_PALETTE, ox=cx - 11, oy=top_y - 22, px=2)
            crown_svg = f'''    <g class="harvestCrown">
{star_svg}
      <rect x="{cx - 34}" y="{top_y + 6}" width="3" height="3" fill="#fef08a" class="star1" />
      <rect x="{cx + 31}" y="{top_y + 12}" width="3" height="3" fill="#facc15" class="star2" />
    </g>'''

        plant_blocks.append(f'''    <!-- PLANT {idx+1}: {pid} (24x26 High-Detail, Stage {stage}) -->
    <rect x="{cx - 34}" y="211" width="68" height="6" fill="#05070b" fill-opacity="0.65" />
    <g class="drop{idx+1}" fill="#38bdf8">
      <rect x="{cx - 6}" y="72" width="3" height="7" />
      <rect x="{cx + 8}" y="80" width="3" height="5" />
    </g>
{crown_svg}
    <g class="{spec['pcls']}">
{top_svg}
    </g>
{pot_svg}''')

        border_col = "#facc15" if stage == 4 else spec["color"]
        card_rects.append(f'''    <rect x="{card_x}" y="231" width="{card_w}" height="64" fill="#0d1117" stroke="{border_col}" stroke-width="2" />
    <rect x="{card_x + 12}" y="277" width="134" height="6" fill="#1f2937" />
    <rect x="{card_x + 12}" y="277" width="{bar_w}" height="6" fill="{border_col}" />''')

        sub_color = "#facc15" if stage == 4 else "#8b949e"
        card_labels.append(f'''  <text x="{cx}" y="251" text-anchor="middle" class="mono" font-size="12" font-weight="800" fill="{spec['color']}">{pid}</text>
  <text x="{cx}" y="268" text-anchor="middle" class="mono" font-size="10.5" fill="{sub_color}">{stage_label} · {waters}/{max_w}</text>''')

    grass_tufts = []
    for gx in [24, 152, 214, 336, 384, 502, 552, 676, 724, 848]:
        grass_tufts.append(f'    <rect x="{gx}" y="207" width="2" height="6" fill="#2ea043" />')
        grass_tufts.append(f'    <rect x="{gx + 3}" y="209" width="2" height="4" fill="#39d353" />')
        grass_tufts.append(f'    <rect x="{gx - 3}" y="210" width="2" height="3" fill="#238636" />')

    # Weather- & Time-Reactive Mascot 1: Ginger Tabby Cat (Sleeps with Zzz at night!)
    cat_zzz_text = ""
    if tod == "night":
        cat_svg = grid_to_rects(CAT_SLEEP_GRID, CAT_PALETTE, ox=164, oy=189, px=2)
        cat_group = f'''    <!-- Mascot 1: Ginger Tabby Cat Sleeping at Night -->
    <g>
{cat_svg}
    </g>'''
        cat_zzz_text = '''  <text x="176" y="186" class="mono zzz1" font-size="10" font-weight="700" fill="#bae6fd">z</text>
  <text x="184" y="177" class="mono zzz2" font-size="11" font-weight="700" fill="#7dd3fc">Z</text>'''
    else:
        cat_svg = grid_to_rects(CAT_AWAKE_GRID, CAT_PALETTE, ox=160, oy=183, px=2)
        cat_group = f'''    <!-- Mascot 1: Ginger Tabby Cat Prowling by Day -->
    <g class="catMascot">
{cat_svg}
    </g>'''

    # Weather-Reactive Mascot 2: Walking Saba Banana Buddy (Holds Pixel Umbrella in Rain/Storm/Typhoon!)
    buddy_svg = grid_to_rects(BUDDY_GRID, BUDDY_PALETTE, ox=508, oy=177, px=2)
    umbrella_svg = ""
    if cond in ("rain", "storm", "typhoon"):
        umbrella_svg = "\n" + grid_to_rects(UMBRELLA_GRID, UMBRELLA_PALETTE, ox=500, oy=157, px=2)
    buddy_group = f'''    <!-- Mascot 2: Walking Saba Banana Buddy ({'with Umbrella' if umbrella_svg else 'Sunny Stroll'}) -->
    <g class="bananaBuddy">
{buddy_svg}{umbrella_svg}
    </g>'''

    horizon_svg = build_mt_isarog_horizon(tod, cond)
    sky_elements = build_sky_elements(cond, tod)
    holiday_decor = build_holiday_decor(holiday)

    fireflies = ""
    if tod in ("night", "sunset") and cond not in ("storm", "typhoon"):
        fireflies = '''    <!-- Fireflies -->
    <rect x="178" y="138" width="4" height="4" fill="#facc15" class="fly1" />
    <rect x="354" y="124" width="4" height="4" fill="#39d353" class="fly2" />
    <rect x="526" y="142" width="4" height="4" fill="#38bdf8" class="fly3" />
    <rect x="698" y="128" width="4" height="4" fill="#fb7185" class="fly4" />'''

    flash_overlay = (
        '  <rect x="5" y="39" width="870" height="174" fill="#ffffff" class="skyFlash" pointer-events="none" />'
        if cond in ("storm", "typhoon")
        else ""
    )

    hud_text = f"[NAGA {temp_c}°C · {w_label} · {tod.upper()}]"
    hud_class = "mono typhoonBlink" if cond == "typhoon" else "mono"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 342" width="880" height="342" role="img" aria-label="pinakro's Live Weather &amp; Holiday Pixel Project Garden — Naga City {temp_c}C {w_label}">
  <defs>
    <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{s0}" />
      <stop offset="65%" stop-color="{s1}" />
      <stop offset="100%" stop-color="{s2}" />
    </linearGradient>
    <pattern id="soilDots" width="16" height="16" patternUnits="userSpaceOnUse">
      <rect width="16" height="16" fill="#18221e" />
      <rect x="2" y="4" width="3" height="3" fill="#1f2e28" />
      <rect x="10" y="10" width="3" height="3" fill="#111916" />
      <rect x="6" y="12" width="2" height="2" fill="#23332c" />
    </pattern>
    <pattern id="glassGrid" width="44" height="44" patternUnits="userSpaceOnUse">
      <path d="M 44 0 L 0 0 0 44" fill="none" stroke="{border_col_main}" stroke-opacity="0.06" stroke-width="1" />
    </pattern>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes sway1 {{ 0%, 100% {{ transform: translate(0px, 0px); }} 50% {{ transform: translate(2px, -3px); }} }}
      @keyframes sway2 {{ 0%, 100% {{ transform: translate(0px, 0px); }} 50% {{ transform: translate(0px, -4px); }} }}
      @keyframes sway3 {{ 0%, 100% {{ transform: translate(0px, 0px); }} 50% {{ transform: translate(-2px, -2px); }} }}
      @keyframes sway4 {{ 0%, 100% {{ transform: translate(0px, 0px); }} 33% {{ transform: translate(2px, -2px); }} 66% {{ transform: translate(-2px, -3px); }} }}
      @keyframes sway5 {{ 0%, 100% {{ transform: translate(0px, 0px); }} 50% {{ transform: translate(2px, -3px); }} }}
      @keyframes cloudDrift {{ 0% {{ transform: translateX(-28px); }} 50% {{ transform: translateX(42px); }} 100% {{ transform: translateX(-28px); }} }}
      @keyframes fireflyA {{ 0%, 100% {{ transform: translate(0px, 0px); opacity: 0.95; }} 50% {{ transform: translate(18px, -14px); opacity: 0.25; }} }}
      @keyframes fireflyB {{ 0%, 100% {{ transform: translate(0px, 0px); opacity: 0.3; }} 50% {{ transform: translate(-16px, -10px); opacity: 1; }} }}
      @keyframes dropFall {{ 0% {{ transform: translateY(0px); opacity: 0; }} 15% {{ opacity: 0.95; }} 80% {{ opacity: 0.9; }} 100% {{ transform: translateY(42px); opacity: 0; }} }}
      @keyframes rainFall {{ 0% {{ transform: translate(14px, -20px); opacity: 0; }} 15% {{ opacity: 0.85; }} 85% {{ opacity: 0.8; }} 100% {{ transform: translate(-18px, 130px); opacity: 0; }} }}
      @keyframes lightningFlash {{ 0%, 84%, 100% {{ opacity: 0; }} 86%, 89% {{ opacity: 1; }} 90% {{ opacity: 0.15; }} 92%, 94% {{ opacity: 0.95; }} }}
      @keyframes skyFlashAnim {{ 0%, 84%, 100% {{ opacity: 0; }} 86%, 89% {{ opacity: 0.2; }} 92%, 94% {{ opacity: 0.12; }} }}
      @keyframes windSweep {{ 0% {{ transform: translateX(-80px); opacity: 0; }} 20% {{ opacity: 0.9; }} 80% {{ opacity: 0.8; }} 100% {{ transform: translateX(260px); opacity: 0; }} }}
      @keyframes sunGlow {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.82; }} }}
      @keyframes starBlink {{ 0%, 100% {{ opacity: 0.95; }} 50% {{ opacity: 0.2; }} }}
      @keyframes crownBob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-4px); }} }}
      @keyframes catProwl {{ 0%, 100% {{ transform: translate(0px, 0px); }} 25% {{ transform: translate(10px, -2px); }} 50% {{ transform: translate(20px, 0px); }} 75% {{ transform: translate(10px, -2px); }} }}
      @keyframes buddyWaddle {{ 0%, 100% {{ transform: translate(0px, 0px); }} 25% {{ transform: translate(16px, -3px); }} 50% {{ transform: translate(32px, 0px); }} 75% {{ transform: translate(16px, -3px); }} }}
      @keyframes bflyFlutterA {{ 0%, 100% {{ transform: translate(0px, 0px); }} 25% {{ transform: translate(16px, -10px); }} 50% {{ transform: translate(32px, -2px); }} 75% {{ transform: translate(14px, 6px); }} }}
      @keyframes bflyFlutterB {{ 0%, 100% {{ transform: translate(0px, 0px); }} 30% {{ transform: translate(-18px, -8px); }} 65% {{ transform: translate(-30px, 4px); }} }}
      @keyframes zzzFloat {{ 0% {{ transform: translateY(0px); opacity: 0; }} 25% {{ opacity: 0.95; }} 80% {{ opacity: 0.7; }} 100% {{ transform: translateY(-16px); opacity: 0; }} }}
      @keyframes bulbFlashA {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.35; }} }}
      @keyframes bulbFlashB {{ 0%, 49% {{ opacity: 0.35; }} 50%, 100% {{ opacity: 1; }} }}
      @keyframes alertPulse {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.45; }} }}
      @keyframes snowDrift {{ 0% {{ transform: translate(0px, 0px); opacity: 0; }} 20% {{ opacity: 0.85; }} 85% {{ opacity: 0.7; }} 100% {{ transform: translate(12px, 110px); opacity: 0; }} }}
      @keyframes fwBurst {{ 0%, 100% {{ opacity: 0; transform: scale(0.92); }} 25%, 65% {{ opacity: 1; transform: scale(1); }} 85% {{ opacity: 0.2; }} }}
      @keyframes heartRise {{ 0% {{ transform: translateY(18px); opacity: 0; }} 20% {{ opacity: 0.95; }} 80% {{ opacity: 0.85; }} 100% {{ transform: translateY(-28px); opacity: 0; }} }}
      @keyframes ghostDrift {{ 0%, 100% {{ transform: translate(0px, 0px); opacity: 0.9; }} 50% {{ transform: translate(22px, -10px); opacity: 0.65; }} }}

      .plant1 {{ animation: sway1 {2.8 * sway_mult:.2f}s steps(2, end) infinite; }}
      .plant2 {{ animation: sway2 {3.2 * sway_mult:.2f}s steps(2, end) infinite 0.4s; }}
      .plant3 {{ animation: sway3 {3.6 * sway_mult:.2f}s steps(2, end) infinite 0.8s; }}
      .plant4 {{ animation: sway4 {2.4 * sway_mult:.2f}s steps(3, end) infinite 0.2s; }}
      .plant5 {{ animation: sway5 {3.0 * sway_mult:.2f}s steps(2, end) infinite 0.6s; }}
      .cloudA {{ animation: cloudDrift 18s linear infinite; }}
      .cloudB {{ animation: cloudDrift 24s linear infinite reverse; }}
      .fly1 {{ animation: fireflyA 3.6s ease-in-out infinite; }}
      .fly2 {{ animation: fireflyB 4.2s ease-in-out infinite 0.7s; }}
      .fly3 {{ animation: fireflyA 4.8s ease-in-out infinite 1.4s; }}
      .fly4 {{ animation: fireflyB 3.9s ease-in-out infinite 0.3s; }}
      .bfly1 {{ animation: bflyFlutterA 5.4s ease-in-out infinite; }}
      .bfly2 {{ animation: bflyFlutterB 6.2s ease-in-out infinite 1.1s; }}
      .zzz1 {{ animation: zzzFloat 2.8s steps(4, end) infinite; }}
      .zzz2 {{ animation: zzzFloat 2.8s steps(4, end) infinite 1.2s; }}
      .drop1 {{ animation: dropFall 2.6s steps(6, end) infinite; }}
      .drop2 {{ animation: dropFall 3.0s steps(6, end) infinite 0.9s; }}
      .drop3 {{ animation: dropFall 2.8s steps(6, end) infinite 1.6s; }}
      .drop4 {{ animation: dropFall 2.4s steps(6, end) infinite 0.4s; }}
      .drop5 {{ animation: dropFall 2.7s steps(6, end) infinite 1.2s; }}
      .rain1 {{ animation: rainFall {0.65 if cond == "typhoon" else 0.95}s linear infinite; }}
      .rain2 {{ animation: rainFall {0.75 if cond == "typhoon" else 1.15}s linear infinite 0.35s; }}
      .rain3 {{ animation: rainFall {0.60 if cond == "typhoon" else 0.85}s linear infinite 0.65s; }}
      .lightning {{ animation: lightningFlash 4.2s steps(2, end) infinite; }}
      .lightning2 {{ animation: lightningFlash 3.3s steps(2, end) infinite 1.4s; }}
      .skyFlash {{ animation: skyFlashAnim 4.2s steps(2, end) infinite; }}
      .wind1 {{ animation: windSweep 2.4s linear infinite; }}
      .wind2 {{ animation: windSweep 3.0s linear infinite 1.1s; }}
      .sunPulse {{ animation: sunGlow 3s steps(2, end) infinite; }}
      .parolGlow {{ animation: sunGlow 2.2s steps(2, end) infinite; }}
      .star1 {{ animation: starBlink 2.2s steps(2, end) infinite; }}
      .star2 {{ animation: starBlink 3.1s steps(2, end) infinite 1s; }}
      .harvestCrown {{ animation: crownBob 2.0s steps(2, end) infinite; }}
      .catMascot {{ animation: catProwl 6.4s steps(6, end) infinite; }}
      .bananaBuddy {{ animation: buddyWaddle 5.6s steps(6, end) infinite; }}
      .bulbA {{ animation: bulbFlashA 1.6s steps(1, end) infinite; }}
      .bulbB {{ animation: bulbFlashB 1.6s steps(1, end) infinite; }}
      .snow1 {{ animation: snowDrift 5.2s linear infinite; }}
      .snow2 {{ animation: snowDrift 6.4s linear infinite 2.1s; }}
      .fw1 {{ animation: fwBurst 2.4s steps(3, end) infinite; transform-box: fill-box; transform-origin: center; }}
      .fw2 {{ animation: fwBurst 2.8s steps(3, end) infinite 0.8s; transform-box: fill-box; transform-origin: center; }}
      .fw3 {{ animation: fwBurst 3.0s steps(3, end) infinite 1.5s; transform-box: fill-box; transform-origin: center; }}
      .heart1 {{ animation: heartRise 3.8s linear infinite; }}
      .heart2 {{ animation: heartRise 4.4s linear infinite 1.6s; }}
      .ghostFloat {{ animation: ghostDrift 4.8s ease-in-out infinite; }}
      .typhoonBlink {{ animation: alertPulse 1.0s steps(1, end) infinite; }}
    </style>
  </defs>

  <!-- Crisp dark outer contrast halo for GitHub Light Mode -->
  <rect x="0" y="0" width="880" height="342" fill="#0d1117" />
  <rect x="5" y="5" width="870" height="332" fill="url(#skyGrad)" />
  <rect x="5" y="39" width="870" height="174" fill="url(#glassGrid)" />

  <g shape-rendering="crispEdges">
    <!-- Holiday-Themed Pixel Frame -->
    <rect x="9" y="1" width="862" height="4" fill="{border_col_main}" />
    <rect x="9" y="337" width="862" height="4" fill="{border_col_main}" />
    <rect x="1" y="9" width="4" height="324" fill="{border_col_main}" />
    <rect x="875" y="9" width="4" height="324" fill="{border_col_main}" />
    <rect x="5" y="5" width="4" height="4" fill="{corner_col_main}" />
    <rect x="871" y="5" width="4" height="4" fill="{corner_col_main}" />
    <rect x="5" y="333" width="4" height="4" fill="{corner_col_main}" />
    <rect x="871" y="333" width="4" height="4" fill="{corner_col_main}" />

    <rect x="5" y="5" width="870" height="32" fill="#131c24" />
    <rect x="5" y="37" width="870" height="2" fill="{border_col_main}" />
    <rect x="18" y="15" width="12" height="12" fill="#f85149" />
    <rect x="38" y="15" width="12" height="12" fill="#facc15" />
    <rect x="58" y="15" width="12" height="12" fill="#39d353" />

{horizon_svg}
{sky_elements}
{holiday_decor}

    <!-- Greenhouse Bench + Pixel Grass Tufts -->
    <rect x="5" y="211" width="870" height="6" fill="{border_col_main}" fill-opacity="0.35" />
    <rect x="5" y="217" width="870" height="90" fill="url(#soilDots)" />
    <rect x="5" y="217" width="870" height="4" fill="{border_col_main}" />
{chr(10).join(grass_tufts)}

    <!-- Bottom Gardener Telemetry Strip -->
    <rect x="5" y="307" width="870" height="30" fill="#0b1017" />
    <rect x="5" y="307" width="870" height="2" fill="#21262d" />

{chr(10).join(plant_blocks)}

{cat_group}

{buddy_group}

{fireflies}

{chr(10).join(card_rects)}
  </g>

{flash_overlay}

  <text x="86" y="26" class="mono" font-size="12.5" font-weight="700" fill="#8b949e">pinakro@adnu:~/garden — ./greenhouse.sh ({updated_pht})</text>
  <text x="858" y="26" text-anchor="end" class="{hud_class}" font-size="12" font-weight="700" fill="{w_color}">{hud_text}</text>

{cat_zzz_text}
{chr(10).join(card_labels)}

  <!-- Bottom HUD Strip Text -->
  <text x="20" y="326" class="mono" font-size="11.5" fill="#8b949e"><tspan fill="#39d353">&gt; LAST GARDENER:</tspan> <tspan fill="#e6edf3" font-weight="700">@{last_gardener}</tspan> ({last_plant})</text>
  <text x="480" y="326" text-anchor="middle" class="mono" font-size="11.5" fill="#38bdf8">💧 TOTAL WATERS: {total_waters}</text>
  <text x="860" y="326" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="{hmeta['tag_color']}">[THEME: {hmeta['tag']}]</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Update and render pinakro's high-detail pixel project garden SVG.")
    parser.add_argument("--fetch-weather", action="store_true", help="Fetch live Naga City weather & calendar holiday")
    parser.add_argument("--weather", choices=["clear", "cloudy", "rain", "storm", "typhoon", "rainbow", "windy"])
    parser.add_argument("--time", dest="time_of_day", choices=["dawn", "day", "sunset", "night"])
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    parser.add_argument("--temp", type=int)
    parser.add_argument("--water", help="Plant ID to water")
    parser.add_argument("--gardener", default="pinakro", help="GitHub username who watered the plant")
    args = parser.parse_args()

    with open(STATE_PATH, "r", encoding="utf-8") as f:
        state = json.load(f)

    if args.fetch_weather:
        fetch_naga_weather(state)
    if args.weather:
        state["weather"]["condition"] = args.weather
    if args.time_of_day:
        state["weather"]["time_of_day"] = args.time_of_day
    if args.holiday:
        state["weather"]["holiday"] = args.holiday
    if args.temp is not None:
        state["weather"]["temp_c"] = args.temp
    if args.water and args.water in state["plants"]:
        p = state["plants"][args.water]
        p["waters"] = min(p["max_waters"], p["waters"] + 1)
        g = state.setdefault("garden", {})
        g["last_gardener"] = args.gardener.lstrip("@")
        g["last_watered_plant"] = args.water
        g["total_waters"] = int(g.get("total_waters", 0)) + 1

    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
        f.write("\n")

    os.makedirs(os.path.dirname(GARDEN_SVG_PATH), exist_ok=True)
    svg = render_garden_svg(state)
    with open(GARDEN_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(svg)

    print(
        f"Rendered Mt. Isarog garden.svg -> {state['weather']['temp_c']}C "
        f"{state['weather']['condition']} ({state['weather']['time_of_day']}, holiday={state['weather'].get('holiday')})"
    )


if __name__ == "__main__":
    main()
