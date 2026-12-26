#!/usr/bin/env python3
"""
Appends a sanitized visitor entry to guestbook.json and renders an animated
16-bit pixel-art "Charon the Ferryman — River Styx Note Delivery" SVG
(assets/guestbook.svg) displaying the live visitor notes from guestbook.json:
  - Subterranean underworld cavern with stalactites, glowing spectral will-o'-wisps,
    ancient Greek stone columns, and a Note Delivery Pier on the right shore
  - Detailed 16-bit pixel Charon in tattered dark hooded robes with glowing cyan
    eyes, ferryman's oar, hanging spectral bow lantern, and a wooden skiff loaded
    with wax-sealed parchment visitor notes gliding across the shimmering River Styx
  - Obsidian & spectral-teal Ferryman's Manifest panel rendering live notes from
    guestbook.json (strictly XML-escaped for safety)
  - Ornate underworld obsidian, bronze-gold & spectral-cyan frame with corner Obol coins
"""
import argparse
import datetime
import html
import json
import os
import re
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUESTBOOK_PATH = os.path.join(ROOT, "guestbook.json")
GUESTBOOK_SVG_PATH = os.path.join(ROOT, "assets", "guestbook.svg")
README_PATH = os.path.join(ROOT, "README.md")

START_MARKER = "<!-- GUESTBOOK:START -->"
END_MARKER = "<!-- GUESTBOOK:END -->"
MAX_ENTRIES = 8
DISPLAY_ENTRIES = 4


def sanitize(text: str, max_len: int = 66) -> str:
    cleaned = re.sub(r"[\r\n\t`]+", " ", text or "")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 1].rstrip() + "…"
    return cleaned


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


# =============================================================================
# 16-BIT PIXEL CHARON THE FERRYMAN, BOAT, LANTERN & DELIVERED SCROLLS
# =============================================================================
# Combined high-detail Charon + Skiff + Wax-Sealed Notes + Hanging Bow Lantern
# Grid: 46x26 at px=3 -> 138x78px!
CHARON_PALETTE = {
    "K": "#05070c",  # crisp ink outline
    "C": "#1e293b",  # dark underworld cloak mid
    "c": "#0f172a",  # deep cloak shadow
    "H": "#334155",  # tattered cloak rim highlight
    "T": "#2dd4bf",  # glowing spectral cyan eye / lantern glow
    "W": "#ccfbf1",  # bright spectral core
    "w": "#78350f",  # weathered dark oak skiff wood
    "B": "#92400e",  # warm oak hull plank
    "b": "#451a03",  # deep shadowed skiff hull
    "Y": "#facc15",  # golden lantern frame & obol glint
    "D": "#ca8a04",  # antique bronze-gold trim
    "P": "#fef3c7",  # glowing parchment visitor note scroll
    "p": "#e7d5a8",  # parchment shadow
    "R": "#dc2626",  # crimson wax seal on visitor note!
    "S": "#a16207",  # ferryman's wooden oar shaft
    "s": "#713f12",  # oar blade shadow
}

CHARON_BOAT_GRID = [
    "..............KKKK............................",
    ".............KccccK...........................",
    "............KccHHccK..........................",
    "...........KccKKKKccK.........................",
    "...........KcKTKKTKcK.........................",
    "...........KccKKKKccK.........................",
    "............KccHHccK................KKKK......",
    "...........KcccHHcccK..............KDDDDK.....",
    "..........KccCCHHCCccK............KD....KDK...",
    ".........KccCCCHHCCCccKS..........KD...KYK....",
    "........KccCCCCHHCCCccKSS.........KD..KYWYK...",
    ".......KccCCCCCHHCCCccK.SS........KD..KWTWK...",
    "......KccCCCCCCHHCCCCcK..SS.......KD...KYK....",
    "......KccCCCCCCHHCCCCcK...SS......KD....K.....",
    ".....KccCCCCCCCHHCCCCcK....SS.....KD..........",
    "....KccCCCCCCCCHHCCCCcK.KKK.SS.KKKDK..........",
    "KK..KccCCCCCCCCHHCCCCcKPPPPK.SKPPPPK..........",
    "KDK.KccCCCCCCCCHHCCCCcKPPRPK..KPPRPK..........",
    ".KDK.KccccccccCHHCCCCcKppppK..KppppK..........",
    ".KBDKKKKKKKKKKKKKKKKKKKKKKKKKKKKKKBDK.........",
    "..KBBBBBBwBBBBBBwBBBBBBwBBBBBBBBBBBBK.........",
    "...KwwwwwwwwwwwwwwwwwwwwwwwSSwwwwwwK..........",
    "....KbbbbbbbbbbbbbbbbbbbbbbbSSbbbbK...........",
    ".....KKKKKKKKKKKKKKKKKKKKKKKKssKKK............",
    ".............................KssK.............",
    "..............................KK..............",
]

