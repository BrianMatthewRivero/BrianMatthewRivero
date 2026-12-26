#!/usr/bin/env python3
"""
Generates an animated 16-bit pixel-art Cosmic Space Toolchain SVG
(assets/toolchain.svg) featuring:
  - Official vector brand icons (Kotlin, TypeScript, Python, Ruby, HTML5, React,
    Tauri, FastAPI, Rails, DuckDB, MySQL, Docker, Android, Antigravity, Claude & AI Crew)
    embedded inline (100% self-hosted, zero external image requests)
  - Deep glowing nebula backdrop, twinkling diamond stars & animated shooting star
  - Right-hand Cosmic Observatory with large pixel Saturn, ice exoplanet & hovering rocket
  - Synced with shared holiday_themes.py border accents + light-mode contrast rim
"""
import argparse
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, get_theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS_PATH = os.path.join(ROOT, "scripts", "toolchain_icons.json")
TOOLCHAIN_SVG_PATH = os.path.join(ROOT, "assets", "toolchain.svg")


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


SATURN_PALETTE = {
    "K": "#05070b", "O": "#f59e0b", "Y": "#facc15", "H": "#fef08a",
    "D": "#b45309", "R": "#c084fc", "r": "#7e22ce", "W": "#f3e8ff",
}
SATURN_GRID = [
    "........KKKKKK........",
    "......KKHHYYYYKK......",
    ".....KHHYYYYYOOOK.....",
    "....KHYYYYOOOOODK..KK.",
    "....KYYYYOOOODDDKKRWK.",
    ".KK.KYYOOODDDKKRRWWK..",
    "KWRKKYOOOKKRRRWWKK....",
    "KrrRRRRRRRRWWKKDK.....",
    ".KKrrRRRRWWKKDDDK.....",
    "...KKKKKKKKODDDK......",
    ".....KOOOOODDDK.......",
    "......KKDDDDKK........",
    "........KKKK..........",
]

ROCKET_PALETTE = {
    "K": "#05070b", "W": "#f8fafc", "S": "#cbd5e1", "R": "#f43f5e",
    "C": "#38bdf8", "I": "#bae6fd", "Y": "#facc15", "O": "#f97316",
}
ROCKET_GRID = [
    ".....KK.....",
    "....KRRK....",
    "...KRRRRK...",
    "...KWWWWK...",
    "..KWWCCWWK..",
    "..KWWCIWWK..",
    "..KWWWWWSK..",
    "..KWWWWWSK..",
    ".KRWWWWWSRK.",
    "KRRKWWWWSRRK",
    "KRK.KWWK.KRK",
    "KK..KKKK..KK",
    "....KYYK....",
    "...KYOOYK...",
    "....KOYK....",
    ".....KK.....",
]

PLANET_PALETTE = {
    "K": "#05070b", "W": "#e0f2fe", "L": "#7dd3fc", "C": "#38bdf8",
    "B": "#0284c7", "D": "#1e3a8a",
}
PLANET_GRID = [
    "...KKKK...",
    ".KKWLLLKK.",
    "KWLLCCCCCK",
    "KLLCCBBBKK",
    "KLCCBBBBBK",
    "KCCBBBBBKK",
    "KCCBBDDDDK",
    "KBBBDDDDDK",
    ".KKDDDDKK.",
    "...KKKK...",
]

# (label, icon_key, border_color, icon_color)
CORE_LANGS = [
    ("Kotlin", "kotlin", "#7F52FF", "#a78bfa"),
    ("TypeScript", "typescript", "#3178c6", "#60a5fa"),
    ("Python", "python", "#eab308", "#facc15"),
    ("Ruby", "ruby", "#e11d48", "#fb7185"),
    ("HTML5", "html5", "#e34f26", "#fb923c"),
]

FRAMEWORKS_ROW1 = [
    ("React 19", "react", "#06b6d4", "#61dafb"),
    ("Tauri v2", "tauri", "#eab308", "#ffc131"),
    ("FastAPI", "fastapi", "#009688", "#2dd4bf"),
    ("Rails 8", "rubyonrails", "#e11d48", "#fb7185"),
]

