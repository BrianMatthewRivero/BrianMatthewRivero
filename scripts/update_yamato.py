#!/usr/bin/env python3
"""
Generates a self-hosted, multi-layer animated high-definition pixel-art SVG of
the IJN Battleship Yamato (assets/yamato.svg) sailing gloriously at full steam
across the moving Pacific Ocean:
  - Layer 1: Radiant sunlit Pacific sky + seamlessly scrolling pixel cloud bank
    + gliding Pacific seabirds
  - Layer 2: Distant Pacific horizon swells (scripts/yamato_sea_back.png) tilted
    along the maritime horizon and scrolling continuously bow-to-stern
  - Layer 3: 7 staggered organic pixel-dithered billowing charcoal smoke clouds
    (scripts/yamato_smoke_puff.png) pouring continuously from the raked funnel
    and streaming aft into the ocean wind
  - Layer 4: Historically exact transparent HD pixel-art IJN Yamato cutout
    (scripts/yamato_ship.png) with gleaming golden Imperial Chrysanthemum crest
    and all six 46cm barrels elevated skyward, pitching and heaving heroically
  - Layer 5: Seamlessly scrolling churning foreground Pacific ocean and frothy
    hull wake (scripts/yamato_sea_fore.png) racing aft along the hull waterline
    at 27-knot speed, plus 4 staggered exploding whitewater bow-wave spray bursts
    (scripts/yamato_bow_spray.png) erupting off the prow cutwater
  - Armored naval steel & polished brass riveted outer frame with light-mode rim
"""
import argparse
import base64
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, get_theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(ROOT, "scripts")
YAMATO_SVG_PATH = os.path.join(ROOT, "assets", "yamato.svg")

SVG_W = 880
SVG_H = 516  # 40px bridge title bar + 468px (288x156 @ px=3) HD pixel scene + 8px bottom armor rim