# Ancient Cracked Greek Stone Delivery Pier + Glowing Note Lectern (Right Shore)
# 26x22 at px=3 -> 78x66px
PIER_PALETTE = {
    "K": "#05070c", "L": "#94a3b8", "M": "#64748b", "D": "#334155", "d": "#1e293b",
    "Y": "#facc15", "G": "#ca8a04", "T": "#2dd4bf", "W": "#ccfbf1",
    "P": "#fef3c7", "R": "#dc2626",
}
PIER_GRID = [
    "..................KKKK....",
    ".................KLLLLK...",
    "................KLDDDDLK..",
    ".................KMMMMK...",
    ".................KMLMMK...",
    ".................KMLMMK...",
    ".....KKKKK.......KMLMMK...",
    "....KPPPPPK......KMLMMK...",
    "....KPPRPPK......KMLMMK...",
    "....KPPPPPK......KMLMMK...",
    "...KKKKKKKKK.....KMLMMK...",
    "...KGGYYYGGK.....KMLMMK...",
    "....KDDDDDK......KMLMMK...",
    ".....KMMMK......KKLLLLKK..",
    ".....KMMMK.....KMMMMMMMMK.",
    "KKKKKKKKKKKKKKKKKKKKKKKKKK",
    "KLLLLLLLLLLLLLLLLLLLLLLLLK",
    "KMMMMMMMMMMMMMMMMMMMMMMMMK",
    "KDDDDDDDDDDDDDDDDDDDDDDDDK",
    "..KdddK......KdddK....KddK",
    "..KdddK......KdddK....KddK",
    "..KKKKK......KKKKK....KKKK",
]

# Left Shore Ancient Greek Ruined Column Silhouette (12x22 at px=3 -> 36x66px)
COLUMN_GRID = [
    "..KKKKKKKK..",
    ".KLLLLLLLLK.",
    ".KDDDDDDDDK.",
    "..KMMLLMMK..",
    "..KMMLLMMK..",
    "..KMMLLMMK..",
    "..KMMLLMMK..",
    "..KMMLLMMK..",
    "..KMMLLMMK..",
    "..KMMLLMMK..",
    "..KMMLLMMK..",
    "..KMMLLMMK..",
    "..KMMLLMMK..",
    "..KMMLLMMK..",
    "..KMMLLMMK..",
    ".KKLLLLLLKK.",
    "KMMMMMMMMMMK",
    "KDDDDDDDDDDK",
    "KddddddddddK",
    "KddddddddddK",
    "KKKKKKKKKKKK",
]