FRAMEWORKS_ROW2 = [
    ("DuckDB", "duckdb", "#ca8a04", "#fff000"),
    ("MySQL", "mysql", "#2563eb", "#60a5fa"),
    ("Docker", "docker", "#0284c7", "#38bdf8"),
    ("Android / Camera2", "android", "#16a34a", "#3ddc84"),
]

AI_CREW = [
    ("Antigravity", "antigravity", "#a855f7", "#c084fc"),
    ("Claude", "claude", "#d97757", "#f59e6c"),
    ("& the AI Crew", "ai_crew", "#38bdf8", "#7dd3fc"),
]


def build_chip_row(items, icons, start_x, y, target_w, gap=9):
    """Builds pixel-bordered cosmic tech chips with embedded smooth 14x14 brand icons."""
    rects = []
    icon_svgs = []
    texts = []

    raw_widths = [max(92, len(label) * 7.6 + 40) for label, _, _, _ in items]
    avail = target_w - gap * (len(items) - 1)
    scale = min(1.18, avail / sum(raw_widths)) if sum(raw_widths) > 0 else 1.0
    widths = [int(round(w * scale)) for w in raw_widths]

    cx = start_x
    for (label, icon_key, stroke, icon_col), w in zip(items, widths):
        # Pixel chip box + tiny cosmic corner glint
        rects.append(
            f'    <rect x="{cx}" y="{y}" width="{w}" height="28" fill="#0b1024" stroke="{stroke}" stroke-width="1.5" />\n'
            f'    <rect x="{cx + 2}" y="{y + 2}" width="2" height="2" fill="{icon_col}" />'
        )
        # Smooth 14x14 inline SVG brand icon
        path_d = icons.get(icon_key, "")
        if path_d:
            icon_svgs.append(
                f'  <svg x="{cx + 9}" y="{y + 7}" width="14" height="14" viewBox="0 0 24 24">'
                f'<path d="{path_d}" fill="{icon_col}" /></svg>'
            )
        texts.append(
            f'  <text x="{cx + 29}" y="{y + 18}" class="mono" font-size="11.5" font-weight="700" fill="#e6edf3">{html.escape(label)}</text>'
        )
        cx += w + gap

    return "\n".join(rects), "\n".join(icon_svgs), "\n".join(texts)


