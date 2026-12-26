#!/usr/bin/env python3
"""
Generates a self-hosted, high-definition 32-bit RPG pixel-art Medieval Castle Courtyard
Entrance Gate hero banner (assets/banner.svg) synced with holiday_themes.py:
  - Embeds the 100% original 288x156 32-bit pixel-art castle courtyard asset
    (scripts/citadel_pixel_art.png) inline via data URI with crisp nearest-neighbor
    pixel rendering (px=3 -> 864x468px inside 880x516px) — zero external requests
  - Live CSS animations: 4 flickering medieval wall lantern halos & flame cores,
    soft sunlit courtyard god-rays, floating golden dust motes, and armored Sir Saba
    Banana Knight greeting travelers at the sunlit stone staircase
  - AAA 32-bit RPG obsidian-and-gold title crest anchored cleanly on the foreground
    courtyard flagstones so the castle turrets, gable, banner & double doors shine
    completely unobstructed
  - Holiday-synced Gothic carved stone & antique gold outer frame + Pasko Parol & lights
"""
import argparse
import base64
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, get_theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_PNG_PATH = os.path.join(ROOT, "scripts", "citadel_pixel_art.png")
BANNER_SVG_PATH = os.path.join(ROOT, "assets", "banner.svg")

SVG_W = 880
SVG_H = 516  # 864x468 pixel-art courtyard (288x156 @ px=3) + 32px header + 8px borders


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


# Armored Sir Saba — Royal Banana Knight of the ABB Order (28x23 @ px=2 -> 56x46px)
KNIGHT_PALETTE = {
    "K": "#05070b",  # crisp ink outline
    "P": "#2563eb",  # royal sapphire castle cape (matches keep banner!)
    "p": "#1e3a8a",  # deep sapphire cape shadow
    "L": "#93c5fd",  # moonlit/sunlit cape rim
    "R": "#dc2626",  # crimson helm plume & shield field
    "r": "#991b1b",  # deep crimson shadow
    "M": "#e2e8f0",  # gleaming knight helmet steel
    "m": "#94a3b8",  # steel midtone
    "d": "#475569",  # dark iron visor slit
    "W": "#ffffff",  # radiant blade core / gleam
    "H": "#fef08a",  # bright banana & enchanted blade gold
    "Y": "#facc15",  # Saba banana gold / royal trim
    "S": "#eab308",  # banana midtone
    "D": "#ca8a04",  # antique gold shadow
    "C": "#38bdf8",  # arcane runeblade cyan aura
    "G": "#84cc16",  # green banana neck
    "b": "#5c3a1e",  # dark leather knight boots
}

SIR_SABA_GRID = [
    "...........KKKK.............",
    "..........KRRrK.............",
    "...........KRRRK........CK..",
    "..........KKMMMKK......KWCK.",
    ".........KMMWWMMmK....KWHWK.",
    ".........KMdKKKdMK...KWHYK..",
    ".........KMMmmmMMK..KWHYK...",
    "..........KYYYYYK..KWHYK....",
    "........KKPPGGPPK.KWHYK.....",
    ".......KLPpKHYKKPKKYDK......",
    "......KLPppKWHYYPKYDK.......",
    ".....KLPppKWHYYYSKDK........",
    "..KKKKLPpKWHYYYSSKK.........",
    ".KYRRYKPpKWHYYYYSDPK........",
    ".KYWWYKPpKWHYYYYSDpK........",
    ".KYRRYKPpKWHYYYSSDpK........",
    ".KYRRYKPpKHYYYYSSDpK........",
    "..KYYKKPppKYYYYSSDDK........",
    "...KK.KPPppKYYSSDDpK........",
    "......KPPpppKKDDKKpK........",
    ".......KKPppK.KK.KpK........",
    ".........KKKbKKbKKK.........",
    "...........KKKKKK...........",
]

# Compact Filipino Parol Star Lantern for Pasko Holiday (11x11 at px=2 -> 22x22px)
PAROL_PAL = {"K": "#1a0b05", "Y": "#facc15", "W": "#fefce8", "R": "#f43f5e", "C": "#38bdf8", "G": "#4ade80"}
PAROL_GRID = [
    ".....K.....",
    "....KYK....",
    "...KYWYK...",
    "KKKWRYRWKKK",
    ".KGYWWWYGK.",
    "..KCWWWC...",
    "..KGYWYG...",
    ".KRYK.KYRK.",
    ".KKK...KKK.",
    "..R.....R..",
    "..Y.....Y..",
]


