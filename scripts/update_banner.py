#!/usr/bin/env python3
"""
Generates the high-detail 16-bit pixel-art terminal banner (assets/banner.svg)
featuring a 24x22 multi-shaded Saba banana sprite, pixel sparkles, CRT scanlines,
and animated typing prompt.
"""
import os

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
    "K": "#05070b",  # crisp dark outline
    "b": "#5c3a1e",  # deep woody stem
    "B": "#8c5a32",  # warm stem highlight
    "g": "#4d7c0f",  # dark saba green
    "G": "#84cc16",  # mid saba green
    "L": "#bef264",  # bright lime sheen
    "W": "#fefce8",  # specular highlight
    "H": "#fef08a",  # bright yellow highlight
    "Y": "#facc15",  # rich banana yellow
    "S": "#eab308",  # warm gold midtone
    "D": "#ca8a04",  # deep gold shadow
    "O": "#a16207",  # rich amber underside
}

# 24x22 high-detail Saba banana (Musa acuminata x balbisiana, ABB Group)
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


def render_banner_svg() -> str:
    # 24*5 = 120px wide, 22*5 = 110px tall, centered nicely inside viewport (x=26..214, y=54..238)
    banana_svg = grid_to_rects(BANANA_GRID, BANANA_PALETTE, ox=58, oy=74, px=5)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 264" width="880" height="264" role="img" aria-label="Brian Matthew Rivero (pinakro) - High-Detail Pixel Terminal Banner">
  <defs>
    <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="2" fill="#000000" fill-opacity="0.14" />
    </pattern>
    <pattern id="pixelgrid" width="16" height="16" patternUnits="userSpaceOnUse">
      <path d="M 16 0 L 0 0 0 16" fill="none" stroke="#39d353" stroke-opacity="0.05" stroke-width="1" />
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
      @keyframes statusPulse {{ 0%, 100% {{ fill: #39d353; }} 50% {{ fill: #facc15; }} }}
      .cursor {{ animation: blink 1s steps(1, end) infinite; }}
      .sprite {{ animation: float 2.4s steps(2, end) infinite; }}
      .spark1 {{ animation: twinkle 1.8s steps(2, end) infinite; }}
      .spark2 {{ animation: twinkle 2.4s steps(2, end) infinite 0.6s; }}
      .sysled {{ animation: statusPulse 2.2s steps(2, end) infinite; }}
    </style>
  </defs>

  <rect x="4" y="4" width="872" height="256" fill="url(#bgGrad)" />
  <rect x="4" y="4" width="872" height="256" fill="url(#pixelgrid)" />

  <g shape-rendering="crispEdges">
    <rect x="8" y="0" width="864" height="4" fill="#2ea043" />
    <rect x="8" y="260" width="864" height="4" fill="#2ea043" />
    <rect x="0" y="8" width="4" height="248" fill="#2ea043" />
    <rect x="876" y="8" width="4" height="248" fill="#2ea043" />
    <rect x="4" y="4" width="4" height="4" fill="#39d353" />
    <rect x="872" y="4" width="4" height="4" fill="#39d353" />
    <rect x="4" y="256" width="4" height="4" fill="#39d353" />
    <rect x="872" y="256" width="4" height="4" fill="#39d353" />

    <rect x="4" y="4" width="872" height="32" fill="#131c24" />
    <rect x="4" y="36" width="872" height="2" fill="#2ea043" />

    <rect x="18" y="14" width="12" height="12" fill="#f85149" />
    <rect x="38" y="14" width="12" height="12" fill="#facc15" />
    <rect x="58" y="14" width="12" height="12" fill="#39d353" />
    <rect x="772" y="16" width="8" height="8" class="sysled" />
  </g>

  <text x="86" y="25" class="mono" font-size="12.5" font-weight="700" fill="#8b949e">pinakro@adnu:~/profile — bash — 88x26</text>
  <text x="858" y="25" text-anchor="end" class="mono" font-size="12" font-weight="700" fill="#39d353">[SYS: OK]</text>

  <g shape-rendering="crispEdges">
    <rect x="26" y="54" width="188" height="184" fill="#080c10" stroke="#238636" stroke-width="2" />
    <!-- Subtle inner pixel bevel -->
    <rect x="30" y="58" width="180" height="176" fill="none" stroke="#16221c" stroke-width="2" />
    <rect x="26" y="54" width="8" height="2" fill="#facc15" />
    <rect x="26" y="54" width="2" height="8" fill="#facc15" />
    <rect x="206" y="54" width="8" height="2" fill="#facc15" />
    <rect x="212" y="54" width="2" height="8" fill="#facc15" />
    <rect x="26" y="236" width="8" height="2" fill="#facc15" />
    <rect x="26" y="230" width="2" height="8" fill="#facc15" />
    <rect x="206" y="236" width="8" height="2" fill="#facc15" />
    <rect x="212" y="230" width="2" height="8" fill="#facc15" />

    <!-- Pixel shadow under floating banana -->
    <rect x="86" y="192" width="68" height="4" fill="#131c24" />
    <rect x="94" y="196" width="52" height="3" fill="#0e161d" />

    <!-- High-detail pixel sparkles -->
    <g class="spark1" fill="#facc15">
      <rect x="48" y="76" width="3" height="15" />
      <rect x="42" y="82" width="15" height="3" />
      <rect x="48" y="82" width="3" height="3" fill="#ffffff" />
    </g>
    <g class="spark2" fill="#39d353">
      <rect x="184" y="162" width="3" height="15" />
      <rect x="178" y="168" width="15" height="3" />
      <rect x="184" y="168" width="3" height="3" fill="#fef08a" />
    </g>
    <rect x="178" y="74" width="4" height="4" fill="#58a6ff" class="spark2" />
    <rect x="48" y="176" width="4" height="4" fill="#facc15" class="spark1" />
    <rect x="190" y="114" width="3" height="3" fill="#fb7185" class="spark1" />

    <!-- 24x22 High-Detail Saba Banana Sprite -->
    <g class="sprite">
{banana_svg}
    </g>

    <rect x="40" y="206" width="160" height="22" fill="#131c24" />
    <rect x="40" y="206" width="160" height="2" fill="#30363d" />
  </g>
  <text x="120" y="221" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="#facc15">SPECIMEN :: ABB GROUP</text>

  <g clip-path="url(#typeClip)">
    <text x="242" y="76" class="mono" font-size="13"><tspan fill="#39d353">pinakro@adnu</tspan><tspan fill="#8b949e">:~$ </tspan><tspan font-weight="700" fill="#e6edf3">./whoami.sh --verbose</tspan></text>
  </g>

  <text x="242" y="114" class="mono" font-size="27" font-weight="800" fill="#e6edf3" letter-spacing="0.5">BRIAN MATTHEW RIVERO</text>

  <g shape-rendering="crispEdges">
    <rect x="602" y="92" width="96" height="26" fill="#1f2d1f" stroke="#39d353" stroke-width="2" />
  </g>
  <text x="650" y="110" text-anchor="middle" class="mono" font-size="13.5" font-weight="700" fill="#39d353">@pinakro</text>

  <g shape-rendering="crispEdges">
    <rect x="242" y="126" width="604" height="2" fill="#21262d" />
    <rect x="242" y="126" width="96" height="2" fill="#facc15" />
    <rect x="344" y="126" width="32" height="2" fill="#39d353" />
    <rect x="382" y="126" width="12" height="2" fill="#58a6ff" />
  </g>

  <text x="242" y="152" class="mono" font-size="13" fill="#facc15" font-weight="700">&gt; ROLE</text>
  <text x="344" y="152" class="mono" font-size="13" fill="#c9d1d9">Computer Engineering Student @ Ateneo de Naga University</text>

  <text x="242" y="175" class="mono" font-size="13" fill="#39d353" font-weight="700">&gt; TAXONOMY</text>
  <text x="344" y="175" class="mono" font-size="13" fill="#c9d1d9">Musa acuminata × balbisiana, ABB Group</text>

  <text x="242" y="198" class="mono" font-size="13" fill="#58a6ff" font-weight="700">&gt; STACK</text>
  <text x="344" y="198" class="mono" font-size="13" fill="#c9d1d9">Kotlin · TypeScript · Python · Rails · Docker · Tauri</text>

  <text x="242" y="221" class="mono" font-size="13" fill="#d2a8ff" font-weight="700">&gt; AGENTS</text>
  <text x="344" y="221" class="mono" font-size="13" fill="#c9d1d9">Antigravity · Claude · &amp; the rest of the AI crew</text>

  <text x="242" y="244" class="mono" font-size="13"><tspan fill="#39d353">pinakro@adnu</tspan><tspan fill="#8b949e">:~$ </tspan><tspan fill="#39d353" class="cursor">█</tspan></text>

  <rect x="4" y="38" width="872" height="222" fill="url(#scanlines)" pointer-events="none" />
</svg>
'''


def main():
    os.makedirs(os.path.dirname(BANNER_SVG_PATH), exist_ok=True)
    with open(BANNER_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_banner_svg())
    print("Rendered high-detail banner.svg.")


if __name__ == "__main__":
    main()