def build_space_border() -> str:
    """Renders a sleek 16-bit sci-fi starship bulkhead & glowing cyan-violet cosmic plasma border
    with armored corner clamps, telemetry rail notches, and twinkling starlight nodes."""
    lines = ['    <!-- Deep-Space Starship Armor & Cosmic Plasma Conduit Frame -->']

    # Outer dark cosmic titanium bulkhead shell
    lines.extend([
        '    <rect x="1" y="1" width="878" height="6" fill="#1e1b4b" />',
        '    <rect x="1" y="303" width="878" height="6" fill="#1e1b4b" />',
        '    <rect x="1" y="1" width="6" height="308" fill="#1e1b4b" />',
        '    <rect x="873" y="1" width="6" height="308" fill="#1e1b4b" />',

        # Glowing cyan-indigo-violet plasma energy rails (using gradient)
        '    <rect x="12" y="2" width="856" height="3" fill="url(#cosmicRailH)" />',
        '    <rect x="12" y="305" width="856" height="3" fill="url(#cosmicRailH)" />',
        '    <rect x="2" y="12" width="3" height="286" fill="url(#cosmicRailV)" />',
        '    <rect x="875" y="12" width="3" height="286" fill="url(#cosmicRailV)" />',

        # Inner hairline star-steel trim
        '    <rect x="7" y="7" width="866" height="1" fill="#312e81" />',
        '    <rect x="7" y="302" width="866" height="1" fill="#312e81" />',
        '    <rect x="7" y="7" width="1" height="296" fill="#312e81" />',
        '    <rect x="872" y="7" width="1" height="296" fill="#312e81" />',
    ])

    # Sci-fi bulkhead clamp notches & glowing sensor pips along top & bottom rails
    for x in [124, 292, 440, 588, 756]:
        # Top bulkhead clamp
        lines.append(f'    <rect x="{x - 16}" y="1" width="32" height="6" fill="#0f172a" />')
        lines.append(f'    <rect x="{x - 14}" y="2" width="28" height="4" fill="#312e81" />')
        lines.append(f'    <rect x="{x - 8}" y="3" width="16" height="2" fill="#38bdf8" />')
        lines.append(f'    <rect x="{x - 2}" y="3" width="4" height="2" fill="#e0f2fe" class="tw1" />')
        # Bottom bulkhead clamp
        lines.append(f'    <rect x="{x - 16}" y="303" width="32" height="6" fill="#0f172a" />')
        lines.append(f'    <rect x="{x - 14}" y="304" width="28" height="4" fill="#312e81" />')
        lines.append(f'    <rect x="{x - 8}" y="305" width="16" height="2" fill="#a855f7" />')
        lines.append(f'    <rect x="{x - 2}" y="305" width="4" height="2" fill="#f3e8ff" class="tw2" />')

    # Side rail energy vents (left & right vertical struts)
    for y in [90, 155, 220]:
        lines.append(f'    <rect x="1" y="{y - 10}" width="6" height="20" fill="#0f172a" />')
        lines.append(f'    <rect x="2" y="{y - 8}" width="4" height="16" fill="#312e81" />')
        lines.append(f'    <rect x="3" y="{y - 4}" width="2" height="8" fill="#38bdf8" class="tw2" />')

        lines.append(f'    <rect x="873" y="{y - 10}" width="6" height="20" fill="#0f172a" />')
        lines.append(f'    <rect x="874" y="{y - 8}" width="4" height="16" fill="#312e81" />')
        lines.append(f'    <rect x="875" y="{y - 4}" width="2" height="8" fill="#c084fc" class="tw1" />')

    # Armored Sci-Fi Corner Clamps + Glowing Warp Core Nodes (all 4 corners)
    def space_corner(cx: int, cy: int, sx: int, sy: int, core_col: str, hi_col: str):
        # Armored stepped outer bracket + glowing warp node
        parts = [
            (0, 0, 18, 6, "#0f172a"), (0, 0, 6, 18, "#0f172a"),
            (1, 1, 16, 4, "#4338ca"), (1, 1, 4, 16, "#4338ca"),
            (2, 2, 12, 2, core_col), (2, 2, 2, 12, core_col),
            # Corner warp core jewel
            (2, 2, 5, 5, "#050714"),
            (3, 3, 3, 3, core_col),
            (3, 3, 1, 1, hi_col),
            # Inner HUD corner tick
            (9, 9, 6, 2, core_col), (9, 9, 2, 6, core_col),
        ]
        out = []
        for dx, dy, w, h, col in parts:
            rx = cx + dx if sx > 0 else cx - dx - w
            ry = cy + dy if sy > 0 else cy - dy - h
            out.append(f'    <rect x="{rx}" y="{ry}" width="{w}" height="{h}" fill="{col}" />')
        return out

    lines.extend(space_corner(1, 1, +1, +1, "#38bdf8", "#ffffff"))
    lines.extend(space_corner(879, 1, -1, +1, "#c084fc", "#ffffff"))
    lines.extend(space_corner(1, 309, +1, -1, "#c084fc", "#ffffff"))
    lines.extend(space_corner(879, 309, -1, -1, "#38bdf8", "#ffffff"))

    # Tiny twinkling star sparks riding along the cosmic border
    for sx, sy, col, cls in [
        (72, 2, "#ffffff", "tw1"), (208, 3, "#fef08a", "tw3"), (366, 2, "#bae6fd", "tw2"),
        (514, 3, "#e9d5ff", "tw1"), (672, 2, "#ffffff", "tw3"), (812, 3, "#fef08a", "tw2"),
        (82, 306, "#bae6fd", "tw2"), (366, 305, "#ffffff", "tw1"), (672, 306, "#e9d5ff", "tw3"),
    ]:
        lines.append(f'    <rect x="{sx}" y="{sy}" width="2" height="2" fill="{col}" class="{cls}" />')

    return "\n".join(lines)


