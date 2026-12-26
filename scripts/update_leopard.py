#!/usr/bin/env python3
"""
Generates a self-hosted, high-definition animated pixel-art SVG of the
Leopard 2A7 Main Battle Tank (assets/leopard.svg) charging across a sandy
proving ground:
  - Embeds the historically exact 288x156 HD pixel-art asset
    (scripts/leopard_pixel_art.png) inline via data URI with crisp nearest-neighbor
    pixel rendering (px=3 -> 864x468px) — zero external requests
  - Subtle authentic armored vehicle motion: heavy 66-ton suspension rumble,
    billowing sandy tread dust plumes kicking up behind the rear tracks,
    subtle warm tactical headlight glints & commander PERI thermal optic ping
  - Armored NATO Olive-Drab & Gunmetal Steel riveted frame matching yamato.svg
"""
import argparse
import base64
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, get_theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_PNG_PATH = os.path.join(ROOT, "scripts", "leopard_pixel_art.png")
LEOPARD_SVG_PATH = os.path.join(ROOT, "assets", "leopard.svg")

SVG_W = 880
SVG_H = 516  # Matches yamato.svg exact 880x516 dimensions


def build_armor_border() -> str:
    """Renders an armored NATO Olive-Drab & Dark Gunmetal Steel frame with tactical brass bolts."""
    h = SVG_H
    lines = ['    <!-- Armored NATO Olive-Drab and Gunmetal Steel Outer Frame -->']
    lines.extend([
        f'    <rect x="1" y="1" width="878" height="7" fill="#1c231c" />',
        f'    <rect x="1" y="{h - 8}" width="878" height="7" fill="#1c231c" />',
        f'    <rect x="1" y="1" width="7" height="{h - 2}" fill="#1c231c" />',
        f'    <rect x="872" y="1" width="7" height="{h - 2}" fill="#1c231c" />',

        # Olive-drab & bronze armor trim rails
        f'    <rect x="12" y="3" width="856" height="2" fill="#65a30d" />',
        f'    <rect x="12" y="{h - 5}" width="856" height="2" fill="#65a30d" />',
        f'    <rect x="3" y="12" width="2" height="{h - 24}" fill="#65a30d" />',
        f'    <rect x="875" y="12" width="2" height="{h - 24}" fill="#65a30d" />',

        # Inner dark steel bevel
        f'    <rect x="7" y="7" width="866" height="1" fill="#3f4d3b" />',
        f'    <rect x="7" y="{h - 8}" width="866" height="1" fill="#3f4d3b" />',
        f'    <rect x="7" y="7" width="1" height="{h - 14}" fill="#3f4d3b" />',
        f'    <rect x="872" y="7" width="1" height="{h - 14}" fill="#3f4d3b" />',
    ])

    # Armored bolt rivets along top & bottom rails
    for rx in range(52, 840, 64):
        lines.append(f'    <rect x="{rx}" y="2" width="4" height="4" fill="#d97706" />')
        lines.append(f'    <rect x="{rx + 1}" y="2" width="2" height="2" fill="#fef08a" />')
        lines.append(f'    <rect x="{rx}" y="{h - 6}" width="4" height="4" fill="#d97706" />')
        lines.append(f'    <rect x="{rx + 1}" y="{h - 6}" width="2" height="2" fill="#fef08a" />')

    # Heavy tactical corner armor studs
    for cx, cy in [(1, 1), (869, 1), (1, h - 11), (869, h - 11)]:
        lines.append(f'    <rect x="{cx}" y="{cy}" width="10" height="10" fill="#0d120e" />')
        lines.append(f'    <rect x="{cx + 1}" y="{cy + 1}" width="8" height="8" fill="#4d7c0f" />')
        lines.append(f'    <rect x="{cx + 2}" y="{cy + 2}" width="6" height="6" fill="#a3e635" />')
        lines.append(f'    <rect x="{cx + 4}" y="{cy + 4}" width="2" height="2" fill="#ecfccb" />')

    return "\n".join(lines)


