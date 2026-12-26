#!/usr/bin/env python3
"""
Generates a self-hosted, high-definition animated pixel-art SVG of the
IJN Battleship Yamato (assets/yamato.svg) sailing gloriously through the
Pacific Ocean with all six 46cm main guns elevated skyward:
  - Embeds the historically accurate, text-free 288x156 HD pixel-art asset
    (scripts/yamato_pixel_art.png) inline via data URI with crisp nearest-neighbor
    pixel rendering (px=3 -> 864x468px) — zero external dependencies or network calls
  - Live animated sailing motion: heavy 72,000-ton ship pitch & ocean heave,
    rushing whitewater hull wake & foreground ocean foam crests racing aft along
    the waterline, exploding bow-wave spray plumes, continuously billowing funnel
    smoke clouds, drifting sky cloud wisps, and gliding Pacific seabirds
  - Armored naval steel & polished brass riveted outer frame with light-mode rim
"""
import argparse
import base64
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, get_theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_PNG_PATH = os.path.join(ROOT, "scripts", "yamato_pixel_art.png")
YAMATO_SVG_PATH = os.path.join(ROOT, "assets", "yamato.svg")

SVG_W = 880
SVG_H = 516  # 40px bridge title bar + 468px (288x156 @ px=3) HD pixel scene + 8px bottom armor rim


def build_naval_border() -> str:
    """Renders an armored Imperial Battleship Steel & Polished Naval Brass outer frame."""
    h = SVG_H
    lines = ['    <!-- Armored Battleship Steel & Naval Brass Outer Frame -->']
    lines.extend([
        f'    <rect x="1" y="1" width="878" height="7" fill="#1e293b" />',
        f'    <rect x="1" y="{h - 8}" width="878" height="7" fill="#1e293b" />',
        f'    <rect x="1" y="1" width="7" height="{h - 2}" fill="#1e293b" />',
        f'    <rect x="872" y="1" width="7" height="{h - 2}" fill="#1e293b" />',

        # Polished Naval Brass inlay rails
        f'    <rect x="12" y="3" width="856" height="2" fill="#ca8a04" />',
        f'    <rect x="12" y="{h - 5}" width="856" height="2" fill="#ca8a04" />',
        f'    <rect x="3" y="12" width="2" height="{h - 24}" fill="#ca8a04" />',
        f'    <rect x="875" y="12" width="2" height="{h - 24}" fill="#ca8a04" />',

        # Crisp inner steel bevel
        f'    <rect x="7" y="7" width="866" height="1" fill="#475569" />',
        f'    <rect x="7" y="{h - 8}" width="866" height="1" fill="#475569" />',
        f'    <rect x="7" y="7" width="1" height="{h - 14}" fill="#475569" />',
        f'    <rect x="872" y="7" width="1" height="{h - 14}" fill="#475569" />',
    ])

    for rx in range(52, 840, 64):
        lines.append(f'    <rect x="{rx}" y="2" width="4" height="4" fill="#facc15" />')
        lines.append(f'    <rect x="{rx + 1}" y="2" width="2" height="2" fill="#fef08a" />')
        lines.append(f'    <rect x="{rx}" y="{h - 6}" width="4" height="4" fill="#facc15" />')
        lines.append(f'    <rect x="{rx + 1}" y="{h - 6}" width="2" height="2" fill="#fef08a" />')

    for cx, cy in [(1, 1), (869, 1), (1, h - 11), (869, h - 11)]:
        lines.append(f'    <rect x="{cx}" y="{cy}" width="10" height="10" fill="#0f172a" />')
        lines.append(f'    <rect x="{cx + 1}" y="{cy + 1}" width="8" height="8" fill="#ca8a04" />')
        lines.append(f'    <rect x="{cx + 2}" y="{cy + 2}" width="6" height="6" fill="#facc15" />')
        lines.append(f'    <rect x="{cx + 4}" y="{cy + 4}" width="2" height="2" fill="#fefce8" />')

    return "\n".join(lines)


