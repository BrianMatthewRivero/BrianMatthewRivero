#!/usr/bin/env python3
"""
Generates the high-detail 16-bit pixel-art terminal banner (assets/banner.svg)
with full holiday theme sync:
  - 24x22 multi-shaded Saba banana sprite
  - Seasonal pixel hats & accessories (Santa hat for Pasko, Party hat for New Year,
    Witch hat for Halloween, Heart crown for Valentine's, PH Sun badge for Kalayaan,
    Fiesta ribbon for Peñafrancia)
  - Light-mode friendly crisp outer contrast rim & holiday-matched frame colors
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, get_theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANNER_SVG_PATH = os.path.join(ROOT, "assets", "banner.svg")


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


BANANA_PALETTE = {
    "K": "#05070b", "b": "#5c3a1e", "B": "#8c5a32",
    "g": "#4d7c0f", "G": "#84cc16", "L": "#bef264",
    "W": "#fefce8", "H": "#fef08a", "Y": "#facc15",
    "S": "#eab308", "D": "#ca8a04", "O": "#a16207",
}

BANANA_GRID = [
    "................KKK.....",
    "...............KbBBK....",
    "...............KbBBK....",
    "..............KKgGGK....",
    ".............KgGLGGK....",
    ".............KgLHYGK....",
    "............KgWHYYYK....",
    "............KWHYYYSK....",
    "...........KWHYYYSSK....",
    "...........KWHYYYSDK....",
    "..........KWHYYYYSDK....",
    ".........KWHYYYYSSDK....",
    "........KWHYYYYYSSDK....",
    ".......KWHYYYYYSSDDK....",
    "......KWHYYYYYSSDDDK....",
    "....KKKHYYYYYSSDDDOK....",
    "...KbggYYYYYSSDDDOK.....",
    "..KbBgYYYYYSSDDDOK......",
    ".KbbBYYYYSSSDDDOK.......",
    "..KKKYSSSSDDDOOK........",
    "....KKSSDDDOOKK.........",
    "......KKKKKKK...........",
]

# Holiday Pixel Hats & Accessories worn by the Saba Banana!
SANTA_PALETTE = {"K": "#05070b", "R": "#e11d48", "r": "#9f1239", "W": "#ffffff", "s": "#cbd5e1"}
SANTA_HAT_GRID = [
    "....KKKK...",
    "...KRRrK...",
    "..KRRRRKK..",
    ".KRRRRrWWK.",
    "KRRRRrKWWK.",
    "KWWWWWWKK..",
    "KWsWWWWK...",
    ".KKKKKK....",
]

PARTY_PALETTE = {"K": "#05070b", "I": "#6366f1", "i": "#4338ca", "Y": "#facc15", "W": "#fef08a"}
PARTY_HAT_GRID = [
    "...KKK...",
    "...KWK...",
    "...KKK...",
    "..KIIK...",
    "..KYYiK..",
    ".KIIYYK..",
    ".KYYIIiK.",
    "KIIYYIIK.",
    ".KKKKKK..",
]

WITCH_PALETTE = {"K": "#05070b", "P": "#7e22ce", "p": "#581c87", "L": "#a855f7", "Y": "#facc15"}
WITCH_HAT_GRID = [
    "......KKK....",
    ".....KLPPK...",
    "....KLPPpK...",
    "....KLPPK....",
    "...KLPPpK....",
    "..KYYYYYYK...",
    "KLPPPPPPPPpK.",
    ".KKKKKKKKKK..",
]

HEART_PALETTE = {"K": "#4c0519", "R": "#f43f5e", "P": "#fb7185", "W": "#fff1f2"}
HEART_CROWN_GRID = [
    ".KK...KK.",
    "KPPK.KPPK",
    "KPWPKPRPK",
    "KPRRRRPPK",
    ".KRRRRPK.",
    "..KRRPK..",
    "...KPK...",
    "....K....",
]

PH_RIBBON_PALETTE = {"K": "#05070b", "B": "#2563eb", "R": "#e11d48", "Y": "#facc15", "W": "#ffffff"}
PH_RIBBON_GRID = [
    "..KKKKKKK..",
    ".KBBBBBBBK.",
    ".KWWYWWYRK.",
    ".KRRRRRRRK.",
    "..KKKKKKK..",
]

FIESTA_CROWN_PALETTE = {"K": "#05070b", "Y": "#facc15", "H": "#fef08a", "C": "#38bdf8", "R": "#f85149"}
FIESTA_CROWN_GRID = [
    "K...K...K",
    "KY.KYK.YK",
    "KYHYHYHYK",
    "KYCYRYCYK",
    ".KKKKKKK.",
]


def build_banana_hat(holiday: str) -> str:
    if holiday == "christmas":
        return grid_to_rects(SANTA_HAT_GRID, SANTA_PALETTE, ox=123, oy=63, px=4)
    if holiday == "new_year":
        return grid_to_rects(PARTY_HAT_GRID, PARTY_PALETTE, ox=127, oy=58, px=4)
    if holiday == "halloween":
        return grid_to_rects(WITCH_HAT_GRID, WITCH_PALETTE, ox=116, oy=62, px=4)
    if holiday == "valentines":
        return grid_to_rects(HEART_CROWN_GRID, HEART_PALETTE, ox=125, oy=60, px=4)
    if holiday == "independence":
        return grid_to_rects(PH_RIBBON_GRID, PH_RIBBON_PALETTE, ox=122, oy=70, px=4)
    if holiday == "penafrancia":
        return grid_to_rects(FIESTA_CROWN_GRID, FIESTA_CROWN_PALETTE, ox=126, oy=68, px=4)
    return ""


def render_banner_svg(holiday: str | None = None) -> str:
    hol, theme = get_theme(holiday)
    border = theme["border"]
    corner = theme["corner"]
    accent = theme["accent"]
    tag_col = theme["tag_color"]
    pill_bg = theme["pill_bg"]

    banana_svg = grid_to_rects(BANANA_GRID, BANANA_PALETTE, ox=58, oy=78, px=5)
    hat_svg = build_banana_hat(hol)
    sys_label = f"[{theme['tag']}]" if hol != "regular" else "[SYS: OK]"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 266" width="880" height="266" role="img" aria-label="Brian Matthew Rivero (pinakro) - High-Detail Pixel Terminal Banner">
  <defs>
    <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="2" fill="#000000" fill-opacity="0.14" />
    </pattern>
    <pattern id="pixelgrid" width="16" height="16" patternUnits="userSpaceOnUse">
      <path d="M 16 0 L 0 0 0 16" fill="none" stroke="{border}" stroke-opacity="0.06" stroke-width="1" />
    </pattern>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0b1017" />
      <stop offset="100%" stop-color="#0d1512" />
    </linearGradient>
    <clipPath id="typeClip">
      <rect x="242" y="56" width="520" height="28">
        <animate attributeName="width" values="125;125;360;360;125" keyTimes="0;0.1;0.45;0.92;1" dur="7s" repeatCount="indefinite" />
      </rect>
    </clipPath>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @keyframes float {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-4px); }} }}
      @keyframes twinkle {{ 0%, 100% {{ opacity: 0.95; }} 50% {{ opacity: 0.2; }} }}
      @keyframes statusPulse {{ 0%, 100% {{ fill: {accent}; }} 50% {{ fill: #facc15; }} }}
      .cursor {{ animation: blink 1s steps(1, end) infinite; }}
      .sprite {{ animation: float 2.4s steps(2, end) infinite; }}
      .spark1 {{ animation: twinkle 1.8s steps(2, end) infinite; }}
      .spark2 {{ animation: twinkle 2.4s steps(2, end) infinite 0.6s; }}
      .sysled {{ animation: statusPulse 2.2s steps(2, end) infinite; }}
    </style>
  </defs>

  <!-- Crisp dark outer contrast halo for GitHub Light Mode -->
  <rect x="0" y="0" width="880" height="266" fill="#0d1117" />
  <rect x="5" y="5" width="870" height="256" fill="url(#bgGrad)" />
  <rect x="5" y="5" width="870" height="256" fill="url(#pixelgrid)" />

  <g shape-rendering="crispEdges">
    <rect x="9" y="1" width="862" height="4" fill="{border}" />
    <rect x="9" y="261" width="862" height="4" fill="{border}" />
    <rect x="1" y="9" width="4" height="248" fill="{border}" />
    <rect x="875" y="9" width="4" height="248" fill="{border}" />
    <rect x="5" y="5" width="4" height="4" fill="{corner}" />
    <rect x="871" y="5" width="4" height="4" fill="{corner}" />
    <rect x="5" y="257" width="4" height="4" fill="{corner}" />
    <rect x="871" y="257" width="4" height="4" fill="{corner}" />

    <rect x="5" y="5" width="870" height="32" fill="#131c24" />
    <rect x="5" y="37" width="870" height="2" fill="{border}" />

    <rect x="18" y="15" width="12" height="12" fill="#f85149" />
    <rect x="38" y="15" width="12" height="12" fill="#facc15" />
    <rect x="58" y="15" width="12" height="12" fill="#39d353" />
    <rect x="716" y="17" width="8" height="8" class="sysled" />
  </g>

  <text x="86" y="26" class="mono" font-size="12.5" font-weight="700" fill="#8b949e">pinakro@adnu:~/profile — bash — 88x26</text>
  <text x="858" y="26" text-anchor="end" class="mono" font-size="12" font-weight="700" fill="{tag_col}">{sys_label}</text>

  <g shape-rendering="crispEdges">
    <rect x="26" y="54" width="188" height="186" fill="#080c10" stroke="{border}" stroke-width="2" />
    <rect x="30" y="58" width="180" height="178" fill="none" stroke="#16221c" stroke-width="2" />
    <rect x="26" y="54" width="8" height="2" fill="{corner}" />
    <rect x="26" y="54" width="2" height="8" fill="{corner}" />
    <rect x="206" y="54" width="8" height="2" fill="{corner}" />
    <rect x="212" y="54" width="2" height="8" fill="{corner}" />
    <rect x="26" y="238" width="8" height="2" fill="{corner}" />
    <rect x="26" y="232" width="2" height="8" fill="{corner}" />
    <rect x="206" y="238" width="8" height="2" fill="{corner}" />
    <rect x="212" y="232" width="2" height="8" fill="{corner}" />

    <!-- Pixel shadow under floating banana -->
    <rect x="86" y="195" width="68" height="4" fill="#131c24" />
    <rect x="94" y="199" width="52" height="3" fill="#0e161d" />

    <!-- High-detail pixel sparkles -->
    <g class="spark1" fill="#facc15">
      <rect x="48" y="76" width="3" height="15" />
      <rect x="42" y="82" width="15" height="3" />
      <rect x="48" y="82" width="3" height="3" fill="#ffffff" />
    </g>
    <g class="spark2" fill="{accent}">
      <rect x="184" y="162" width="3" height="15" />
      <rect x="178" y="168" width="15" height="3" />
      <rect x="184" y="168" width="3" height="3" fill="#fef08a" />
    </g>
    <rect x="182" y="76" width="4" height="4" fill="#58a6ff" class="spark2" />
    <rect x="48" y="176" width="4" height="4" fill="#facc15" class="spark1" />
    <rect x="190" y="116" width="3" height="3" fill="{corner}" class="spark1" />

    <!-- 24x22 High-Detail Saba Banana + Seasonal Pixel Hat -->
    <g class="sprite">
{banana_svg}
{hat_svg}
    </g>

    <rect x="40" y="208" width="160" height="22" fill="#131c24" />
    <rect x="40" y="208" width="160" height="2" fill="#30363d" />
  </g>
  <text x="120" y="223" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="#facc15">SPECIMEN :: ABB GROUP</text>

  <g clip-path="url(#typeClip)">
    <text x="242" y="76" class="mono" font-size="13"><tspan fill="#39d353">pinakro@adnu</tspan><tspan fill="#8b949e">:~$ </tspan><tspan font-weight="700" fill="#e6edf3">./whoami.sh --verbose</tspan></text>
  </g>

  <text x="242" y="114" class="mono" font-size="27" font-weight="800" fill="#e6edf3" letter-spacing="0.5">BRIAN MATTHEW RIVERO</text>

  <g shape-rendering="crispEdges">
    <rect x="602" y="92" width="96" height="26" fill="{pill_bg}" stroke="{border}" stroke-width="2" />
  </g>
  <text x="650" y="110" text-anchor="middle" class="mono" font-size="13.5" font-weight="700" fill="{tag_col}">@pinakro</text>

  <g shape-rendering="crispEdges">
    <rect x="242" y="126" width="604" height="2" fill="#21262d" />
    <rect x="242" y="126" width="96" height="2" fill="#facc15" />
    <rect x="344" y="126" width="32" height="2" fill="{border}" />
    <rect x="382" y="126" width="12" height="2" fill="{corner}" />
  </g>

  <text x="242" y="152" class="mono" font-size="13" fill="#facc15" font-weight="700">&gt; ROLE</text>
  <text x="344" y="152" class="mono" font-size="13" fill="#c9d1d9">Computer Engineering Student @ Ateneo de Naga University</text>

  <text x="242" y="175" class="mono" font-size="13" fill="#39d353" font-weight="700">&gt; TAXONOMY</text>
  <text x="344" y="175" class="mono" font-size="13" fill="#c9d1d9">Musa acuminata × balbisiana, ABB Group</text>

  <text x="242" y="198" class="mono" font-size="13" fill="#58a6ff" font-weight="700">&gt; STACK</text>
  <text x="344" y="198" class="mono" font-size="13" fill="#c9d1d9">Kotlin · TypeScript · Python · Rails · Docker · Tauri</text>

  <text x="242" y="221" class="mono" font-size="13" fill="#d2a8ff" font-weight="700">&gt; AGENTS</text>
  <text x="344" y="221" class="mono" font-size="13" fill="#c9d1d9">Antigravity · Claude · &amp; the rest of the AI crew</text>

  <text x="242" y="244" class="mono" font-size="13"><tspan fill="#39d353">pinakro@adnu</tspan><tspan fill="#8b949e">:~$ </tspan><tspan fill="{tag_col}" class="cursor">█</tspan></text>

  <rect x="5" y="39" width="870" height="222" fill="url(#scanlines)" pointer-events="none" />
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render holiday-synced high-detail banner.svg.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(BANNER_SVG_PATH), exist_ok=True)
    with open(BANNER_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_banner_svg(args.holiday))
    hol, _ = get_theme(args.holiday)
    print(f"Rendered holiday-synced banner.svg (holiday={hol}).")


if __name__ == "__main__":
    main()