def build_styx_border() -> str:
    """Renders an ornate Underworld obsidian, antique-gold & spectral-cyan border with Corner Obols."""
    lines = ['    <!-- Underworld Obsidian, Bronze-Gold & Spectral-Styx Border -->']
    lines.extend([
        '    <rect x="1" y="1" width="878" height="6" fill="#131622" />',
        '    <rect x="1" y="303" width="878" height="6" fill="#131622" />',
        '    <rect x="1" y="1" width="6" height="308" fill="#131622" />',
        '    <rect x="873" y="1" width="6" height="308" fill="#131622" />',

        # Spectral teal + antique bronze dual rail
        '    <rect x="12" y="2" width="856" height="2" fill="#2dd4bf" />',
        '    <rect x="12" y="5" width="856" height="1" fill="#ca8a04" />',
        '    <rect x="12" y="306" width="856" height="2" fill="#2dd4bf" />',
        '    <rect x="12" y="304" width="856" height="1" fill="#ca8a04" />',

        '    <rect x="2" y="12" width="2" height="286" fill="#2dd4bf" />',
        '    <rect x="5" y="12" width="1" height="286" fill="#ca8a04" />',
        '    <rect x="876" y="12" width="2" height="286" fill="#2dd4bf" />',
        '    <rect x="874" y="12" width="1" height="286" fill="#ca8a04" />',
    ])

    # Greek meander bronze notches along top & bottom rails
    for x in range(44, 836, 48):
        lines.append(f'    <rect x="{x}" y="2" width="10" height="2" fill="#facc15" />')
        lines.append(f'    <rect x="{x}" y="306" width="10" height="2" fill="#facc15" />')

    # Four Corner Golden Charon's Obol Coins
    for cx, cy in [(1, 1), (869, 1), (1, 299), (869, 299)]:
        lines.append(f'    <rect x="{cx}" y="{cy}" width="10" height="10" fill="#090b12" />')
        lines.append(f'    <rect x="{cx + 1}" y="{cy + 1}" width="8" height="8" fill="#ca8a04" />')
        lines.append(f'    <rect x="{cx + 2}" y="{cy + 2}" width="6" height="6" fill="#facc15" />')
        lines.append(f'    <rect x="{cx + 4}" y="{cy + 4}" width="2" height="2" fill="#fefce8" />')

    return "\n".join(lines)


