#!/usr/bin/env python3
"""
Generates an animated, menacing 16-bit pixel-art "AI Overlords Water-Cooling
Citadel" SVG (assets/datacenter.svg) featuring:
  - Apocalyptic crimson-lit industrial storm sky with crackling plasma lightning
  - A COLOSSAL 32x21 Mecha-Titan AI Overlord Core looming over the datacenter
    with jagged cybernetic horns, blazing crimson-white eye, furnace jaw grille,
    and an animated sweeping red laser scanner beam
  - Towering dark-steel datacenter fortress with 3 angry pulsing GPU rack bays
    and 3 giant cooling chimneys billowing thick dark industrial steam
  - Dual industrial suction pipes vacuuming water furiously out of a shrinking
    Naga River (12% remaining) while a tiny pixel duck panics (!)
  - Holiday-synced outer pixel frame + light-mode crisp dark outer contrast halo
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


# COLOSSAL SYMMETRICAL AI OVERLORD TITAN CORE (32x21 at px=3 -> 96x63px!)
OVERLORD_PALETTE = {
    "K": "#05070b",  # deep armor outline
    "A": "#1e293b",  # gunmetal armor
    "S": "#475569",  # steel highlight
    "L": "#94a3b8",  # sharp metallic rim
    "r": "#7f1d1d",  # dark crimson visor glow
    "R": "#dc2626",  # ominous red
    "B": "#ef4444",  # blazing crimson iris
    "O": "#f97316",  # molten orange core
    "Y": "#fef08a",  # incandescent yellow
    "W": "#ffffff",  # white-hot AI pupil
}
_OVERLORD_HALF = [
    ".K..............",
    "KSK.............",
    "KAKK....KKKKKKKK",
    ".KAAKKKKLLSSSSSS",
    "..KAAAAASSSSSAAA",
    "..KAKKAAKRRRRKKR",
    "..KSAAKKrrrrrrrr",
    ".KSSAKrrRRBBBBBB",
    ".KAAAKrRBBBOOOOO",
    ".KAAAKrRBBBOYYWW",
    ".KAAAKrRBBBOYYWW",
    ".KAAAKrRBBBOOOOO",
    ".KSSAKrrRRBBBBBB",
    "..KSAAKKrrrrrrrr",
    "..KAAAAKKKKKKKKK",
    "...KAAAASSSSAAAA",
    "...KAAKKRKRKRKRK",
    "....KAKKRKRKRKRK",
    "....KAAKKKKKKKKK",
    ".....KAAASSSSAAA",
    "......KKKKKKKKKK",
]
OVERLORD_GRID = [row + row[::-1] for row in _OVERLORD_HALF]

# Tiny Panicking Pixel Duck on the draining river (10x8 at px=2 -> 20x16px)
DUCK_PALETTE = {
    "K": "#05070b", "Y": "#facc15", "H": "#fef08a", "S": "#eab308",
    "O": "#f97316", "E": "#05070b", "W": "#ffffff",
}
DUCK_GRID = [
    "....KKKK..",
    "...KHHYYK.",
    "...KHWEYKK",
    "...KYYYYOO",
    ".KKKYYYYKK",
    "KHHYYYYYDK",
    "KYYYYYYDDK",
    ".KKKKKKKK.",
]

# Thick Dark Industrial Steam Plume (14x7 at px=3 -> 42x21px)
STEAM_PALETTE = {"D": "#334155", "M": "#64748b", "L": "#94a3b8", "E": "#f97316"}
STEAM_GRID = [
    "....MMMMM.....",
    "..MMLLLLLMM...",
    ".MLLLLLLLLMM..",
    "MLLLLLMMMMDDM.",
    ".DMMMMDDDDDD..",
    "..DDDEDDDDD...",
    "....DDDDD.....",
]


def build_fortress_racks() -> str:
    """Renders 4 menacing crimson-dominant high-density GPU server bays across the citadel."""
    lines = ['    <!-- 4 Menacing High-Density GPU Rack Bays -->']
    bay_xs = [410, 514, 618, 722]
    led_colors = ["#ef4444", "#f97316", "#ef4444", "#facc15", "#38bdf8"]
    for b_idx, bx in enumerate(bay_xs):
        lines.append(f'    <rect x="{bx}" y="176" width="92" height="92" fill="#06070d" stroke="#450a0a" stroke-width="2" />')
        lines.append(f'    <rect x="{bx + 2}" y="178" width="88" height="2" fill="#dc2626" fill-opacity="0.55" />')
        for row in range(6):
            ry = 184 + row * 13
            lines.append(f'    <rect x="{bx + 5}" y="{ry}" width="82" height="9" fill="#0f1320" stroke="#1e293b" stroke-width="1" />')
            # Glowing heat vents
            for vx in range(bx + 52, bx + 82, 6):
                lines.append(f'    <rect x="{vx}" y="{ry + 2}" width="3" height="5" fill="#7f1d1d" fill-opacity="0.7" />')
            # 5 aggressive blinking GPU LEDs
            for l_i in range(5):
                lx = bx + 9 + l_i * 8
                col = led_colors[(b_idx * 2 + row * 3 + l_i) % len(led_colors)]
                cls = f"led{((b_idx + row + l_i) % 3) + 1}"
                lines.append(f'    <rect x="{lx}" y="{ry + 3}" width="4" height="3" fill="{col}" class="{cls}" />')
    return "\n".join(lines)


def render_datacenter_svg(holiday: str | None = None) -> str:
    _, theme = get_theme(holiday)
    border = theme["border"]
    corner = theme["corner"]

    overlord_svg = grid_to_rects(OVERLORD_GRID, OVERLORD_PALETTE, ox=556, oy=48, px=4)
    duck_svg = grid_to_rects(DUCK_GRID, DUCK_PALETTE, ox=34, oy=238, px=2)
    steam1 = grid_to_rects(STEAM_GRID, STEAM_PALETTE, ox=426, oy=48, px=3)
    steam2 = grid_to_rects(STEAM_GRID, STEAM_PALETTE, ox=764, oy=46, px=3)
    racks_svg = build_fortress_racks()

    # Fast rushing cyan coolant slugs in main upper pipe (y=170) & lower booster pipe (y=198)
    slugs_top = []
    slugs_bot = []
    for i in range(6):
        sx = 166 + i * 42
        slugs_top.append(
            f'      <rect x="{sx}" y="172" width="22" height="8" fill="#38bdf8" />\n'
            f'      <rect x="{sx + 4}" y="173" width="10" height="3" fill="#e0f2fe" />'
        )
        slugs_bot.append(
            f'      <rect x="{sx}" y="201" width="18" height="6" fill="#0ea5e9" />\n'
            f'      <rect x="{sx + 3}" y="202" width="8" height="2" fill="#bae6fd" />'
        )

    # Vertical intake suction bubbles racing UP
    up_bubbles = []
    for i in range(5):
        by = 178 + i * 18
        up_bubbles.append(
            f'      <rect x="148" y="{by}" width="10" height="8" fill="#38bdf8" />\n'
            f'      <rect x="150" y="{by + 1}" width="4" height="3" fill="#e0f2fe" />'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 318" width="880" height="318" role="img" aria-label="Colossal AI Overlords Citadel Siphoning Naga River Water">
  <defs>
    <linearGradient id="overlordSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#05040a" />
      <stop offset="45%" stop-color="#140710" />
      <stop offset="82%" stop-color="#2a0a14" />
      <stop offset="100%" stop-color="#3b0d14" />
    </linearGradient>
    <radialGradient id="crimsonAura" cx="71%" cy="32%" r="34%">
      <stop offset="0%" stop-color="#ef4444" stop-opacity="0.42" />
      <stop offset="50%" stop-color="#991b1b" stop-opacity="0.18" />
      <stop offset="100%" stop-color="#05040a" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="laserBeam" x1="1" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ef4444" stop-opacity="0.55" />
      <stop offset="60%" stop-color="#dc2626" stop-opacity="0.22" />
      <stop offset="100%" stop-color="#ef4444" stop-opacity="0" />
    </linearGradient>
    <clipPath id="hPipeTop">
      <rect x="162" y="170" width="234" height="12" />
    </clipPath>
    <clipPath id="hPipeBot">
      <rect x="162" y="199" width="234" height="10" />
    </clipPath>
    <clipPath id="vPipeClip">
      <rect x="146" y="178" width="14" height="92" />
    </clipPath>
    <clipPath id="citadelClip">
      <rect x="5" y="39" width="870" height="244" />
    </clipPath>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes flowFast {{ 0% {{ transform: translateX(-42px); }} 100% {{ transform: translateX(42px); }} }}
      @keyframes suckFast {{ 0% {{ transform: translateY(18px); }} 100% {{ transform: translateY(-18px); }} }}
      @keyframes waveBob {{ 0%, 100% {{ transform: translateX(0px); }} 50% {{ transform: translateX(6px); }} }}
      @keyframes duckPanic {{ 0%, 100% {{ transform: translate(0px, 0px); }} 50% {{ transform: translate(2px, -3px); }} }}
      @keyframes exclaimBlink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.15; }} }}
      @keyframes steamBillow {{
        0% {{ transform: translate(0px, 16px); opacity: 0; }}
        25% {{ opacity: 0.9; }}
        80% {{ opacity: 0.55; }}
        100% {{ transform: translate(-16px, -26px); opacity: 0; }}
      }}
      @keyframes bossHover {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-3px); }} }}
      @keyframes laserSweep {{
        0%, 100% {{ transform: rotate(-6deg); opacity: 0.72; }}
        50% {{ transform: rotate(9deg); opacity: 0.95; }}
      }}
      @keyframes plasmaZap {{
        0%, 78%, 100% {{ opacity: 0; }}
        80%, 84% {{ opacity: 1; }}
        86% {{ opacity: 0.2; }}
        88%, 92% {{ opacity: 0.95; }}
      }}
      @keyframes ledA {{ 0%, 45% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.15; }} }}
      @keyframes ledB {{ 0%, 30%, 70%, 100% {{ opacity: 1; }} 45%, 60% {{ opacity: 0.15; }} }}
      @keyframes ledC {{ 0%, 60% {{ opacity: 0.2; }} 65%, 95% {{ opacity: 1; }} 100% {{ opacity: 0.2; }} }}
      @keyframes redAlert {{ 0%, 49% {{ fill: #ef4444; }} 50%, 100% {{ fill: #facc15; }} }}

      .pipeTop {{ animation: flowFast 0.55s linear infinite; }}
      .pipeBot {{ animation: flowFast 0.75s linear infinite 0.2s; }}
      .pipeUp {{ animation: suckFast 0.45s linear infinite; }}
      .wave {{ animation: waveBob 2.4s steps(4, end) infinite; }}
      .duck {{ animation: duckPanic 1.2s steps(2, end) infinite; }}
      .panicMark {{ animation: exclaimBlink 0.9s steps(1, end) infinite; }}
      .steam1 {{ animation: steamBillow 3.0s steps(6, end) infinite; }}
      .steam2 {{ animation: steamBillow 3.5s steps(6, end) infinite 1.3s; }}
      .bossCore {{ animation: bossHover 2.8s steps(2, end) infinite; }}
      .scanner {{ animation: laserSweep 4.6s ease-in-out infinite; transform-origin: 620px 88px; }}
      .zap1 {{ animation: plasmaZap 3.2s steps(2, end) infinite; }}
      .zap2 {{ animation: plasmaZap 3.8s steps(2, end) infinite 1.5s; }}
      .led1 {{ animation: ledA 0.9s steps(1, end) infinite; }}
      .led2 {{ animation: ledB 1.3s steps(1, end) infinite 0.2s; }}
      .led3 {{ animation: ledC 1.1s steps(1, end) infinite 0.5s; }}
      .dcLed {{ animation: redAlert 0.9s steps(1, end) infinite; }}
    </style>
  </defs>

  <!-- Light-mode friendly crisp outer contrast halo -->
  <rect x="0" y="0" width="880" height="318" fill="#0d1117" />
  <rect x="5" y="5" width="870" height="308" fill="url(#overlordSky)" />
  <rect x="5" y="39" width="870" height="244" fill="url(#crimsonAura)" />

  <g shape-rendering="crispEdges">
    <!-- Holiday-synced outer pixel frame -->
    <rect x="9" y="1" width="862" height="4" fill="{border}" />
    <rect x="9" y="313" width="862" height="4" fill="{border}" />
    <rect x="1" y="9" width="4" height="300" fill="{border}" />
    <rect x="875" y="9" width="4" height="300" fill="{border}" />
    <rect x="5" y="5" width="4" height="4" fill="{corner}" />
    <rect x="871" y="5" width="4" height="4" fill="{corner}" />
    <rect x="5" y="309" width="4" height="4" fill="{corner}" />
    <rect x="871" y="309" width="4" height="4" fill="{corner}" />

    <!-- Title Bar -->
    <rect x="5" y="5" width="870" height="32" fill="#14090e" />
    <rect x="5" y="37" width="870" height="2" fill="#dc2626" />
    <rect x="18" y="15" width="12" height="12" fill="#ef4444" />
    <rect x="38" y="15" width="12" height="12" fill="#facc15" />
    <rect x="58" y="15" width="12" height="12" fill="#39d353" />
    <rect x="614" y="17" width="8" height="8" class="dcLed" />
  </g>

  <!-- Main Colossal AI Overlords Citadel Scene -->
  <g clip-path="url(#citadelClip)">
    <!-- Sweeping Red AI Laser Scanner Beam scanning down toward the river & duck! -->
    <polygon points="620,88 18,244 138,274" fill="url(#laserBeam)" class="scanner" />

    <g shape-rendering="crispEdges">
      <!-- Distant Industrial Skyline / Red Embers in Storm Sky -->
      <rect x="46" y="58" width="3" height="3" fill="#fca5a5" />
      <rect x="132" y="72" width="2" height="2" fill="#facc15" />
      <rect x="256" y="54" width="3" height="3" fill="#ef4444" />
      <rect x="348" y="84" width="2" height="2" fill="#fca5a5" />
      <rect x="844" y="64" width="3" height="3" fill="#ef4444" />

      <!-- Thick Dark Industrial Steam Clouds billowing from Twin Smokestacks -->
      <g class="steam1">
{steam1}
      </g>
      <g class="steam2">
{steam2}
      </g>

      <!-- Crackling Plasma Arcs Jumping off the Enlarged Overlord's Horns -->
      <g class="zap1" fill="#38bdf8">
        <rect x="524" y="54" width="10" height="3" />
        <rect x="534" y="50" width="8" height="4" fill="#ffffff" />
        <rect x="542" y="54" width="12" height="3" />
        <rect x="514" y="58" width="10" height="3" fill="#ef4444" />
      </g>
      <g class="zap2" fill="#ef4444">
        <rect x="686" y="54" width="12" height="3" />
        <rect x="698" y="50" width="8" height="4" fill="#fef08a" />
        <rect x="706" y="56" width="10" height="3" />
        <rect x="716" y="60" width="10" height="3" fill="#38bdf8" />
      </g>

      <!-- Heavy Armored Neck Conduits Plugging the Giant Overlord into the Citadel -->
      <rect x="582" y="124" width="14" height="18" fill="#1e293b" stroke="#475569" stroke-width="2" />
      <rect x="644" y="124" width="14" height="18" fill="#1e293b" stroke="#475569" stroke-width="2" />
      <rect x="606" y="124" width="28" height="18" fill="#111827" stroke="#dc2626" stroke-width="2" />
      <rect x="614" y="128" width="12" height="4" fill="#ef4444" class="led1" />
      <rect x="614" y="134" width="12" height="4" fill="#f97316" class="led2" />

      <!-- Twin Brutalist Cooling Smokestacks flanking the AI Overlord Titan -->
      <rect x="434" y="82" width="44" height="58" fill="#111827" stroke="#475569" stroke-width="2" />
      <rect x="428" y="78" width="56" height="8" fill="#334155" stroke="#64748b" stroke-width="1" />
      <rect x="444" y="88" width="24" height="5" fill="#ef4444" fill-opacity="0.7" />
      <rect x="442" y="102" width="28" height="4" fill="#facc15" />
      <rect x="442" y="106" width="28" height="4" fill="#05070b" />

      <rect x="770" y="82" width="44" height="58" fill="#111827" stroke="#475569" stroke-width="2" />
      <rect x="764" y="78" width="56" height="8" fill="#334155" stroke="#64748b" stroke-width="1" />
      <rect x="780" y="88" width="24" height="5" fill="#ef4444" fill-opacity="0.7" />
      <rect x="778" y="102" width="28" height="4" fill="#facc15" />
      <rect x="778" y="106" width="28" height="4" fill="#05070b" />

      <!-- Massive Armored Monolith Pedestal Supporting the Giant AI Overlord -->
      <rect x="394" y="138" width="464" height="145" fill="#0b0e17" stroke="#475569" stroke-width="2" />
      <rect x="398" y="142" width="456" height="24" fill="#160a10" stroke="#7f1d1d" stroke-width="1" />
      <!-- Armored Citadel Buttresses / Spikes -->
      <rect x="392" y="130" width="14" height="10" fill="#334155" />
      <rect x="846" y="130" width="14" height="10" fill="#334155" />

      <!-- Menacing Red Neon Banner Built Into Citadel Brow -->
      <rect x="524" y="144" width="192" height="20" fill="#090408" stroke="#ef4444" stroke-width="2" />

      <!-- COLOSSAL 32x21 MECHA-TITAN AI OVERLORD HEAD LOOMING OVER THE CITADEL! -->
      <g class="bossCore">
{overlord_svg}
      </g>

      <!-- 4 High-Density Crimson GPU Rack Bays -->
{racks_svg}

      <!-- Right-Wing Core Reactor Bar Meter -->
      <rect x="822" y="176" width="26" height="92" fill="#06070d" stroke="#7f1d1d" stroke-width="2" />
      <rect x="828" y="184" width="14" height="12" fill="#ef4444" class="led1" />
      <rect x="828" y="200" width="14" height="12" fill="#f97316" class="led2" />
      <rect x="828" y="216" width="14" height="12" fill="#facc15" />
      <rect x="828" y="232" width="14" height="12" fill="#38bdf8" class="led3" />
      <rect x="828" y="248" width="14" height="14" fill="#38bdf8" />

      <!-- Shrinking Naga River (Visibly Draining Low!) -->
      <rect x="5" y="252" width="214" height="31" fill="#0369a1" />
      <rect x="5" y="252" width="214" height="6" fill="#0284c7" />
      <rect x="5" y="268" width="214" height="15" fill="#0c4a6e" />
      <!-- Exposed Dry Muddy Riverbank showing how much water the AI already sucked! -->
      <rect x="208" y="236" width="18" height="47" fill="#451a03" />
      <rect x="216" y="230" width="178" height="53" fill="#1c1917" />
      <rect x="216" y="230" width="178" height="5" fill="#3f6212" />
      <rect x="216" y="235" width="178" height="6" fill="#292524" />

      <!-- Animated River Ripples + Violent Suction Whirlpool -->
      <g class="wave">
        <rect x="16" y="255" width="26" height="2" fill="#7dd3fc" />
        <rect x="74" y="258" width="30" height="2" fill="#38bdf8" />
        <rect x="118" y="254" width="24" height="2" fill="#bae6fd" />
        <rect x="176" y="257" width="28" height="2" fill="#7dd3fc" />
      </g>

      <!-- Tiny Panicking Pixel Duck -->
      <g class="duck">
{duck_svg}
      </g>
      <!-- Blinking Red Panic "!" Above the Duck -->
      <g class="panicMark" fill="#ef4444">
        <rect x="43" y="220" width="3" height="9" />
        <rect x="43" y="232" width="3" height="3" />
      </g>

      <!-- Warning Signpost Beside the Pipes -->
      <rect x="292" y="212" width="4" height="20" fill="#64748b" />
      <rect x="234" y="138" width="122" height="20" fill="#090408" stroke="#ef4444" stroke-width="2" />
      <rect x="292" y="158" width="4" height="12" fill="#64748b" />

      <!-- MASSIVE DOUBLE-BARRELED SUCTION PIPELINE -->
      <!-- Vertical Main Intake Pipe plunging into river -->
      <rect x="142" y="166" width="22" height="106" fill="#334155" stroke="#64748b" stroke-width="2" />
      <rect x="146" y="178" width="14" height="92" fill="#071324" />
      <!-- Heavy Vacuum Nozzle + Whirlpool Splash -->
      <rect x="134" y="266" width="38" height="9" fill="#475569" stroke="#94a3b8" stroke-width="1" />
      <rect x="136" y="275" width="8" height="4" fill="#bae6fd" class="pipeUp" />
      <rect x="160" y="276" width="8" height="4" fill="#7dd3fc" class="pipeUp" />

      <!-- Primary Horizontal Coolant Pipe -->
      <rect x="142" y="166" width="256" height="20" fill="#334155" stroke="#64748b" stroke-width="2" />
      <rect x="162" y="170" width="234" height="12" fill="#071324" />

      <!-- Secondary Booster Suction Pipe -->
      <rect x="158" y="196" width="240" height="16" fill="#1e293b" stroke="#475569" stroke-width="2" />
      <rect x="162" y="199" width="234" height="10" fill="#071324" />

      <!-- Animated High-Pressure Water Racing UP & RIGHT into the Citadel -->
      <g clip-path="url(#vPipeClip)">
        <g class="pipeUp">
{chr(10).join(up_bubbles)}
        </g>
      </g>
      <g clip-path="url(#hPipeTop)">
        <g class="pipeTop">
{chr(10).join(slugs_top)}
        </g>
      </g>
      <g clip-path="url(#hPipeBot)">
        <g class="pipeBot">
{chr(10).join(slugs_bot)}
        </g>
      </g>

      <!-- Pipe Flanges, Support Pillars & Hazard Intake Valves -->
      <rect x="226" y="162" width="10" height="54" fill="#64748b" stroke="#05070b" stroke-width="1" />
      <rect x="229" y="216" width="4" height="16" fill="#475569" />
      <rect x="334" y="162" width="10" height="54" fill="#64748b" stroke="#05070b" stroke-width="1" />
      <rect x="337" y="216" width="4" height="16" fill="#475569" />

      <!-- Hazard Warning Intake Valve on Citadel Wall -->
      <rect x="392" y="162" width="10" height="54" fill="#facc15" />
      <rect x="392" y="168" width="10" height="6" fill="#05070b" />
      <rect x="392" y="180" width="10" height="6" fill="#05070b" />
      <rect x="392" y="192" width="10" height="6" fill="#05070b" />
      <rect x="392" y="204" width="10" height="6" fill="#05070b" />
    </g>
  </g>

  <!-- Bottom Telemetry Strip -->
  <g shape-rendering="crispEdges">
    <rect x="5" y="283" width="870" height="30" fill="#09050a" />
    <rect x="5" y="283" width="870" height="2" fill="#7f1d1d" />
  </g>

  <!-- Text Labels -->
  <text x="86" y="26" class="mono" font-size="12.5" font-weight="700" fill="#fca5a5">pinakro@adnu:~/citadel — ./overlords_dc.sh --drain</text>
  <text x="858" y="26" text-anchor="end" class="mono" font-size="11.5" font-weight="800" fill="#ef4444">[⚠ OVERLORD CORE: 108°C]</text>

  <!-- Citadel Banner Text -->
  <text x="620" y="158" text-anchor="middle" class="mono" font-size="12" font-weight="800" fill="#fca5a5">⚠ AI OVERLORDS // CORE 01</text>

  <!-- Warning Sign Text -->
  <text x="295" y="152" text-anchor="middle" class="mono" font-size="9.5" font-weight="800" fill="#fca5a5">DRAINING RIVER → GPUs</text>

  <!-- Bottom Telemetry Text -->
  <text x="20" y="302" class="mono" font-size="11" fill="#94a3b8"><tspan fill="#38bdf8">&gt; SIPHON:</tspan> <tspan fill="#fef08a" font-weight="700">94,000 L/s</tspan> <tspan fill="#ef4444">(RIVER: 12%)</tspan></text>
  <text x="502" y="302" text-anchor="middle" class="mono" font-size="11" fill="#e9d5ff">FEEDING: ANTIGRAVITY · CLAUDE · &amp; CO.</text>
  <text x="860" y="302" text-anchor="end" class="mono" font-size="11" font-weight="800" fill="#ef4444">[INSATIABLE 💧]</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render colossal AI Overlords citadel datacenter SVG.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(DATACENTER_SVG_PATH), exist_ok=True)
    with open(DATACENTER_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_datacenter_svg(args.holiday))
    hol, _ = get_theme(args.holiday)
    print(f"Rendered Colossal AI Overlords datacenter.svg (holiday={hol}).")


if __name__ == "__main__":
    main()
