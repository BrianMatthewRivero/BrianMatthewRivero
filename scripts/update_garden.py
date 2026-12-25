#!/usr/bin/env python3
"""
Updates garden_state.json (from live Open-Meteo Naga City weather and/or visitor
watering actions) and renders the animated pixel-art assets/garden.svg featuring:
  - 4 physical plant evolution stages (Seed -> Growing -> Blooming -> Golden Harvest)
  - Both pixel mascots: Ginger Pixel Cat & Walking Saba Banana Buddy
  - Live Naga City weather (clear, cloudy, rain, storm, windy, rainbow, typhoon)
  - Seasonal events (Holiday fairy lights in Dec/Jan, Peñafrancia banderitas in Sept)
  - "Last watered by @user" HUD strip

Uses Python standard library only — zero external dependencies.
"""
import argparse
import datetime
import json
import os
import urllib.request
from zoneinfo import ZoneInfo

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


def detect_season(now_pht: datetime.datetime) -> str:
    m, d = now_pht.month, now_pht.day
    if m == 12 or (m == 1 and d <= 6):
        return "holiday"
    if m == 9 and d <= 21:
        return "penafrancia"
    return "regular"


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
    req = urllib.request.Request(url, headers={"User-Agent": "pinakro-garden-bot/2.0"})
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
    season = detect_season(now_pht)

    state["weather"] = {
        "condition": condition,
        "prev_condition": prev_cond,
        "time_of_day": tod,
        "temp_c": temp_c,
        "wind_kmh": wind_kmh,
        "humidity": humidity,
        "season": season,
        "updated_pht": now_pht.strftime("%H:%M PHT"),
    }

    # Natural rain bonus: gentle hydration for all plants during Naga City rain/storm
    if condition in ("rain", "storm", "typhoon"):
        g = state.setdefault("garden", {"last_gardener": "naga-rain", "last_watered_plant": "all", "total_waters": 0})
        for p in state["plants"].values():
            if p["waters"] < p["max_waters"]:
                p["waters"] = min(p["max_waters"], p["waters"] + 1)
                g["total_waters"] = int(g.get("total_waters", 0)) + 1


# =============================================================================
# Pixel-art sprites
# =============================================================================
POT_PALETTE = {"K": "#05070b", "P": "#a0522d", "p": "#c87143", "r": "#6d3318"}
POT_GRID = [
    "..KKKKKKKKKKKK..",
    "..KppppppppppK..",
    "...KPPPPPPPPrK..",
    "...KPPpPPPPrK...",
    "....KPPPPPPrK...",
    "....KKKKKKKK....",
]

# Stage 1: Seed / Sprout (0-4 waters)
STAGE1_GRID = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    ".....KK..KK.....",
    "....KGGKKGGK....",
    ".....KKgGKK.....",
    "......KgK.......",
    ".....KAgAK......",
]

# Stage 2: Growing Sapling (5-11 waters)
STAGE2_GRID = [
    "................",
    "................",
    "................",
    "......KKKK......",
    ".....KAAAAK.....",
    ".....KAGAgK.....",
    "....KKGggGKK....",
    "...KGGdKgKdGK...",
    "....KKKgGKKK....",
    ".....KKgKK......",
    "....KGGgGGK.....",
    ".....KKgKK......",
]

# Floating Golden Harvest Crown Star (Stage 4: 20+ waters)
STAR_PALETTE = {"K": "#05070b", "Y": "#facc15", "H": "#fef08a", "W": "#ffffff"}
STAR_GRID = [
    "...K...",
    "..KHK..",
    "KKHWHKK",
    ".KYHYK.",
    "..KYK..",
    ".KY.YK.",
]

# Mascot 1: Ginger Pixel Cat (11x9)
CAT_PALETTE = {
    "K": "#05070b",
    "O": "#f59e0b",
    "L": "#fde68a",
    "W": "#f8fafc",
    "E": "#39d353",
    "P": "#fb7185",
}
CAT_GRID = [
    ".K...K.....",
    "KOK.KOK..K.",
    "KOLOLOK.KOK",
    "KOEOEOK..KO",
    "KOOLOOK..KO",
    ".KKKKOKKKO.",
    ".KOOOWOOK..",
    ".KWWWWWOK..",
    ".K.K..K.K..",
]