def build_cavern_stalactites() -> str:
    """Renders jagged underworld cavern ceiling stalactites along y=39..64."""
    lines = ['    <!-- Underworld Cavern Ceiling Stalactites -->']
    specs = [
        (16, 18, 16), (48, 12, 10), (96, 22, 20), (144, 14, 12), (206, 20, 18),
        (268, 16, 14), (336, 24, 22), (402, 14, 12), (476, 20, 18), (546, 16, 14),
        (612, 22, 18), (682, 14, 12), (748, 20, 18), (814, 16, 14), (848, 18, 16),
    ]
    for sx, sw, sh in specs:
        steps = max(2, sh // 4)
        for i in range(steps):
            w = max(4, int(sw * (1.0 - i / steps)))
            lx = sx + (sw - w) // 2
            lines.append(f'    <rect x="{lx}" y="{39 + i * 4}" width="{w}" height="4" fill="#0b101c" />')
            if w > 6:
                lines.append(f'    <rect x="{lx + 2}" y="{39 + i * 4}" width="2" height="4" fill="#1b263b" />')
    return "\n".join(lines)


def build_river_styx_waves() -> str:
    """Renders dark shimmering River Styx surface with glowing spectral cyan wave streaks."""
    lines = ['    <!-- Shimmering River Styx Waters -->']
    lines.append('    <rect x="7" y="132" width="866" height="36" fill="#06141f" />')
    lines.append('    <rect x="7" y="132" width="866" height="3" fill="#0f3443" />')
    lines.append('    <rect x="7" y="142" width="866" height="26" fill="#040d15" />')

    # Animated spectral cyan water wave ripples
    lines.append('    <g class="styxWaveA">')
    for wx, wy, ww in [
        (24, 136, 42), (120, 140, 56), (228, 136, 48), (344, 144, 64),
        (468, 138, 52), (590, 146, 58), (706, 137, 46), (802, 142, 44),
        (76, 154, 48), (290, 156, 54), (522, 154, 62), (748, 156, 42),
    ]:
        lines.append(f'      <rect x="{wx}" y="{wy}" width="{ww}" height="2" fill="#14b8a6" fill-opacity="0.55" />')
        lines.append(f'      <rect x="{wx + 6}" y="{wy}" width="{ww // 3}" height="2" fill="#5eead4" fill-opacity="0.75" />')
    lines.append('    </g>')

    lines.append('    <g class="styxWaveB">')
    for wx, wy, ww in [
        (68, 146, 44), (178, 150, 50), (398, 137, 46), (512, 144, 52),
        (648, 140, 48), (766, 150, 42), (240, 160, 44), (618, 160, 46),
    ]:
        lines.append(f'      <rect x="{wx}" y="{wy}" width="{ww}" height="2" fill="#0d9488" fill-opacity="0.5" />')
    lines.append('    </g>')
    return "\n".join(lines)


def render_guestbook_svg(entries: list) -> str:
    charon_svg = grid_to_rects(CHARON_BOAT_GRID, CHARON_PALETTE, ox=0, oy=0, px=3)
    pier_svg = grid_to_rects(PIER_GRID, PIER_PALETTE, ox=780, oy=94, px=3)
    col_l_svg = grid_to_rects(COLUMN_GRID, PIER_PALETTE, ox=16, oy=96, px=3)

    stalactites_svg = build_cavern_stalactites()
    waves_svg = build_river_styx_waves()
    border_svg = build_styx_border()

    # Format up to DISPLAY_ENTRIES notes safely into the Ferryman's Manifest panel (y=184..288)
    shown = entries[:DISPLAY_ENTRIES]
    note_rows = []
    note_coins = []
    for idx, entry in enumerate(shown):
        ry = 204 + idx * 21
        date = html.escape(str(entry.get("date", "----")))
        user = html.escape(f"@{entry.get('user', 'guest')}")
        msg = html.escape(sanitize(str(entry.get("message", "")), max_len=74))
        note_coins.append(
            f'    <rect x="26" y="{ry - 8}" width="7" height="7" fill="#ca8a04" />\n'
            f'    <rect x="27" y="{ry - 7}" width="5" height="5" fill="#facc15" />\n'
            f'    <rect x="28" y="{ry - 6}" width="2" height="2" fill="#fefce8" />'
        )
        note_rows.append(
            f'  <text x="42" y="{ry}" class="mono" font-size="11.2" fill="#5eead4">[{date}]</text>\n'
            f'  <text x="128" y="{ry}" class="mono" font-size="11.2" font-weight="700" fill="#fde047">{user}</text>\n'
            f'  <text x="284" y="{ry}" class="mono" font-size="11.2" fill="#2dd4bf">::</text>\n'
            f'  <text x="304" y="{ry}" class="mono" font-size="11.2" fill="#e2e8f0">{msg}</text>'
        )

    for idx in range(len(shown), DISPLAY_ENTRIES):
        ry = 204 + idx * 21
        note_coins.append(
            f'    <rect x="27" y="{ry - 7}" width="5" height="5" fill="#1e293b" stroke="#334155" stroke-width="1" />'
        )
        placeholder = (
            "Awaiting next soul's message... click below to pay 1 obol."
            if idx == len(shown)
            else "··· river styx manifest slot open ···"
        )
        note_rows.append(
            f'  <text x="42" y="{ry}" class="mono" font-size="11" fill="#475569" font-style="italic">{html.escape(placeholder)}</text>'
        )

    total_count = len(entries)
    count_label = f"{total_count} NOTE" if total_count == 1 else f"{total_count} NOTES"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 310" width="880" height="310" role="img" aria-label="Charon the Ferryman Delivering Visitor Notes Across the River Styx">
  <defs>
    <linearGradient id="styxSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#05070e" />
      <stop offset="48%" stop-color="#0a1322" />
      <stop offset="100%" stop-color="#0d2633" />
    </linearGradient>
    <radialGradient id="lanternAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#5eead4" stop-opacity="0.68" />
      <stop offset="45%" stop-color="#14b8a6" stop-opacity="0.26" />
      <stop offset="100%" stop-color="#0a1322" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="pierGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#facc15" stop-opacity="0.34" />
      <stop offset="55%" stop-color="#2dd4bf" stop-opacity="0.14" />
      <stop offset="100%" stop-color="#0a1322" stop-opacity="0" />
    </radialGradient>
    <clipPath id="styxClip">
      <rect x="7" y="39" width="866" height="129" />
    </clipPath>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes ferryCross {{
        0% {{ transform: translate(76px, 78px); }}
        25% {{ transform: translate(236px, 75px); }}
        50% {{ transform: translate(404px, 79px); }}
        75% {{ transform: translate(556px, 75px); }}
        90% {{ transform: translate(602px, 77px); }}
        100% {{ transform: translate(76px, 78px); }}
      }}
      @keyframes waveDriftA {{
        0%, 100% {{ transform: translateX(0px); }}
        50% {{ transform: translateX(-16px); }}
      }}
      @keyframes waveDriftB {{
        0%, 100% {{ transform: translateX(-12px); }}
        50% {{ transform: translateX(12px); }}
      }}
      @keyframes wispFloat {{
        0%, 100% {{ transform: translateY(0px); opacity: 0.9; }}
        50% {{ transform: translateY(-9px); opacity: 0.35; }}
      }}
      @keyframes styxLed {{
        0%, 49% {{ fill: #2dd4bf; }}
        50%, 100% {{ fill: #facc15; }}
      }}

      /* Negative delay places Charon gliding gloriously near center-right on static load */
      .charonFerry {{ animation: ferryCross 22s ease-in-out -10.5s infinite; }}
      .styxWaveA {{ animation: waveDriftA 4.2s ease-in-out infinite; }}
      .styxWaveB {{ animation: waveDriftB 5.4s ease-in-out infinite; }}
      .wisp1 {{ animation: wispFloat 3.0s ease-in-out infinite; }}
      .wisp2 {{ animation: wispFloat 3.8s ease-in-out -1.1s infinite; }}
      .wisp3 {{ animation: wispFloat 4.4s ease-in-out -2.2s infinite; }}
      .ferryLed {{ animation: styxLed 1.8s steps(1, end) infinite; }}
    </style>
  </defs>

  <!-- Crisp dark outer contrast halo for GitHub Light Mode -->
  <rect x="0" y="0" width="880" height="310" fill="#0d1117" />
  <rect x="7" y="7" width="866" height="296" fill="#080c14" />
  <rect x="7" y="39" width="866" height="129" fill="url(#styxSky)" />

  <!-- Clipped River Styx Cavern Scene -->
  <g clip-path="url(#styxClip)">
    <!-- Soft Spectral Glow Over Right-Shore Note Shrine Pier -->
    <circle cx="804" cy="116" r="46" fill="url(#pierGlow)" />
  </g>

  <g clip-path="url(#styxClip)" shape-rendering="crispEdges">
    <!-- Distant Underworld Cavern Mist Horizon -->
    <rect x="7" y="114" width="866" height="18" fill="#0e2a38" fill-opacity="0.45" />
    <rect x="7" y="124" width="866" height="8" fill="#14b8a6" fill-opacity="0.14" />

    <!-- Hanging Cavern Stalactites -->
{stalactites_svg}

    <!-- Ghostly Spectral Will-o'-the-Wisp Soul Embers -->
    <g class="wisp1">
      <rect x="138" y="72" width="4" height="4" fill="#2dd4bf" />
      <rect x="139" y="73" width="2" height="2" fill="#ccfbf1" />
    </g>
    <g class="wisp2">
      <rect x="292" y="62" width="4" height="4" fill="#5eead4" />
      <rect x="293" y="63" width="2" height="2" fill="#ffffff" />
    </g>
    <g class="wisp3">
      <rect x="520" y="68" width="4" height="4" fill="#2dd4bf" />
      <rect x="521" y="69" width="2" height="2" fill="#ccfbf1" />
    </g>
    <g class="wisp1">
      <rect x="698" y="64" width="4" height="4" fill="#facc15" />
      <rect x="699" y="65" width="2" height="2" fill="#fefce8" />
    </g>
    <g class="wisp2">
      <rect x="418" y="56" width="3" height="3" fill="#5eead4" />
    </g>

    <!-- Shimmering River Styx Waters -->
{waves_svg}

    <!-- Left Ruined Greek Column & Right Ancient Note-Delivery Pier Rising From the Styx -->
{col_l_svg}
{pier_svg}

    <!-- CHARON THE FERRYMAN Rowing His Note-Laden Skiff Across the Styx! -->
    <g class="charonFerry">
      <!-- Spectral Lantern Glow Halo Traveling with the Hanging Bow Lantern -->
      <circle cx="122" cy="34" r="32" fill="url(#lanternAura)" />
      <!-- Water Wake Trail Behind Charon's Skiff -->
      <rect x="-34" y="69" width="34" height="3" fill="#2dd4bf" fill-opacity="0.45" />
      <rect x="-56" y="73" width="26" height="2" fill="#5eead4" fill-opacity="0.30" />
{charon_svg}
    </g>
  </g>

  <g shape-rendering="crispEdges">
    <!-- Underworld Terminal Title Bar -->
    <rect x="7" y="7" width="866" height="30" fill="#0d1320" />
    <rect x="7" y="37" width="866" height="2" fill="#2dd4bf" />
    <rect x="20" y="16" width="12" height="12" fill="#dc2626" />
    <rect x="40" y="16" width="12" height="12" fill="#facc15" />
    <rect x="60" y="16" width="12" height="12" fill="#2dd4bf" />
    <rect x="668" y="18" width="8" height="8" class="ferryLed" />

    <!-- Divider Between River Styx Panorama & Ferryman's Manifest Ledger -->
    <rect x="7" y="168" width="866" height="2" fill="#1e293b" />
    <rect x="7" y="170" width="866" height="1" fill="#ca8a04" fill-opacity="0.65" />

    <!-- Illuminated Obsidian Ferryman's Manifest Panel (y=176..296) -->
    <rect x="18" y="178" width="844" height="116" fill="#0a0f1a" stroke="#1e3a4c" stroke-width="1.5" />
    <rect x="18" y="178" width="844" height="2" fill="#2dd4bf" fill-opacity="0.55" />

    <!-- Golden Obol Note Bullets -->
{chr(10).join(note_coins)}

    <!-- Ornate Underworld Obsidian, Bronze-Gold & Spectral-Teal Frame -->
{border_svg}
  </g>

  <!-- Title Bar Text -->
  <text x="86" y="27" class="mono" font-size="12.5" font-weight="700" fill="#99f6e4">pinakro@styx:~/ferry — tail -n {DISPLAY_ENTRIES} /var/log/visitors.log</text>
  <text x="858" y="27" text-anchor="end" class="mono" font-size="11.5" font-weight="800" fill="#facc15">[CHARON'S FERRY · {count_label}]</text>

  <!-- Subtle River Pier Inscription -->
  <text x="774" y="84" text-anchor="end" class="mono" font-size="9.5" font-weight="700" fill="#5eead4" opacity="0.85">NOTE PIER →</text>

  <!-- Delivered Visitor Notes from guestbook.json -->
{chr(10).join(note_rows)}

  <!-- Bottom Manifest Status Whisper -->
  <text x="850" y="287" text-anchor="end" class="mono" font-size="9.5" font-weight="700" fill="#ca8a04">✦ FARE: 1 OBOL — CLICK BELOW TO FERRY YOUR NOTE ACROSS THE STYX ✦</text>
</svg>
'''


def update_readme(entries: list) -> None:
    if not os.path.exists(README_PATH):
        return
    with open(README_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    if START_MARKER not in content or END_MARKER not in content:
        return

    pattern = re.compile(
        re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER),
        flags=re.DOTALL,
    )
    svg_embed = (
        '<p align="center">\n'
        '  <img src="./assets/guestbook.svg" alt="Charon the Ferryman Delivering Visitor Notes Across the River Styx" width="100%" />\n'
        '</p>'
    )
    replacement = f"{START_MARKER}\n{svg_embed}\n{END_MARKER}"
    updated = pattern.sub(lambda _: replacement, content, count=1)

    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(updated)


def main():
    parser = argparse.ArgumentParser(description="Update /var/log/visitors.log guestbook & render Charon SVG.")
    parser.add_argument("--user", help="GitHub username signing the guestbook")
    parser.add_argument("--message", help="Guestbook message")
    args = parser.parse_args()

    entries = []
    if os.path.exists(GUESTBOOK_PATH):
        with open(GUESTBOOK_PATH, "r", encoding="utf-8") as f:
            entries = json.load(f)

    if args.user and args.message:
        msg = sanitize(args.message)
        user = sanitize(args.user.lstrip("@"), max_len=24) or "visitor"
        if msg:
            today = datetime.datetime.now(ZoneInfo("Asia/Manila")).strftime("%Y-%m-%d")
            entries.insert(0, {"date": today, "user": user, "message": msg})
            entries = entries[:MAX_ENTRIES]
            with open(GUESTBOOK_PATH, "w", encoding="utf-8") as f:
                json.dump(entries, f, indent=2)
                f.write("\n")

    os.makedirs(os.path.dirname(GUESTBOOK_SVG_PATH), exist_ok=True)
    with open(GUESTBOOK_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_guestbook_svg(entries))

    update_readme(entries)
    print(f"Synced Charon guestbook SVG ({len(entries)} entries).")


if __name__ == "__main__":
    main()
