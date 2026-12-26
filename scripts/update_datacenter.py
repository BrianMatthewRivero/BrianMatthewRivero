#!/usr/bin/env python3
"""
Generates an animated 16-bit pixel-art "AI Overlords Cooling Datacenter" SVG
(assets/datacenter.svg) featuring:
  - Pixel lake/river reservoir with rippling waves & a tiny pixel duck
  - Thick industrial suction pipe vacuuming water bubbles & glowing coolant slugs
    through glass pipe sections into a towering server datacenter
  - Monolithic GPU datacenter with 3 blinking LED server rack bays, a glowing
    crimson/cyan AI Overlord Eye billboard, and twin cooling towers billowing
    animated pixel steam clouds
  - Synced with shared holiday_themes.py border accents + light-mode contrast rim
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, get_theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATACENTER_SVG_PATH = os.path.join(ROOT, "assets", "datacenter.svg")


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


# Tiny Concerned Pixel Duck floating on the shrinking lake (10x8 at px=2 -> 20x16px)
DUCK_PALETTE = {
    "K": "#05070b", "Y": "#facc15", "H": "#fef08a", "S": "#eab308",
    "O": "#f97316", "E": "#05070b", "W": "#ffffff",
}
DUCK_GRID = [
    "....KKKK..",
    "...KHHYYK.",
    "...KHKEYKK",
    "...KYYYYOO",
    ".KKKYYYYKK",
    "KHHYYYYYDK",
    "KYYYYYYDDK",
    ".KKKKKKKK.",
]

# Pixel Steam Cloud Puff (12x6 at px=3 -> 36x18px)
STEAM_PALETTE = {"S": "#94a3b8", "L": "#cbd5e1", "W": "#f8fafc"}
STEAM_GRID = [
    "...LLLL.....",
    ".LLWWWWLL...",
    "LWWWWWWWWLL.",
    "LWWWWWWWWWWL",
    ".SLLLLLLLLS.",
    "...SSSSSS...",
]

# Giant All-Seeing AI Overlord Eye (14x9 at px=2 -> 28x18px)
EYE_PALETTE = {
    "K": "#05070b", "S": "#334155", "R": "#ef4444", "r": "#991b1b",
    "O": "#fb923c", "Y": "#fef08a", "W": "#ffffff",
}
EYE_GRID = [
    "....KKKKKK....",
    "..KKSSrrSSKK..",
    ".KSSrRRRRrSSK.",
    "KSSrRRYYRRrSSK",
    "KSRRRWYWRRRSSK",
    "KSSrRROORRrSSK",
    ".KSSrRRRRrSSK.",
    "..KKSSrrSSKK..",
    "....KKKKKK....",
]


def build_server_racks() -> str:
    """Generates 3 glowing server-rack windows packed with animated blinking GPU LEDs."""
    lines = ['    <!-- 3 Glowing Server Rack Bays with Blinking GPU LEDs -->']
    bay_xs = [492, 594, 696]
    led_colors = ["#ef4444", "#38bdf8", "#39d353", "#facc15", "#c084fc"]
    for b_idx, bx in enumerate(bay_xs):
        # Rack recess
        lines.append(f'    <rect x="{bx}" y="114" width="84" height="72" fill="#060912" stroke="#334155" stroke-width="2" />')
        # 5 horizontal GPU blades per bay
        for row in range(5):
            ry = 120 + row * 13
            lines.append(f'    <rect x="{bx + 4}" y="{ry}" width="76" height="9" fill="#111827" stroke="#1f2937" stroke-width="1" />')
            # Cooling vent slots on right half
            for vx in range(bx + 46, bx + 74, 6):
                lines.append(f'    <rect x="{vx}" y="{ry + 2}" width="3" height="5" fill="#1e293b" />')
            # 4 blinking status LEDs on left half
            for l_i in range(4):
                lx = bx + 8 + l_i * 8
                col = led_colors[(b_idx * 3 + row * 2 + l_i) % len(led_colors)]
                cls = f"led{((b_idx + row + l_i) % 3) + 1}"
                lines.append(f'    <rect x="{lx}" y="{ry + 3}" width="4" height="3" fill="{col}" class="{cls}" />')
    return "\n".join(lines)


def render_datacenter_svg(holiday: str | None = None) -> str:
    _, theme = get_theme(holiday)
    border = theme["border"]
    corner = theme["corner"]
    tag_col = theme["tag_color"]

    duck_svg = grid_to_rects(DUCK_GRID, DUCK_PALETTE, ox=46, oy=146, px=2)
    eye_svg = grid_to_rects(EYE_GRID, EYE_PALETTE, ox=796, oy=132, px=2)
    steam1 = grid_to_rects(STEAM_GRID, STEAM_PALETTE, ox=504, oy=42, px=3)
    steam2 = grid_to_rects(STEAM_GRID, STEAM_PALETTE, ox=706, oy=44, px=3)
    racks_svg = build_server_racks()

    # Animated water slugs flowing right along the horizontal glass pipe (x=194..468, y=104)
    slugs = []
    for i in range(6):
        sx = 198 + i * 44
        slugs.append(
            f'      <rect x="{sx}" y="106" width="22" height="8" fill="#38bdf8" />\n'
            f'      <rect x="{sx + 4}" y="107" width="10" height="3" fill="#e0f2fe" />'
        )

    # Vertical water suction bubbles rushing UP inside the vertical intake pipe (x=180..192, y=112..182)
    up_bubbles = []
    for i in range(4):
        by = 122 + i * 16
        up_bubbles.append(
            f'      <rect x="182" y="{by}" width="8" height="7" fill="#38bdf8" />\n'
            f'      <rect x="184" y="{by + 1}" width="3" height="3" fill="#e0f2fe" />'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 236" width="880" height="236" role="img" aria-label="AI Overlords Water-Cooling Datacenter Siphoning River Water">
  <defs>
    <linearGradient id="dcSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#070b14" />
      <stop offset="65%" stop-color="#0f172a" />
      <stop offset="100%" stop-color="#172033" />
    </linearGradient>
    <radialGradient id="eyeGlow" cx="92%" cy="60%" r="16%">
      <stop offset="0%" stop-color="#ef4444" stop-opacity="0.32" />
      <stop offset="100%" stop-color="#070b14" stop-opacity="0" />
    </radialGradient>
    <clipPath id="hPipeClip">
      <rect x="194" y="104" width="276" height="12" />
    </clipPath>
    <clipPath id="vPipeClip">
      <rect x="180" y="114" width="12" height="74" />
    </clipPath>
    <clipPath id="sceneClip">
      <rect x="5" y="39" width="870" height="162" />
    </clipPath>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes flowRight {{
        0% {{ transform: translateX(-44px); }}
        100% {{ transform: translateX(44px); }}
      }}
      @keyframes suckUp {{
        0% {{ transform: translateY(16px); }}
        100% {{ transform: translateY(-16px); }}
      }}
      @keyframes waveBob {{
        0%, 100% {{ transform: translateX(0px); }}
        50% {{ transform: translateX(8px); }}
      }}
      @keyframes duckBob {{
        0%, 100% {{ transform: translate(0px, 0px); }}
        50% {{ transform: translate(3px, -2px); }}
      }}
      @keyframes steamDrift {{
        0% {{ transform: translate(0px, 14px); opacity: 0; }}
        25% {{ opacity: 0.85; }}
        75% {{ opacity: 0.55; }}
        100% {{ transform: translate(18px, -22px); opacity: 0; }}
      }}
      @keyframes ledBlinkA {{ 0%, 45% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.2; }} }}
      @keyframes ledBlinkB {{ 0%, 30%, 70%, 100% {{ opacity: 1; }} 45%, 60% {{ opacity: 0.15; }} }}
      @keyframes ledBlinkC {{ 0%, 60% {{ opacity: 0.25; }} 65%, 95% {{ opacity: 1; }} 100% {{ opacity: 0.25; }} }}
      @keyframes eyePulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.72; }} }}
      @keyframes alertFlash {{ 0%, 49% {{ fill: #ef4444; }} 50%, 100% {{ fill: #38bdf8; }} }}

      .pipeFlow {{ animation: flowRight 0.9s linear infinite; }}
      .pipeUp {{ animation: suckUp 0.65s linear infinite; }}
      .wave {{ animation: waveBob 2.8s steps(4, end) infinite; }}
      .duck {{ animation: duckBob 2.4s steps(2, end) infinite; }}
      .steam1 {{ animation: steamDrift 3.2s steps(6, end) infinite; }}
      .steam2 {{ animation: steamDrift 3.8s steps(6, end) infinite 1.2s; }}
      .led1 {{ animation: ledBlinkA 1.1s steps(1, end) infinite; }}
      .led2 {{ animation: ledBlinkB 1.6s steps(1, end) infinite 0.3s; }}
      .led3 {{ animation: ledBlinkC 1.4s steps(1, end) infinite 0.6s; }}
      .overlordEye {{ animation: eyePulse 2.0s steps(2, end) infinite; }}
      .dcLed {{ animation: alertFlash 1.2s steps(1, end) infinite; }}
    </style>
  </defs>

  <!-- Crisp dark outer contrast halo for GitHub Light Mode -->
  <rect x="0" y="0" width="880" height="236" fill="#0d1117" />
  <rect x="5" y="5" width="870" height="226" fill="url(#dcSky)" />
  <rect x="5" y="39" width="870" height="162" fill="url(#eyeGlow)" />

  <g shape-rendering="crispEdges">
    <!-- Holiday-synced pixel frame -->
    <rect x="9" y="1" width="862" height="4" fill="{border}" />
    <rect x="9" y="231" width="862" height="4" fill="{border}" />
    <rect x="1" y="9" width="4" height="218" fill="{border}" />
    <rect x="875" y="9" width="4" height="218" fill="{border}" />
    <rect x="5" y="5" width="4" height="4" fill="{corner}" />
    <rect x="871" y="5" width="4" height="4" fill="{corner}" />
    <rect x="5" y="227" width="4" height="4" fill="{corner}" />
    <rect x="871" y="227" width="4" height="4" fill="{corner}" />

    <!-- Title Bar -->
    <rect x="5" y="5" width="870" height="32" fill="#101524" />
    <rect x="5" y="37" width="870" height="2" fill="{border}" />
    <rect x="18" y="15" width="12" height="12" fill="#f85149" />
    <rect x="38" y="15" width="12" height="12" fill="#facc15" />
    <rect x="58" y="15" width="12" height="12" fill="#39d353" />
    <rect x="642" y="17" width="8" height="8" class="dcLed" />
  </g>

  <!-- Main Datacenter Scene -->
  <g clip-path="url(#sceneClip)" shape-rendering="crispEdges">
    <!-- Stars in Industrial Night Sky -->
    <rect x="42" y="50" width="2" height="2" fill="#fef08a" />
    <rect x="140" y="58" width="2" height="2" fill="#bae6fd" />
    <rect x="278" y="48" width="3" height="3" fill="#ffffff" />
    <rect x="396" y="56" width="2" height="2" fill="#facc15" />

    <!-- Cooling Tower Steam Clouds (billowing from roof chimneys!) -->
    <g class="steam1">
{steam1}
    </g>
    <g class="steam2">
{steam2}
    </g>

    <!-- Twin Industrial Cooling Exhaust Chimneys on Roof -->
    <rect x="506" y="64" width="36" height="28" fill="#1e293b" stroke="#475569" stroke-width="2" />
    <rect x="502" y="62" width="44" height="6" fill="#64748b" />
    <rect x="514" y="68" width="20" height="4" fill="#38bdf8" fill-opacity="0.45" />

    <rect x="708" y="64" width="36" height="28" fill="#1e293b" stroke="#475569" stroke-width="2" />
    <rect x="704" y="62" width="44" height="6" fill="#64748b" />
    <rect x="716" y="68" width="20" height="4" fill="#38bdf8" fill-opacity="0.45" />

    <!-- Neon Roof Signboard: AI OVERLORDS -->
    <rect x="556" y="62" width="138" height="24" fill="#090d16" stroke="#ef4444" stroke-width="2" />
    <rect x="560" y="66" width="130" height="16" fill="#1a0b12" />
    <rect x="568" y="86" width="4" height="8" fill="#475569" />
    <rect x="678" y="86" width="4" height="8" fill="#475569" />

    <!-- Ground / Earth & Riverbed -->
    <rect x="5" y="160" width="248" height="42" fill="#0369a1" />
    <rect x="5" y="160" width="248" height="8" fill="#0284c7" />
    <rect x="5" y="182" width="248" height="20" fill="#0c4a6e" />
    <!-- Animated Pixel Ripples -->
    <g class="wave">
      <rect x="18" y="163" width="28" height="3" fill="#7dd3fc" />
      <rect x="86" y="167" width="34" height="3" fill="#38bdf8" />
      <rect x="148" y="162" width="24" height="3" fill="#bae6fd" />
      <rect x="206" y="166" width="28" height="3" fill="#7dd3fc" />
      <rect x="44" y="176" width="22" height="2" fill="#38bdf8" />
      <rect x="122" y="178" width="26" height="2" fill="#7dd3fc" />
    </g>

    <!-- Concerned Pixel Duck on the Lake -->
    <g class="duck">
{duck_svg}
    </g>

    <!-- Riverbank Slope & Industrial Concrete Pad -->
    <rect x="242" y="160" width="18" height="42" fill="#15803d" />
    <rect x="248" y="166" width="24" height="36" fill="#1e293b" />
    <rect x="256" y="158" width="214" height="44" fill="#1e293b" />
    <rect x="256" y="158" width="214" height="4" fill="#22c55e" />
    <rect x="256" y="162" width="214" height="6" fill="#15803d" />

    <!-- Pixel Signpost beside the Pipe -->
    <rect x="330" y="138" width="4" height="22" fill="#64748b" />
    <rect x="284" y="124" width="96" height="18" fill="#0f172a" stroke="#facc15" stroke-width="2" />

    <!-- Vertical Suction Intake Pipe plunging into River -->
    <rect x="176" y="100" width="20" height="90" fill="#334155" stroke="#64748b" stroke-width="2" />
    <rect x="180" y="114" width="12" height="74" fill="#0c192c" />
    <!-- Submerged Suction Intake Nozzle + Bubbles -->
    <rect x="170" y="184" width="32" height="8" fill="#475569" stroke="#94a3b8" stroke-width="1" />
    <rect x="174" y="192" width="6" height="4" fill="#bae6fd" class="pipeUp" />
    <rect x="192" y="194" width="5" height="4" fill="#7dd3fc" class="pipeUp" />

    <!-- Horizontal Glass Coolant Pipeline into Datacenter -->
    <rect x="176" y="100" width="296" height="20" fill="#334155" stroke="#64748b" stroke-width="2" />
    <rect x="194" y="104" width="276" height="12" fill="#0c192c" />

    <!-- Animated Water Flowing UP & RIGHT through the Pipes! -->
    <g clip-path="url(#vPipeClip)">
      <g class="pipeUp">
{chr(10).join(up_bubbles)}
      </g>
    </g>
    <g clip-path="url(#hPipeClip)">
      <g class="pipeFlow">
{chr(10).join(slugs)}
      </g>
    </g>

    <!-- Bolted Steel Pipe Flanges & Support Stanchions -->
    <rect x="266" y="96" width="10" height="28" fill="#64748b" stroke="#05070b" stroke-width="1" />
    <rect x="269" y="124" width="4" height="36" fill="#475569" />
    <rect x="382" y="96" width="10" height="28" fill="#64748b" stroke="#05070b" stroke-width="1" />
    <rect x="385" y="124" width="4" height="36" fill="#475569" />
    <!-- Mini Pump Pressure Gauge on Pipe -->
    <rect x="322" y="84" width="18" height="16" fill="#0f172a" stroke="#94a3b8" stroke-width="2" />
    <rect x="329" y="90" width="6" height="2" fill="#ef4444" />
    <rect x="326" y="88" width="2" height="2" fill="#39d353" />
    <rect x="334" y="88" width="2" height="2" fill="#facc15" />

    <!-- Towering Cyberpunk AI Overlords Datacenter Building -->
    <rect x="468" y="92" width="388" height="110" fill="#0f172a" stroke="#475569" stroke-width="2" />
    <rect x="472" y="96" width="380" height="10" fill="#1e293b" />
    <!-- Hazard Yellow-Black Stripes around Intake Valve -->
    <rect x="466" y="98" width="8" height="24" fill="#facc15" />
    <rect x="466" y="102" width="8" height="4" fill="#05070b" />
    <rect x="466" y="110" width="8" height="4" fill="#05070b" />
    <rect x="466" y="118" width="8" height="4" fill="#05070b" />

    <!-- 3 Server Rack Bays -->
{racks_svg}

    <!-- AI Overlord Eye Chamber (Right Wing of Datacenter) -->
    <rect x="788" y="114" width="56" height="72" fill="#090b12" stroke="#991b1b" stroke-width="2" />
    <g class="overlordEye">
{eye_svg}
    </g>
    <!-- Eye Chamber Cooling Bars -->
    <rect x="796" y="160" width="40" height="4" fill="#1e293b" />
    <rect x="796" y="160" width="34" height="4" fill="#ef4444" class="led1" />
    <rect x="796" y="168" width="40" height="4" fill="#1e293b" />
    <rect x="796" y="168" width="38" height="4" fill="#38bdf8" />
    <rect x="796" y="176" width="40" height="4" fill="#1e293b" />
    <rect x="796" y="176" width="28" height="4" fill="#facc15" class="led2" />
  </g>

  <!-- Bottom Telemetry Strip -->
  <g shape-rendering="crispEdges">
    <rect x="5" y="201" width="870" height="30" fill="#090d16" />
    <rect x="5" y="201" width="870" height="2" fill="#21262d" />
  </g>

  <!-- Text Labels -->
  <text x="86" y="26" class="mono" font-size="12.5" font-weight="700" fill="#94a3b8">pinakro@adnu:~/cooling — ./overlords_dc.sh --hydrate</text>
  <text x="858" y="26" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="#ef4444">[GPU: 99°C · SIPHONING]</text>

  <!-- Roof Signboard Text -->
  <text x="625" y="78" text-anchor="middle" class="mono" font-size="12" font-weight="800" fill="#fca5a5">AI OVERLORDS</text>

  <!-- Pipe Sign Text -->
  <text x="332" y="136" text-anchor="middle" class="mono" font-size="9.5" font-weight="800" fill="#facc15">H2O → GPUs</text>

  <!-- Bottom Telemetry Text -->
  <text x="20" y="220" class="mono" font-size="11" fill="#8b949e"><tspan fill="#38bdf8">&gt; INTAKE:</tspan> <tspan fill="#e6edf3" font-weight="700">4,200 L/min</tspan> (Naga River)</text>
  <text x="488" y="220" text-anchor="middle" class="mono" font-size="11" fill="#c084fc">COOLING: ANTIGRAVITY · CLAUDE · &amp; CO.</text>
  <text x="860" y="220" text-anchor="end" class="mono" font-size="11" font-weight="700" fill="{tag_col}">[OVERLORDS: THIRSTY 💧]</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render animated AI Overlords cooling datacenter SVG.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(DATACENTER_SVG_PATH), exist_ok=True)
    with open(DATACENTER_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_datacenter_svg(args.holiday))
    hol, _ = get_theme(args.holiday)
    print(f"Rendered AI Overlords datacenter.svg (holiday={hol}).")


if __name__ == "__main__":
    main()