def build_gothic_border(border_col: str, corner_col: str) -> str:
    """Carved medieval castle slate-stone & antique-gold Gothic outer frame."""
    h = SVG_H
    lines = ['    <!-- Carved Medieval Castle Stone and Antique Gold Gothic Outer Frame -->']
    lines.extend([
        f'    <rect x="1" y="1" width="878" height="7" fill="#111624" />',
        f'    <rect x="1" y="{h - 8}" width="878" height="7" fill="#111624" />',
        f'    <rect x="1" y="1" width="7" height="{h - 2}" fill="#111624" />',
        f'    <rect x="872" y="1" width="7" height="{h - 2}" fill="#111624" />',

        # Dual gilded medieval gold + slate-sapphire outer rails
        f'    <rect x="12" y="2" width="856" height="2" fill="#ca8a04" />',
        f'    <rect x="12" y="5" width="856" height="2" fill="{border_col}" fill-opacity="0.85" />',
        f'    <rect x="12" y="{h - 4}" width="856" height="2" fill="#ca8a04" />',
        f'    <rect x="12" y="{h - 7}" width="856" height="2" fill="{border_col}" fill-opacity="0.85" />',

        f'    <rect x="2" y="12" width="2" height="{h - 24}" fill="#ca8a04" />',
        f'    <rect x="5" y="12" width="2" height="{h - 24}" fill="{border_col}" fill-opacity="0.85" />',
        f'    <rect x="876" y="12" width="2" height="{h - 24}" fill="#ca8a04" />',
        f'    <rect x="873" y="12" width="2" height="{h - 24}" fill="{border_col}" fill-opacity="0.85" />',
    ])

    # Medieval gilded rivets along top & bottom rails
    for x in range(56, 836, 64):
        lines.append(f'    <rect x="{x}" y="2" width="12" height="2" fill="#facc15" />')
        lines.append(f'    <rect x="{x + 5}" y="1" width="2" height="4" fill="#fef08a" />')
        lines.append(f'    <rect x="{x}" y="{h - 4}" width="12" height="2" fill="#facc15" />')
        lines.append(f'    <rect x="{x + 5}" y="{h - 5}" width="2" height="4" fill="#fef08a" />')

    # Ornate Royal Corner Medallions with Holiday Gem
    for cx, cy in [(1, 1), (867, 1), (1, h - 13), (867, h - 13)]:
        lines.append(f'    <rect x="{cx}" y="{cy}" width="12" height="12" fill="#0b0e18" />')
        lines.append(f'    <rect x="{cx + 1}" y="{cy + 1}" width="10" height="10" fill="#ca8a04" />')
        lines.append(f'    <rect x="{cx + 2}" y="{cy + 2}" width="8" height="8" fill="#facc15" />')
        lines.append(f'    <rect x="{cx + 4}" y="{cy + 4}" width="4" height="4" fill="{corner_col}" />')
        lines.append(f'    <rect x="{cx + 5}" y="{cy + 5}" width="2" height="2" fill="#ffffff" />')

    return "\n".join(lines)