# Mascot 2: Walking Pixel Saba Banana Buddy (8x10)
BUDDY_PALETTE = {
    "K": "#05070b",
    "G": "#84cc16",
    "H": "#fef08a",
    "Y": "#facc15",
    "S": "#eab308",
    "D": "#ca8a04",
    "E": "#0b1017",
    "P": "#fb7185",
}
BUDDY_GRID = [
    "....KK..",
    "...KGGK.",
    "..KHYYSK",
    ".KHEYEYK",
    ".KHPYYPK",
    ".KYYYYDK",
    "..KYYDK.",
    "...KKK..",
    "..K..K..",
    ".KK..KK.",
]

PLANT_SPECS = [
    {
        "id": "framesight",
        "subtitle": "Aperture Bloom",
        "color": "#facc15",
        "pcls": "plant1",
        "palette": {
            **POT_PALETTE,
            "g": "#2ea043", "G": "#39d353", "d": "#1b5e20", "A": "#facc15",
            "Y": "#facc15", "H": "#fef08a", "C": "#111827", "L": "#38bdf8", "W": "#ffffff",
        },
        "top": [
            ".....KKKKKK.....",
            "...KKHYYYYHKK...",
            "..KHYKKCCKKYHK..",
            ".KHYKCLWWLCKYHK.",
            ".KYYKCLCCLCKYYK.",
            ".KHYKCCLLCCKYHK.",
            "..KHYKKCCKKYHK..",
            "...KKHYYYYHKK...",
            ".....KKgKKK.....",
            "...KKGKgKGKK....",
            "..KGGdKgKdGGK...",
            "...KKKdgdKKK....",
        ],
    },
    {
        "id": "meridian",
        "subtitle": "Quant Cactus",
        "color": "#39d353",
        "pcls": "plant2",
        "palette": {
            **POT_PALETTE,
            "G": "#39d353", "g": "#238636", "d": "#14532d", "A": "#39d353",
            "Y": "#facc15", "R": "#f85149",
        },
        "top": [
            "...........KK...",
            "..........KYYK..",
            ".......KK.KGGK..",
            "......KYYKKGgK..",
            "......KGGKKGgK..",
            "...KK.KGgKKGgK..",
            "..KRRKKGgKKGgK..",
            "..KGGKKGgKKGgK..",
            "..KGgKKGgKKGgK..",
            "..KGgKKGgKKGgK..",
            "..KGgdKGgdKGgdK.",
            "..KKKKKKKKKKKKK.",
        ],
    },
    {
        "id": "vantageBase",
        "subtitle": "Kotlin Bonsai",
        "color": "#c084fc",
        "pcls": "plant3",
        "palette": {
            **POT_PALETTE,
            "T": "#6b4423", "t": "#8c5a32", "V": "#a855f7", "v": "#d8b4fe", "A": "#c084fc",
            "G": "#39d353", "g": "#2ea043", "d": "#1b5e20",
        },
        "top": [
            "....KKKKKKKK....",
            "..KKGGvVVvGGKK..",
            ".KGGGVvvvvVGGGK.",
            ".KGgGGVVVVGGgGK.",
            "KGGgGggGGggGgGGK",
            "KddgggGGGGgggddK",
            ".KKddddggddddKK.",
            "...KKKKTTKKKK...",
            ".....KKtTKK.....",
            "....KKTtTTKK....",
            "....KTtTTTtK....",
            "...KKTTTTTTKK...",
        ],
    },
    {
        "id": "acousticmanifold",
        "subtitle": "Harmonic Fern",
        "color": "#38bdf8",
        "pcls": "plant4",
        "palette": {
            **POT_PALETTE,
            "C": "#38bdf8", "c": "#bae6fd", "M": "#2dd4bf", "m": "#14b8a6", "A": "#38bdf8",
            "G": "#39d353", "g": "#238636", "d": "#14532d",
        },
        "top": [
            "......KK..KK....",
            "..KK.KcCKKcCK...",
            ".KcCKKMCKKCMKK..",
            ".KMCKKmCKKCmKCK.",
            "..KMCKmGKKGmKMK.",
            ".KKmCKmGKKGmKmK.",
            "KcCmGKgGKKGgKmK.",
            ".KMGgKgGKKGgGMK.",
            "..KGGggGKKggGGK.",
            "...KKgGGGGgKK...",
            ".....KGGGGK.....",
            ".....KKggKK.....",
        ],
    },
    {
        "id": "col_lab4",
        "subtitle": "Ruby Rose · AdNU",
        "color": "#fb7185",
        "pcls": "plant5",
        "palette": {
            **POT_PALETTE,
            "R": "#e11d48", "r": "#be123c", "H": "#fb7185", "W": "#ffe4e6", "A": "#fb7185",
            "G": "#39d353", "g": "#2ea043", "d": "#1b5e20",
        },
        "top": [
            ".....KKKKKK.....",
            "...KKHHRRHHKK...",
            "..KHWRHRRHRWHK..",
            "..KHRRHRRHRRHK..",
            "..KRRHHRRHHRRK..",
            "...KRRrRRrRRK...",
            "....KKrrrrKK....",
            ".....KKgKKK.....",
            "...KKGKgKGKK....",
            "..KGGdKgKdGGK...",
            "....KKKgdKK.....",
            "......KgK.......",
        ],
    },
]