def build_tank_effects() -> str:
    """Builds subtle crisp px=3 pixel-art armored action overlays:
      - Rolling sandy dust plumes kicking up behind the rear left & right tracks
      - Crisp flying grit/sand particles tossed by the churning cleats
      - Subtle glowing warm tactical headlight glints and PERI thermal optic glint
    """
    out = []

    # 1. BILLOWING SANDY DUST CLOUDS KICKING UP BEHIND THE REAR TRACKS (left & right treads)
    dust_groups = [
        ("dustPlume1", [
            (20, 398, 24, 15, "#d6b892", 0.42), (44, 380, 27, 18, "#cbb08a", 0.36),
            (68, 416, 30, 15, "#e2c8a4", 0.38), (12, 344, 21, 15, "#d6b892", 0.30),
            (748, 444, 24, 12, "#cbb08a", 0.36), (780, 434, 21, 12, "#d6b892", 0.32),
        ]),
        ("dustPlume2", [
            (32, 410, 27, 15, "#e2c8a4", 0.40), (56, 368, 24, 15, "#cbb08a", 0.32),
            (18, 368, 24, 18, "#d6b892", 0.34), (92, 434, 27, 12, "#d6b892", 0.36),
            (764, 452, 27, 12, "#e2c8a4", 0.34),
        ]),
        ("dustPlume3", [
            (14, 422, 24, 15, "#cbb08a", 0.38), (48, 395, 24, 15, "#e2c8a4", 0.34),
            (26, 332, 18, 15, "#d6b892", 0.28), (732, 456, 21, 9, "#d6b892", 0.34),
        ]),
    ]
    out.append('    <!-- Billowing Sandy Tread Dust Plumes -->')
    for cls, puffs in dust_groups:
        out.append(f'    <g class="{cls}">')
        for px, py, pw, ph, col, op in puffs:
            out.append(f'      <rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="{col}" fill-opacity="{op}" />')
            out.append(f'      <rect x="{px + 6}" y="{py - 3}" width="{max(6, pw - 12)}" height="3" fill="{col}" fill-opacity="{op * 0.85:.2f}" />')
            out.append(f'      <rect x="{px + 6}" y="{py + ph}" width="{max(6, pw - 12)}" height="3" fill="{col}" fill-opacity="{op * 0.85:.2f}" />')
        out.append('    </g>')

    # 2. CHURNING SAND & GRIT KICKED UP ALONG THE FOREGROUND TRACKS
    out.append('    <!-- Flying Track Grit Particles -->')
    out.append('    <g class="gritA" fill="#e7d2b5">')
    for gx, gy in [(122, 452), (164, 464), (218, 470), (274, 476), (680, 472), (722, 466)]:
        out.append(f'      <rect x="{gx}" y="{gy}" width="6" height="3" fill-opacity="0.78" />')
    out.append('    </g>')
    out.append('    <g class="gritB" fill="#cbb08a">')
    for gx, gy in [(142, 458), (192, 468), (246, 474), (654, 476), (702, 468), (748, 462)]:
        out.append(f'      <rect x="{gx}" y="{gy}" width="3" height="3" fill-opacity="0.82" />')
    out.append('    </g>')

    # 3. SUBTLE COMMANDER PERI OPTIC GLINT & TWIN HEADLIGHT GLOW SPARKLES
    out.append('    <!-- Commander PERI Thermal Sight Ping and Tactical Headlight Glints -->')
    out.append('    <g class="opticPing">')
    out.append('      <rect x="256" y="100" width="6" height="6" fill="#4ade80" fill-opacity="0.85" />')
    out.append('      <rect x="259" y="100" width="3" height="3" fill="#ffffff" />')
    out.append('    </g>')
    out.append('    <g class="headlightGlint">')
    # Left front headlight glint
    out.append('      <rect x="431" y="280" width="3" height="9" fill="#fef9c3" fill-opacity="0.85" />')
    out.append('      <rect x="428" y="283" width="9" height="3" fill="#fef9c3" fill-opacity="0.85" />')
    out.append('      <rect x="431" y="283" width="3" height="3" fill="#ffffff" />')
    # Right front headlight glint
    out.append('      <rect x="677" y="292" width="3" height="9" fill="#fef9c3" fill-opacity="0.85" />')
    out.append('      <rect x="674" y="295" width="9" height="3" fill="#fef9c3" fill-opacity="0.85" />')
    out.append('      <rect x="677" y="295" width="3" height="3" fill="#ffffff" />')
    out.append('    </g>')

    return "\n".join(out)


