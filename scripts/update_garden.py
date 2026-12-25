#!/usr/bin/env python3
"""
Updates garden_state.json (from live Open-Meteo Naga City weather and/or visitor
watering actions) and renders the animated pixel-art assets/garden.svg.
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


def wmo_to_condition(code: int, wind_kmh: float) -> str:
    if code in (95, 96, 99):
        return "storm"
    if code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
        return "rain"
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
    req = urllib.request.Request(url, headers={"User-Agent": "pinakro-garden-bot/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    cur = data.get("current", {})
    temp_c = round(float(cur.get("temperature_2m", 28)))
    humidity = round(float(cur.get("relative_humidity_2m", 75)))
    wind_kmh = round(float(cur.get("wind_speed_10m", 10)))
    wmo = int(cur.get("weather_code", 0))

    now_pht = datetime.datetime.now(ZoneInfo("Asia/Manila"))
    condition = wmo_to_condition(wmo, wind_kmh)
    tod = hour_to_time_of_day(now_pht.hour)

    state["weather"] = {
        "condition": condition,
        "time_of_day": tod,
        "temp_c": temp_c,
        "wind_kmh": wind_kmh,
        "humidity": humidity,
        "updated_pht": now_pht.strftime("%H:%M PHT"),
    }

    # Natural rain bonus: gentle hydration for all plants if it's raining in Naga City!
    if condition in ("rain", "storm"):
        for p in state["plants"].values():
            if p["waters"] < p["max_waters"]:
                p["waters"] = min(p["max_waters"], p["waters"] + 1)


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

PLANT_SPECS = [
    {
        "id": "framesight",
        "subtitle": "Aperture Bloom",
        "color": "#facc15",
        "pcls": "plant1",
        "palette": {
            **POT_PALETTE,
            "g": "#2ea043", "G": "#39d353", "d": "#1b5e20",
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
            "G": "#39d353", "g": "#238636", "d": "#14532d", "Y": "#facc15", "R": "#f85149",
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
            "T": "#6b4423", "t": "#8c5a32", "V": "#a855f7", "v": "#d8b4fe",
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
            "C": "#38bdf8", "c": "#bae6fd", "M": "#2dd4bf", "m": "#14b8a6",
            "G": "#39d353", "g": "#238636",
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
            "R": "#e11d48", "r": "#be123c", "H": "#fb7185", "W": "#ffe4e6",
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
    "windy": ("BREEZY", "#2dd4bf"),
}


def build_sky_elements(condition: str, tod: str) -> str:
    parts = []
    is_stormy = condition in ("rain", "storm")
    is_night = tod == "night"

    # Celestial body (Sun vs Crescent Moon)
    if is_night:
        parts.append('''    <!-- Pixel Crescent Moon -->
    <rect x="822" y="50" width="16" height="4" fill="#fef08a" />
    <rect x="818" y="54" width="12" height="4" fill="#fef08a" />
    <rect x="814" y="58" width="12" height="12" fill="#fef08a" />
    <rect x="818" y="70" width="12" height="4" fill="#fef08a" />
    <rect x="822" y="74" width="16" height="4" fill="#fef08a" />
    <rect x="834" y="54" width="4" height="4" fill="#fde047" />
    <rect x="834" y="70" width="4" height="4" fill="#fde047" />''')
        if not is_stormy:
            parts.append('''    <!-- Twinkling Night Stars -->
    <rect x="148" y="56" width="4" height="4" fill="#fef08a" class="star1" />
    <rect x="276" y="70" width="4" height="4" fill="#58a6ff" class="star2" />
    <rect x="410" y="52" width="4" height="4" fill="#fef08a" class="star2" />
    <rect x="640" y="60" width="4" height="4" fill="#39d353" class="star1" />
    <rect x="742" y="52" width="4" height="4" fill="#fb7185" class="star1" />''')
    else:
        sun_core = "#fef08a" if tod == "day" else "#fdba74"
        sun_rim = "#facc15" if tod == "day" else "#fb923c"
        parts.append(f'''    <!-- Pixel Sun + Animated Rays -->
    <g class="sunPulse">
      <rect x="814" y="54" width="20" height="20" fill="{sun_rim}" />
      <rect x="818" y="50" width="12" height="28" fill="{sun_rim}" />
      <rect x="810" y="58" width="28" height="12" fill="{sun_rim}" />
      <rect x="818" y="58" width="12" height="12" fill="{sun_core}" />
      <rect x="822" y="42" width="4" height="4" fill="{sun_core}" />
      <rect x="822" y="82" width="4" height="4" fill="{sun_core}" />
      <rect x="802" y="62" width="4" height="4" fill="{sun_core}" />
      <rect x="842" y="62" width="4" height="4" fill="{sun_core}" />
    </g>''')

    # Clouds (density & shade depend on weather)
    if is_stormy:
        cpal = {"C": "#1e293b", "c": "#334155"}
    elif tod == "day":
        cpal = {"C": "#94a3b8", "c": "#e2e8f0"}
    elif tod in ("dawn", "sunset"):
        cpal = {"C": "#6b4c6e", "c": "#d99b8c"}
    else:
        cpal = {"C": "#1e293b", "c": "#334155"}

    cloud_specs = [(40, 52, 5, "cloudA"), (470, 58, 4, "cloudB")]
    if condition in ("cloudy", "rain", "storm"):
        cloud_specs.extend([
            (230, 48, 5, "cloudB"),
            (640, 50, 5, "cloudA"),
            (360, 66, 4, "cloudA"),
        ])
    for cx, cy, cpx, ccls in cloud_specs:
        parts.append(f'    <g class="{ccls}">\n{grid_to_rects(CLOUD_GRID, cpal, cx, cy, cpx)}\n    </g>')

    # Rain streaks (rain & storm)
    if condition in ("rain", "storm"):
        rain_xs = [64, 132, 198, 264, 338, 412, 486, 558, 632, 706, 776, 836]
        rain_lines = []
        for i, rx in enumerate(rain_xs):
            rcls = f"rain{(i % 3) + 1}"
            ry = 58 + (i % 3) * 14
            rain_lines.append(f'      <rect x="{rx}" y="{ry}" width="3" height="14" fill="#38bdf8" class="{rcls}" />')
            rain_lines.append(f'      <rect x="{rx - 4}" y="{ry + 14}" width="3" height="10" fill="#7dd3fc" class="{rcls}" />')
        parts.append("    <!-- Pixel Rain Streaks -->\n" + "\n".join(rain_lines))

    # Lightning bolt (storm only)
    if condition == "storm":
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

    # Wind streaks & drifting leaves (windy only)
    if condition == "windy":
        parts.append('''    <!-- Pixel Wind Gusts & Drifting Leaves -->
    <g class="wind1">
      <rect x="60" y="84" width="44" height="3" fill="#7dd3fc" fill-opacity="0.7" />
      <rect x="104" y="81" width="10" height="3" fill="#7dd3fc" fill-opacity="0.7" />
      <rect x="180" y="116" width="6" height="4" fill="#39d353" />
      <rect x="184" y="114" width="4" height="4" fill="#84cc16" />
    </g>
    <g class="wind2">
      <rect x="340" y="96" width="56" height="3" fill="#2dd4bf" fill-opacity="0.65" />
      <rect x="520" y="132" width="6" height="4" fill="#39d353" />
      <rect x="524" y="130" width="4" height="4" fill="#facc15" />
    </g>''')

    return "\n".join(parts)


def render_garden_svg(state: dict) -> str:
    w = state["weather"]
    cond = w["condition"]
    tod = w["time_of_day"]
    temp_c = w["temp_c"]
    updated_pht = w.get("updated_pht", "LIVE")

    # Sky colors (darken slightly on storm/rain)
    s0, s1, s2 = SKY_THEMES.get(tod, SKY_THEMES["night"])
    if cond == "storm":
        s0, s1, s2 = ("#060911", "#0f172a", "#16202a")
    elif cond == "rain" and tod == "day":
        s0, s1, s2 = ("#162638", "#243b53", "#234048")

    w_label, w_color = WEATHER_LABELS.get(cond, ("CLEAR", "#facc15"))
    sway_mult = 0.55 if cond == "windy" else (0.75 if cond == "storm" else 1.0)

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
        bar_w = round(134 * min(1.0, waters / max_w))

        cx = plot_centers[idx]
        ox = cx - sprite_w // 2
        card_x = cx - card_w // 2
        top_svg = grid_to_rects(spec["top"], spec["palette"], ox=ox, oy=top_y, px=px)
        pot_svg = grid_to_rects(POT_GRID, POT_PALETTE, ox=ox, oy=pot_y, px=px)

        plant_blocks.append(f'''    <!-- PLANT {idx+1}: {pid} -->
    <rect x="{cx - 30}" y="210" width="60" height="6" fill="#05070b" fill-opacity="0.65" />
    <g class="drop{idx+1}" fill="#38bdf8">
      <rect x="{cx - 6}" y="76" width="4" height="8" />
      <rect x="{cx + 8}" y="84" width="4" height="6" />
    </g>
    <g class="{spec['pcls']}">
{top_svg}
    </g>
{pot_svg}''')

        card_rects.append(f'''    <rect x="{card_x}" y="230" width="{card_w}" height="64" fill="#0d1117" stroke="{spec['color']}" stroke-width="2" />
    <rect x="{card_x + 12}" y="276" width="134" height="6" fill="#1f2937" />
    <rect x="{card_x + 12}" y="276" width="{bar_w}" height="6" fill="{spec['color']}" />''')

        card_labels.append(f'''  <text x="{cx}" y="250" text-anchor="middle" class="mono" font-size="12" font-weight="800" fill="{spec['color']}">{pid}</text>
  <text x="{cx}" y="267" text-anchor="middle" class="mono" font-size="10.5" fill="#8b949e">{spec['subtitle']}</text>''')

    sky_elements = build_sky_elements(cond, tod)
    fireflies = ""
    if tod in ("night", "sunset") and cond != "storm":
        fireflies = '''    <!-- Fireflies -->
    <rect x="178" y="138" width="5" height="5" fill="#facc15" class="fly1" />
    <rect x="354" y="124" width="5" height="5" fill="#39d353" class="fly2" />
    <rect x="526" y="142" width="5" height="5" fill="#38bdf8" class="fly3" />
    <rect x="698" y="128" width="5" height="5" fill="#fb7185" class="fly4" />'''

    flash_overlay = (
        '  <rect x="4" y="38" width="872" height="174" fill="#ffffff" class="skyFlash" pointer-events="none" />'
        if cond == "storm"
        else ""
    )

    hud_text = f"[NAGA {temp_c}°C · {w_label} · {tod.upper()}]"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 312" width="880" height="312" role="img" aria-label="pinakro's Live Weather Pixel Project Garden — Naga City {temp_c}C {w_label}">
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
      @keyframes skyFlashAnim {{ 0%, 84%, 100% {{ opacity: 0; }} 86%, 89% {{ opacity: 0.18; }} 92%, 94% {{ opacity: 0.12; }} }}
      @keyframes windSweep {{ 0% {{ transform: translateX(-80px); opacity: 0; }} 20% {{ opacity: 0.9; }} 80% {{ opacity: 0.8; }} 100% {{ transform: translateX(260px); opacity: 0; }} }}
      @keyframes sunGlow {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.82; }} }}
      @keyframes starBlink {{ 0%, 100% {{ opacity: 0.9; }} 50% {{ opacity: 0.2; }} }}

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
      .rain1 {{ animation: rainFall 0.95s linear infinite; }}
      .rain2 {{ animation: rainFall 1.15s linear infinite 0.35s; }}
      .rain3 {{ animation: rainFall 0.85s linear infinite 0.65s; }}
      .lightning {{ animation: lightningFlash 4.6s steps(2, end) infinite; }}
      .skyFlash {{ animation: skyFlashAnim 4.6s steps(2, end) infinite; }}
      .wind1 {{ animation: windSweep 2.6s linear infinite; }}
      .wind2 {{ animation: windSweep 3.2s linear infinite 1.1s; }}
      .sunPulse {{ animation: sunGlow 3s steps(2, end) infinite; }}
      .star1 {{ animation: starBlink 2.2s steps(2, end) infinite; }}
      .star2 {{ animation: starBlink 3.1s steps(2, end) infinite 1s; }}
    </style>
  </defs>

  <rect x="4" y="4" width="872" height="304" fill="url(#skyGrad)" />
  <rect x="4" y="38" width="872" height="174" fill="url(#glassGrid)" />

  <g shape-rendering="crispEdges">
    <rect x="8" y="0" width="864" height="4" fill="#2ea043" />
    <rect x="8" y="308" width="864" height="4" fill="#2ea043" />
    <rect x="0" y="8" width="4" height="296" fill="#2ea043" />
    <rect x="876" y="8" width="4" height="296" fill="#2ea043" />
    <rect x="4" y="4" width="4" height="4" fill="#39d353" />
    <rect x="872" y="4" width="4" height="4" fill="#39d353" />
    <rect x="4" y="304" width="4" height="4" fill="#39d353" />
    <rect x="872" y="304" width="4" height="4" fill="#39d353" />

    <rect x="4" y="4" width="872" height="32" fill="#131c24" />
    <rect x="4" y="36" width="872" height="2" fill="#2ea043" />
    <rect x="18" y="14" width="12" height="12" fill="#f85149" />
    <rect x="38" y="14" width="12" height="12" fill="#facc15" />
    <rect x="58" y="14" width="12" height="12" fill="#39d353" />

{sky_elements}

    <!-- Greenhouse Bench -->
    <rect x="4" y="210" width="872" height="6" fill="#39d353" fill-opacity="0.35" />
    <rect x="4" y="216" width="872" height="92" fill="url(#soilDots)" />
    <rect x="4" y="216" width="872" height="4" fill="#238636" />

{chr(10).join(plant_blocks)}

{fireflies}

{chr(10).join(card_rects)}
  </g>

{flash_overlay}

  <text x="86" y="25" class="mono" font-size="12.5" font-weight="700" fill="#8b949e">pinakro@adnu:~/garden — ./greenhouse.sh ({updated_pht})</text>
  <text x="858" y="25" text-anchor="end" class="mono" font-size="12" font-weight="700" fill="{w_color}">{hud_text}</text>

{chr(10).join(card_labels)}
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Update and render pinakro's pixel project garden SVG.")
    parser.add_argument("--fetch-weather", action="store_true", help="Fetch live Naga City weather via Open-Meteo")
    parser.add_argument("--weather", choices=["clear", "cloudy", "rain", "storm", "windy"], help="Override weather condition")
    parser.add_argument("--time", dest="time_of_day", choices=["dawn", "day", "sunset", "night"], help="Override time of day")
    parser.add_argument("--temp", type=int, help="Override temperature in C")
    parser.add_argument("--water", help="Plant ID to water (framesight, meridian, vantageBase, acousticmanifold, col_lab4)")
    args = parser.parse_args()

    with open(STATE_PATH, "r", encoding="utf-8") as f:
        state = json.load(f)

    if args.fetch_weather:
        fetch_naga_weather(state)
    if args.weather:
        state["weather"]["condition"] = args.weather
    if args.time_of_day:
        state["weather"]["time_of_day"] = args.time_of_day
    if args.temp is not None:
        state["weather"]["temp_c"] = args.temp
    if args.water and args.water in state["plants"]:
        p = state["plants"][args.water]
        p["waters"] = min(p["max_waters"], p["waters"] + 1)

    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
        f.write("\n")

    os.makedirs(os.path.dirname(GARDEN_SVG_PATH), exist_ok=True)
    svg = render_garden_svg(state)
    with open(GARDEN_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(svg)

    print(
        f"Rendered garden.svg -> {state['weather']['temp_c']}C "
        f"{state['weather']['condition']} ({state['weather']['time_of_day']})"
    )


if __name__ == "__main__":
    main()