CLOUD_GRID = [
    "...CCCC.....",
    ".CCccccCC...",
    "CccccccccCC.",
    "CCCCCCCCCCCC",
]

SKY_THEMES = {
    "dawn": ("#1b1d36", "#58355e", "#c96c5b"),
    "day": ("#0c2a4d", "#184e77", "#1e6078"),
    "sunset": ("#1a1438", "#6d2e46", "#d97742"),
    "night": ("#070d16", "#0d1924", "#11221d"),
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


def build_seasonal_decor(season: str) -> str:
    if season == "holiday":
        # Twinkling pixel fairy lights draped across top greenhouse glass (Dec / Pasko!)
        colors = ["#f85149", "#facc15", "#39d353", "#38bdf8", "#fb7185"]
        lines = ['    <!-- Seasonal: Holiday Pixel Fairy Lights -->']
        lines.append('    <rect x="8" y="42" width="864" height="2" fill="#30363d" />')
        for i, bx in enumerate(range(24, 860, 44)):
            col = colors[i % len(colors)]
            cls = "bulbA" if i % 2 == 0 else "bulbB"
            drop = 44 if i % 2 == 0 else 46
            lines.append(f'    <rect x="{bx + 2}" y="42" width="2" height="{drop - 42}" fill="#484f58" />')
            lines.append(f'    <rect x="{bx}" y="{drop}" width="6" height="6" fill="{col}" class="{cls}" />')
        return "\n".join(lines)
    if season == "penafrancia":
        # Festive Naga City Peñafrancia fiesta banderitas!
        colors = ["#facc15", "#38bdf8", "#f85149", "#39d353", "#c084fc"]
        lines = ['    <!-- Seasonal: Peñafrancia Fiesta Banderitas -->']
        lines.append('    <rect x="8" y="42" width="864" height="2" fill="#484f58" />')
        for i, bx in enumerate(range(20, 860, 36)):
            col = colors[i % len(colors)]
            lines.append(f'    <rect x="{bx}" y="44" width="16" height="4" fill="{col}" />')
            lines.append(f'    <rect x="{bx + 4}" y="48" width="8" height="4" fill="{col}" />')
            lines.append(f'    <rect x="{bx + 6}" y="52" width="4" height="4" fill="{col}" />')
        return "\n".join(lines)
    return ""


def build_sky_elements(condition: str, tod: str) -> str:
    parts = []
    is_stormy = condition in ("rain", "storm", "typhoon")
    is_night = tod == "night"

    # Pixel Rainbow Arc (rainbow after rain!)
    if condition == "rainbow":
        bands = [
            ("#f85149", 0),
            ("#fb923c", 6),
            ("#facc15", 12),
            ("#39d353", 18),
            ("#38bdf8", 24),
            ("#a855f7", 30),
        ]
        rb = ['    <!-- Pixel Rainbow After Rain -->', '    <g opacity="0.58">']
        for col, off in bands:
            # Stepped pixel arch spanning x=180..700
            rb.append(f'      <rect x="{260 + off}" y="{66 + off}" width="{360 - off * 2}" height="6" fill="{col}" />')
            rb.append(f'      <rect x="{220 + off}" y="{72 + off}" width="46" height="6" fill="{col}" />')
            rb.append(f'      <rect x="{614 - off}" y="{72 + off}" width="46" height="6" fill="{col}" />')
            rb.append(f'      <rect x="{194 + off}" y="{78 + off}" width="32" height="10" fill="{col}" />')
            rb.append(f'      <rect x="{654 - off}" y="{78 + off}" width="32" height="10" fill="{col}" />')
            rb.append(f'      <rect x="{178 + off}" y="{88 + off}" width="22" height="28" fill="{col}" />')
            rb.append(f'      <rect x="{680 - off}" y="{88 + off}" width="22" height="28" fill="{col}" />')
        rb.append("    </g>")
        parts.append("\n".join(rb))

    # Celestial body
    if is_night:
        parts.append('''    <!-- Pixel Crescent Moon -->
    <rect x="822" y="54" width="16" height="4" fill="#fef08a" />
    <rect x="818" y="58" width="12" height="4" fill="#fef08a" />
    <rect x="814" y="62" width="12" height="12" fill="#fef08a" />
    <rect x="818" y="74" width="12" height="4" fill="#fef08a" />
    <rect x="822" y="78" width="16" height="4" fill="#fef08a" />
    <rect x="834" y="58" width="4" height="4" fill="#fde047" />
    <rect x="834" y="74" width="4" height="4" fill="#fde047" />''')
        if not is_stormy:
            parts.append('''    <!-- Twinkling Night Stars -->
    <rect x="148" y="60" width="4" height="4" fill="#fef08a" class="star1" />
    <rect x="276" y="74" width="4" height="4" fill="#58a6ff" class="star2" />
    <rect x="410" y="56" width="4" height="4" fill="#fef08a" class="star2" />
    <rect x="640" y="64" width="4" height="4" fill="#39d353" class="star1" />
    <rect x="742" y="56" width="4" height="4" fill="#fb7185" class="star1" />''')
    else:
        sun_core = "#fef08a" if tod == "day" else "#fdba74"
        sun_rim = "#facc15" if tod == "day" else "#fb923c"
        parts.append(f'''    <!-- Pixel Sun + Animated Rays -->
    <g class="sunPulse">
      <rect x="814" y="58" width="20" height="20" fill="{sun_rim}" />
      <rect x="818" y="54" width="12" height="28" fill="{sun_rim}" />
      <rect x="810" y="62" width="28" height="12" fill="{sun_rim}" />
      <rect x="818" y="62" width="12" height="12" fill="{sun_core}" />
      <rect x="822" y="48" width="4" height="4" fill="{sun_core}" />
      <rect x="822" y="86" width="4" height="4" fill="{sun_core}" />
      <rect x="802" y="66" width="4" height="4" fill="{sun_core}" />
      <rect x="842" y="66" width="4" height="4" fill="{sun_core}" />
    </g>''')

    # Clouds
    if is_stormy:
        cpal = {"C": "#1e293b", "c": "#334155"}
    elif tod == "day":
        cpal = {"C": "#94a3b8", "c": "#e2e8f0"}
    elif tod in ("dawn", "sunset"):
        cpal = {"C": "#6b4c6e", "c": "#d99b8c"}
    else:
        cpal = {"C": "#1e293b", "c": "#334155"}

    cloud_specs = [(40, 56, 5, "cloudA"), (470, 62, 4, "cloudB")]
    if condition in ("cloudy", "rain", "storm", "typhoon"):
        cloud_specs.extend([(230, 52, 5, "cloudB"), (640, 54, 5, "cloudA"), (360, 70, 4, "cloudA")])
    for cx, cy, cpx, ccls in cloud_specs:
        parts.append(f'    <g class="{ccls}">\n{grid_to_rects(CLOUD_GRID, cpal, cx, cy, cpx)}\n    </g>')

    # Rain streaks
    if is_stormy:
        rain_xs = [44, 96, 152, 206, 264, 326, 386, 446, 506, 566, 626, 686, 746, 806, 848]
        if condition == "rain":
            rain_xs = rain_xs[::2] + [132, 338, 558, 776]
        rain_lines = []
        for i, rx in enumerate(rain_xs):
            rcls = f"rain{(i % 3) + 1}"
            ry = 58 + (i % 3) * 14
            rain_lines.append(f'      <rect x="{rx}" y="{ry}" width="3" height="14" fill="#38bdf8" class="{rcls}" />')
            rain_lines.append(f'      <rect x="{rx - 4}" y="{ry + 14}" width="3" height="10" fill="#7dd3fc" class="{rcls}" />')
        parts.append("    <!-- Pixel Rain Streaks -->\n" + "\n".join(rain_lines))

    # Lightning bolt(s)
    if condition in ("storm", "typhoon"):
        parts.append('''    <!-- Pixel Lightning Bolt -->
    <g class="lightning">
      <rect x="444" y="66" width="12" height="8" fill="#fef08a" />
      <rect x="436" y="74" width="12" height="8" fill="#ffffff" />
      <rect x="428" y="82" width="16" height="8" fill="#fef08a" />
      <rect x="440" y="90" width="16" height="8" fill="#ffffff" />
      <rect x="436" y="98" width="12" height="8" fill="#facc15" />
      <rect x="428" y="106" width="12" height="8" fill="#fef08a" />
      <rect x="424" y="114" width="8" height="8" fill="#facc15" />
    </g>''')
    if condition == "typhoon":
        parts.append('''    <!-- Secondary Typhoon Lightning -->
    <g class="lightning2">
      <rect x="692" y="62" width="10" height="8" fill="#fef08a" />
      <rect x="684" y="70" width="10" height="8" fill="#ffffff" />
      <rect x="690" y="78" width="12" height="8" fill="#facc15" />
      <rect x="682" y="86" width="10" height="8" fill="#ffffff" />
    </g>''')

    # Wind gusts
    if condition in ("windy", "typhoon"):
        parts.append('''    <!-- Pixel Wind Gusts & Drifting Leaves -->
    <g class="wind1">
      <rect x="60" y="88" width="44" height="3" fill="#7dd3fc" fill-opacity="0.75" />
      <rect x="104" y="85" width="10" height="3" fill="#7dd3fc" fill-opacity="0.75" />
      <rect x="180" y="120" width="6" height="4" fill="#39d353" />
      <rect x="184" y="118" width="4" height="4" fill="#84cc16" />
    </g>
    <g class="wind2">
      <rect x="340" y="100" width="56" height="3" fill="#2dd4bf" fill-opacity="0.7" />
      <rect x="520" y="136" width="6" height="4" fill="#39d353" />
      <rect x="524" y="134" width="4" height="4" fill="#facc15" />
    </g>''')

    return "\n".join(parts)


def render_garden_svg(state: dict) -> str:
    w = state["weather"]
    g = state.get("garden", {})
    cond = w["condition"]
    tod = w["time_of_day"]
    temp_c = w["temp_c"]
    season = w.get("season", "regular")
    updated_pht = w.get("updated_pht", "LIVE")

    last_gardener = g.get("last_gardener", "pinakro")
    last_plant = g.get("last_watered_plant", "col_lab4")
    total_waters = g.get("total_waters", sum(p["waters"] for p in state["plants"].values()))

    s0, s1, s2 = SKY_THEMES.get(tod, SKY_THEMES["night"])
    if cond in ("storm", "typhoon"):
        s0, s1, s2 = ("#05080f", "#0d1526", "#161d29")
    elif cond == "rain" and tod == "day":
        s0, s1, s2 = ("#162638", "#243b53", "#234048")

    w_label, w_color = WEATHER_LABELS.get(cond, ("CLEAR", "#facc15"))
    sway_mult = 0.4 if cond == "typhoon" else (0.55 if cond == "windy" else (0.75 if cond == "storm" else 1.0))

    plot_centers = [96, 268, 440, 612, 784]
    card_w = 158
    px = 5
    sprite_w = 16 * px
    top_y = 122
    pot_y = top_y + 12 * px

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
            # Golden Harvest floating star crown & golden aura sparkles!
            star_svg = grid_to_rects(STAR_GRID, STAR_PALETTE, ox=cx - 10, oy=top_y - 24, px=3)
            crown_svg = f'''    <g class="harvestCrown">
{star_svg}
      <rect x="{cx - 32}" y="{top_y + 8}" width="4" height="4" fill="#fef08a" class="star1" />
      <rect x="{cx + 28}" y="{top_y + 14}" width="4" height="4" fill="#facc15" class="star2" />
    </g>'''

        plant_blocks.append(f'''    <!-- PLANT {idx+1}: {pid} (Stage {stage}: {stage_label}) -->
    <rect x="{cx - 30}" y="210" width="60" height="6" fill="#05070b" fill-opacity="0.65" />
    <g class="drop{idx+1}" fill="#38bdf8">
      <rect x="{cx - 6}" y="76" width="4" height="8" />
      <rect x="{cx + 8}" y="84" width="4" height="6" />
    </g>
{crown_svg}
    <g class="{spec['pcls']}">
{top_svg}
    </g>
{pot_svg}''')

        border_col = "#facc15" if stage == 4 else spec["color"]
        card_rects.append(f'''    <rect x="{card_x}" y="230" width="{card_w}" height="64" fill="#0d1117" stroke="{border_col}" stroke-width="2" />
    <rect x="{card_x + 12}" y="276" width="134" height="6" fill="#1f2937" />
    <rect x="{card_x + 12}" y="276" width="{bar_w}" height="6" fill="{border_col}" />''')

        sub_color = "#facc15" if stage == 4 else "#8b949e"
        card_labels.append(f'''  <text x="{cx}" y="250" text-anchor="middle" class="mono" font-size="12" font-weight="800" fill="{spec['color']}">{pid}</text>
  <text x="{cx}" y="267" text-anchor="middle" class="mono" font-size="10.5" fill="{sub_color}">{stage_label} · {waters}/{max_w}</text>''')

    # Both mascots on the greenhouse floor!
    cat_svg = grid_to_rects(CAT_GRID, CAT_PALETTE, ox=164, oy=186, px=3)
    buddy_svg = grid_to_rects(BUDDY_GRID, BUDDY_PALETTE, ox=514, oy=183, px=3)

    sky_elements = build_sky_elements(cond, tod)
    seasonal_decor = build_seasonal_decor(season)

    fireflies = ""
    if tod in ("night", "sunset") and cond not in ("storm", "typhoon"):
        fireflies = '''    <!-- Fireflies -->
    <rect x="178" y="138" width="5" height="5" fill="#facc15" class="fly1" />
    <rect x="354" y="124" width="5" height="5" fill="#39d353" class="fly2" />
    <rect x="526" y="142" width="5" height="5" fill="#38bdf8" class="fly3" />
    <rect x="698" y="128" width="5" height="5" fill="#fb7185" class="fly4" />'''

    flash_overlay = (
        '  <rect x="4" y="38" width="872" height="174" fill="#ffffff" class="skyFlash" pointer-events="none" />'
        if cond in ("storm", "typhoon")
        else ""
    )

    hud_text = f"[NAGA {temp_c}°C · {w_label} · {tod.upper()}]"
    season_tag = "PASKO LIGHTS" if season == "holiday" else ("PEÑAFRANCIA" if season == "penafrancia" else "TROPICAL")
    hud_class = "mono typhoonBlink" if cond == "typhoon" else "mono"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 340" width="880" height="340" role="img" aria-label="pinakro's Live Weather Pixel Project Garden — Naga City {temp_c}C {w_label}">
  <defs>
    <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{s0}" />
      <stop offset="65%" stop-color="{s1}" />
      <stop offset="100%" stop-color="{s2}" />
    </linearGradient>
    <pattern id="soilDots" width="16" height="16" patternUnits="userSpaceOnUse">
      <rect width="16" height="16" fill="#18221e" />
      <rect x="2" y="4" width="4" height="4" fill="#1f2e28" />
      <rect x="10" y="10" width="4" height="4" fill="#111916" />
    </pattern>
    <pattern id="glassGrid" width="44" height="44" patternUnits="userSpaceOnUse">
      <path d="M 44 0 L 0 0 0 44" fill="none" stroke="#39d353" stroke-opacity="0.06" stroke-width="1" />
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
      @keyframes cloudDrift {{ 0% {{ transform: translateX(-30px); }} 50% {{ transform: translateX(45px); }} 100% {{ transform: translateX(-30px); }} }}
      @keyframes fireflyA {{ 0%, 100% {{ transform: translate(0px, 0px); opacity: 0.95; }} 50% {{ transform: translate(18px, -14px); opacity: 0.25; }} }}
      @keyframes fireflyB {{ 0%, 100% {{ transform: translate(0px, 0px); opacity: 0.3; }} 50% {{ transform: translate(-16px, -10px); opacity: 1; }} }}
      @keyframes dropFall {{ 0% {{ transform: translateY(0px); opacity: 0; }} 15% {{ opacity: 0.95; }} 80% {{ opacity: 0.9; }} 100% {{ transform: translateY(44px); opacity: 0; }} }}
      @keyframes rainFall {{ 0% {{ transform: translate(14px, -20px); opacity: 0; }} 15% {{ opacity: 0.85; }} 85% {{ opacity: 0.8; }} 100% {{ transform: translate(-18px, 130px); opacity: 0; }} }}
      @keyframes lightningFlash {{ 0%, 84%, 100% {{ opacity: 0; }} 86%, 89% {{ opacity: 1; }} 90% {{ opacity: 0.15; }} 92%, 94% {{ opacity: 0.95; }} }}
      @keyframes skyFlashAnim {{ 0%, 84%, 100% {{ opacity: 0; }} 86%, 89% {{ opacity: 0.2; }} 92%, 94% {{ opacity: 0.12; }} }}
      @keyframes windSweep {{ 0% {{ transform: translateX(-80px); opacity: 0; }} 20% {{ opacity: 0.9; }} 80% {{ opacity: 0.8; }} 100% {{ transform: translateX(260px); opacity: 0; }} }}
      @keyframes sunGlow {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.82; }} }}
      @keyframes starBlink {{ 0%, 100% {{ opacity: 0.9; }} 50% {{ opacity: 0.2; }} }}
      @keyframes crownBob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-4px); }} }}
      @keyframes catProwl {{ 0%, 100% {{ transform: translate(0px, 0px); }} 25% {{ transform: translate(12px, -2px); }} 50% {{ transform: translate(24px, 0px); }} 75% {{ transform: translate(12px, -2px); }} }}
      @keyframes buddyWaddle {{ 0%, 100% {{ transform: translate(0px, 0px); }} 20% {{ transform: translate(34px, -3px); }} 40% {{ transform: translate(68px, 0px); }} 50% {{ transform: translate(170px, -2px); }} 75% {{ transform: translate(110px, -3px); }} 90% {{ transform: translate(28px, 0px); }} }}
      @keyframes bulbFlashA {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.35; }} }}
      @keyframes bulbFlashB {{ 0%, 49% {{ opacity: 0.35; }} 50%, 100% {{ opacity: 1; }} }}
      @keyframes alertPulse {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.45; }} }}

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
      .star1 {{ animation: starBlink 2.2s steps(2, end) infinite; }}
      .star2 {{ animation: starBlink 3.1s steps(2, end) infinite 1s; }}
      .harvestCrown {{ animation: crownBob 2.0s steps(2, end) infinite; }}
      .catMascot {{ animation: catProwl 6.4s steps(6, end) infinite; }}
      .bananaBuddy {{ animation: buddyWaddle 10.5s steps(12, end) infinite; }}
      .bulbA {{ animation: bulbFlashA 1.6s steps(1, end) infinite; }}
      .bulbB {{ animation: bulbFlashB 1.6s steps(1, end) infinite; }}
      .typhoonBlink {{ animation: alertPulse 1.0s steps(1, end) infinite; }}
    </style>
  </defs>

  <rect x="4" y="4" width="872" height="332" fill="url(#skyGrad)" />
  <rect x="4" y="38" width="872" height="174" fill="url(#glassGrid)" />

  <g shape-rendering="crispEdges">
    <rect x="8" y="0" width="864" height="4" fill="#2ea043" />
    <rect x="8" y="336" width="864" height="4" fill="#2ea043" />
    <rect x="0" y="8" width="4" height="324" fill="#2ea043" />
    <rect x="876" y="8" width="4" height="324" fill="#2ea043" />
    <rect x="4" y="4" width="4" height="4" fill="#39d353" />
    <rect x="872" y="4" width="4" height="4" fill="#39d353" />
    <rect x="4" y="332" width="4" height="4" fill="#39d353" />
    <rect x="872" y="332" width="4" height="4" fill="#39d353" />

    <rect x="4" y="4" width="872" height="32" fill="#131c24" />
    <rect x="4" y="36" width="872" height="2" fill="#2ea043" />
    <rect x="18" y="14" width="12" height="12" fill="#f85149" />
    <rect x="38" y="14" width="12" height="12" fill="#facc15" />
    <rect x="58" y="14" width="12" height="12" fill="#39d353" />