def render_leopard_svg(holiday: str | None = None) -> str:
    _, _theme = get_theme(holiday)

    with open(BASE_PNG_PATH, "rb") as f:
        b64_png = base64.b64encode(f.read()).decode("ascii")

    border_svg = build_armor_border()
    effects_svg = build_tank_effects()

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SVG_W} {SVG_H}" width="{SVG_W}" height="{SVG_H}" role="img" aria-label="High-Definition Pixel Art of Leopard 2A7 Main Battle Tank">
  <defs>
    <clipPath id="fieldClip">
      <rect x="8" y="40" width="864" height="468" />
    </clipPath>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      /* Heavy 66-ton armored tank subtle diesel rumble and torsion-bar suspension roll */
      @keyframes tankRumble {{
        0%, 100% {{ transform: translate(0px, 0px) rotate(0deg) scale(1.026); }}
        25% {{ transform: translate(1px, -2px) rotate(0.15deg) scale(1.026); }}
        50% {{ transform: translate(0px, 1px) rotate(-0.12deg) scale(1.026); }}
        75% {{ transform: translate(-1px, -1px) rotate(0.10deg) scale(1.026); }}
      }}
      /* Billowing sandy dust plumes rolling backward-left behind the churning rear tracks */
      @keyframes dustDrift {{
        0% {{ transform: translate(24px, 10px) scale(0.82); opacity: 0; }}
        22% {{ opacity: 0.90; }}
        75% {{ opacity: 0.65; }}
        100% {{ transform: translate(-48px, -34px) scale(1.18); opacity: 0; }}
      }}
      @keyframes gritKick {{
        0% {{ transform: translate(0px, 4px); opacity: 0; }}
        28% {{ transform: translate(-10px, -6px); opacity: 0.9; }}
        100% {{ transform: translate(-26px, 2px); opacity: 0; }}
      }}
      @keyframes opticBlink {{
        0%, 66%, 100% {{ opacity: 0.15; }}
        76%, 88% {{ opacity: 1; }}
      }}
      @keyframes lightSparkle {{
        0%, 55%, 100% {{ opacity: 0.35; }}
        70%, 82% {{ opacity: 1; }}
      }}
      @keyframes armorLed {{
        0%, 49% {{ fill: #84cc16; }}
        50%, 100% {{ fill: #facc15; }}
      }}

      .leopardHull {{
        animation: tankRumble 2.6s ease-in-out infinite;
        transform-origin: 440px 300px;
      }}
      .dustPlume1 {{ animation: dustDrift 2.8s linear infinite; transform-origin: 80px 410px; }}
      .dustPlume2 {{ animation: dustDrift 2.8s linear -0.95s infinite; transform-origin: 80px 410px; }}
      .dustPlume3 {{ animation: dustDrift 2.8s linear -1.90s infinite; transform-origin: 80px 410px; }}
      .gritA {{ animation: gritKick 1.2s ease-out infinite; }}
      .gritB {{ animation: gritKick 1.2s ease-out -0.6s infinite; }}
      .opticPing {{ animation: opticBlink 3.6s steps(2, end) infinite; }}
      .headlightGlint {{ animation: lightSparkle 4.2s steps(2, end) infinite; }}
      .tankLed {{ animation: armorLed 1.8s steps(1, end) infinite; }}
    </style>
  </defs>

  <!-- Crisp dark outer contrast rim for GitHub Light Mode -->
  <rect x="0" y="0" width="{SVG_W}" height="{SVG_H}" fill="#0d1117" />

  <!-- Clipped High-Definition Pixel Art Leopard 2A7 Scene -->
  <g clip-path="url(#fieldClip)">
    <!-- Historically Exact 288x156 HD Pixel Art Leopard 2A7 (rendered crisp at 3x nearest-neighbor) -->
    <g class="leopardHull">
      <image x="8" y="40" width="864" height="468" href="data:image/png;base64,{b64_png}" preserveAspectRatio="none" style="image-rendering: pixelated; image-rendering: crisp-edges;" />
    </g>

    <!-- Crisp px=3 Animated Dust Plumes, Track Grit and Optic Glints -->
    <g shape-rendering="crispEdges">
{effects_svg}
    </g>
  </g>

  <g shape-rendering="crispEdges">
    <!-- Tactical Armored Crew Title Bar -->
    <rect x="8" y="8" width="864" height="30" fill="#121812" />
    <rect x="8" y="38" width="864" height="2" fill="#65a30d" />
    <rect x="20" y="17" width="12" height="12" fill="#dc2626" />
    <rect x="40" y="17" width="12" height="12" fill="#facc15" />
    <rect x="60" y="17" width="12" height="12" fill="#84cc16" />
    <rect x="646" y="19" width="8" height="8" class="tankLed" />

    <!-- Armored NATO Olive-Drab and Gunmetal Steel Outer Frame -->
{border_svg}
  </g>

  <!-- Title Bar Text -->
  <text x="86" y="28" class="mono" font-size="12.5" font-weight="700" fill="#d9f99d">pinakro@adnu:~/armor — ./leopard2.sh --l55-ready</text>
  <text x="858" y="28" text-anchor="end" class="mono" font-size="11.5" font-weight="800" fill="#facc15">[120MM L/55 · FULL THROTTLE]</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render High-Definition Animated Pixel Art Leopard 2A7 SVG.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(LEOPARD_SVG_PATH), exist_ok=True)
    with open(LEOPARD_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_leopard_svg(args.holiday))
    hol, _ = get_theme(args.holiday)
    print(f"Rendered accurate HD Pixel Art Leopard 2A7 leopard.svg (holiday={hol}).")


if __name__ == "__main__":
    main()
