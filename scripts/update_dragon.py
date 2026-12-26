#!/usr/bin/env python3
"""
Generates a self-hosted, animated 16-bit pixel-art "Sky Dragon over Mountains"
GitHub contribution graph SVG (assets/dragon.svg) where an articulated horned
crimson-and-gold pixel Sky Dragon flies across snow-capped mountain peaks and
swallows your real GitHub contribution squares!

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

ORB_COLORS = {
    1: ("#15803d", "#4ade80"),
    2: ("#22c55e", "#86efac"),
    3: ("#39d353", "#fef08a"),
    4: ("#eab308", "#fefce8"),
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
                    "User-Agent": "pinakro-dragon-bot/1.0",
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

    # Fallback pattern if API unavailable
    grid = [[0] * 7 for _ in range(53)]
    for c in range(36, 53):
        grid[c][(c * 3) % 7] = ((c % 4) + 1)
    return 113, grid


# =============================================================================
# 16-BIT PIXEL SKY DRAGON SPRITES (centered around (0,0) for smooth transforms)
# =============================================================================
DRAGON_PALETTE = {
    "K": "#05070b",  # crisp outline
    "R": "#e11d48",  # vibrant crimson dragon scales
    "r": "#9f1239",  # deep crimson shadow
    "H": "#fb7185",  # bright scale highlight
    "Y": "#facc15",  # golden horns, spines & belly
    "W": "#fef08a",  # bright gold / glowing eye
    "O": "#f97316",  # jaw flame ember
    "F": "#fefce8",  # white-hot flame core
}

# Fierce Horned Dragon Head with Flame Breath (20x12 at px=2 -> 40x24px)
DRAGON_HEAD_GRID = [
    "...KK...............",
    "..KYYK..KK..........",
    "...KYYKKYYK.........",
    "....KKHHRRKK........",
    "...KKHRRRRRKKK......",
    "..KHRRKWWRRRRRKK....",
    ".KRRRRKWWKRRRRRRK...",
    ".KrRRRRRRRRRRRRRK...",
    "..KrrRRKKKKOOFWOFY..",
    "...KKrRKY.KOOYFFO...",
    ".....KKK..KrrKK.....",
    "..........KKKK......",
]

# Majestic Swept-Back Dragon Wing + Torso (16x16 at px=2 -> 32x32px)
DRAGON_WING_GRID = [
    ".KKKKK..........",
    "KYYYYYKK........",
    "KHRRRYYKK.......",
    ".KHRRRRYYK......",
    "..KHRRRRYYK.....",
    "...KHRRRRRYK....",
    "....KKRRRRRYK...",
    "......KRRRRRRK..",
    ".....KKRRRRRRRK.",
    "....KHRRRRRRRRRK",
    "....KrRRYYYYYRRK",
    ".....KrrYYYYYrK.",
    "......KKKKKKKK..",
]

# Articulated Scaled Body Segment (9x8 at px=2 -> 18x16px)
DRAGON_BODY_GRID = [
    "...KKK...",
    "..KYYYK..",
    ".KHHRRHK.",
    "KRRRRRRRK",
    "KrRYYYRrK",
    ".KrYYYrK.",
    "..KKKKK..",
]

# Spiked Tail Segment with Tail Flame (11x7 at px=2 -> 22x14px)
DRAGON_TAIL_GRID = [
    "....KK.....",
    ".KKKYYK....",
    "KFOYRRKK...",
    "KFFOYYYYKK.",
    "KFOYrrrrKK.",
    ".KKK..KK...",
]

CLOUD_GRID = [
    ".....CCCCCC.......",
    "...CCccccccCC.....",
    ".CCcchhhhhhccCC...",
    "CccchhhhhhhhcccCC.",
    "CccccccccccccccccC",
    ".CCCCCCCCCCCCCCCC.",
]


def build_mountains() -> str:
    """Renders 3 high-contrast layered pixel-art alpine mountain ranges with crisp snowcaps."""
    lines = ['    <!-- Pixel-Art Mountain Range & Snow-Capped Peaks -->']

    # Far majestic snow-capped peaks (3 dramatic peaks across 880px!)
    peaks = [
        (168, 98, 165, 6),
        (456, 84, 205, 7),
        (742, 94, 175, 6),
    ]
    far_rock = "#1c2d42"
    far_shadow = "#111d2d"
    snow_hi = "#f8fafc"
    snow_mid = "#cbd5e1"

    for cx, py, half_w, snow_rows in peaks:
        rows = (224 - py) // 4
        for i in range(rows):
            ry = py + i * 4
            w = max(8, int((i + 1) / max(rows, 1) * half_w * 2))
            jitter = ((i * 7 + cx) % 3 - 1) * 4 if i > 2 else 0
            lx = max(5, cx - w // 2 + jitter)
            rw = min(w, 875 - lx)
            lines.append(f'    <rect x="{lx}" y="{ry}" width="{rw}" height="4" fill="{far_rock}" />')
            sw = max(4, rw // 2 - 4)
            lines.append(f'    <rect x="{lx + rw - sw}" y="{ry}" width="{sw}" height="4" fill="{far_shadow}" />')
            if i < snow_rows:
                snow_w = max(6, rw - (i % 2) * 4)
                lines.append(f'    <rect x="{lx}" y="{ry}" width="{snow_w}" height="4" fill="{snow_hi if i < snow_rows - 2 else snow_mid}" />')

    # Mid pine-slate mountain ridge
    mid_peaks = [(60, 150, 135), (312, 142, 165), (602, 146, 170), (835, 152, 125)]
    for cx, py, half_w in mid_peaks:
        rows = (232 - py) // 4
        for i in range(rows):
            ry = py + i * 4
            w = max(12, int((i + 1) / max(rows, 1) * half_w * 2))
            lx = max(5, cx - w // 2)
            rw = min(w, 875 - lx)
            lines.append(f'    <rect x="{lx}" y="{ry}" width="{rw}" height="4" fill="#112233" />')

    # Foreground misty pine cliff base
    lines.append('    <rect x="5" y="196" width="870" height="54" fill="#09131d" />')
    for rx, ry, rw in [(5, 188, 220), (260, 184, 190), (500, 188, 210), (740, 182, 135)]:
        lines.append(f'    <rect x="{rx}" y="{ry}" width="{rw}" height="8" fill="#0d1b28" />')

    # Silhouette mountain pines along foreground ridge
    for tx in [22, 58, 118, 274, 336, 428, 534, 650, 764, 836]:
        lines.append(f'    <rect x="{tx}" y="182" width="8" height="6" fill="#071018" />')
        lines.append(f'    <rect x="{tx + 2}" y="178" width="4" height="4" fill="#071018" />')

    return "\n".join(lines)


def build_dragon_path(grid: list[list[int]], ox: int, oy: int, pitch: int):
    """
    Constructs a smooth, dramatic Sky Dragon hunting flight path across the
    53x7 contribution grid that visits every active contribution square in
    left-to-right column order while gliding in a serpentine wave across empty sky.
    Returns: (waypoints[(x, y)], eaten_times{(col, row): pct_0_to_100})
    """
    waypoints = []
    eaten_times = {}

    # Entry off-screen left, soaring smoothly into the mountain sky
    waypoints.append((-36.0, float(oy + 3 * pitch)))

    cell_visit_indices = {}
    for c in range(len(grid)):
        active_rows = [r for r in range(7) if grid[c][r] > 0]
        if active_rows:
            # Sort rows alternating up/down to make smooth diving swoops
            if c % 2 == 1:
                active_rows.reverse()
            for r in active_rows:
                px = ox + c * pitch + 5
                py = oy + r * pitch + 5
                cell_visit_indices[(c, r)] = len(waypoints)
                waypoints.append((float(px), float(py)))
        elif c % 4 == 0:
            # Graceful sinusoidal dragon glide over the mountain peaks when no orbs in column
            wave_r = 3.0 + 1.8 * math.sin(c * 0.45)
            px = ox + c * pitch + 5
            py = oy + wave_r * pitch + 5
            waypoints.append((float(px), float(py)))

    # Exit soaring gracefully off-screen right
    waypoints.append((912.0, float(oy + 2 * pitch)))

    # Parameterize path by cumulative arc length so the dragon flies at steady speed!
    dists = [0.0]
    for i in range(1, len(waypoints)):
        dx = waypoints[i][0] - waypoints[i - 1][0]
        dy = waypoints[i][1] - waypoints[i - 1][1]
        dists.append(dists[-1] + math.hypot(dx, dy))
    total_dist = max(dists[-1], 1.0)

    # Map each active cell to exact percentage [0..96%] when dragon's jaws reach it
    for (c, r), idx in cell_visit_indices.items():
        pct = (dists[idx] / total_dist) * 96.0
        eaten_times[(c, r)] = pct

    # Build CSS @keyframes percentages
    kf_points = []
    for i, (wx, wy) in enumerate(waypoints):
        pct = (dists[i] / total_dist) * 96.0
        kf_points.append((pct, wx, wy))
    kf_points.append((100.0, 912.0, float(oy + 2 * pitch)))

    return kf_points, eaten_times


def render_dragon_svg(total_contribs: int, grid: list[list[int]], holiday: str | None = None) -> str:
    _, theme = get_theme(holiday)
    border = theme["border"]
    corner = theme["corner"]
    tag_col = theme["tag_color"]

    # Grid layout: 53 cols * 15px pitch = 795px wide, centered inside 880px -> ox=44
    ox = 44
    oy = 62
    pitch = 15
    cell = 11
    dur = 18.0  # full dragon hunt cycle in seconds

    kf_points, eaten_times = build_dragon_path(grid, ox, oy, pitch)

    # CSS flight path keyframes for the articulated dragon segments
    flight_kf_lines = []
    for pct, wx, wy in kf_points:
        flight_kf_lines.append(f"        {pct:.2f}% {{ transform: translate({wx:.1f}px, {wy:.1f}px); }}")
    flight_kf_css = "\n".join(flight_kf_lines)

    # Render 53x7 contribution cells + synchronized eating animations for active cells!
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
                    f'    <rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" fill="#0c1f36" fill-opacity="0.45" stroke="#38bdf8" stroke-opacity="0.14" stroke-width="1" />'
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
                    f"        {t_chomp:.2f}% {{ opacity: 1; filter: brightness(2); }}\n"
                    f"        {t_gone:.2f}%, 98.8% {{ opacity: 0.14; }}\n"
                    f"        100% {{ opacity: 1; }}\n"
                    f"      }}\n"
                    f"      .{cls} {{ animation: eat{eat_idx} {dur:.1f}s linear infinite; }}"
                )
                active_cells.append(
                    f'    <g class="{cls}">\n'
                    f'      <rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" fill="{col}" stroke="#05070b" stroke-width="1" />\n'
                    f'      <rect x="{cx + 2}" y="{cy + 2}" width="3" height="3" fill="{glint}" />\n'
                    f'    </g>'
                )

    # Build 9 articulated Sky Dragon segments (rendered tail-to-head so head is always on top!)
    head_svg = grid_to_rects(DRAGON_HEAD_GRID, DRAGON_PALETTE, ox=-18, oy=-13, px=2)
    wing_svg = grid_to_rects(DRAGON_WING_GRID, DRAGON_PALETTE, ox=-16, oy=-20, px=2)
    body_svg = grid_to_rects(DRAGON_BODY_GRID, DRAGON_PALETTE, ox=-9, oy=-8, px=2)
    tail_svg = grid_to_rects(DRAGON_TAIL_GRID, DRAGON_PALETTE, ox=-14, oy=-7, px=2)

    # IMPORTANT: In CSS, MORE negative delay = FURTHER AHEAD in time!
    # So Head (s_idx=0) has the most negative delay (-13.6s), and Tail (s_idx=8) trails behind (-11.84s)!
    base_phase = -13.6
    seg_step = 0.14
    dragon_segments = []
    seg_specs = [
        (8, tail_svg, "Tail"),
        (7, body_svg, "Body 7"),
        (6, body_svg, "Body 6"),
        (5, body_svg, "Body 5"),
        (4, body_svg, "Body 4"),
        (3, body_svg, "Body 3"),
        (2, wing_svg, "Winged Torso"),
        (1, body_svg, "Neck"),
        (0, head_svg, "Dragon Head"),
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

    cloud_pal = {"C": "#64748b", "c": "#cbd5e1", "h": "#f8fafc"}
    cloud1 = grid_to_rects(CLOUD_GRID, cloud_pal, ox=78, oy=48, px=3)
    cloud2 = grid_to_rects(CLOUD_GRID, cloud_pal, ox=530, oy=44, px=3)
    cloud3 = grid_to_rects(CLOUD_GRID, {"C": "#334155", "c": "#64748b", "h": "#94a3b8"}, ox=290, oy=164, px=3)

    mountains_svg = build_mountains()

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 256" width="880" height="256" role="img" aria-label="pinakro Sky Dragon Devouring GitHub Contributions Over Mountains">
  <defs>
    <linearGradient id="alpineSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0b1d3d" />
      <stop offset="40%" stop-color="#1d4b7a" />
      <stop offset="72%" stop-color="#3b799e" />
      <stop offset="100%" stop-color="#8b6b78" />
    </linearGradient>
    <clipPath id="skyClip">
      <rect x="5" y="39" width="870" height="212" />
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
      @keyframes cloudGlideA {{ 0%, 100% {{ transform: translateX(-22px); }} 50% {{ transform: translateX(36px); }} }}
      @keyframes cloudGlideB {{ 0%, 100% {{ transform: translateX(28px); }} 50% {{ transform: translateX(-30px); }} }}
      @keyframes starTw {{ 0%, 100% {{ opacity: 0.95; }} 50% {{ opacity: 0.25; }} }}
      @keyframes emberLed {{ 0%, 49% {{ fill: #f43f5e; }} 50%, 100% {{ fill: #facc15; }} }}

      .cloud1 {{ animation: cloudGlideA 22s linear infinite; }}
      .cloud2 {{ animation: cloudGlideB 28s linear infinite; }}
      .cloud3 {{ animation: cloudGlideA 32s linear infinite reverse; }}
      .st1 {{ animation: starTw 2.2s steps(2, end) infinite; }}
      .st2 {{ animation: starTw 3.1s steps(2, end) infinite 0.9s; }}
      .wyrmLed {{ animation: emberLed 1.6s steps(1, end) infinite; }}
      .hoardFill {{ animation: hoardBar {dur:.1f}s linear {base_phase:.2f}s infinite; }}

{chr(10).join(eat_css_rules)}
{chr(10).join(eat_css_synced)}
    </style>
  </defs>

  <!-- Crisp dark outer contrast halo for GitHub Light Mode -->
  <rect x="0" y="0" width="880" height="256" fill="#0d1117" />
  <rect x="5" y="5" width="870" height="246" fill="url(#alpineSky)" />

  <g shape-rendering="crispEdges">
    <!-- Holiday-synced pixel frame -->
    <rect x="9" y="1" width="862" height="4" fill="{border}" />
    <rect x="9" y="251" width="862" height="4" fill="{border}" />
    <rect x="1" y="9" width="4" height="238" fill="{border}" />
    <rect x="875" y="9" width="4" height="238" fill="{border}" />
    <rect x="5" y="5" width="4" height="4" fill="{corner}" />
    <rect x="871" y="5" width="4" height="4" fill="{corner}" />
    <rect x="5" y="247" width="4" height="4" fill="{corner}" />
    <rect x="871" y="247" width="4" height="4" fill="{corner}" />

    <!-- Title Bar -->
    <rect x="5" y="5" width="870" height="32" fill="#0e1624" />
    <rect x="5" y="37" width="870" height="2" fill="{border}" />
    <rect x="18" y="15" width="12" height="12" fill="#f85149" />
    <rect x="38" y="15" width="12" height="12" fill="#facc15" />
    <rect x="58" y="15" width="12" height="12" fill="#39d353" />
    <rect x="652" y="17" width="8" height="8" class="wyrmLed" />
  </g>

  <!-- Clipped Mountain Sky Panorama -->
  <g clip-path="url(#skyClip)" shape-rendering="crispEdges">
    <!-- High-Altitude Zenith Stars -->
    <rect x="132" y="46" width="2" height="2" fill="#fef08a" class="st1" />
    <rect x="284" y="52" width="3" height="3" fill="#bae6fd" class="st2" />
    <rect x="444" y="46" width="2" height="2" fill="#ffffff" class="st1" />
    <rect x="646" y="50" width="3" height="3" fill="#fef08a" class="st2" />
    <rect x="786" y="48" width="2" height="2" fill="#fda4af" class="st1" />

    <!-- Drifting High Clouds -->
    <g class="cloud1" opacity="0.72">
{cloud1}
    </g>
    <g class="cloud2" opacity="0.65">
{cloud2}
    </g>

    <!-- 3-Layer Snow-Capped Pixel Mountain Range -->
{mountains_svg}

    <!-- Low Valley Mist Cloud -->
    <g class="cloud3" opacity="0.5">
{cloud3}
    </g>

    <!-- 53x7 GitHub Contribution Grid Floating Over the Peaks -->
{chr(10).join(empty_cells)}
{chr(10).join(active_cells)}

    <!-- Articulated 9-Segment Horned Pixel Sky Dragon -->
{chr(10).join(dragon_segments)}

    <!-- Bottom Dragon Hoard Devour Progress Bar -->
    <rect x="43" y="232" width="796" height="8" fill="#071019" stroke="#1e3a5f" stroke-width="1" />
    <rect x="44" y="233" width="0" height="6" fill="#facc15" class="hoardFill" />
  </g>

  <!-- Title Bar Text -->
  <text x="86" y="26" class="mono" font-size="12.5" font-weight="700" fill="#94a3b8">pinakro@adnu:~/peaks — ./dragon.sh --contributions</text>
  <text x="858" y="26" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="{tag_col}">[{total_contribs} ORBS · SKY WYRM]</text>

  <!-- Subtle Mountain Legend Footer -->
  <text x="44" y="226" class="mono" font-size="10" font-weight="700" fill="#94a3b8">🐉 SKY WYRM FEEDING GROUND // {total_contribs} YEARLY CONTRIBUTIONS</text>
  <text x="838" y="226" text-anchor="end" class="mono" font-size="10" font-weight="700" fill="#facc15">HOARD PROGRESS</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render animated Sky Dragon contribution graph SVG.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    total, grid = fetch_contributions()
    os.makedirs(os.path.dirname(DRAGON_SVG_PATH), exist_ok=True)
    with open(DRAGON_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_dragon_svg(total, grid, args.holiday))
    hol, _ = get_theme(args.holiday)
    active = sum(1 for col in grid for lvl in col if lvl > 0)
    print(f"Rendered Sky Dragon dragon.svg (total={total}, active_days={active}, holiday={hol}).")


if __name__ == "__main__":
    main()