{sky_elements}
{seasonal_decor}

    <!-- Greenhouse Bench -->
    <rect x="4" y="210" width="872" height="6" fill="#39d353" fill-opacity="0.35" />
    <rect x="4" y="216" width="872" height="90" fill="url(#soilDots)" />
    <rect x="4" y="216" width="872" height="4" fill="#238636" />

    <!-- Bottom Gardener Telemetry Strip -->
    <rect x="4" y="306" width="872" height="30" fill="#0b1017" />
    <rect x="4" y="306" width="872" height="2" fill="#21262d" />

{chr(10).join(plant_blocks)}

    <!-- Mascot 1: Ginger Pixel Cat patrolling between framesight & meridian -->
    <g class="catMascot">
{cat_svg}
    </g>

    <!-- Mascot 2: Walking Pixel Saba Banana Buddy -->
    <g class="bananaBuddy">
{buddy_svg}
    </g>

{fireflies}

{chr(10).join(card_rects)}
  </g>

{flash_overlay}

  <text x="86" y="25" class="mono" font-size="12.5" font-weight="700" fill="#8b949e">pinakro@adnu:~/garden — ./greenhouse.sh ({updated_pht})</text>
  <text x="858" y="25" text-anchor="end" class="{hud_class}" font-size="12" font-weight="700" fill="{w_color}">{hud_text}</text>

