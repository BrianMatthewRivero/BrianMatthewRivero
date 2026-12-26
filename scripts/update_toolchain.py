#!/usr/bin/env python3
"""
Generates an animated 16-bit pixel-art Cosmic Space Toolchain SVG
(assets/toolchain.svg) featuring:
  - Deep glowing nebula backdrop with stepped pixel nebula clouds & twinkling diamond stars
  - Animated pixel shooting star streaking across the cosmos
  - Right-hand Cosmic Observatory featuring a large pixel Saturn (px=3),
    orbiting pixel moon, and hovering pixel starship rocket (px=3) with thruster sparks
  - 3 tightly balanced orbital tech decks (Languages, Frameworks & Data, AI Co-pilots)
  - Synced with shared holiday_themes.py border accents + light-mode contrast rim
"""
import argparse
import html
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, get_theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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


# Pixel-Art Ringed Planet Saturn (22x13 at px=3 -> 66x39px)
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

# Pixel-Art Starship Rocket (12x16 at px=3 -> 36x48px)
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

# Mini Cyan-Ice Exoplanet (10x10 at px=3 -> 30x30px)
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

CORE_LANGS = [
    ("Kotlin", "#a855f7", "#c084fc"),
    ("TypeScript", "#3178c6", "#60a5fa"),
    ("Python", "#eab308", "#fde047"),
    ("Ruby", "#e11d48", "#fb7185"),
    ("HTML5", "#ea580c", "#fb923c"),
]

FRAMEWORKS_ROW1 = [
    ("React 19", "#06b6d4", "#67e8f9"),
    ("Tauri v2", "#eab308", "#facc15"),
    ("FastAPI", "#10b981", "#34d399"),
    ("Rails 8", "#e11d48", "#fb7185"),
]

FRAMEWORKS_ROW2 = [
    ("DuckDB", "#ca8a04", "#fef08a"),
    ("MySQL", "#2563eb", "#60a5fa"),
    ("Docker", "#0284c7", "#38bdf8"),
    ("Android / Camera2", "#16a34a", "#4ade80"),
]

AI_CREW = [
    ("★ Antigravity", "#a855f7", "#e9d5ff"),
    ("★ Claude", "#ea580c", "#fed7aa"),
    ("✦ & the AI Crew", "#38bdf8", "#bae6fd"),
]


def build_chip_row(items, start_x, y, target_w, gap=10):
    """Distributes chips cleanly across target_w so rows look balanced with zero wasted space."""
    rects = []
    texts = []
    raw_widths = [max(88, len(label) * 7.6 + 34) for label, _, _ in items]
    avail = target_w - gap * (len(items) - 1)
    # Stretch gently up to fill ~96% of target_w cleanly
    scale = min(1.18, avail / sum(raw_widths)) if sum(raw_widths) > 0 else 1.0
    widths = [int(round(w * scale)) for w in raw_widths]

    cx = start_x
    for (label, stroke, glow), w in zip(items, widths):
        rects.append(
            f'    <rect x="{cx}" y="{y}" width="{w}" height="26" fill="#0b1024" stroke="{stroke}" stroke-width="1.5" />\n'
            f'    <rect x="{cx + 2}" y="{y + 2}" width="3" height="3" fill="{glow}" />\n'
            f'    <rect x="{cx + 10}" y="{y + 9}" width="8" height="8" fill="{stroke}" />\n'
            f'    <rect x="{cx + 12}" y="{y + 11}" width="3" height="3" fill="{glow}" />'
        )
        texts.append(
            f'  <text x="{cx + 24}" y="{y + 17}" class="mono" font-size="11.5" font-weight="700" fill="#e6edf3">{html.escape(label)}</text>'
        )
        cx += w + gap

    return "\n".join(rects), "\n".join(texts)


