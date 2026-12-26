#!/usr/bin/env python3
"""
Generates a self-hosted, animated 16-bit pixel-art "Imperial Chinese Sky Dragon"
(Celestial Lóng 龙) GitHub contribution graph SVG (assets/dragon.svg) featuring:
  - Ornate Chinese lacquer-red & imperial-gold border with pixel key-fret (回纹)
    meander corner ornaments and twin swaying red festival lanterns
  - Festive midnight-crimson sky bursting with animated multi-color pixel fireworks
  - Misty Chinese mountain peaks with tiered golden-lit pagoda silhouettes and
    auspicious gold-rimmed scrolling clouds
  - Articulated 11-segment Chinese Imperial Dragon (stag antlers, long flowing
    whiskers, golden mane, clawed serpentine torso, fiery fan tail) chasing a
    Flaming Pearl of Wisdom while devouring your real GitHub contribution squares!

Uses Python standard library only — fetches real contribution data via GitHub
GraphQL API (with GITHUB_TOKEN / GH_TOKEN or `gh api` fallback).
"""
import argparse
import json
import math
import os
import subprocess
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, get_theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAGON_SVG_PATH = os.path.join(ROOT, "assets", "dragon.svg")
USERNAME = "BrianMatthewRivero"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
          }
        }
      }
    }
  }
}
"""

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}

# Imperial Jade & Gold Pearl Contribution Levels
ORB_COLORS = {
    1: ("#059669", "#6ee7b7"),  # deep imperial jade
    2: ("#10b981", "#a7f3d0"),  # radiant jade
    3: ("#f59e0b", "#fef08a"),  # festival amber gold
    4: ("#facc15", "#fefce8"),  # blazing imperial pearl
}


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


def fetch_contributions() -> tuple[int, list[list[int]]]:
    """Returns (total_contributions, grid[col][row]) with 53 cols x 7 rows."""
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    data = None

    if token:
        try:
            body = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}}).encode("utf-8")
            req = urllib.request.Request(
                "https://api.github.com/graphql",
                data=body,
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json",
                    "User-Agent": "pinakro-dragon-bot/2.0",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except Exception:
            data = None

    if data is None:
        try:
            res = subprocess.run(
                ["gh", "api", "graphql", "-f", f"query={GRAPHQL_QUERY}", "-f", f"login={USERNAME}"],
                capture_output=True,
                text=True,
                timeout=15,
            )
            if res.returncode == 0:
                data = json.loads(res.stdout)
        except Exception:
            data = None

    if data and data.get("data") and data["data"].get("user"):
        cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
        total = int(cal.get("totalContributions", 0))
        weeks = cal.get("weeks", [])[-53:]
        grid = []
        for wk in weeks:
            col = [0] * 7
            for idx, day in enumerate(wk.get("contributionDays", [])[:7]):
                lvl = LEVEL_MAP.get(day.get("contributionLevel", "NONE"), 0)
                if lvl == 0 and int(day.get("contributionCount", 0)) > 0:
                    lvl = 1
                col[idx] = lvl
            grid.append(col)
        while len(grid) < 53:
            grid.insert(0, [0] * 7)
        return total, grid

    grid = [[0] * 7 for _ in range(53)]
    for c in range(36, 53):
        grid[c][(c * 3) % 7] = ((c % 4) + 1)
    return 113, grid


# =============================================================================
# 16-BIT PIXEL IMPERIAL CHINESE DRAGON (LÓNG 龙) SPRITES
# =============================================================================
DRAGON_PALETTE = {
    "K": "#09040a",  # deep lacquer outline
    "R": "#dc2626",  # imperial vermilion red scales
    "r": "#991b1b",  # deep lacquer crimson shadow
    "H": "#fb7185",  # bright red scale glint
    "Y": "#facc15",  # imperial gold antlers, mane, whiskers & belly
    "D": "#ca8a04",  # burnished gold shadow
    "W": "#fef9c3",  # radiant pearl / antler tip / eye glint
    "J": "#10b981",  # jade dorsal fin crest
    "O": "#f97316",  # fiery mane / pearl aura
    "F": "#ffffff",  # white-hot pearl core
}

# Flaming Pearl of Wisdom (火珠) pursued by the Imperial Dragon (9x9 at px=2 -> 18x18px)
PEARL_GRID = [
    "...OYO...",
    "..OYWYO..",
    ".OYWFWYO.",
    "OYWFFFWYO",
    "YWWFFFWWY",
    "OYWFFFWYO",
    ".OYWFWYO.",
    "..OYWYO..",
    "...OYO...",
]

# Majestic Chinese Imperial Dragon Head with Stag Antlers, Flowing Mane & Long Whiskers
# (22x15 at px=2 -> 44x30px)
LONG_HEAD_GRID = [
    "..KW..KW..............",
    "..KYK.KYK.............",
    ".KYYKKYYK.............",
    "..KKYKKYKK............",
    ".KOYOYYHHRKK..........",
    "KOOYRRRRRRRKKK........",
    ".KOYRRKWWRRRRRKK......",
    "KOOYRRKWWKRRRRRRK.....",
    ".KOYRRRRRRRRRRRRRK..Y.",
    "..KKrRRRRRRRRRYYKK.Y..",
    "...KOYrRKKKKKYY..YY...",
    "....KKrRKY..KrrKK.....",
    "......KKK....KKKK..Y..",
    "................YY....",
    "...............Y......",
]

# Imperial Serpentine Body with Flowing Gold Mane & Imperial Front/Rear Claws (11x11 at px=2 -> 22x22px)
LONG_CLAW_GRID = [
    "...KJK.....",
    "..KYYYK....",
    ".KHHRRHK...",
    "KRRRRRRRK..",
    "KrRYYYRrK..",
    ".KrYYYrK...",
    "..KKrRKK...",
    "...KRRK....",
    "..KYYKYK...",
    "..KY..KY...",
    "...........",
]

# Serpentine Imperial Scaled Body Segment with Jade & Gold Dorsal Crest (10x8 at px=2 -> 20x16px)
LONG_BODY_GRID = [
    "...KJK....",
    "..KYYYK...",
    ".KHHRRHHK.",
    "KRRRRRRRRK",
    "KrRYYYYRrK",
    ".KrDYYDrK.",
    "..KKKKKK..",
]

# Feathery Flaming Chinese Dragon Fan Tail (13x9 at px=2 -> 26x18px)
LONG_TAIL_GRID = [
    "..KOY........",
    ".KOOYKK......",
    "KFYOYYRKK....",
    "KFFOYRRRKK...",
    "KFYOYYYYRKK..",
    "KFOYrrrrKK...",
    ".KOOYKK......",
    "..KOY........",
]

# Auspicious Scrolling Chinese Cloud (祥云) (18x6 at px=3 -> 54x18px)
AUSPICIOUS_CLOUD_GRID = [
    ".....YYYYYY.......",
    "...YYccccccYY.....",
    ".YYcchhhhhhccYY...",
    "YccchhhhhhhhcccYY.",
    "YccccccccccccccccY",
    ".YYYYYYYYYYYYYYYY.",
]

# Glowing Red Chinese Festival Lantern (灯笼) (9x14 at px=2 -> 18x28px)
LANTERN_PALETTE = {
    "K": "#1a050a", "Y": "#facc15", "D": "#ca8a04",
    "R": "#dc2626", "r": "#991b1b", "H": "#f87171", "W": "#fef08a",
}
LANTERN_GRID = [
    "....Y....",
    "..KYYYK..",
    ".KRRRRRK.",
    "KRHRWRHRK",
    "KRHRWRHRK",
    "KRHRWRHRK",
    "KrRRRRRrK",
    ".KrrrrrK.",
    "..KYYYK..",
    "....Y....",
    "...RYR...",
    "...R.R...",
    "...r.r...",
]


def build_chinese_border() -> str:
    """Renders an ornate Chinese lacquer-red & imperial-gold border with classic
    pixel key-fret (huíwén 回纹) corner ornaments and repeating fret motifs."""
    lines = ['    <!-- Ornate Chinese Lacquer-Red & Imperial-Gold Meander Border -->']

    # Outer Gold Trim + Lacquer Red Band + Inner Gold Hairline
    lines.extend([
        '    <rect x="1" y="1" width="878" height="2" fill="#facc15" />',
        '    <rect x="1" y="253" width="878" height="2" fill="#facc15" />',
        '    <rect x="1" y="1" width="2" height="254" fill="#facc15" />',
        '    <rect x="877" y="1" width="2" height="254" fill="#facc15" />',

        '    <rect x="3" y="3" width="874" height="4" fill="#b91c1c" />',
        '    <rect x="3" y="249" width="874" height="4" fill="#b91c1c" />',
        '    <rect x="3" y="3" width="4" height="250" fill="#b91c1c" />',
        '    <rect x="873" y="3" width="4" height="250" fill="#b91c1c" />',

        '    <rect x="7" y="7" width="866" height="1" fill="#ca8a04" />',
        '    <rect x="7" y="248" width="866" height="1" fill="#ca8a04" />',
        '    <rect x="7" y="7" width="1" height="242" fill="#ca8a04" />',
        '    <rect x="872" y="7" width="1" height="242" fill="#ca8a04" />',
    ])

    # Repeating Gold Key-Fret (回纹) dashes along top, bottom, left, right lacquer red bands
    for x in range(28, 846, 20):
        lines.append(f'    <rect x="{x}" y="4" width="10" height="2" fill="#facc15" />')
        lines.append(f'    <rect x="{x + 12}" y="4" width="2" height="2" fill="#fef08a" />')
        lines.append(f'    <rect x="{x}" y="250" width="10" height="2" fill="#facc15" />')
        lines.append(f'    <rect x="{x + 12}" y="250" width="2" height="2" fill="#fef08a" />')
    for y in range(28, 224, 18):
        lines.append(f'    <rect x="4" y="{y}" width="2" height="8" fill="#facc15" />')
        lines.append(f'    <rect x="4" y="{y + 10}" width="2" height="2" fill="#fef08a" />')
        lines.append(f'    <rect x="874" y="{y}" width="2" height="8" fill="#facc15" />')
        lines.append(f'    <rect x="874" y="{y + 10}" width="2" height="2" fill="#fef08a" />')

    # Ornate Chinese Corner Meander Brackets (4 corners)
    def fret_corner(cx: int, cy: int, sx: int, sy: int):
        # sx, sy in (+1, -1) specify inward direction
        pts = [
            # Outer gold L-bracket
            (0, 0, 18, 2), (0, 0, 2, 18),
            # Inner stepped Chinese spiral hook
            (4, 4, 10, 2), (4, 4, 2, 10),
            (12, 4, 2, 6), (4, 12, 6, 2),
            (8, 8, 2, 2),
        ]
        out = []
        for dx, dy, w, h in pts:
            rx = cx + dx if sx > 0 else cx - dx - w
            ry = cy + dy if sy > 0 else cy - dy - h
            col = "#fef08a" if (dx == 8 and dy == 8) else "#facc15"
            out.append(f'    <rect x="{rx}" y="{ry}" width="{w}" height="{h}" fill="{col}" />')
        return out

    # Place golden fret brackets right inside the sky frame corners (y=41 & y=245)
    lines.extend(fret_corner(10, 41, +1, +1))
    lines.extend(fret_corner(870, 41, -1, +1))
    lines.extend(fret_corner(10, 246, +1, -1))
    lines.extend(fret_corner(870, 246, -1, -1))

    # Corner Jade & Gold Studs on Outer Frame
    for sx, sy in [(2, 2), (870, 2), (2, 246), (870, 246)]:
        lines.append(f'    <rect x="{sx}" y="{sy}" width="8" height="8" fill="#991b1b" />')
        lines.append(f'    <rect x="{sx + 1}" y="{sy + 1}" width="6" height="6" fill="#facc15" />')
        lines.append(f'    <rect x="{sx + 3}" y="{sy + 3}" width="2" height="2" fill="#dc2626" />')

    return "\n".join(lines)


def build_fireworks() -> str:
    """Renders 6 staggered animated pixel-art Chinese festival firework bursts across the sky."""
    lines = ['    <!-- Animated Pixel-Art Chinese Festival Fireworks -->']
    # (cx, cy, primary, bright, core, cls_name)
    bursts = [
        (124, 70, "#facc15", "#fef08a", "#ffffff", "fw1"),   # Imperial Gold
        (276, 62, "#f43f5e", "#fda4af", "#fef08a", "fw2"),   # Festival Crimson-Rose
        (426, 66, "#f59e0b", "#fde047", "#ffffff", "fw3"),   # Lantern Gold-Amber
        (566, 58, "#10b981", "#a7f3d0", "#fefce8", "fw4"),   # Imperial Jade
        (696, 68, "#fb7185", "#facc15", "#ffffff", "fw5"),   # Crimson & Gold Grand Burst
        (802, 62, "#facc15", "#f97316", "#ffffff", "fw6"),   # Right Horizon Golden Chrysanthemum
    ]
    ray_dirs = [
        (0, -1), (1, -1), (1, 0), (1, 1),
        (0, 1), (-1, 1), (-1, 0), (-1, -1),
    ]
    sub_dirs = [
        (0.45, -0.9), (0.9, -0.45), (0.9, 0.45), (0.45, 0.9),
        (-0.45, 0.9), (-0.9, 0.45), (-0.9, -0.45), (-0.45, -0.9),
    ]
    for cx, cy, col1, col2, core, cls in bursts:
        lines.append(f'    <g class="{cls}" style="transform-origin: {cx}px {cy}px;">')
        # Soft luminous burst flash halo
        lines.append(f'      <rect x="{cx - 12}" y="{cy - 12}" width="24" height="24" fill="{col1}" fill-opacity="0.14" />')
        # Glowing core starburst
        lines.append(f'      <rect x="{cx - 2}" y="{cy - 2}" width="4" height="4" fill="{core}" />')
        lines.append(f'      <rect x="{cx - 6}" y="{cy - 1}" width="12" height="2" fill="{col2}" />')
        lines.append(f'      <rect x="{cx - 1}" y="{cy - 6}" width="2" height="12" fill="{col2}" />')
        # Primary 8-ray chrysanthemum burst
        for dx, dy in ray_dirs:
            ix = cx + dx * 10 - 1
            iy = cy + dy * 10 - 1
            lines.append(f'      <rect x="{ix}" y="{iy}" width="3" height="3" fill="{col2}" />')
            ox = cx + dx * 20 - 1
            oy = cy + dy * 19 - 1
            lines.append(f'      <rect x="{ox}" y="{oy}" width="3" height="3" fill="{col1}" />')
            lines.append(f'      <rect x="{ox + dx * 4}" y="{oy + dy * 4 + 3}" width="2" height="2" fill="{col2}" fill-opacity="0.88" />')
        # Secondary interstitial golden glitter sparks
        for sx, sy in sub_dirs:
            mx = round(cx + sx * 15) - 1
            my = round(cy + sy * 15) - 1
            lines.append(f'      <rect x="{mx}" y="{my}" width="2" height="2" fill="{col2}" />')
        lines.append('    </g>')
    return "\n".join(lines)


def build_pagoda(px: int, py: int, tiers: int = 3) -> list[str]:
    """Draws a crisp pixel-art tiered Chinese pagoda silhouette with glowing golden lantern windows."""
    out = []
    # Spire finial
    out.append(f'    <rect x="{px - 1}" y="{py - tiers * 8 - 8}" width="2" height="8" fill="#facc15" />')
    for t in range(tiers):
        ty = py - (tiers - t) * 8
        roof_w = 14 + t * 6
        body_w = 8 + t * 4
        # Swept upturned eaves roof
        out.append(f'    <rect x="{px - roof_w // 2}" y="{ty}" width="{roof_w}" height="3" fill="#991b1b" />')
        out.append(f'    <rect x="{px - roof_w // 2 - 2}" y="{ty - 1}" width="3" height="2" fill="#facc15" />')
        out.append(f'    <rect x="{px + roof_w // 2 - 1}" y="{ty - 1}" width="3" height="2" fill="#facc15" />')
        # Pagoda chamber walls + warm glowing gold window
        out.append(f'    <rect x="{px - body_w // 2}" y="{ty + 3}" width="{body_w}" height="5" fill="#1b0d1e" />')
        out.append(f'    <rect x="{px - 1}" y="{ty + 4}" width="2" height="3" fill="#fef08a" />')
    return out


def build_chinese_mountains() -> str:
    """Renders misty Guilin/Huangshan-style Chinese mountain peaks with tiered pagodas."""
    lines = ['    <!-- Misty Chinese Karst Peaks & Tiered Pagoda Silhouettes -->']

    # Tall dramatic far karst peaks
    peaks = [
        (158, 96, 145),
        (444, 82, 180),
        (736, 92, 155),
    ]
    far_rock = "#261634"
    far_shadow = "#170d24"
    mist_cap = "#58355e"

    for cx, py, half_w in peaks:
        rows = (224 - py) // 4
        for i in range(rows):
            ry = py + i * 4
            # Steeper karst silhouette curve
            t = (i + 1) / max(rows, 1)
            w = max(10, int((t ** 0.85) * half_w * 2))
            jitter = ((i * 7 + cx) % 3 - 1) * 4 if i > 2 else 0
            lx = max(8, cx - w // 2 + jitter)
            rw = min(w, 872 - lx)
            lines.append(f'    <rect x="{lx}" y="{ry}" width="{rw}" height="4" fill="{far_rock}" />')
            sw = max(4, rw // 2 - 4)
            lines.append(f'    <rect x="{lx + rw - sw}" y="{ry}" width="{sw}" height="4" fill="{far_shadow}" />')
            if i < 3:
                lines.append(f'    <rect x="{lx}" y="{ry}" width="{max(6, rw - 4)}" height="2" fill="{mist_cap}" fill-opacity="0.55" />')

    # Mid dark-crimson/plum mountain ridge
    mid_peaks = [(68, 148, 130), (308, 140, 155), (596, 144, 160), (824, 150, 120)]
    for cx, py, half_w in mid_peaks:
        rows = (230 - py) // 4
        for i in range(rows):
            ry = py + i * 4
            w = max(12, int((i + 1) / max(rows, 1) * half_w * 2))
            lx = max(8, cx - w // 2)
            rw = min(w, 872 - lx)
            lines.append(f'    <rect x="{lx}" y="{ry}" width="{rw}" height="4" fill="#180c1f" />')

    # Tiered Chinese Pagodas perched on the distant ridges!
    lines.extend(build_pagoda(158, 102, tiers=2))
    lines.extend(build_pagoda(736, 98, tiers=2))
    lines.extend(build_pagoda(308, 148, tiers=3))
    lines.extend(build_pagoda(596, 152, tiers=2))

    # Foreground dark lacquer valley & cliff terrace
    lines.append('    <rect x="8" y="196" width="864" height="52" fill="#100612" />')
    for rx, ry, rw in [(8, 188, 220), (260, 184, 190), (500, 188, 210), (740, 182, 132)]:
        lines.append(f'    <rect x="{rx}" y="{ry}" width="{rw}" height="8" fill="#190b1c" />')

    # Silhouette bonsai pines along ridge
    for tx in [26, 62, 120, 274, 344, 428, 534, 650, 764, 836]:
        lines.append(f'    <rect x="{tx}" y="182" width="10" height="4" fill="#0b040d" />')
        lines.append(f'    <rect x="{tx + 2}" y="178" width="6" height="4" fill="#0b040d" />')
        lines.append(f'    <rect x="{tx + 4}" y="186" width="2" height="4" fill="#0b040d" />')

    return "\n".join(lines)


def build_dragon_path(grid: list[list[int]], ox: int, oy: int, pitch: int):
    """
    Constructs a smooth, dramatic serpentine Chinese Dragon flight path across the
    53x7 contribution grid that visits every active contribution square in
    left-to-right column order while undulating gracefully through the fireworks sky.
    """
    waypoints = []
    eaten_times = {}

    waypoints.append((-42.0, float(oy + 3 * pitch)))

    cell_visit_indices = {}
    for c in range(len(grid)):
        active_rows = [r for r in range(7) if grid[c][r] > 0]
        if active_rows:
            if c % 2 == 1:
                active_rows.reverse()
            for r in active_rows:
                px = ox + c * pitch + 5
                py = oy + r * pitch + 5
                cell_visit_indices[(c, r)] = len(waypoints)
                waypoints.append((float(px), float(py)))
        elif c % 3 == 0:
            # Classic undulating Chinese dragon sine wave across the festival sky!
            wave_r = 3.0 + 2.0 * math.sin(c * 0.5)
            px = ox + c * pitch + 5
            py = oy + wave_r * pitch + 5
            waypoints.append((float(px), float(py)))

    waypoints.append((920.0, float(oy + 2 * pitch)))

    dists = [0.0]
    for i in range(1, len(waypoints)):
        dx = waypoints[i][0] - waypoints[i - 1][0]
        dy = waypoints[i][1] - waypoints[i - 1][1]
        dists.append(dists[-1] + math.hypot(dx, dy))
    total_dist = max(dists[-1], 1.0)

    for (c, r), idx in cell_visit_indices.items():
        pct = (dists[idx] / total_dist) * 96.0
        eaten_times[(c, r)] = pct

    kf_points = []
    for i, (wx, wy) in enumerate(waypoints):
        pct = (dists[i] / total_dist) * 96.0
        kf_points.append((pct, wx, wy))
    kf_points.append((100.0, 920.0, float(oy + 2 * pitch)))

    return kf_points, eaten_times


def render_dragon_svg(total_contribs: int, grid: list[list[int]], holiday: str | None = None) -> str:
    _, _theme = get_theme(holiday)

    # Grid layout: 53 cols * 15px pitch = 795px wide, centered inside 880px -> ox=44
    ox = 44
    oy = 62
    pitch = 15
    cell = 11
    dur = 18.0

    kf_points, eaten_times = build_dragon_path(grid, ox, oy, pitch)

    flight_kf_lines = []
    for pct, wx, wy in kf_points:
        flight_kf_lines.append(f"        {pct:.2f}% {{ transform: translate({wx:.1f}px, {wy:.1f}px); }}")
    flight_kf_css = "\n".join(flight_kf_lines)

    empty_cells = []
    active_cells = []
    eat_css_rules = []
    eat_idx = 0

    for c in range(len(grid)):
        for r in range(7):
            cx = ox + c * pitch
            cy = oy + r * pitch
            lvl = grid[c][r]
            if lvl == 0:
                empty_cells.append(
                    f'    <rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" fill="#1a0c21" fill-opacity="0.46" stroke="#facc15" stroke-opacity="0.16" stroke-width="1" />'
                )
            else:
                eat_idx += 1
                col, glint = ORB_COLORS.get(lvl, ORB_COLORS[2])
                t = eaten_times.get((c, r), 50.0)
                t_pre = max(0.0, t - 0.8)
                t_chomp = min(97.5, t + 0.6)
                t_gone = min(98.5, t + 1.6)
                cls = f"orb{eat_idx}"
                eat_css_rules.append(
                    f"      @keyframes eat{eat_idx} {{\n"
                    f"        0%, {t_pre:.2f}% {{ opacity: 1; }}\n"
                    f"        {t_chomp:.2f}% {{ opacity: 1; filter: brightness(2.1); }}\n"
                    f"        {t_gone:.2f}%, 98.8% {{ opacity: 0.14; }}\n"
                    f"        100% {{ opacity: 1; }}\n"
                    f"      }}\n"
                    f"      .{cls} {{ animation: eat{eat_idx} {dur:.1f}s linear infinite; }}"
                )
                active_cells.append(
                    f'    <g class="{cls}">\n'
                    f'      <rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" fill="{col}" stroke="#1a050a" stroke-width="1" />\n'
                    f'      <rect x="{cx + 2}" y="{cy + 2}" width="3" height="3" fill="{glint}" />\n'
                    f'    </g>'
                )

    # Build 11-segment Imperial Chinese Sky Dragon (Lóng) chasing the Flaming Pearl!
    pearl_svg = grid_to_rects(PEARL_GRID, DRAGON_PALETTE, ox=-9, oy=-9, px=2)
    head_svg = grid_to_rects(LONG_HEAD_GRID, DRAGON_PALETTE, ox=-20, oy=-16, px=2)
    claw_svg = grid_to_rects(LONG_CLAW_GRID, DRAGON_PALETTE, ox=-10, oy=-9, px=2)
    body_svg = grid_to_rects(LONG_BODY_GRID, DRAGON_PALETTE, ox=-10, oy=-8, px=2)
    tail_svg = grid_to_rects(LONG_TAIL_GRID, DRAGON_PALETTE, ox=-16, oy=-8, px=2)

    # More negative delay = further ahead along the flight path!
    # Choose base_phase so at t=0 (static screenshot) the full serpentine Chinese Dragon
    # is showcased majestically soaring across the center-right sky chasing the Flaming Pearl!
    base_phase = -8.4
    seg_step = 0.13
    dragon_segments = []
    seg_specs = [
        (10, tail_svg, "Feathery Dragon Tail"),
        (9, body_svg, "Serpentine Body 9"),
        (8, body_svg, "Serpentine Body 8"),
        (7, claw_svg, "Rear Imperial Claws"),
        (6, body_svg, "Serpentine Body 6"),
        (5, body_svg, "Serpentine Body 5"),
        (4, body_svg, "Serpentine Body 4"),
        (3, body_svg, "Serpentine Body 3"),
        (2, claw_svg, "Front Imperial Claws"),
        (1, body_svg, "Neck"),
        (0, head_svg, "Imperial Dragon Head (Antlers & Whiskers)"),
        (-2.2, pearl_svg, "Flaming Pearl of Wisdom"),
    ]
    for s_idx, s_svg, s_name in seg_specs:
        delay = base_phase + s_idx * seg_step
        dragon_segments.append(
            f'    <!-- {s_name} -->\n'
            f'    <g style="animation: dragonFlight {dur:.1f}s linear {delay:.2f}s infinite;">\n'
            f'{s_svg}\n'
            f'    </g>'
        )

    eat_css_synced = []
    for idx in range(1, eat_idx + 1):
        eat_css_synced.append(f"      .orb{idx} {{ animation-delay: {base_phase:.2f}s; }}")

    cloud1 = grid_to_rects(AUSPICIOUS_CLOUD_GRID, {"Y": "#ca8a04", "c": "#4a1936", "h": "#be185d"}, ox=72, oy=48, px=3)
    cloud2 = grid_to_rects(AUSPICIOUS_CLOUD_GRID, {"Y": "#ca8a04", "c": "#4a1936", "h": "#be185d"}, ox=516, oy=46, px=3)
    cloud3 = grid_to_rects(AUSPICIOUS_CLOUD_GRID, {"Y": "#92400e", "c": "#2e1026", "h": "#581c43"}, ox=282, oy=164, px=3)

    # Hang twin swaying red festival lanterns cleanly beneath the golden key-fret corners
    lantern_l = grid_to_rects(LANTERN_GRID, LANTERN_PALETTE, ox=16, oy=64, px=2)
    lantern_r = grid_to_rects(LANTERN_GRID, LANTERN_PALETTE, ox=846, oy=64, px=2)

    border_svg = build_chinese_border()
    fireworks_svg = build_fireworks()
    mountains_svg = build_chinese_mountains()

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 256" width="880" height="256" role="img" aria-label="pinakro Imperial Chinese Sky Dragon Devouring GitHub Contributions Amid Fireworks">
  <defs>
    <linearGradient id="imperialSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0b0516" />
      <stop offset="38%" stop-color="#1f0b2c" />
      <stop offset="72%" stop-color="#4c132b" />
      <stop offset="100%" stop-color="#7f1d1d" />
    </linearGradient>
    <radialGradient id="lanternGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#facc15" stop-opacity="0.58" />
      <stop offset="50%" stop-color="#ef4444" stop-opacity="0.28" />
      <stop offset="100%" stop-color="#ef4444" stop-opacity="0" />
    </radialGradient>
    <clipPath id="skyClip">
      <rect x="8" y="39" width="864" height="209" />
    </clipPath>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes dragonFlight {{
{flight_kf_css}
      }}
      @keyframes hoardBar {{
        0% {{ width: 0px; }}
        96% {{ width: 794px; }}
        100% {{ width: 0px; }}
      }}
      @keyframes fwBloom {{
        0% {{ transform: scale(0.15); opacity: 0; }}
        18% {{ transform: scale(0.95); opacity: 1; }}
        58% {{ transform: scale(1.16); opacity: 0.95; }}
        84% {{ transform: scale(1.30); opacity: 0.30; }}
        100% {{ transform: scale(1.40); opacity: 0; }}
      }}
      @keyframes lanternSway {{
        0%, 100% {{ transform: rotate(-3deg); }}
        50% {{ transform: rotate(3deg); }}
      }}
      @keyframes cloudGlideA {{ 0%, 100% {{ transform: translateX(-22px); }} 50% {{ transform: translateX(36px); }} }}
      @keyframes cloudGlideB {{ 0%, 100% {{ transform: translateX(28px); }} 50% {{ transform: translateX(-30px); }} }}
      @keyframes starTw {{ 0%, 100% {{ opacity: 0.95; }} 50% {{ opacity: 0.25; }} }}
      @keyframes emberLed {{ 0%, 49% {{ fill: #dc2626; }} 50%, 100% {{ fill: #facc15; }} }}

      .cloud1 {{ animation: cloudGlideA 22s linear infinite; }}
      .cloud2 {{ animation: cloudGlideB 28s linear infinite; }}
      .cloud3 {{ animation: cloudGlideA 32s linear infinite reverse; }}
      .st1 {{ animation: starTw 2.0s steps(2, end) infinite; }}
      .st2 {{ animation: starTw 2.9s steps(2, end) infinite 0.8s; }}
      .wyrmLed {{ animation: emberLed 1.4s steps(1, end) infinite; }}
      .hoardFill {{ animation: hoardBar {dur:.1f}s linear {base_phase:.2f}s infinite; }}

      .fw1 {{ animation: fwBloom 3.2s ease-out -1.1s infinite; }}
      .fw2 {{ animation: fwBloom 3.8s ease-out -0.9s infinite; }}
      .fw3 {{ animation: fwBloom 3.4s ease-out -1.5s infinite; }}
      .fw4 {{ animation: fwBloom 4.0s ease-out -1.3s infinite; }}
      .fw5 {{ animation: fwBloom 3.5s ease-out -1.0s infinite; }}
      .fw6 {{ animation: fwBloom 3.6s ease-out -1.8s infinite; }}

      .lanternL {{ animation: lanternSway 3.4s ease-in-out infinite; transform-origin: 25px 64px; }}
      .lanternR {{ animation: lanternSway 3.8s ease-in-out -1.2s infinite; transform-origin: 855px 64px; }}

{chr(10).join(eat_css_rules)}
{chr(10).join(eat_css_synced)}
    </style>
  </defs>

  <!-- Crisp dark outer contrast halo for GitHub Light Mode -->
  <rect x="0" y="0" width="880" height="256" fill="#0d1117" />
  <rect x="7" y="7" width="866" height="242" fill="url(#imperialSky)" />

  <!-- Clipped Imperial Festival Sky Panorama -->
  <g clip-path="url(#skyClip)">
    <!-- Soft Warm Glow Behind Twin Festival Lanterns -->
    <circle cx="25" cy="76" r="24" fill="url(#lanternGlow)" />
    <circle cx="855" cy="76" r="24" fill="url(#lanternGlow)" />
  </g>

  <g clip-path="url(#skyClip)" shape-rendering="crispEdges">
    <!-- Twinkling Festival Night Stars -->
    <rect x="86" y="48" width="2" height="2" fill="#fef08a" class="st1" />
    <rect x="218" y="46" width="3" height="3" fill="#fde047" class="st2" />
    <rect x="378" y="50" width="2" height="2" fill="#ffffff" class="st1" />
    <rect x="546" y="46" width="3" height="3" fill="#fef08a" class="st2" />
    <rect x="692" y="48" width="2" height="2" fill="#fda4af" class="st1" />
    <rect x="812" y="50" width="2" height="2" fill="#fef08a" class="st2" />

    <!-- Animated Multi-Color Chinese Festival Fireworks -->
{fireworks_svg}

    <!-- Auspicious Gold-Trimmed Scrolling Clouds -->
    <g class="cloud1" opacity="0.68">
{cloud1}
    </g>
    <g class="cloud2" opacity="0.62">
{cloud2}
    </g>

    <!-- Misty Chinese Karst Peaks & Glowing Tiered Pagodas -->
{mountains_svg}

    <!-- Low Valley Mist Cloud -->
    <g class="cloud3" opacity="0.52">
{cloud3}
    </g>

    <!-- 53x7 GitHub Contribution Grid Floating Over the Festival Peaks -->
{chr(10).join(empty_cells)}
{chr(10).join(active_cells)}

    <!-- Twin Swaying Red Chinese Festival Lanterns -->
    <g class="lanternL">
      <rect x="24" y="58" width="2" height="6" fill="#ca8a04" />
{lantern_l}
    </g>
    <g class="lanternR">
      <rect x="854" y="58" width="2" height="6" fill="#ca8a04" />
{lantern_r}
    </g>

    <!-- Articulated 11-Segment Imperial Chinese Dragon (Lóng) Chasing the Flaming Pearl -->
{chr(10).join(dragon_segments)}

    <!-- Bottom Imperial Pearl Hoard Progress Bar -->
    <rect x="43" y="230" width="796" height="8" fill="#16060c" stroke="#991b1b" stroke-width="1" />
    <rect x="44" y="231" width="0" height="6" fill="#facc15" class="hoardFill" />
  </g>

  <g shape-rendering="crispEdges">
    <!-- Lacquer-Crimson Imperial Title Bar -->
    <rect x="7" y="7" width="866" height="30" fill="#21080e" />
    <rect x="7" y="37" width="866" height="2" fill="#facc15" />
    <rect x="20" y="16" width="12" height="12" fill="#dc2626" />
    <rect x="40" y="16" width="12" height="12" fill="#facc15" />
    <rect x="60" y="16" width="12" height="12" fill="#10b981" />
    <rect x="644" y="18" width="8" height="8" class="wyrmLed" />

    <!-- Ornate Chinese Key-Fret Border Drawn Crisp on Top -->
{border_svg}
  </g>

  <!-- Title Bar Text -->
  <text x="86" y="27" class="mono" font-size="12.5" font-weight="700" fill="#fde68a">pinakro@adnu:~/celestial — ./dragon.sh --imperial-long</text>
  <text x="858" y="27" text-anchor="end" class="mono" font-size="11.5" font-weight="800" fill="#facc15">[{total_contribs} PEARLS · CELESTIAL LÓNG]</text>

  <!-- Subtle Festival Footer Legend -->
  <text x="44" y="224" class="mono" font-size="10" font-weight="700" fill="#fca5a5">🐉 CELESTIAL LÓNG FESTIVAL // {total_contribs} YEARLY CONTRIBUTIONS</text>
  <text x="838" y="224" text-anchor="end" class="mono" font-size="10" font-weight="800" fill="#facc15">PEARL HOARD</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render animated Chinese Imperial Sky Dragon contribution graph SVG.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    total, grid = fetch_contributions()
    os.makedirs(os.path.dirname(DRAGON_SVG_PATH), exist_ok=True)
    with open(DRAGON_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_dragon_svg(total, grid, args.holiday))
    hol, _ = get_theme(args.holiday)
    active = sum(1 for col in grid for lvl in col if lvl > 0)
    print(f"Rendered Chinese Imperial Dragon dragon.svg (total={total}, active_days={active}, holiday={hol}).")


if __name__ == "__main__":
    main()