{chr(10).join(card_labels)}

  <!-- Bottom HUD Strip Text -->
  <text x="20" y="325" class="mono" font-size="11.5" fill="#8b949e"><tspan fill="#39d353">&gt; LAST GARDENER:</tspan> <tspan fill="#e6edf3" font-weight="700">@{last_gardener}</tspan> ({last_plant})</text>
  <text x="480" y="325" text-anchor="middle" class="mono" font-size="11.5" fill="#38bdf8">💧 TOTAL WATERS: {total_waters}</text>
  <text x="860" y="325" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="#facc15">[SEASON: {season_tag}]</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Update and render pinakro's pixel project garden SVG.")
    parser.add_argument("--fetch-weather", action="store_true", help="Fetch live Naga City weather via Open-Meteo")
    parser.add_argument("--weather", choices=["clear", "cloudy", "rain", "storm", "typhoon", "rainbow", "windy"])
    parser.add_argument("--time", dest="time_of_day", choices=["dawn", "day", "sunset", "night"])
    parser.add_argument("--season", choices=["regular", "holiday", "penafrancia"])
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
    if args.season:
        state["weather"]["season"] = args.season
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
        f"Rendered garden.svg -> {state['weather']['temp_c']}C "
        f"{state['weather']['condition']} ({state['weather']['time_of_day']}, season={state['weather'].get('season')})"
    )


if __name__ == "__main__":
    main()