def render_toolchain_svg(holiday: str | None = None) -> str:
    _, theme = get_theme(holiday)
    border = theme["border"]
    corner = theme["corner"]
    tag_col = theme["tag_color"]

    # Right Cosmic Observatory viewport: x=654..860 (206px wide!)
    saturn_svg = grid_to_rects(SATURN_GRID, SATURN_PALETTE, ox=770, oy=64, px=3)
    planet_svg = grid_to_rects(PLANET_GRID, PLANET_PALETTE, ox=678, oy=142, px=3)
    rocket_svg = grid_to_rects(ROCKET_GRID, ROCKET_PALETTE, ox=786, oy=210, px=3)

    # Sector panels: x=24..638 (width=614), chip area: x=38..624 (target_w=586)
    lang_r, lang_t = build_chip_row(CORE_LANGS, start_x=38, y=82, target_w=586, gap=9)
    fw1_r, fw1_t = build_chip_row(FRAMEWORKS_ROW1, start_x=38, y=148, target_w=586, gap=9)
    fw2_r, fw2_t = build_chip_row(FRAMEWORKS_ROW2, start_x=38, y=182, target_w=586, gap=9)
    ai_r, ai_t = build_chip_row(AI_CREW, start_x=38, y=248, target_w=586, gap=10)

    stars = '''    <!-- Twinkling Cosmic Starfield -->
    <rect x="668" y="64" width="2" height="2" fill="#e2e8f0" class="tw1" />
    <rect x="720" y="54" width="3" height="3" fill="#fef08a" class="tw2" />
    <rect x="752" y="114" width="2" height="2" fill="#7dd3fc" class="tw3" />
    <rect x="844" y="128" width="3" height="3" fill="#f472b6" class="tw1" />
    <rect x="742" y="176" width="2" height="2" fill="#fef08a" class="tw2" />
    <rect x="676" y="218" width="3" height="3" fill="#c084fc" class="tw3" />
    <rect x="730" y="258" width="2" height="2" fill="#7dd3fc" class="tw1" />
    <rect x="842" y="268" width="2" height="2" fill="#fef08a" class="tw2" />
    <rect x="668" y="274" width="2" height="2" fill="#ffffff" class="tw3" />
    <rect x="196" y="48" width="2" height="2" fill="#fef08a" class="tw2" />
    <rect x="448" y="46" width="3" height="3" fill="#e9d5ff" class="tw1" />

    <!-- Pixel 4-Point Diamond Stars -->
    <g class="tw1" fill="#fef08a">
      <rect x="712" y="84" width="2" height="10" />
      <rect x="708" y="88" width="10" height="2" />
      <rect x="712" y="88" width="2" height="2" fill="#ffffff" />
    </g>
    <g class="tw2" fill="#38bdf8">
      <rect x="838" y="166" width="2" height="10" />
      <rect x="834" y="170" width="10" height="2" />
      <rect x="838" y="170" width="2" height="2" fill="#ffffff" />
    </g>
    <g class="tw3" fill="#c084fc">
      <rect x="706" y="232" width="2" height="8" />
      <rect x="703" y="235" width="8" height="2" />
    </g>

    <!-- Dotted Orbital Ring Arcs in Cosmic Observatory -->
    <g fill="#818cf8" fill-opacity="0.35">
      <rect x="692" y="114" width="3" height="3" />
      <rect x="704" y="106" width="3" height="3" />
      <rect x="718" y="100" width="3" height="3" />
      <rect x="734" y="96" width="3" height="3" />
      <rect x="750" y="94" width="3" height="3" />
      <rect x="718" y="182" width="3" height="3" />
      <rect x="734" y="194" width="3" height="3" />
      <rect x="750" y="204" width="3" height="3" />
      <rect x="766" y="212" width="3" height="3" />
    </g>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 302" width="880" height="302" role="img" aria-label="pinakro Cosmic Space Toolchain — Languages, Frameworks &amp; AI Co-pilots">
  <defs>
    <linearGradient id="spaceBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#050714" />
      <stop offset="55%" stop-color="#0b0f29" />
      <stop offset="100%" stop-color="#150c2e" />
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
      @keyframes pulseOrb {{ 0%, 100% {{ fill: #a855f7; }} 50% {{ fill: #38bdf8; }} }}

      .tw1 {{ animation: twinkle 2.0s steps(2, end) infinite; }}
      .tw2 {{ animation: twinkle 2.8s steps(2, end) infinite 0.6s; }}
      .tw3 {{ animation: twinkle 3.4s steps(2, end) infinite 1.2s; }}
      .saturn {{ animation: saturnFloat 3.8s steps(2, end) infinite; }}
      .planet {{ animation: planetBob 4.4s steps(2, end) infinite 0.5s; }}
      .rocket {{ animation: rocketHover 2.0s steps(2, end) infinite; }}
      .comet {{ animation: shoot 5.2s linear infinite; }}
      .orbLed {{ animation: pulseOrb 2.4s steps(2, end) infinite; }}
    </style>
  </defs>

  <!-- Light-mode friendly crisp outer contrast rim -->
  <rect x="0" y="0" width="880" height="302" fill="#0d1117" />
  <rect x="5" y="5" width="870" height="292" fill="url(#spaceBg)" />
  <rect x="5" y="39" width="870" height="258" fill="url(#nebulaGlow1)" />
  <rect x="5" y="39" width="870" height="258" fill="url(#nebulaGlow2)" />
  <rect x="5" y="5" width="870" height="292" fill="url(#starGrid)" />

  <g shape-rendering="crispEdges">
    <!-- Holiday-synced outer pixel frame -->
    <rect x="9" y="1" width="862" height="4" fill="{border}" />
    <rect x="9" y="297" width="862" height="4" fill="{border}" />
    <rect x="1" y="9" width="4" height="284" fill="{border}" />
    <rect x="875" y="9" width="4" height="284" fill="{border}" />
    <rect x="5" y="5" width="4" height="4" fill="{corner}" />
    <rect x="871" y="5" width="4" height="4" fill="{corner}" />
    <rect x="5" y="293" width="4" height="4" fill="{corner}" />
    <rect x="871" y="293" width="4" height="4" fill="{corner}" />

    <!-- Title Bar -->
    <rect x="5" y="5" width="870" height="32" fill="#101528" />
    <rect x="5" y="37" width="870" height="2" fill="{border}" />
    <rect x="18" y="15" width="12" height="12" fill="#f85149" />
    <rect x="38" y="15" width="12" height="12" fill="#facc15" />
    <rect x="58" y="15" width="12" height="12" fill="#39d353" />
    <rect x="708" y="17" width="8" height="8" class="orbLed" />

{stars}

    <!-- Animated Pixel Shooting Star in Observatory -->
    <g class="comet">
      <rect x="836" y="48" width="6" height="3" fill="#ffffff" />
      <rect x="842" y="46" width="10" height="3" fill="#bae6fd" />
      <rect x="852" y="44" width="14" height="2" fill="#38bdf8" fill-opacity="0.7" />
    </g>

    <!-- 3 Balanced Orbital Deck Panels (Left: x=24..638) -->
    <rect x="24" y="56" width="614" height="60" fill="#080c1c" fill-opacity="0.82" stroke="#4c1d95" stroke-width="1.5" />
    <rect x="24" y="56" width="6" height="60" fill="#a855f7" />

    <rect x="24" y="124" width="614" height="92" fill="#080c1c" fill-opacity="0.82" stroke="#1e3a5f" stroke-width="1.5" />
    <rect x="24" y="124" width="6" height="92" fill="#38bdf8" />

    <rect x="24" y="224" width="614" height="58" fill="#080c1c" fill-opacity="0.86" stroke="#713f12" stroke-width="1.5" />
    <rect x="24" y="224" width="6" height="58" fill="#facc15" />

    <!-- Right Cosmic Observatory Window Frame (x=654..858) -->
    <rect x="654" y="56" width="204" height="226" fill="none" stroke="#312e81" stroke-width="1.5" />
    <rect x="654" y="56" width="8" height="2" fill="#a855f7" />
    <rect x="654" y="56" width="2" height="8" fill="#a855f7" />
    <rect x="850" y="56" width="8" height="2" fill="#a855f7" />
    <rect x="856" y="56" width="2" height="8" fill="#a855f7" />
    <rect x="654" y="280" width="8" height="2" fill="#38bdf8" />
    <rect x="654" y="274" width="2" height="8" fill="#38bdf8" />
    <rect x="850" y="280" width="8" height="2" fill="#38bdf8" />
    <rect x="856" y="274" width="2" height="8" fill="#38bdf8" />

    <!-- Pixel Chips -->
{lang_r}
{fw1_r}
{fw2_r}
{ai_r}

    <!-- Large Ringed Saturn (px=3) -->
    <g class="saturn">
{saturn_svg}
    </g>

    <!-- Ice Exoplanet (px=3) -->
    <g class="planet">
{planet_svg}
    </g>

    <!-- Hovering Starship Rocket (px=3) -->
    <g class="rocket">
{rocket_svg}
    </g>
  </g>

  <!-- Title Bar Text -->
  <text x="86" y="26" class="mono" font-size="12.5" font-weight="700" fill="#94a3b8">pinakro@adnu:~/cosmos — ./toolchain.sh --orbital</text>
  <text x="858" y="26" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="{tag_col}">[ORBITAL STACK]</text>

  <!-- Deck Headers -->
  <text x="38" y="73" class="mono" font-size="11" font-weight="800" fill="#c084fc">✦ SECTOR 01 // LANGUAGES &amp; CORE SYSTEMS</text>
  <text x="38" y="140" class="mono" font-size="11" font-weight="800" fill="#38bdf8">✦ SECTOR 02 // FRAMEWORKS, DESKTOP &amp; DATA</text>
  <text x="38" y="240" class="mono" font-size="11" font-weight="800" fill="#facc15">★ SECTOR 03 // AI CO-PILOTS &amp; AGENTS</text>

  <!-- Observatory Caption -->
  <text x="756" y="274" text-anchor="middle" class="mono" font-size="10" font-weight="700" fill="#818cf8">DEEP SPACE :: ORBIT 03</text>

  <!-- Chip Labels -->
{lang_t}
{fw1_t}
{fw2_t}
{ai_t}
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render animated cosmic pixel-art toolchain.svg.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(TOOLCHAIN_SVG_PATH), exist_ok=True)
    with open(TOOLCHAIN_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_toolchain_svg(args.holiday))
    hol, _ = get_theme(args.holiday)
    print(f"Rendered cosmic observatory toolchain.svg (holiday={hol}).")


if __name__ == "__main__":
    main()
