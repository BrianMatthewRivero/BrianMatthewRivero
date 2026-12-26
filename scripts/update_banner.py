#!/usr/bin/env python3
"""
Generates the 16-bit Pixel-Art "Grand RPG Realm Entrance Gate" hero banner
(assets/banner.svg) with full holiday theme sync:
  - Starry twilight sky with pixel crescent moon & Mt. Isarog volcanic silhouette
  - Twin-tower medieval stone fortress archway with fluttering heraldic banners,
    open iron portcullis, shimmering mystical portal glow, and flickering torches
  - Holiday-synced castle decorations (Pasko Parol & fairy lights, New Year
    fireworks, Halloween bats & pumpkins, Valentine hearts, PH fiesta bunting)
  - Ornate welcome marquee ("WELCOME TO PINAKRO'S REALM") with zero repeated bio text
  - Animated Pixel Saba Banana Knight holding a tiny sword & shield greeting
    visitors on the cobblestone path ("WELCOME, TRAVELER!")
  - Light-mode friendly crisp dark outer contrast rim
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


# =============================================================================
# 16-BIT PIXEL SABA BANANA KNIGHT (24x24 at px=3 -> 72x72px)
# Wearing a silver visored knight helm with crimson plume, raising a pixel sword
# & holding a golden-trimmed crimson shield to greet travelers!
# =============================================================================
KNIGHT_PALETTE = {
    "K": "#05070b",  # crisp ink outline
    "R": "#e11d48",  # crimson plume & shield field
    "r": "#9f1239",  # deep crimson shadow
    "M": "#e2e8f0",  # gleaming knight helmet & sword steel
    "m": "#94a3b8",  # steel midtone
    "d": "#475569",  # dark iron shadow / visor slit
    "W": "#fefce8",  # specular highlight
    "H": "#fef08a",  # bright banana highlight
    "Y": "#facc15",  # Saba banana gold / shield trim
    "S": "#eab308",  # banana warm gold
    "D": "#ca8a04",  # banana shadow / sword pommel
    "G": "#84cc16",  # green stem neck
    "b": "#5c3a1e",  # dark stem & leather boots
}

BANANA_KNIGHT_GRID = [
    ".........KKK............",
    "........KRRrK...........",
    ".........KRRRK..........",
    "........KKMMMKK.........",
    ".......KMMWWMMmK........",
    ".......KMdddddMK....KK..",
    ".......KMMmmmMMK...KWMK.",
    "........KKGGKKK...KWMmK.",
    "........KgHYYK...KWMmK..",
    ".......KWHYYYSK.KWMmK...",
    "......KWHYYYSSKKYYYK....",
    "..KKKKKWHYYYYSDKDKK.....",
    ".KYRRYKWHYYYYSDK........",
    ".KYWWYKWHYYYSSDK........",
    ".KYRRYKWHYYYSSDK........",
    ".KYRRYKHYYYYSSDK........",
    "..KYYKKYYYYSSDDK........",
    "...KK..KYYSSDDK.........",
    "........KKDDKK..........",
    ".........K..K...........",
    "........KbKKbK..........",
    "........KKKKKK..........",
]

# Flickering Medieval Fortress Wall Torch (7x14 at px=3 -> 21x42px)
TORCH_BASE_PAL = {"K": "#05070b", "Y": "#facc15", "D": "#b45309", "M": "#475569", "d": "#1e293b"}
TORCH_BASE_GRID = [
    "KYYYYYK",
    ".KDDDK.",
    "..KMK..",
    "..KMK..",
    "..KdK..",
    "..KKK..",
]
TORCH_FLAME_PAL = {"W": "#ffffff", "Y": "#fef08a", "O": "#f97316", "R": "#ef4444"}
TORCH_FLAME_GRID = [
    "...R...",
    "..ROR..",
    ".ROYYR.",
    ".OYYWO.",
    "..YWO..",
    "...Y...",
]

# Glowing Filipino Parol Star Lantern for Pasko Holiday (11x11 at px=3 -> 33x33px)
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


def build_mt_isarog_skyline() -> str:
    """Renders the iconic wide Mt. Isarog volcanic ridge towering behind the fortress towers."""
    lines = ['    <!-- Distant Mt. Isarog Volcanic Ridge Silhouette -->']
    # Broad volcanic slopes clearly visible flanking both watchtowers & rising into twilight sky
    rows = [
        (336, 208, 72), (304, 272, 80), (262, 356, 88), (218, 444, 96),
        (170, 540, 104), (120, 640, 114), (72, 736, 124), (32, 816, 136),
        (10, 860, 148), (5, 870, 162), (5, 870, 178),
    ]
    for rx, rw, ry in rows:
        lines.append(f'    <rect x="{rx}" y="{ry}" width="{rw}" height="14" fill="#1e173d" />')
        # Soft moonlit violet ridge highlight on left slope
        lines.append(f'    <rect x="{rx}" y="{ry}" width="{min(36, rw // 4)}" height="8" fill="#322663" />')
    # Crater rim notch at Mt. Isarog summit
    lines.append('    <rect x="404" y="72" width="72" height="8" fill="#151033" />')
    # Secondary flanking mountain foothills on far left & right
    for fx, fw, fy in [(5, 160, 166), (5, 130, 154), (715, 160, 166), (745, 130, 154)]:
        lines.append(f'    <rect x="{fx}" y="{fy}" width="{fw}" height="32" fill="#15102d" />')
    # Foreground dark pine treeline flanking the fortress walls
    for tx in [16, 40, 68, 96, 118, 750, 774, 804, 834, 856]:
        th = 26 + ((tx * 7) % 16)
        ty = 248 - th
        lines.append(f'    <rect x="{tx}" y="{ty + 10}" width="18" height="{th - 10}" fill="#0c191f" />')
        lines.append(f'    <rect x="{tx + 3}" y="{ty + 4}" width="12" height="8" fill="#11242b" />')
        lines.append(f'    <rect x="{tx + 6}" y="{ty}" width="6" height="6" fill="#163038" />')
    return "\n".join(lines)


def build_fortress_gate(holiday: str) -> str:
    """Renders the Grand Twin-Tower Medieval Stone Fortress Entrance Gate, glowing portal,
    battlements, fluttering pennants, and holiday-synced decorations."""
    lines = ['    <!-- Grand Twin-Tower Medieval Stone Fortress Entrance Gate -->']

    # 1. Outer Stone Curtain Walls extending left & right from the twin towers
    lines.extend([
        '    <rect x="5" y="196" width="144" height="54" fill="#1f2436" />',
        '    <rect x="731" y="196" width="144" height="54" fill="#1f2436" />',
        '    <rect x="5" y="196" width="144" height="4" fill="#475569" />',
        '    <rect x="731" y="196" width="144" height="4" fill="#475569" />',
    ])
    for mx in range(12, 138, 22):
        lines.append(f'    <rect x="{mx}" y="186" width="12" height="10" fill="#2d344d" />')
        lines.append(f'    <rect x="{mx}" y="186" width="12" height="3" fill="#64748b" />')
    for mx in range(742, 864, 22):
        lines.append(f'    <rect x="{mx}" y="186" width="12" height="10" fill="#2d344d" />')
        lines.append(f'    <rect x="{mx}" y="186" width="12" height="3" fill="#64748b" />')

    # 2. Central Gatehouse Stone Wall & Crenelated Battlements (x=222..658, y=108..250)
    lines.extend([
        '    <rect x="222" y="114" width="436" height="136" fill="#24293d" />',
        '    <rect x="222" y="114" width="436" height="4" fill="#64748b" />',
    ])
    # Subtle stone brick courses on central gatehouse
    for by in range(124, 246, 14):
        lines.append(f'    <rect x="222" y="{by}" width="436" height="2" fill="#161926" />')
    # Central battlements merlons across top of gatehouse
    for bx in range(230, 650, 26):
        lines.append(f'    <rect x="{bx}" y="102" width="16" height="12" fill="#2f3650" />')
        lines.append(f'    <rect x="{bx}" y="102" width="16" height="3" fill="#94a3b8" />')

    # 3. Shimmering Open Stone Archway & Mystical Portal Courtyard (x=290..590, y=144..250)
    lines.extend([
        '    <!-- Dark Stone Arch Surround -->',
        '    <rect x="282" y="148" width="316" height="102" fill="#0d0b1a" />',
        '    <rect x="296" y="140" width="288" height="10" fill="#0d0b1a" />',
        '    <rect x="318" y="134" width="244" height="8" fill="#0d0b1a" />',
        '    <!-- Glowing Mystical Realm Portal Backdrop Inside Archway -->',
        '    <rect x="292" y="152" width="296" height="98" fill="url(#portalGlow)" />',
        '    <rect x="306" y="144" width="268" height="10" fill="url(#portalGlow)" />',
        '    <!-- Raised Open Iron Portcullis Teeth at Top of Gateway -->',
        '    <rect x="292" y="152" width="296" height="4" fill="#1e293b" />',
        '    <rect x="292" y="162" width="296" height="3" fill="#1e293b" />',
    ])
    for gx in range(304, 582, 22):
        lines.append(f'    <rect x="{gx}" y="150" width="4" height="20" fill="#334155" />')
        lines.append(f'    <rect x="{gx + 1}" y="170" width="2" height="4" fill="#94a3b8" />')

    # Carved Gold & Stone Arch Voussoirs (Framing the Gateway!)
    lines.extend([
        '    <rect x="278" y="148" width="10" height="102" fill="#475569" />',
        '    <rect x="278" y="148" width="3" height="102" fill="#94a3b8" />',
        '    <rect x="592" y="148" width="10" height="102" fill="#475569" />',
        '    <rect x="599" y="148" width="3" height="102" fill="#1e293b" />',
        '    <!-- Stepped Arch Rim + Golden Keystone -->',
        '    <rect x="284" y="144" width="24" height="6" fill="#64748b" />',
        '    <rect x="572" y="144" width="24" height="6" fill="#64748b" />',
        '    <rect x="302" y="138" width="36" height="6" fill="#64748b" />',
        '    <rect x="542" y="138" width="36" height="6" fill="#64748b" />',
        '    <rect x="328" y="132" width="224" height="6" fill="#ca8a04" />',
        '    <rect x="424" y="128" width="32" height="12" fill="#facc15" />',
        '    <rect x="434" y="131" width="12" height="6" fill="#a855f7" />',
    ])

    # 4. Twin Watchtowers Flanking the Gate (Left: x=142..226, Right: x=654..738)
    for tx in (142, 654):
        lines.extend([
            f'    <rect x="{tx}" y="82" width="84" height="168" fill="#2c334a" />',
            f'    <rect x="{tx}" y="82" width="14" height="168" fill="#414b6b" />',
            f'    <rect x="{tx + 72}" y="82" width="12" height="168" fill="#1b2030" />',
            # Tower stone crown ledge & battlements
            f'    <rect x="{tx - 6}" y="76" width="96" height="8" fill="#475569" />',
            f'    <rect x="{tx - 6}" y="76" width="96" height="3" fill="#94a3b8" />',
            f'    <rect x="{tx - 6}" y="64" width="18" height="12" fill="#333c57" />',
            f'    <rect x="{tx + 20}" y="64" width="18" height="12" fill="#333c57" />',
            f'    <rect x="{tx + 46}" y="64" width="18" height="12" fill="#333c57" />',
            f'    <rect x="{tx + 72}" y="64" width="18" height="12" fill="#333c57" />',
            f'    <rect x="{tx - 6}" y="64" width="18" height="3" fill="#94a3b8" />',
            f'    <rect x="{tx + 20}" y="64" width="18" height="3" fill="#94a3b8" />',
            f'    <rect x="{tx + 46}" y="64" width="18" height="3" fill="#94a3b8" />',
            f'    <rect x="{tx + 72}" y="64" width="18" height="3" fill="#94a3b8" />',
            # Warm glowing golden medieval arrow-slit tower windows
            f'    <rect x="{tx + 34}" y="106" width="16" height="24" fill="#0d0b14" />',
            f'    <rect x="{tx + 38}" y="110" width="8" height="16" fill="#facc15" class="winGlow" />',
            f'    <rect x="{tx + 40}" y="112" width="4" height="8" fill="#fefce8" />',
            f'    <rect x="{tx + 36}" y="164" width="12" height="20" fill="#0d0b14" />',
            f'    <rect x="{tx + 39}" y="168" width="6" height="12" fill="#f59e0b" class="winGlow" />',
            # Tower roof flagpole + fluttering crimson & gold heraldic pennant
            f'    <rect x="{tx + 40}" y="42" width="4" height="34" fill="#cbd5e1" />',
            f'    <rect x="{tx + 39}" y="40" width="6" height="4" fill="#facc15" />',
        ])
        # Fluttering pennant flag
        lines.append(f'    <g class="flagWave">')
        lines.append(f'      <rect x="{tx + 44}" y="44" width="26" height="12" fill="#dc2626" />')
        lines.append(f'      <rect x="{tx + 44}" y="48" width="26" height="4" fill="#facc15" />')
        lines.append(f'      <rect x="{tx + 70}" y="46" width="10" height="8" fill="#991b1b" />')
        lines.append('    </g>')
        # Horizontal masonry joints on tower
        for ty in (144, 198, 232):
            lines.append(f'    <rect x="{tx}" y="{ty}" width="84" height="2" fill="#171b29" />')

    # 5. Cobblestone Welcome Courtyard & Emerald Roadside Grass (y=248..304)
    lines.extend([
        '    <rect x="5" y="248" width="870" height="56" fill="#14291d" />',
        '    <rect x="5" y="248" width="870" height="4" fill="#22c55e" fill-opacity="0.45" />',
        # Widening cobblestone road emerging straight out of the archway!
        '    <rect x="282" y="248" width="316" height="12" fill="#334155" />',
        '    <rect x="260" y="260" width="360" height="14" fill="#2d3748" />',
        '    <rect x="234" y="274" width="412" height="30" fill="#1e293b" />',
        # Cobblestone border curbs
        '    <rect x="278" y="248" width="6" height="12" fill="#64748b" />',
        '    <rect x="596" y="248" width="6" height="12" fill="#64748b" />',
        '    <rect x="254" y="260" width="8" height="14" fill="#64748b" />',
        '    <rect x="618" y="260" width="8" height="14" fill="#64748b" />',
        '    <rect x="226" y="274" width="10" height="30" fill="#475569" />',
        '    <rect x="644" y="274" width="10" height="30" fill="#475569" />',
    ])
    # Individual pixel cobblestones along path
    for cx, cy, cw in [
        (304, 252, 22), (344, 254, 26), (392, 252, 24), (442, 254, 28), (496, 252, 24), (546, 254, 22),
        (280, 264, 26), (332, 266, 28), (386, 264, 30), (448, 266, 28), (508, 264, 26), (566, 266, 24),
        (256, 278, 28), (314, 280, 32), (534, 280, 30), (594, 278, 28),
    ]:
        lines.append(f'    <rect x="{cx}" y="{cy}" width="{cw}" height="5" fill="#475569" />')
        lines.append(f'    <rect x="{cx + 2}" y="{cy}" width="{cw - 6}" height="2" fill="#64748b" />')

    # Roadside pixel wildflowers & stone lanterns flanking the road
    for fx, fy, fcol in [(56, 262, "#facc15"), (108, 272, "#fb7185"), (188, 264, "#38bdf8"),
                         (696, 264, "#facc15"), (764, 274, "#c084fc"), (822, 260, "#4ade80")]:
        lines.append(f'    <rect x="{fx}" y="{fy}" width="4" height="4" fill="{fcol}" />')
        lines.append(f'    <rect x="{fx + 1}" y="{fy + 4}" width="2" height="4" fill="#22c55e" />')

    # 6. HOLIDAY-SYNCED FORTRESS ENTRANCE DECORATIONS!
    if holiday == "christmas":
        # Filipino Pasko Parol hanging proudly inside the upper archway + twinkling fairy lights across battlements!
        lines.append('    <!-- Pasko Parol Star Lantern & Festive Fairy Lights -->')
        lines.append('    <rect x="439" y="138" width="2" height="10" fill="#facc15" />')
        lines.append('    <g class="parolGlow">')
        lines.append(grid_to_rects(PAROL_GRID, PAROL_PAL, ox=424, oy=146, px=3))
        lines.append('    </g>')
        light_cols = ["#f43f5e", "#facc15", "#4ade80", "#38bdf8"]
        for i, lx in enumerate(range(148, 732, 22)):
            lc = light_cols[i % len(light_cols)]
            ly = 82 if (lx < 226 or lx > 652) else 114
            cls = "tw1" if i % 2 == 0 else "tw2"
            lines.append(f'    <rect x="{lx}" y="{ly}" width="4" height="4" fill="{lc}" class="{cls}" />')
    elif holiday == "new_year":
        # Golden & cyan celebration fireworks over Mt. Isarog
        for fcx, fcy, fcol in [(88, 86, "#facc15"), (792, 82, "#38bdf8")]:
            lines.append(f'    <g class="tw1" fill="{fcol}">')
            lines.append(f'      <rect x="{fcx}" y="{fcy}" width="4" height="4" fill="#ffffff" />')
            for dx, dy in [(-12, 0), (12, 0), (0, -12), (0, 12), (-9, -9), (9, -9), (-9, 9), (9, 9)]:
                lines.append(f'      <rect x="{fcx + dx}" y="{fcy + dy}" width="3" height="3" />')
            lines.append('    </g>')
    elif holiday == "halloween":
        # Glowing Jack-o'-Lanterns flanking the gate pillars
        for jx in (246, 616):
            lines.append(f'    <rect x="{jx}" y="232" width="18" height="16" fill="#ea580c" />')
            lines.append(f'    <rect x="{jx + 7}" y="228" width="4" height="4" fill="#16a34a" />')
            lines.append(f'    <rect x="{jx + 3}" y="236" width="4" height="4" fill="#fef08a" />')
            lines.append(f'    <rect x="{jx + 11}" y="236" width="4" height="4" fill="#fef08a" />')
            lines.append(f'    <rect x="{jx + 4}" y="243" width="10" height="3" fill="#fef08a" />')
    elif holiday == "independence":
        # PH flag color bunting across gatehouse
        bunt = ["#2563eb", "#dc2626", "#facc15", "#ffffff"]
        for i, lx in enumerate(range(232, 646, 20)):
            lines.append(f'    <rect x="{lx}" y="116" width="12" height="6" fill="{bunt[i % 4]}" />')
    elif holiday == "valentines":
        # Floating pink pixel hearts flanking the gate
        for hx, hy in [(92, 108), (784, 104)]:
            lines.append(f'    <g class="tw1" fill="#fb7185">')
            lines.append(f'      <rect x="{hx}" y="{hy}" width="4" height="4" /><rect x="{hx + 6}" y="{hy}" width="4" height="4" />')
            lines.append(f'      <rect x="{hx - 2}" y="{hy + 3}" width="14" height="4" /><rect x="{hx + 1}" y="{hy + 7}" width="8" height="4" />')
            lines.append(f'      <rect x="{hx + 3}" y="{hy + 11}" width="4" height="3" />')
            lines.append('    </g>')

    return "\n".join(lines)


def render_banner_svg(holiday: str | None = None) -> str:
    hol_key, theme = get_theme(holiday)
    border = theme["border"]
    corner = theme["corner"]
    tag = theme["tag"]
    tag_col = theme["tag_color"]

    skyline_svg = build_mt_isarog_skyline()
    gate_svg = build_fortress_gate(hol_key)

    # Twin flickering wall torches mounted on the inner gatehouse pillars (x=242 & x=617)
    torch_l_base = grid_to_rects(TORCH_BASE_GRID, TORCH_BASE_PAL, ox=244, oy=198, px=3)
    torch_l_flame = grid_to_rects(TORCH_FLAME_GRID, TORCH_FLAME_PAL, ox=244, oy=180, px=3)
    torch_r_base = grid_to_rects(TORCH_BASE_GRID, TORCH_BASE_PAL, ox=615, oy=198, px=3)
    torch_r_flame = grid_to_rects(TORCH_FLAME_GRID, TORCH_FLAME_PAL, ox=615, oy=180, px=3)

    # Saba Banana Knight greeting visitors right in front of the glowing portal!
    knight_svg = grid_to_rects(BANANA_KNIGHT_GRID, KNIGHT_PALETTE, ox=406, oy=192, px=3)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 310" width="880" height="310" role="img" aria-label="Welcome to Pinakro's Realm — Grand Pixel RPG Entrance Gate">
  <defs>
    <linearGradient id="realmSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#070514" />
      <stop offset="48%" stop-color="#151033" />
      <stop offset="82%" stop-color="#2b1b4e" />
      <stop offset="100%" stop-color="#482552" />
    </linearGradient>
    <radialGradient id="portalGlow" cx="50%" cy="62%" r="58%">
      <stop offset="0%" stop-color="#fef08a" stop-opacity="0.48" />
      <stop offset="38%" stop-color="#a855f7" stop-opacity="0.34" />
      <stop offset="78%" stop-color="#311b5e" stop-opacity="0.22" />
      <stop offset="100%" stop-color="#0d0b1a" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="torchLight" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.52" />
      <stop offset="55%" stop-color="#f97316" stop-opacity="0.18" />
      <stop offset="100%" stop-color="#151033" stop-opacity="0" />
    </radialGradient>
    <clipPath id="realmClip">
      <rect x="5" y="39" width="870" height="266" />
    </clipPath>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes knightIdle {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-3px); }}
      }}
      @keyframes torchFlicker {{
        0%, 100% {{ transform: translateY(0px) scaleY(1); opacity: 1; }}
        50% {{ transform: translateY(-2px) scaleY(1.12); opacity: 0.85; }}
      }}
      @keyframes flagFlutter {{
        0%, 100% {{ transform: translateX(0px); }}
        50% {{ transform: translateX(2px); }}
      }}
      @keyframes twinkle {{
        0%, 100% {{ opacity: 0.95; }}
        50% {{ opacity: 0.25; }}
      }}
      @keyframes promptBlink {{
        0%, 55% {{ opacity: 1; }}
        56%, 100% {{ opacity: 0.35; }}
      }}
      @keyframes bubbleFloat {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-3px); }}
      }}
      @keyframes statusDot {{
        0%, 49% {{ fill: #facc15; }}
        50%, 100% {{ fill: #a855f7; }}
      }}

      .bananaKnight {{ animation: knightIdle 1.6s steps(2, end) infinite; }}
      .flameA {{ animation: torchFlicker 0.65s steps(2, end) infinite; transform-box: fill-box; transform-origin: bottom; }}
      .flameB {{ animation: torchFlicker 0.80s steps(2, end) -0.3s infinite; transform-box: fill-box; transform-origin: bottom; }}
      .flagWave {{ animation: flagFlutter 1.4s steps(2, end) infinite; }}
      .tw1 {{ animation: twinkle 2.0s steps(2, end) infinite; }}
      .tw2 {{ animation: twinkle 2.7s steps(2, end) -0.8s infinite; }}
      .winGlow {{ animation: twinkle 3.6s ease-in-out infinite; }}
      .parolGlow {{ animation: twinkle 2.2s ease-in-out infinite; }}
      .scrollHint {{ animation: promptBlink 1.8s steps(1, end) infinite; }}
      .greetingBubble {{ animation: bubbleFloat 2.4s ease-in-out infinite; }}
      .gateLed {{ animation: statusDot 2.0s steps(1, end) infinite; }}
    </style>
  </defs>

  <!-- Crisp dark outer contrast halo for GitHub Light Mode -->
  <rect x="0" y="0" width="880" height="310" fill="#0d1117" />
  <rect x="5" y="39" width="870" height="266" fill="url(#realmSky)" />

  <!-- Clipped Grand Pixel RPG Entrance Panorama -->
  <g clip-path="url(#realmClip)">
    <!-- Soft Warm Amber Torchlight Halos -->
    <circle cx="254" cy="190" r="46" fill="url(#torchLight)" class="tw1" />
    <circle cx="625" cy="190" r="46" fill="url(#torchLight)" class="tw2" />
  </g>

  <g clip-path="url(#realmClip)" shape-rendering="crispEdges">
    <!-- Starry Twilight Sky & Pixel Crescent Moon -->
    <rect x="38" y="54" width="3" height="3" fill="#fef08a" class="tw1" />
    <rect x="98" y="68" width="2" height="2" fill="#e0f2fe" class="tw2" />
    <rect x="274" y="52" width="3" height="3" fill="#c084fc" class="tw1" />
    <rect x="614" y="50" width="3" height="3" fill="#fef08a" class="tw2" />
    <rect x="774" y="56" width="3" height="3" fill="#ffffff" class="tw1" />
    <rect x="836" y="72" width="2" height="2" fill="#bae6fd" class="tw2" />
    <rect x="56" y="108" width="2" height="2" fill="#fef08a" class="tw2" />
    <rect x="814" y="114" width="3" height="3" fill="#c084fc" class="tw1" />

    <!-- Curved Pixel Crescent Moon (Upper Left Sky) -->
    <g fill="#fef08a">
      <rect x="66" y="54" width="9" height="3" />
      <rect x="60" y="57" width="9" height="3" />
      <rect x="57" y="60" width="6" height="9" />
      <rect x="60" y="69" width="9" height="3" />
      <rect x="66" y="72" width="9" height="3" />
      <rect x="63" y="60" width="3" height="9" fill="#fde047" />
    </g>

    <!-- Mt. Isarog Silhouette & Pines -->
{skyline_svg}

    <!-- Twin-Tower Medieval Fortress Entrance Gate, Portal & Cobblestone Path -->
{gate_svg}

    <!-- Twin Flickering Gatehouse Wall Torches -->
{torch_l_base}
{torch_r_base}
    <g class="flameA">
{torch_l_flame}
    </g>
    <g class="flameB">
{torch_r_flame}
    </g>

    <!-- Grand Illuminated Royal Welcome Marquee Signboard Above the Arch (x=250..630, y=52..118) -->
    <rect x="250" y="52" width="380" height="66" fill="#0d0a1a" fill-opacity="0.94" stroke="#ca8a04" stroke-width="2" />
    <rect x="254" y="56" width="372" height="58" fill="none" stroke="#4c1d95" stroke-width="1" />
    <!-- Gold Corner Rivets on Signboard -->
    <rect x="254" y="56" width="6" height="6" fill="#facc15" />
    <rect x="620" y="56" width="6" height="6" fill="#facc15" />
    <rect x="254" y="108" width="6" height="6" fill="#facc15" />
    <rect x="620" y="108" width="6" height="6" fill="#facc15" />

    <!-- Animated Pixel Saba Banana Knight Greeting Visitors at the Gate! -->
    <g class="bananaKnight">
{knight_svg}
    </g>

    <!-- Classic RPG Pixel Speech Bubble Beside the Banana Knight -->
    <g class="greetingBubble">
      <rect x="476" y="188" width="132" height="22" fill="#0d0a1a" stroke="#facc15" stroke-width="1.5" />
      <rect x="470" y="198" width="6" height="4" fill="#facc15" />
      <rect x="474" y="198" width="4" height="4" fill="#0d0a1a" />
    </g>
  </g>

  <g shape-rendering="crispEdges">
    <!-- Holiday-Synced Outer Pixel Frame -->
    <rect x="9" y="1" width="862" height="4" fill="{border}" />
    <rect x="9" y="305" width="862" height="4" fill="{border}" />
    <rect x="1" y="9" width="4" height="292" fill="{border}" />
    <rect x="875" y="9" width="4" height="292" fill="{border}" />
    <rect x="5" y="5" width="4" height="4" fill="{corner}" />
    <rect x="871" y="5" width="4" height="4" fill="{corner}" />
    <rect x="5" y="301" width="4" height="4" fill="{corner}" />
    <rect x="871" y="301" width="4" height="4" fill="{corner}" />

    <!-- Terminal Title Bar -->
    <rect x="5" y="5" width="870" height="32" fill="#130e24" />
    <rect x="5" y="37" width="870" height="2" fill="{border}" />
    <rect x="18" y="15" width="12" height="12" fill="#f85149" />
    <rect x="38" y="15" width="12" height="12" fill="#facc15" />
    <rect x="58" y="15" width="12" height="12" fill="#39d353" />
    <rect x="756" y="17" width="8" height="8" class="gateLed" />
  </g>

  <!-- Title Bar Text -->
  <text x="86" y="26" class="mono" font-size="12.5" font-weight="700" fill="#d8b4fe">pinakro@adnu:~/realm — ./enter_gate.sh</text>
  <text x="858" y="26" text-anchor="end" class="mono" font-size="11.5" font-weight="800" fill="{tag_col}">[{tag}]</text>

  <!-- Grand Welcome Marquee Typography (Zero Repeated Bio Text!) -->
  <text x="440" y="69" text-anchor="middle" class="mono" font-size="9.5" font-weight="800" fill="#c084fc">✦ WELCOME TO THE REALM OF ✦</text>
  <text x="440" y="95" text-anchor="middle" class="mono" font-size="25" font-weight="900" letter-spacing="4" fill="#fef08a">PINAKRO</text>
  <text x="440" y="110" text-anchor="middle" class="mono" font-size="9" font-weight="700" fill="#94a3b8">GARDEN · RUINS · DRAGON · STYX · COSMOS · FLEET</text>

  <!-- Banana Knight Greeting Speech Text (synchronized float with bubble) -->
  <text x="542" y="203" text-anchor="middle" class="mono greetingBubble" font-size="9.5" font-weight="800" fill="#fef08a">WELCOME, TRAVELER!</text>

  <!-- Classic RPG Scroll-To-Explore Prompt Along Cobblestone Path -->
  <text x="440" y="294" text-anchor="middle" class="mono scrollHint" font-size="10.5" font-weight="800" fill="#facc15">▼  SCROLL DOWN TO EXPLORE THE REALM  ▼</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render Grand Pixel RPG Entrance Gate banner.svg.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(BANNER_SVG_PATH), exist_ok=True)
    with open(BANNER_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_banner_svg(args.holiday))
    hol, _ = get_theme(args.holiday)
    print(f"Rendered Grand RPG Entrance Gate banner.svg (holiday={hol}).")


if __name__ == "__main__":
    main()