def build_sailing_layers() -> str:
    """Builds crisp px=3 pixel-art animated overlays that bring the Yamato to life sailing at 27 knots:
      - Continuously rushing whitewater hull wake streaks sliding aft along the waterline
      - Racing foreground ocean wave foam crests sweeping past the hull
      - Exploding whitewater bow-wave spray plumes arcing upward & backward off the prow
      - Continuously rising & drifting billowing charcoal funnel smoke puffs
      - Subtle drifting sunlit cloud wisps & gliding Pacific seabirds
    """
    out = []

    # 1. RUSHING HULL WAKE STREAKS (aligned cleanly on the water surface just below Yamato's keel:
    # bow cutwater (250, 488) -> stern waterline (820, 380))
    wake_groups = [
        ("wakeRush1", [
            (264, 486, 36, 3, "#ffffff", 0.78), (324, 475, 48, 3, "#e0f2fe", 0.72),
            (408, 459, 45, 3, "#ffffff", 0.68), (516, 439, 54, 3, "#cbd5e1", 0.64),
            (636, 416, 45, 3, "#e0f2fe", 0.60), (738, 396, 39, 3, "#ffffff", 0.56),
        ]),
        ("wakeRush2", [
            (291, 482, 42, 3, "#e0f2fe", 0.74), (372, 467, 51, 3, "#ffffff", 0.68),
            (468, 449, 45, 3, "#e0f2fe", 0.64), (582, 427, 48, 3, "#ffffff", 0.60),
            (696, 405, 42, 3, "#cbd5e1", 0.56),
        ]),
        ("wakeRush3", [
            (258, 494, 33, 3, "#f8fafc", 0.66), (348, 478, 42, 3, "#ffffff", 0.64),
            (450, 459, 48, 3, "#e0f2fe", 0.60), (564, 437, 42, 3, "#ffffff", 0.58),
            (678, 415, 45, 3, "#e0f2fe", 0.54),
        ]),
    ]
    out.append('    <!-- Rushing Whitewater Hull Wake & Churning Sea Crests Racing Aft -->')
    for cls, strips in wake_groups:
        out.append(f'    <g class="{cls}">')
        for sx, sy, sw, sh, col, op in strips:
            out.append(f'      <rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{col}" fill-opacity="{op}" />')
            out.append(f'      <rect x="{sx + 6}" y="{sy - 3}" width="{max(9, sw // 2)}" height="3" fill="#ffffff" fill-opacity="{op * 0.85:.2f}" />')
        out.append('    </g>')

    # 2. FOREGROUND OCEAN SWELL FOAM STREAKS RACING PAST THE HULL (lower-right choppy Pacific!)
    sea_groups = [
        ("seaRush1", [
            (318, 500, 54, 3, "#e0f2fe", 0.68), (438, 482, 66, 3, "#cbd5e1", 0.64),
            (570, 458, 60, 3, "#ffffff", 0.66), (702, 431, 57, 3, "#e0f2fe", 0.62),
            (796, 410, 48, 3, "#ffffff", 0.56), (504, 502, 63, 3, "#bae6fd", 0.62),
            (648, 479, 57, 3, "#e0f2fe", 0.62), (768, 452, 54, 3, "#ffffff", 0.58),
        ]),
        ("seaRush2", [
            (378, 494, 48, 3, "#ffffff", 0.64), (510, 470, 57, 3, "#bae6fd", 0.60),
            (636, 443, 63, 3, "#e0f2fe", 0.62), (750, 419, 51, 3, "#ffffff", 0.58),
            (582, 497, 60, 3, "#cbd5e1", 0.58), (720, 470, 54, 3, "#e0f2fe", 0.60),
            (114, 490, 42, 3, "#e0f2fe", 0.44), (186, 500, 36, 3, "#ffffff", 0.46),
        ]),
    ]
    for cls, strips in sea_groups:
        out.append(f'    <g class="{cls}">')
        for sx, sy, sw, sh, col, op in strips:
            out.append(f'      <rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{col}" fill-opacity="{op}" />')
        out.append('    </g>')

    # 3. EXPLODING CRASHING BOW WAVE SPRAY PLUMES (crisp fine px=3 spray erupting at the prow cutwater!)
    sprays = [
        ("bowSpray1", [
            (237, 474, 6, 6), (249, 462, 6, 6), (261, 453, 6, 3), (273, 459, 6, 6),
            (285, 468, 6, 3), (252, 450, 3, 3), (267, 444, 3, 3), (279, 456, 3, 3),
        ]),
        ("bowSpray2", [
            (243, 468, 6, 6), (258, 456, 6, 6), (270, 450, 6, 3), (279, 462, 6, 6),
            (246, 453, 3, 3), (264, 441, 3, 3), (291, 465, 3, 3), (231, 477, 6, 3),
        ]),
        ("bowSpray3", [
            (252, 465, 6, 6), (264, 456, 6, 6), (276, 447, 6, 3), (288, 459, 6, 6),
            (255, 447, 3, 3), (273, 438, 3, 3), (297, 462, 3, 3),
        ]),
    ]
    out.append('    <!-- Exploding Whitewater Bow Spray Plumes -->')
    for cls, drops in sprays:
        out.append(f'    <g class="{cls}">')
        for dx, dy, dw, dh in drops:
            out.append(f'      <rect x="{dx}" y="{dy}" width="{dw}" height="{dh}" fill="#f8fafc" fill-opacity="0.82" />')
            out.append(f'      <rect x="{dx}" y="{dy}" width="3" height="3" fill="#ffffff" />')
        out.append('    </g>')

    # 4. CONTINUOUSLY BILLOWING FUNNEL SMOKE PUFFS (streaming up-right from the raked smokestack!)
    smoke_puffs = [
        ("smokeStream1", [
            (606, 138, 24, 18, "#1f2226", 0.55), (624, 123, 30, 21, "#2a2d32", 0.50),
            (648, 105, 36, 24, "#35393f", 0.45), (675, 87, 39, 24, "#40454c", 0.40),
        ]),
        ("smokeStream2", [
            (612, 132, 27, 18, "#25282c", 0.52), (636, 114, 33, 21, "#30343a", 0.48),
            (660, 96, 39, 24, "#3b4047", 0.42), (687, 78, 42, 24, "#4b5159", 0.36),
        ]),
        ("smokeStream3", [
            (618, 126, 24, 18, "#1c1e22", 0.50), (642, 108, 30, 21, "#2b2f35", 0.46),
            (669, 90, 36, 24, "#383d44", 0.40),
        ]),
    ]
    out.append('    <!-- Continuously Billowing Funnel Smoke Plumes -->')
    for cls, puffs in smoke_puffs:
        out.append(f'    <g class="{cls}">')
        for px, py, pw, ph, col, op in puffs:
            out.append(f'      <rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="{col}" fill-opacity="{op}" />')
            out.append(f'      <rect x="{px + 6}" y="{py - 3}" width="{pw - 12}" height="3" fill="{col}" fill-opacity="{op * 0.85:.2f}" />')
            out.append(f'      <rect x="{px + 6}" y="{py + ph}" width="{pw - 12}" height="3" fill="{col}" fill-opacity="{op * 0.85:.2f}" />')
        out.append('    </g>')

    # 5. DISTANT SOARING PACIFIC SEABIRDS & GOLDEN BOW CREST GLINT
    out.append('    <!-- Gliding Pacific Seabirds -->')
    out.append('    <g class="gull1" fill="#e0f2fe">')
    out.append('      <rect x="132" y="120" width="6" height="3" /><rect x="138" y="123" width="6" height="3" /><rect x="144" y="120" width="6" height="3" />')
    out.append('    </g>')
    out.append('    <g class="gull2" fill="#f8fafc">')
    out.append('      <rect x="204" y="96" width="6" height="3" /><rect x="210" y="99" width="3" height="3" /><rect x="213" y="96" width="6" height="3" />')
    out.append('    </g>')
    # Subtle animated sunlit glint on the Golden Imperial Chrysanthemum Bow Crest!
    out.append('    <g class="crestGlint">')
    out.append('      <rect x="173" y="355" width="3" height="9" fill="#fef9c3" />')
    out.append('      <rect x="170" y="358" width="9" height="3" fill="#fef9c3" />')
    out.append('      <rect x="173" y="358" width="3" height="3" fill="#ffffff" />')
    out.append('    </g>')

    return "\n".join(out)