def render_banner_svg(holiday: str | None = None) -> str:
    hol_key, theme = get_theme(holiday)
    border = theme["border"]
    corner = theme["corner"]
    tag = theme["tag"]
    tag_col = theme["tag_color"]

    if not os.path.exists(BASE_PNG_PATH):
        raise FileNotFoundError(
            f"Missing {BASE_PNG_PATH}. Run scripts/build_citadel_art.py first."
        )

    with open(BASE_PNG_PATH, "rb") as f:
        b64_png = base64.b64encode(f.read()).decode("ascii")

    border_svg = build_gothic_border(border, corner)

    # Armored Sir Saba Banana Knight standing at the bottom-center of the sunlit castle steps!
    # Courtyard steps sit around y=403..438; Sir Saba stands proudly at x=412..468, y=378..424
    knight_svg = grid_to_rects(SIR_SABA_GRID, KNIGHT_PALETTE, ox=412, oy=376, px=2)

    # Exact SVG centers of the 4 forged-iron medieval wall lanterns in citadel_pixel_art.png
    # Logical (55, 85), (88, 86), (199, 86), (232, 85) -> SVG = (8 + lx*3 + 1.5, 40 + ly*3 + 1.5)
    lantern_coords = [
        (174, 296, 52, "lanternA"),
        (273, 299, 64, "lanternB"),
        (606, 299, 64, "lanternA"),
        (705, 296, 52, "lanternB"),
    ]
    lantern_halos = "\n".join(
        f'    <circle cx="{cx}" cy="{cy}" r="{rad}" fill="url(#lanternWarm)" class="{cls}" />'
        for cx, cy, rad, cls in lantern_coords
    )
    lantern_cores = "\n".join(
        f'      <rect x="{cx - 4}" y="{cy - 4}" width="8" height="8" fill="#fef9c3" fill-opacity="0.72" class="{cls}" />'
        for cx, cy, _, cls in lantern_coords
    )

    # Holiday-synced castle flourishes (Pasko Parol tucked cleanly on the lintel above main arch + lights + snow!)
    holiday_overlay = ""
    if hol_key == "christmas":
        parol_svg = grid_to_rects(PAROL_GRID, PAROL_PAL, ox=429, oy=236, px=2)
        lights = []
        lcols = ["#f43f5e", "#facc15", "#4ade80", "#38bdf8"]
        for i, lx in enumerate(range(308, 574, 18)):
            lights.append(f'      <rect x="{lx}" y="232" width="4" height="4" fill="{lcols[i % 4]}" />')
        lights_str = "\n".join(lights)
        holiday_overlay = f'''    <!-- Pasko Parol Star Lantern Suspended Beneath the Central Keep Entablature -->
    <g shape-rendering="crispEdges" class="parolGlow">
      <rect x="439" y="231" width="2" height="6" fill="#facc15" />
{parol_svg}
    </g>
    <!-- Festive Twinkling Battlement Fairy Lights -->
    <g shape-rendering="crispEdges" class="tw1">
{lights_str}
    </g>
    <!-- Soft Drifting Starlight Snowflakes in the Sunlit Courtyard -->
    <g shape-rendering="crispEdges" class="snowFall" fill="#ffffff" fill-opacity="0.72">
      <rect x="128" y="88" width="3" height="3" /><rect x="242" y="132" width="2" height="2" />
      <rect x="356" y="74" width="3" height="3" /><rect x="524" y="82" width="2" height="2" />
      <rect x="644" y="118" width="3" height="3" /><rect x="752" y="96" width="2" height="2" />
      <rect x="392" y="186" width="2" height="2" /><rect x="496" y="204" width="3" height="3" />
    </g>'''
    elif hol_key == "new_year":
        holiday_overlay = '''    <!-- New Year Golden Starburst Sparks Over Castle Sky -->
    <g shape-rendering="crispEdges" class="tw1" fill="#fef08a">
      <rect x="382" y="72" width="4" height="4" /><rect x="372" y="72" width="4" height="4" />
      <rect x="392" y="72" width="4" height="4" /><rect x="382" y="62" width="4" height="4" />
      <rect x="382" y="82" width="4" height="4" />
    </g>
    <g shape-rendering="crispEdges" class="tw2" fill="#38bdf8">
      <rect x="502" y="68" width="4" height="4" /><rect x="492" y="68" width="4" height="4" />
      <rect x="512" y="68" width="4" height="4" /><rect x="502" y="58" width="4" height="4" />
      <rect x="502" y="78" width="4" height="4" />
    </g>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SVG_W} {SVG_H}" width="{SVG_W}" height="{SVG_H}" role="img" aria-label="Welcome to Pinakro's Realm — 32-bit Pixel-Art Medieval Castle Courtyard Entrance">
  <defs>
    <radialGradient id="lanternWarm" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fef08a" stop-opacity="0.52" />
      <stop offset="42%" stop-color="#f59e0b" stop-opacity="0.22" />
      <stop offset="100%" stop-color="#1e293b" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="courtyardSun" x1="0.3" y1="0" x2="0.7" y2="1">
      <stop offset="0%" stop-color="#fef9c3" stop-opacity="0.16" />
      <stop offset="55%" stop-color="#fde68a" stop-opacity="0.06" />
      <stop offset="100%" stop-color="#fde68a" stop-opacity="0" />
    </linearGradient>
    <clipPath id="courtyardClip">
      <rect x="8" y="40" width="864" height="468" />
    </clipPath>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      .pixelArt {{
        image-rendering: -moz-crisp-edges;
        image-rendering: -webkit-crisp-edges;
        image-rendering: pixelated;
        image-rendering: crisp-edges;
      }}
      @keyframes lanternFlicker {{
        0%, 100% {{ opacity: 0.96; transform: scale(1); }}
        35% {{ opacity: 0.78; transform: scale(0.95); }}
        70% {{ opacity: 1.00; transform: scale(1.04); }}
      }}
      @keyframes knightIdle {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-2px); }}
      }}
      @keyframes bubbleFloat {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-2px); }}
      }}
      @keyframes moteDrift {{
        0% {{ transform: translate(0px, 14px); opacity: 0; }}
        25% {{ opacity: 0.85; }}
        80% {{ opacity: 0.65; }}
        100% {{ transform: translate(12px, -24px); opacity: 0; }}
      }}
      @keyframes leafFloat {{
        0% {{ transform: translate(0px, -14px) rotate(0deg); opacity: 0; }}
        20% {{ opacity: 0.90; }}
        85% {{ opacity: 0.75; }}
        100% {{ transform: translate(26px, 52px) rotate(110deg); opacity: 0; }}
      }}
      @keyframes snowDrift {{
        0% {{ transform: translate(0px, -16px); opacity: 0; }}
        20% {{ opacity: 0.85; }}
        85% {{ opacity: 0.65; }}
        100% {{ transform: translate(14px, 42px); opacity: 0; }}
      }}
      @keyframes twinkle {{
        0%, 100% {{ opacity: 0.95; }}
        50% {{ opacity: 0.42; }}
      }}
      @keyframes statusDot {{
        0%, 49% {{ fill: #facc15; }}
        50%, 100% {{ fill: #38bdf8; }}
      }}

      .lanternA {{ animation: lanternFlicker 1.9s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      .lanternB {{ animation: lanternFlicker 2.3s ease-in-out -0.8s infinite; transform-box: fill-box; transform-origin: center; }}
      .sirSaba {{ animation: knightIdle 1.8s steps(2, end) infinite; }}
      .greetingBubble {{ animation: bubbleFloat 2.4s ease-in-out infinite; }}
      .mote1 {{ animation: moteDrift 4.6s linear infinite; }}
      .mote2 {{ animation: moteDrift 5.4s linear -2.1s infinite; }}
      .leafA {{ animation: leafFloat 6.6s linear infinite; }}
      .leafB {{ animation: leafFloat 7.8s linear -3.1s infinite; }}
      .snowFall {{ animation: snowDrift 5.8s linear infinite; }}
      .parolGlow {{ animation: twinkle 2.2s ease-in-out infinite; }}
      .tw1 {{ animation: twinkle 2.0s steps(2, end) infinite; }}
      .tw2 {{ animation: twinkle 2.8s steps(2, end) -0.9s infinite; }}
      .gateLed {{ animation: statusDot 2.0s steps(1, end) infinite; }}
    </style>
  </defs>

  <!-- Crisp dark outer contrast halo for GitHub Light Mode -->
  <rect x="0" y="0" width="{SVG_W}" height="{SVG_H}" fill="#0d1117" />

  <!-- Clipped 32-Bit Pixel-Art Medieval Castle Courtyard Scene -->
  <g clip-path="url(#courtyardClip)">
    <!-- 288x156 Crisp Nearest-Neighbor Pixel-Art Castle Courtyard (px=3 -> 864x468) -->
    <image class="pixelArt" x="8" y="40" width="864" height="468" preserveAspectRatio="none"
           href="data:image/png;base64,{b64_png}" />

    <!-- Subtle Slanting Sunbeams Pouring Into the Castle Courtyard Plaza -->
    <polygon points="318,40 446,40 538,448 336,448" fill="url(#courtyardSun)" />
    <polygon points="458,40 562,40 620,448 512,448" fill="url(#courtyardSun)" />

    <!-- 4 Warm Flickering Medieval Wall Lantern Glow Halos -->
{lantern_halos}

    <!-- Flickering Lantern Flame Core Highlights -->
    <g shape-rendering="crispEdges">
{lantern_cores}
      <!-- Floating Sunlit Golden Dust Motes and Drifting Ivy Leaves -->
      <g class="mote1" fill="#fef08a">
        <rect x="334" y="346" width="3" height="3" /><rect x="488" y="328" width="3" height="3" />
        <rect x="556" y="366" width="2" height="2" />
      </g>
      <g class="mote2" fill="#e0f2fe">
        <rect x="366" y="294" width="2" height="2" /><rect x="518" y="274" width="3" height="3" />
        <rect x="444" y="316" width="2" height="2" />
      </g>
      <g class="leafA" fill="#4ade80">
        <rect x="244" y="138" width="4" height="3" /><rect x="614" y="164" width="4" height="3" />
      </g>
      <g class="leafB" fill="#86efac">
        <rect x="318" y="198" width="3" height="3" /><rect x="548" y="218" width="4" height="3" />
      </g>
    </g>

    <!-- Holiday-Synced Courtyard Decorations (Pasko Parol / Lights / Snow) -->
{holiday_overlay}

    <!-- Armored Sir Saba Banana Knight Standing Guard at the Sunlit Castle Steps -->
    <g shape-rendering="crispEdges" class="sirSaba">
      <!-- Crisp Ground Contact Shadow on the Sunlit Steps -->
      <rect x="424" y="421" width="32" height="4" fill="#0b101d" fill-opacity="0.58" />
{knight_svg}
    </g>

    <!-- Compact Medieval Greeting Scroll Beside Sir Saba -->
    <g shape-rendering="crispEdges" class="greetingBubble">
      <rect x="466" y="340" width="118" height="22" fill="#0d1324" fill-opacity="0.92" stroke="#facc15" stroke-width="1.5" />
      <rect x="469" y="343" width="112" height="16" fill="none" stroke="#3b82f6" stroke-width="1" />
      <rect x="472" y="362" width="6" height="4" fill="#facc15" />
      <rect x="474" y="360" width="4" height="4" fill="#0d1324" />
    </g>

    <!-- AAA 32-Bit RPG Illuminated Crest Plaque Anchored Cleanly on the Foreground Plaza -->
    <g shape-rendering="crispEdges">
      <!-- Stepped Gilded Wing Brackets -->
      <rect x="248" y="452" width="12" height="30" fill="#10182b" fill-opacity="0.94" stroke="#ca8a04" stroke-width="1.5" />
      <rect x="620" y="452" width="12" height="30" fill="#10182b" fill-opacity="0.94" stroke="#ca8a04" stroke-width="1.5" />
      <rect x="242" y="461" width="6" height="12" fill="#ca8a04" />
      <rect x="632" y="461" width="6" height="12" fill="#ca8a04" />
      <!-- Central Royal Obsidian-Sapphire-Gold Plaque -->
      <rect x="260" y="438" width="360" height="58" fill="#0a0f1e" fill-opacity="0.92" stroke="#facc15" stroke-width="2" />
      <rect x="265" y="443" width="350" height="48" fill="none" stroke="#3b82f6" stroke-width="1.5" />
      <!-- Ornate Gold Corner Rivets -->
      <rect x="265" y="443" width="5" height="5" fill="#facc15" />
      <rect x="610" y="443" width="5" height="5" fill="#facc15" />
      <rect x="265" y="486" width="5" height="5" fill="#facc15" />
      <rect x="610" y="486" width="5" height="5" fill="#facc15" />
    </g>
  </g>

  <!-- Terminal Header Bar & Carved Medieval Gothic Outer Frame -->
  <g shape-rendering="crispEdges">
    <rect x="8" y="8" width="864" height="30" fill="#0e1424" />
    <rect x="8" y="38" width="864" height="2" fill="#ca8a04" />
    <rect x="20" y="17" width="12" height="12" fill="#dc2626" />
    <rect x="40" y="17" width="12" height="12" fill="#facc15" />
    <rect x="60" y="17" width="12" height="12" fill="#3b82f6" />
    <rect x="748" y="19" width="8" height="8" class="gateLed" />

    <!-- Carved Medieval Castle Stone and Antique Gold Gothic Outer Frame -->
{border_svg}
  </g>

  <!-- Title Bar Text -->
  <text x="86" y="28" class="mono" font-size="12.5" font-weight="700" fill="#dbeafe">pinakro@adnu:~/citadel — ./enter_realm.sh</text>
  <text x="858" y="28" text-anchor="end" class="mono" font-size="11.5" font-weight="800" fill="{tag_col}">[{tag}]</text>

  <!-- Sir Saba Greeting Speech Text -->
  <text x="525" y="354" text-anchor="middle" class="mono greetingBubble" font-size="8.4" font-weight="800" fill="#fef08a">WELCOME, TRAVELER!</text>

  <!-- Grand RPG Crest Plaque Typography (Zero Repeated Bio!) -->
  <text x="440" y="454" text-anchor="middle" class="mono" font-size="8.8" font-weight="800" fill="#93c5fd">✦  ENTER THE SANCTUM OF  ✦</text>
  <text x="442" y="478" text-anchor="middle" class="mono" font-size="24" font-weight="900" letter-spacing="6" fill="#1e3a8a">PINAKRO</text>
  <text x="440" y="476" text-anchor="middle" class="mono" font-size="24" font-weight="900" letter-spacing="6" fill="#fef08a">PINAKRO</text>
  <text x="440" y="489" text-anchor="middle" class="mono" font-size="8.2" font-weight="700" fill="#cbd5e1">GARDEN · RUINS · DRAGON · STYX · COSMOS · SHRINE · FLEET</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render 32-bit Pixel-Art Medieval Castle Courtyard banner.svg.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(BANNER_SVG_PATH), exist_ok=True)
    with open(BANNER_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_banner_svg(args.holiday))
    hol, _ = get_theme(args.holiday)
    print(f"Rendered 32-bit Castle Courtyard banner.svg (holiday={hol}).")


if __name__ == "__main__":
    main()