def load_b64(filename: str) -> str:
    with open(os.path.join(SCRIPTS_DIR, filename), "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


def build_naval_border() -> str:
    """Renders an armored Imperial Battleship Steel & Polished Naval Brass outer frame."""
    h = SVG_H
    lines = ['    <!-- Armored Battleship Steel and Naval Brass Outer Frame -->']
    lines.extend([
        f'    <rect x="1" y="1" width="878" height="7" fill="#1e293b" />',
        f'    <rect x="1" y="{h - 8}" width="878" height="7" fill="#1e293b" />',
        f'    <rect x="1" y="1" width="7" height="{h - 2}" fill="#1e293b" />',
        f'    <rect x="872" y="1" width="7" height="{h - 2}" fill="#1e293b" />',

        f'    <rect x="12" y="3" width="856" height="2" fill="#ca8a04" />',
        f'    <rect x="12" y="{h - 5}" width="856" height="2" fill="#ca8a04" />',
        f'    <rect x="3" y="12" width="2" height="{h - 24}" fill="#ca8a04" />',
        f'    <rect x="875" y="12" width="2" height="{h - 24}" fill="#ca8a04" />',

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


def render_yamato_svg(holiday: str | None = None) -> str:
    _, _theme = get_theme(holiday)

    ship_b64 = load_b64("yamato_ship.png")
    sea_back_b64 = load_b64("yamato_sea_back.png")
    sea_fore_b64 = load_b64("yamato_sea_fore.png")
    clouds_b64 = load_b64("yamato_clouds.png")
    smoke_b64 = load_b64("yamato_smoke_puff.png")
    spray_b64 = load_b64("yamato_bow_spray.png")

    border_svg = build_naval_border()

    # 7 staggered organic billowing funnel smoke clouds continuously streaming from the funnel mouth
    # Funnel mouth behind upper pagoda sits around (x=570, y=132) -> puffs roll & expand up-right!
    smoke_items = []
    for i in range(7):
        delay = -round(i * 0.52, 2)
        dur = 3.64
        oy_off = -6 if (i % 2 == 0) else 6
        smoke_items.append(
            f'      <g style="animation: funnelSmoke {dur:.2f}s linear {delay:.2f}s infinite; transform-origin: 582px {166 + oy_off}px;">\n'
            f'        <use x="524" y="{112 + oy_off}" href="#smokePuff" class="pix" />\n'
            f'      </g>'
        )

    # 4 staggered organic exploding bow-wave spray plumes erupting off the Yamato's cutwater prow!
    spray_items = []
    for i, (sx, sy, dur, delay) in enumerate([
        (178, 418, 1.4, -0.15),
        (194, 412, 1.5, -0.55),
        (172, 426, 1.35, -0.95),
        (210, 420, 1.6, -1.25),
    ]):
        spray_items.append(
            f'      <g style="animation: bowWaveBurst {dur:.2f}s ease-out {delay:.2f}s infinite; transform-origin: {sx + 48}px {sy + 68}px;">\n'
            f'        <use x="{sx}" y="{sy}" href="#bowSpray" class="pix" />\n'
            f'      </g>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SVG_W} {SVG_H}" width="{SVG_W}" height="{SVG_H}" role="img" aria-label="High-Definition Pixel Art of Battleship Yamato Sailing Through the Moving Pacific Ocean">
  <defs>
    <linearGradient id="pacificSky" x1="0" y1="0" x2="0.18" y2="1">
      <stop offset="0%" stop-color="#1d5fd6" />
      <stop offset="32%" stop-color="#3b82f6" />
      <stop offset="62%" stop-color="#7cb8fb" />
      <stop offset="84%" stop-color="#c9e4fc" />
      <stop offset="100%" stop-color="#e8f3fe" />
    </linearGradient>
    <radialGradient id="sunGlow" cx="76%" cy="54%" r="42%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.48" />
      <stop offset="55%" stop-color="#e0f2fe" stop-opacity="0.18" />
      <stop offset="100%" stop-color="#3b82f6" stop-opacity="0" />
    </radialGradient>

    <!-- Reusable crisp nearest-neighbor pixel sprites -->
    <image id="cloudTile" width="864" height="288" href="data:image/png;base64,{clouds_b64}" preserveAspectRatio="none" />
    <image id="seaBackTile" width="576" height="204" href="data:image/png;base64,{sea_back_b64}" preserveAspectRatio="none" />
    <image id="seaForeTile" width="576" height="222" href="data:image/png;base64,{sea_fore_b64}" preserveAspectRatio="none" />
    <image id="smokePuff" width="114" height="104" href="data:image/png;base64,{smoke_b64}" preserveAspectRatio="none" />
    <image id="bowSpray" width="112" height="92" href="data:image/png;base64,{spray_b64}" preserveAspectRatio="none" />

    <clipPath id="seaClip">
      <rect x="8" y="40" width="864" height="468" />
    </clipPath>
    <!-- Foreground churning wake clip: begins cleanly at Yamato's bow cutwater (x=218) and sweeps aft to right edge -->
    <clipPath id="wakeClip">
      <polygon points="212,456 872,334 872,508 186,508" />
    </clipPath>

    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      .pix {{
        image-rendering: pixelated;
        image-rendering: crisp-edges;
      }}

      /* Seamless horizontal scrolling for drifting sunlit Pacific clouds (bow-to-stern breeze) */
      @keyframes cloudScroll {{
        from {{ transform: translateX(-864px); }}
        to {{ transform: translateX(0px); }}
      }}
      /* Seamless distant horizon ocean swells scrolling steadily left-to-right behind the ship */
      @keyframes seaBackScroll {{
        from {{ transform: translateX(-576px); }}
        to {{ transform: translateX(0px); }}
      }}
      /* Seamless fast churning foreground ocean swells and frothy wake racing aft at 27 knots! */
      @keyframes seaForeScroll {{
        from {{ transform: translateX(-576px); }}
        to {{ transform: translateX(0px); }}
      }}
      /* Heavy 72,000-ton battleship heroic ocean heave and slight pitch cutting through the swells */
      @keyframes yamatoSailPitch {{
        0%, 100% {{ transform: translate(0px, 0px) rotate(0deg); }}
        30% {{ transform: translate(-3px, 5px) rotate(-0.55deg); }}
        65% {{ transform: translate(2px, -3px) rotate(0.35deg); }}
      }}
      /* Organic rolling billowing charcoal smoke pouring continuously from the funnel into the wind */
      @keyframes funnelSmoke {{
        0% {{ transform: translate(0px, 16px) scale(0.42) rotate(-8deg); opacity: 0; }}
        12% {{ transform: translate(18px, -2px) scale(0.68) rotate(-2deg); opacity: 0.94; }}
        45% {{ transform: translate(68px, -48px) scale(1.06) rotate(12deg); opacity: 0.92; }}
        80% {{ transform: translate(134px, -96px) scale(1.38) rotate(26deg); opacity: 0.56; }}
        100% {{ transform: translate(182px, -126px) scale(1.62) rotate(36deg); opacity: 0; }}
      }}
      /* Crashing explosive whitewater bow-wave spray bursting up and sweeping aft off the cutwater */
      @keyframes bowWaveBurst {{
        0% {{ transform: translate(-8px, 18px) scale(0.65); opacity: 0; }}
        22% {{ transform: translate(0px, 0px) scale(1.0); opacity: 0.95; }}
        62% {{ transform: translate(24px, -14px) scale(1.14); opacity: 0.78; }}
        100% {{ transform: translate(58px, -16px) scale(1.22); opacity: 0; }}
      }}
      /* Additional fast crisp whitewater foam streaks speeding past the churning sea */
      @keyframes foamStreak {{
        0% {{ transform: translate(-60px, 12px); opacity: 0; }}
        20% {{ opacity: 0.85; }}
        80% {{ opacity: 0.72; }}
        100% {{ transform: translate(130px, -25px); opacity: 0; }}
      }}
      @keyframes gullFly {{
        0% {{ transform: translate(0px, 0px); opacity: 0.85; }}
        50% {{ transform: translate(42px, -9px); opacity: 1; }}
        100% {{ transform: translate(84px, -2px); opacity: 0.85; }}
      }}
      @keyframes crestSparkle {{
        0%, 62%, 100% {{ opacity: 0; }}
        74%, 84% {{ opacity: 1; }}
      }}
      @keyframes bridgeLed {{
        0%, 49% {{ fill: #facc15; }}
        50%, 100% {{ fill: #38bdf8; }}
      }}

      .cloudsLayer {{ animation: cloudScroll 34s linear infinite; }}
      .seaBackTrack {{ animation: seaBackScroll 7.8s linear infinite; }}
      .seaForeTrack {{ animation: seaForeScroll 2.6s linear infinite; }}
      .yamatoShip {{
        animation: yamatoSailPitch 4.4s ease-in-out infinite;
        transform-origin: 450px 360px;
      }}
      .foamFast1 {{ animation: foamStreak 1.5s linear infinite; }}
      .foamFast2 {{ animation: foamStreak 1.5s linear -0.75s infinite; }}
      .gull1 {{ animation: gullFly 7.5s ease-in-out infinite alternate; }}
      .gull2 {{ animation: gullFly 9.2s ease-in-out -2.4s infinite alternate; }}
      .crestGlint {{ animation: crestSparkle 4.0s steps(2, end) infinite; }}
      .navLed {{ animation: bridgeLed 2.0s steps(1, end) infinite; }}
    </style>
  </defs>

  <!-- Crisp dark outer contrast rim for GitHub Light Mode -->
  <rect x="0" y="0" width="{SVG_W}" height="{SVG_H}" fill="#0d1117" />

  <!-- Clipped Living Sailing Yamato Panorama -->
  <g clip-path="url(#seaClip)">
    <!-- LAYER 1: Clean Radiant Pacific Sky + Soft Sunlit Haze (ZERO text on background!) -->
    <rect x="8" y="40" width="864" height="468" fill="url(#pacificSky)" />
    <rect x="8" y="40" width="864" height="468" fill="url(#sunGlow)" />

    <!-- Slowly Drifting Seamless Sunlit Pixel Clouds -->
    <g class="cloudsLayer" opacity="0.88">
      <use x="8" y="96" href="#cloudTile" class="pix" />
      <use x="872" y="96" href="#cloudTile" class="pix" />
    </g>

    <!-- Distant Gliding Pacific Seabirds -->
    <g shape-rendering="crispEdges">
      <g class="gull1" fill="#ffffff">
        <rect x="132" y="120" width="6" height="3" /><rect x="138" y="123" width="6" height="3" /><rect x="144" y="120" width="6" height="3" />
      </g>
      <g class="gull2" fill="#e0f2fe">
        <rect x="204" y="96" width="6" height="3" /><rect x="210" y="99" width="3" height="3" /><rect x="213" y="96" width="6" height="3" />
      </g>
    </g>

    <!-- LAYER 2: Distant Pacific Horizon Swells Scrolling Steadily Behind the Battleship -->
    <g transform="translate(8, 428) rotate(-6.4)">
      <g class="seaBackTrack">
        <use x="0" y="0" href="#seaBackTile" class="pix" />
        <use x="576" y="0" href="#seaBackTile" class="pix" />
        <use x="1152" y="0" href="#seaBackTile" class="pix" />
      </g>
    </g>

    <!-- LAYER 3: Organic Billowing Funnel Smoke Plumes Continuously Streaming Into the Wind! -->
    <g>
{chr(10).join(smoke_items)}
    </g>

    <!-- LAYER 4: Historically Accurate Transparent HD Pixel-Art IJN Yamato Pitching Through the Sea -->
    <g class="yamatoShip">
      <image x="8" y="40" width="864" height="468" href="data:image/png;base64,{ship_b64}" preserveAspectRatio="none" class="pix" />
      <!-- Subtle Animated Sunlit Glint on the Golden Imperial Chrysanthemum Bow Crest -->
      <g shape-rendering="crispEdges" class="crestGlint">
        <rect x="175" y="357" width="3" height="9" fill="#fef9c3" />
        <rect x="172" y="360" width="9" height="3" fill="#fef9c3" />
        <rect x="175" y="360" width="3" height="3" fill="#ffffff" />
      </g>
    </g>

    <!-- LAYER 5: Churning Foreground Pacific Ocean & Frothy Hull Wake Racing Aft at 27 Knots! -->
    <g clip-path="url(#wakeClip)">
      <g transform="translate(206, 472) rotate(-10.8)">
        <g class="seaForeTrack">
          <use x="0" y="0" href="#seaForeTile" class="pix" />
          <use x="576" y="0" href="#seaForeTile" class="pix" />
          <use x="1152" y="0" href="#seaForeTile" class="pix" />
        </g>
      </g>
    </g>

    <!-- Crisp Fast-Racing Whitewater Foam Streaks Accenting the Rushing Waterline -->
    <g shape-rendering="crispEdges">
      <g class="foamFast1">
        <rect x="290" y="476" width="42" height="3" fill="#ffffff" fill-opacity="0.82" />
        <rect x="440" y="447" width="54" height="3" fill="#e0f2fe" fill-opacity="0.72" />
        <rect x="612" y="414" width="48" height="3" fill="#ffffff" fill-opacity="0.70" />
        <rect x="520" y="478" width="57" height="3" fill="#e0f2fe" fill-opacity="0.62" />
        <rect x="700" y="442" width="51" height="3" fill="#ffffff" fill-opacity="0.58" />
      </g>
      <g class="foamFast2">
        <rect x="364" y="462" width="48" height="3" fill="#ffffff" fill-opacity="0.78" />
        <rect x="528" y="430" width="51" height="3" fill="#e0f2fe" fill-opacity="0.68" />
        <rect x="692" y="399" width="45" height="3" fill="#ffffff" fill-opacity="0.64" />
        <rect x="424" y="492" width="60" height="3" fill="#bae6fd" fill-opacity="0.58" />
        <rect x="620" y="458" width="54" height="3" fill="#e0f2fe" fill-opacity="0.60" />
      </g>
    </g>

    <!-- Exploding Crashing Whitewater Bow Wave Spray Erupting Upward Off the Flared Prow! -->
    <g>
{chr(10).join(spray_items)}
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

    <!-- Armored Naval Steel and Brass Outer Frame -->
{border_svg}
  </g>

  <!-- Title Bar Text (Zero text anywhere on the ship's sky/ocean background!) -->
  <text x="86" y="28" class="mono" font-size="12.5" font-weight="700" fill="#cbd5e1">pinakro@adnu:~/pacific — ./yamato.sh --full-ahead</text>
  <text x="858" y="28" text-anchor="end" class="mono" font-size="11.5" font-weight="800" fill="#facc15">[46CM SALVO · FULL AHEAD]</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render multi-layer animated HD Pixel Art Yamato SVG.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(YAMATO_SVG_PATH), exist_ok=True)
    with open(YAMATO_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_yamato_svg(args.holiday))
    hol, _ = get_theme(args.holiday)
    print(f"Rendered multi-layer animated sailing Yamato yamato.svg (holiday={hol}).")


if __name__ == "__main__":
    main()