def render_yamato_svg(holiday: str | None = None) -> str:
    _, _theme = get_theme(holiday)

    with open(BASE_PNG_PATH, "rb") as f:
        b64_png = base64.b64encode(f.read()).decode("ascii")

    border_svg = build_naval_border()
    sailing_svg = build_sailing_layers()

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SVG_W} {SVG_H}" width="{SVG_W}" height="{SVG_H}" role="img" aria-label="High-Definition Pixel Art of Battleship Yamato Sailing Gloriously Through the Pacific">
  <defs>
    <clipPath id="seaClip">
      <rect x="8" y="40" width="864" height="468" />
    </clipPath>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      /* Heavy 72,000-ton battleship heroic ocean heave and slight pitch into oncoming Pacific swells */
      @keyframes shipSailHeave {{
        0%, 100% {{ transform: translate(0px, 0px) rotate(0deg) scale(1.032); }}
        35% {{ transform: translate(-4px, 3px) rotate(-0.35deg) scale(1.032); }}
        70% {{ transform: translate(2px, -3px) rotate(0.25deg) scale(1.032); }}
      }}
      /* Whitewater hull wake rushing rapidly aft (+x, -y) along the exact angled waterline! */
      @keyframes wakeSlide {{
        0% {{ transform: translate(-48px, 10px); opacity: 0; }}
        18% {{ opacity: 0.95; }}
        82% {{ opacity: 0.85; }}
        100% {{ transform: translate(84px, -17px); opacity: 0; }}
      }}
      /* Foreground ocean wave crests speeding diagonally past the ship */
      @keyframes seaSlide {{
        0% {{ transform: translate(-54px, 12px); opacity: 0; }}
        20% {{ opacity: 0.88; }}
        80% {{ opacity: 0.78; }}
        100% {{ transform: translate(96px, -22px); opacity: 0; }}
      }}
      /* Violent whitewater bow spray bursting upward and sweeping back in the sea wind */
      @keyframes sprayBurst {{
        0% {{ transform: translate(0px, 10px) scale(0.85); opacity: 0; }}
        25% {{ transform: translate(-4px, -4px) scale(1.0); opacity: 0.95; }}
        65% {{ transform: translate(12px, -14px) scale(1.08); opacity: 0.75; }}
        100% {{ transform: translate(28px, -10px) scale(1.12); opacity: 0; }}
      }}
      /* Billowing dark funnel smoke pouring continuously up-right into the Pacific breeze */
      @keyframes smokePlume {{
        0% {{ transform: translate(-18px, 18px) scale(0.85); opacity: 0; }}
        20% {{ opacity: 0.92; }}
        75% {{ opacity: 0.72; }}
        100% {{ transform: translate(78px, -54px) scale(1.18); opacity: 0; }}
      }}
      @keyframes gullFly {{
        0% {{ transform: translate(0px, 0px); opacity: 0.85; }}
        50% {{ transform: translate(34px, -8px); opacity: 1; }}
        100% {{ transform: translate(68px, -2px); opacity: 0.85; }}
      }}
      @keyframes crestSparkle {{
        0%, 62%, 100% {{ opacity: 0; }}
        74%, 84% {{ opacity: 1; }}
      }}
      @keyframes bridgeLed {{
        0%, 49% {{ fill: #facc15; }}
        50%, 100% {{ fill: #38bdf8; }}
      }}

      .yamatoShip {{
        animation: shipSailHeave 4.8s ease-in-out infinite;
        transform-origin: 440px 280px;
      }}
      .wakeRush1 {{ animation: wakeSlide 1.8s linear infinite; }}
      .wakeRush2 {{ animation: wakeSlide 1.8s linear -0.6s infinite; }}
      .wakeRush3 {{ animation: wakeSlide 1.8s linear -1.2s infinite; }}
      .seaRush1 {{ animation: seaSlide 2.2s linear infinite; }}
      .seaRush2 {{ animation: seaSlide 2.2s linear -1.1s infinite; }}
      .bowSpray1 {{ animation: sprayBurst 1.5s ease-out infinite; transform-origin: 260px 448px; }}
      .bowSpray2 {{ animation: sprayBurst 1.5s ease-out -0.5s infinite; transform-origin: 260px 448px; }}
      .bowSpray3 {{ animation: sprayBurst 1.5s ease-out -1.0s infinite; transform-origin: 260px 448px; }}
      .smokeStream1 {{ animation: smokePlume 3.6s linear infinite; transform-origin: 640px 115px; }}
      .smokeStream2 {{ animation: smokePlume 3.6s linear -1.2s infinite; transform-origin: 640px 115px; }}
      .smokeStream3 {{ animation: smokePlume 3.6s linear -2.4s infinite; transform-origin: 640px 115px; }}
      .gull1 {{ animation: gullFly 7.5s ease-in-out infinite alternate; }}
      .gull2 {{ animation: gullFly 9.2s ease-in-out -2.4s infinite alternate; }}
      .crestGlint {{ animation: crestSparkle 4.0s steps(2, end) infinite; }}
      .navLed {{ animation: bridgeLed 2.0s steps(1, end) infinite; }}
    </style>
  </defs>

  <!-- Crisp dark outer contrast rim for GitHub Light Mode -->
  <rect x="0" y="0" width="{SVG_W}" height="{SVG_H}" fill="#0d1117" />

  <!-- Clipped High-Definition Pixel Art Yamato Sailing Scene -->
  <g clip-path="url(#seaClip)">
    <!-- Historically Accurate 288x156 HD Pixel Art Yamato (rendered razor-sharp at 3x nearest-neighbor) -->
    <g class="yamatoShip">
      <image x="8" y="40" width="864" height="468" href="data:image/png;base64,{b64_png}" preserveAspectRatio="none" style="image-rendering: pixelated; image-rendering: crisp-edges;" />
    </g>

    <!-- Crisp px=3 Animated Sailing Effects: Rushing Wake, Bow Spray, Funnel Smoke & Seabirds -->
    <g shape-rendering="crispEdges">
{sailing_svg}
    </g>
  </g>

  <g shape-rendering="crispEdges">
    <!-- Naval Bridge Title Bar -->
    <rect x="8" y="8" width="864" height="30" fill="#0e1726" />
    <rect x="8" y="38" width="864" height="2" fill="#ca8a04" />
    <rect x="20" y="17" width="12" height="12" fill="#dc2626" />
    <rect x="40" y="17" width="12" height="12" fill="#facc15" />
    <rect x="60" y="17" width="12" height="12" fill="#38bdf8" />
    <rect x="668" y="19" width="8" height="8" class="navLed" />

    <!-- Armored Naval Steel & Brass Outer Frame -->
{border_svg}
  </g>

  <!-- Title Bar Text (Zero text anywhere on the ship's sky/ocean background!) -->
  <text x="86" y="28" class="mono" font-size="12.5" font-weight="700" fill="#cbd5e1">pinakro@adnu:~/pacific — ./yamato.sh --full-ahead</text>
  <text x="858" y="28" text-anchor="end" class="mono" font-size="11.5" font-weight="800" fill="#facc15">[46CM SALVO · FULL AHEAD]</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render High-Definition Animated Pixel Art Yamato SVG.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(YAMATO_SVG_PATH), exist_ok=True)
    with open(YAMATO_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_yamato_svg(args.holiday))
    hol, _ = get_theme(args.holiday)
    print(f"Rendered accurate HD Pixel Art sailing Yamato yamato.svg (holiday={hol}).")


if __name__ == "__main__":
    main()