def render_toolchain_svg(holiday: str | None = None) -> str:
    _, _theme = get_theme(holiday)

    with open(ICONS_PATH, "r", encoding="utf-8") as f:
        icons = json.load(f)

    saturn_svg = grid_to_rects(SATURN_GRID, SATURN_PALETTE, ox=770, oy=64, px=3)
    planet_svg = grid_to_rects(PLANET_GRID, PLANET_PALETTE, ox=678, oy=144, px=3)
    rocket_svg = grid_to_rects(ROCKET_GRID, ROCKET_PALETTE, ox=786, oy=214, px=3)

    lang_r, lang_i, lang_t = build_chip_row(CORE_LANGS, icons, start_x=38, y=82, target_w=586, gap=9)
    fw1_r, fw1_i, fw1_t = build_chip_row(FRAMEWORKS_ROW1, icons, start_x=38, y=150, target_w=586, gap=9)
    fw2_r, fw2_i, fw2_t = build_chip_row(FRAMEWORKS_ROW2, icons, start_x=38, y=185, target_w=586, gap=9)
    ai_r, ai_i, ai_t = build_chip_row(AI_CREW, icons, start_x=38, y=252, target_w=586, gap=10)

    space_border_svg = build_space_border()

    stars = '''    <!-- Twinkling Cosmic Starfield -->
    <rect x="668" y="64" width="2" height="2" fill="#e2e8f0" class="tw1" />
    <rect x="720" y="54" width="3" height="3" fill="#fef08a" class="tw2" />
    <rect x="752" y="114" width="2" height="2" fill="#7dd3fc" class="tw3" />
    <rect x="844" y="128" width="3" height="3" fill="#f472b6" class="tw1" />
    <rect x="742" y="178" width="2" height="2" fill="#fef08a" class="tw2" />
    <rect x="676" y="220" width="3" height="3" fill="#c084fc" class="tw3" />
    <rect x="730" y="262" width="2" height="2" fill="#7dd3fc" class="tw1" />
    <rect x="842" y="272" width="2" height="2" fill="#fef08a" class="tw2" />
    <rect x="668" y="278" width="2" height="2" fill="#ffffff" class="tw3" />
    <rect x="196" y="48" width="2" height="2" fill="#fef08a" class="tw2" />
    <rect x="448" y="46" width="3" height="3" fill="#e9d5ff" class="tw1" />

    <!-- Pixel 4-Point Diamond Stars -->
    <g class="tw1" fill="#fef08a">
      <rect x="712" y="84" width="2" height="10" />
      <rect x="708" y="88" width="10" height="2" />
      <rect x="712" y="88" width="2" height="2" fill="#ffffff" />
    </g>
    <g class="tw2" fill="#38bdf8">
      <rect x="838" y="168" width="2" height="10" />
      <rect x="834" y="172" width="10" height="2" />
      <rect x="838" y="172" width="2" height="2" fill="#ffffff" />
    </g>
    <g class="tw3" fill="#c084fc">
      <rect x="706" y="236" width="2" height="8" />
      <rect x="703" y="239" width="8" height="2" />
    </g>

    <!-- Dotted Orbital Ring Arcs -->
    <g fill="#818cf8" fill-opacity="0.35">
      <rect x="692" y="114" width="3" height="3" />
      <rect x="704" y="106" width="3" height="3" />
      <rect x="718" y="100" width="3" height="3" />
      <rect x="734" y="96" width="3" height="3" />
      <rect x="750" y="94" width="3" height="3" />
      <rect x="718" y="184" width="3" height="3" />
      <rect x="734" y="196" width="3" height="3" />
      <rect x="750" y="206" width="3" height="3" />
      <rect x="766" y="214" width="3" height="3" />
    </g>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 310" width="880" height="310" role="img" aria-label="pinakro Cosmic Space Toolchain — Languages, Frameworks &amp; AI Co-pilots">
  <defs>
    <linearGradient id="spaceBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#050714" />
      <stop offset="55%" stop-color="#0b0f29" />
      <stop offset="100%" stop-color="#150c2e" />
    </linearGradient>
    <linearGradient id="cosmicRailH" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#38bdf8" />
      <stop offset="28%" stop-color="#818cf8" />
      <stop offset="50%" stop-color="#c084fc" />
      <stop offset="75%" stop-color="#818cf8" />
      <stop offset="100%" stop-color="#38bdf8" />
    </linearGradient>
    <linearGradient id="cosmicRailV" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#38bdf8" />
      <stop offset="50%" stop-color="#a855f7" />
      <stop offset="100%" stop-color="#38bdf8" />
    </linearGradient>
    <radialGradient id="nebulaGlow1" cx="82%" cy="28%" r="36%">
      <stop offset="0%" stop-color="#a855f7" stop-opacity="0.28" />
      <stop offset="55%" stop-color="#4f46e5" stop-opacity="0.12" />
      <stop offset="100%" stop-color="#050714" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="nebulaGlow2" cx="76%" cy="74%" r="34%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.24" />
      <stop offset="60%" stop-color="#1d4ed8" stop-opacity="0.10" />
      <stop offset="100%" stop-color="#050714" stop-opacity="0" />
    </radialGradient>
    <pattern id="starGrid" width="24" height="24" patternUnits="userSpaceOnUse">
      <path d="M 24 0 L 0 0 0 24" fill="none" stroke="#818cf8" stroke-opacity="0.05" stroke-width="1" />
    </pattern>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes twinkle {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.2; }} }}
      @keyframes saturnFloat {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-4px); }} }}
      @keyframes planetBob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(4px); }} }}
      @keyframes rocketHover {{ 0%, 100% {{ transform: translate(0px, 0px); }} 50% {{ transform: translate(0px, -6px); }} }}
      @keyframes shoot {{
        0%, 68% {{ transform: translate(0px, 0px); opacity: 0; }}
        72% {{ opacity: 1; }}
        90% {{ transform: translate(-150px, 56px); opacity: 0.95; }}
        100% {{ transform: translate(-180px, 68px); opacity: 0; }}
      }}
      @keyframes pulseOrb {{ 0%, 100% {{ fill: #c084fc; }} 50% {{ fill: #38bdf8; }} }}
      @keyframes pulseScan {{
        0% {{ transform: translateX(0px); opacity: 0; }}
        15% {{ opacity: 1; }}
        85% {{ opacity: 1; }}
        100% {{ transform: translateX(760px); opacity: 0; }}
      }}

      .tw1 {{ animation: twinkle 2.0s steps(2, end) infinite; }}
      .tw2 {{ animation: twinkle 2.8s steps(2, end) infinite 0.6s; }}
      .tw3 {{ animation: twinkle 3.4s steps(2, end) infinite 1.2s; }}
      .saturn {{ animation: saturnFloat 3.8s steps(2, end) infinite; }}
      .planet {{ animation: planetBob 4.4s steps(2, end) infinite 0.5s; }}
      .rocket {{ animation: rocketHover 2.0s steps(2, end) infinite; }}
      .comet {{ animation: shoot 5.2s linear infinite; }}
      .orbLed {{ animation: pulseOrb 2.4s steps(2, end) infinite; }}
      .railPulseT {{ animation: pulseScan 4.5s linear infinite; }}
      .railPulseB {{ animation: pulseScan 5.2s linear reverse infinite; }}
    </style>
  </defs>

  <!-- Light-mode friendly crisp outer contrast rim -->
  <rect x="0" y="0" width="880" height="310" fill="#0d1117" />
  <rect x="7" y="7" width="866" height="296" fill="url(#spaceBg)" />
  <rect x="7" y="39" width="866" height="264" fill="url(#nebulaGlow1)" />
  <rect x="7" y="39" width="866" height="264" fill="url(#nebulaGlow2)" />
  <rect x="7" y="7" width="866" height="296" fill="url(#starGrid)" />

  <g shape-rendering="crispEdges">
    <!-- Title Bar -->
    <rect x="7" y="7" width="866" height="30" fill="#0d1226" />
    <rect x="7" y="37" width="866" height="2" fill="url(#cosmicRailH)" />
    <rect x="24" y="16" width="12" height="12" fill="#f472b6" />
    <rect x="44" y="16" width="12" height="12" fill="#facc15" />
    <rect x="64" y="16" width="12" height="12" fill="#38bdf8" />
    <rect x="734" y="18" width="8" height="8" class="orbLed" />

    <!-- Deep-Space Starship Armor & Cosmic Plasma Border -->
{space_border_svg}
    <!-- Traveling Plasma Pulses Along Top & Bottom Rails -->
    <rect x="40" y="2" width="28" height="3" fill="#ffffff" fill-opacity="0.75" class="railPulseT" />
    <rect x="40" y="305" width="28" height="3" fill="#e0f2fe" fill-opacity="0.75" class="railPulseB" />

{stars}

    <!-- Animated Pixel Shooting Star -->
    <g class="comet">
      <rect x="836" y="48" width="6" height="3" fill="#ffffff" />
      <rect x="842" y="46" width="10" height="3" fill="#bae6fd" />
      <rect x="852" y="44" width="14" height="2" fill="#38bdf8" fill-opacity="0.7" />
    </g>

    <!-- 3 Balanced Orbital Deck Panels -->
    <rect x="24" y="56" width="614" height="62" fill="#080c1c" fill-opacity="0.82" stroke="#4c1d95" stroke-width="1.5" />
    <rect x="24" y="56" width="6" height="62" fill="#a855f7" />

    <rect x="24" y="126" width="614" height="96" fill="#080c1c" fill-opacity="0.82" stroke="#1e3a5f" stroke-width="1.5" />
    <rect x="24" y="126" width="6" height="96" fill="#38bdf8" />

    <rect x="24" y="230" width="614" height="60" fill="#080c1c" fill-opacity="0.86" stroke="#713f12" stroke-width="1.5" />
    <rect x="24" y="230" width="6" height="60" fill="#facc15" />

    <!-- Right Cosmic Observatory Window -->
    <rect x="654" y="56" width="204" height="234" fill="none" stroke="#312e81" stroke-width="1.5" />
    <rect x="654" y="56" width="8" height="2" fill="#a855f7" />
    <rect x="654" y="56" width="2" height="8" fill="#a855f7" />
    <rect x="850" y="56" width="8" height="2" fill="#a855f7" />
    <rect x="856" y="56" width="2" height="8" fill="#a855f7" />
    <rect x="654" y="288" width="8" height="2" fill="#38bdf8" />
    <rect x="654" y="282" width="2" height="8" fill="#38bdf8" />
    <rect x="850" y="288" width="8" height="2" fill="#38bdf8" />
    <rect x="856" y="282" width="2" height="8" fill="#38bdf8" />

    <!-- Pixel Chip Borders -->
{lang_r}
{fw1_r}
{fw2_r}
{ai_r}

    <!-- Large Ringed Saturn -->
    <g class="saturn">
{saturn_svg}
    </g>

    <!-- Ice Exoplanet -->
    <g class="planet">
{planet_svg}
    </g>

    <!-- Hovering Starship Rocket -->
    <g class="rocket">
{rocket_svg}
    </g>
  </g>

  <!-- Crisp Smooth Vector Brand Logos -->
{lang_i}
{fw1_i}
{fw2_i}
{ai_i}

  <!-- Title Bar Text -->
  <text x="90" y="27" class="mono" font-size="12.5" font-weight="700" fill="#c7d2fe">pinakro@adnu:~/cosmos — ./toolchain.sh --orbital</text>
  <text x="858" y="27" text-anchor="end" class="mono" font-size="11.5" font-weight="800" fill="#38bdf8">[ORBITAL STACK]</text>

  <!-- Deck Headers -->
  <text x="38" y="73" class="mono" font-size="11" font-weight="800" fill="#c084fc">✦ SECTOR 01 // LANGUAGES &amp; CORE SYSTEMS</text>
  <text x="38" y="142" class="mono" font-size="11" font-weight="800" fill="#38bdf8">✦ SECTOR 02 // FRAMEWORKS, DESKTOP &amp; DATA</text>
  <text x="38" y="245" class="mono" font-size="11" font-weight="800" fill="#facc15">★ SECTOR 03 // AI CO-PILOTS &amp; AGENTS</text>

  <!-- Observatory Caption -->
  <text x="756" y="282" text-anchor="middle" class="mono" font-size="10" font-weight="700" fill="#818cf8">DEEP SPACE :: ORBIT 03</text>

  <!-- Chip Labels -->
{lang_t}
{fw1_t}
{fw2_t}
{ai_t}
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render animated cosmic pixel-art toolchain.svg with official brand icons.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(TOOLCHAIN_SVG_PATH), exist_ok=True)
    with open(TOOLCHAIN_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_toolchain_svg(args.holiday))
    hol, _ = get_theme(args.holiday)
    print(f"Rendered cosmic toolchain.svg with 16 brand icons (holiday={hol}).")


if __name__ == "__main__":
    main()
