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


def build_sir_saba_svg(ox: int, oy: int, px: int = 2, indent: str = "      ") -> str:
    """Renders a high-detail 40x42 pixel-art Heroic Sir Saba Banana Knight with:
      - Unmistakable curved golden Saba banana silhouette & green stem crown
      - Flowing crimson horsehair plume & gleaming open-visor medieval steel helm
      - Determined golden banana face beneath the visor brow
      - Silver-and-gold medieval plate breastplate, pauldrons, leather belt & steel boots
      - Billowing royal sapphire-and-gold knight cape
      - Ornate gold-rimmed heraldic kite shield & raised enchanted steel broadsword
      - Automatic crisp 1px dark pixel ink outline around the full silhouette
    """
    w, h = 40, 42
    buf: list[list[str | None]] = [[None] * w for _ in range(h)]

    def sp(x: int, y: int, col: str):
        if 1 <= x < w - 1 and 1 <= y < h - 1:
            buf[y][x] = col

    def srect(x0: int, y0: int, rw: int, rh: int, col: str):
        for yy in range(y0, y0 + rh):
            for xx in range(x0, x0 + rw):
                sp(xx, yy, col)

    # Color Palette
    INK = "#060810"
    # Banana Peel Golds & Green Stem
    G0, G1, G2 = "#3f6212", "#65a30d", "#a3e635"
    BR = "#5c3a1e"
    Y0, Y1, Y2, Y3 = "#b45309", "#eab308", "#facc15", "#fef08a"
    # Plate Steel Armor
    M0, M1, M2, M3 = "#334155", "#64748b", "#cbd5e1", "#f8fafc"
    # Royal Sapphire Cape
    C0, C1, C2, C3 = "#172554", "#1d4ed8", "#3b82f6", "#93c5fd"
    # Crimson Plume & Heraldry
    R0, R1, R2 = "#7f1d1d", "#dc2626", "#f87171"
    # Enchanted Rune Cyan & Gold Trim
    CY = "#38bdf8"
    GLD0, GLD1, GLD2 = "#a16207", "#facc15", "#fef9c3"

    # 1. BILLOWING ROYAL SAPPHIRE-AND-GOLD CAPE (behind left side, x=3..17, y=15..36)
    for y in range(15, 37):
        t = (y - 15) / 21.0
        left_x = int(round(12 - 8.5 * (t ** 0.82)))
        right_x = int(round(18 - 1.5 * t))
        for x in range(left_x, right_x + 1):
            if y >= 35:
                col = GLD1 if x > left_x + 1 else GLD0  # gold cape hem trim
            elif x <= left_x + 1:
                col = C3  # sunlit billowing outer cape rim
            elif (x - left_x) % 4 == 0:
                col = C0  # deep fabric fold shadow
            elif x < left_x + 5:
                col = C2
            else:
                col = C1
            sp(x, y, col)

    # 2. FLOWING SCARLET KNIGHT PLUME (sweeping back behind helm, x=8..19, y=3..11)
    plume_rows = [
        (14, 18, 3), (11, 18, 4), (9, 17, 5), (8, 15, 6), (8, 13, 7), (9, 12, 8), (10, 11, 9),
    ]
    for x0, x1, y in plume_rows:
        for x in range(x0, x1 + 1):
            col = R2 if (y <= 4 or x == x0 + 1) else (R1 if y <= 6 else R0)
            sp(x, y, col)

    # 3. UNMISTAKABLE CURVED GOLDEN SABA BANANA BODY (centerline curves cleanly!)
    # Banana crescent curve: top leans right (cx=22), mid bows slightly left (cx=18.5), base centers (cx=19.5)
    def banana_cx(y: int) -> float:
        t = (y - 5) / 28.0
        return 18.2 + 4.4 * ((t - 0.56) ** 2) * 3.0

    # Curved Green Saba Banana Stem & Woody Tip sticking proudly out the top! (y=1..6)
    sp(24, 2, BR); sp(25, 2, BR)
    sp(23, 3, G0); sp(24, 3, G1); sp(25, 3, G0)
    sp(22, 4, G1); sp(23, 4, G2); sp(24, 4, G1)
    sp(21, 5, G1); sp(22, 5, G2); sp(23, 5, G1)
    sp(20, 6, G1); sp(21, 6, Y2); sp(22, 6, G0)

    # Main Curved Golden Banana Body (y=6..33)
    for y in range(6, 34):
        cx = banana_cx(y)
        # Taper cleanly at top neck & bottom tip like a real Saba banana!
        if y < 10:
            hw = 2.6 + (y - 6) * 0.75
        elif y <= 27:
            hw = 5.4
        else:
            hw = max(2.2, 5.4 - (y - 27) * 0.55)
        x0 = int(round(cx - hw))
        x1 = int(round(cx + hw))
        for x in range(x0, x1 + 1):
            rel = (x - cx) / max(1.0, hw)
            if rel < -0.35:
                col = Y3  # bright sunlit banana highlight ridge
            elif rel < 0.25:
                col = Y2  # vibrant golden Saba peel
            elif rel < 0.68:
                col = Y1  # warm banana midtone
            else:
                col = Y0  # curved right shadow edge
            sp(x, y, col)

    # 4. OPEN-VISOR ROYAL MEDIEVAL STEEL SALLET HELMET (y=6..15, showing golden banana face!)
    # Sleek curved knight browplate + gold crown band + steel cheekguards
    for y in range(6, 13):
        cx = int(round(banana_cx(y)))
        hw = 4 if y == 6 else (5 if y == 7 else 6)
        for x in range(cx - hw, cx + hw + 1):
            # Leave bright golden banana face open below y=10 in the center!
            if y >= 11 and (cx - 3) <= x <= (cx + 4):
                continue
            if y == 9:
                col = GLD2 if x < cx else GLD1  # royal gold helmet crown band
            elif y == 10:
                col = GLD0 if x > cx + 1 else M0  # brow shadow lip
            elif x <= cx - 2:
                col = M3  # gleaming white-steel highlight
            elif x <= cx + 2:
                col = M2
            else:
                col = M1
            sp(x, y, col)
    # Protective steel cheek guards framing Sir Saba's golden banana cheeks (y=11..14)
    for y in range(11, 15):
        cx = int(round(banana_cx(y)))
        sp(cx - 5, y, M2); sp(cx - 4, y, M1)
        sp(cx + 5, y, M1)
    # Determined heroic dark pixel eyes gleaming on his golden banana face! (y=12..13)
    cx_face = int(round(banana_cx(13)))
    sp(cx_face - 1, 12, INK); sp(cx_face - 1, 13, INK); sp(cx_face - 1, 12, "#1e293b")
    sp(cx_face + 2, 12, INK); sp(cx_face + 2, 13, INK)
    sp(cx_face - 1, 13, INK); sp(cx_face + 2, 13, INK)
    # Subtle heroic smirk/brow line
    sp(cx_face, 14, Y0); sp(cx_face + 1, 14, Y0)

    # 5. GLEAMING SILVER-AND-GOLD MEDIEVAL PLATE BREASTPLATE, PAULDRONS & BELT (y=17..28)
    # Armored Gorget & Plate Cuirass fitted neatly across the banana torso (leaving golden banana neck & lower peel visible!)
    for y in range(17, 26):
        cx = int(round(banana_cx(y)))
        hw = 5 if y < 23 else 4
        for x in range(cx - hw, cx + hw + 1):
            # Gold V-chevron emblem & royal trim down center of steel chestplate
            if y == 17 or y == 25:
                col = GLD1 if x <= cx + 1 else GLD0
            elif (y in (19, 20) and abs(x - cx) == 2) or (y in (21, 22) and abs(x - cx) == 1) or (y == 23 and x == cx):
                col = GLD2 if y <= 20 else GLD1
            elif x <= cx - 2:
                col = M3
            elif x <= cx + 1:
                col = M2
            elif x <= cx + 3:
                col = M1
            else:
                col = M0
            sp(x, y, col)

    # Layered Steel Shoulder Pauldrons with Gold Rivet Trim (left x=11..15, right x=22..26, y=16..20)
    for (px0, is_r) in [(11, False), (22, True)]:
        for dy in range(5):
            for dx in range(5):
                if dy == 0 and dx in (0, 4):
                    continue
                if dy == 4:
                    col = GLD1
                elif dy == 1 and dx in (1, 2):
                    col = M3
                elif (is_r and dx >= 3) or (not is_r and dx == 4):
                    col = M0
                else:
                    col = M2 if dy <= 2 else M1
                sp(px0 + dx, 16 + dy, col)

    # Sturdy Brown Leather Knight Belt & Gleaming Gold Buckle (y=26..27)
    cx_b = int(round(banana_cx(26)))
    srect(cx_b - 5, 26, 11, 2, BR)
    srect(cx_b - 1, 26, 3, 2, GLD1)
    sp(cx_b, 26, GLD2)

    # 6. ARMORED STEEL GREAVES & KNIGHT SABATON BOOTS (wide heroic stance, y=33..39)
    # Left leg & armored boot (x=13..18)
    srect(15, 33, 3, 4, M1); srect(15, 33, 2, 3, M2); sp(15, 33, M3)
    srect(13, 37, 5, 2, M0); srect(14, 37, 4, 1, M2); sp(14, 36, GLD1)
    # Right leg & armored boot (x=21..26)
    srect(21, 33, 3, 4, M1); srect(21, 33, 2, 3, M2); sp(21, 33, M3)
    srect(21, 37, 5, 2, M0); srect(21, 37, 4, 1, M2); sp(23, 36, GLD1)

    # 7. ORNATE MEDIEVAL HERALDIC KITE SHIELD (Left Arm, x=5..14, y=20..32)
    shield_w = [
        (20, 5, 13), (21, 5, 13), (22, 5, 13), (23, 5, 13), (24, 5, 13),
        (25, 5, 13), (26, 6, 12), (27, 6, 12), (28, 7, 11), (29, 7, 11),
        (30, 8, 10), (31, 9, 9),
    ]
    for y, sx0, sx1 in shield_w:
        for x in range(sx0, sx1 + 1):
            is_border = (y == 20 or x == sx0 or x == sx1 or y == 31)
            if is_border:
                col = GLD2 if (y <= 23 and x <= 8) else (GLD1 if x < 11 else GLD0)
            elif x == 9 or y == 25:
                col = GLD2 if (x == 9 and y == 25) else GLD1  # golden royal cross emblem
            else:
                # Quartered royal crimson & sapphire heraldic shield field!
                if (x < 9 and y < 25) or (x > 9 and y > 25):
                    col = R1 if x <= 7 else R0
                else:
                    col = C2 if x <= 7 else C1
            sp(x, y, col)

    # 8. HEROIC RAISED ENCHANTED STEEL BROADSWORD & RIGHT STEEL GAUNTLET (x=24..38, y=5..24)
    # Steel right forearm & gauntlet gripping the hilt (x=24..28, y=20..24)
    srect(24, 21, 4, 3, M2); srect(24, 21, 2, 2, M3); srect(24, 23, 4, 1, M0)
    # Leather sword hilt & gleaming ruby pommel
    sp(24, 24, BR); sp(23, 25, R1); sp(23, 25, R2)
    # Wide Gilded Gold Crossguard angled cleanly perpendicular to blade!
    for gx, gy in [(24, 18), (25, 19), (26, 20), (27, 21), (28, 22), (29, 23)]:
        sp(gx, gy, GLD2 if gx <= 26 else GLD1)
        sp(gx, gy + 1, GLD0)
    # Long Diagonal Gleaming Enchanted Greatsword Blade rising from (27,19) -> sharp tip (37,5)!
    for step in range(15):
        bx = int(round(27 + step * 0.72))
        by = int(round(19 - step * 1.0))
        if step < 13:
            sp(bx - 1, by, M3)       # razor-sharp sunlit white steel edge
            sp(bx, by, CY if step in (3, 7, 10) else M2)  # enchanted cyan rune fuller glints!
            sp(bx + 1, by, M1)       # shadowed lower blade bevel
            if step in (5, 9):
                sp(bx - 1, by - 1, GLD2)  # tiny arcane blade sparkle
        else:
            # Gleaming sharp sword point
            sp(bx, by, M3)
            if step == 13:
                sp(bx + 1, by, M2)

    # 9. AUTOMATIC CRISP 1PX DARK PIXEL INK OUTLINE AROUND FULL SILHOUETTE
    outline_pts = []
    for y in range(h):
        for x in range(w):
            if buf[y][x] is not None:
                continue
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and buf[ny][nx] is not None:
                    outline_pts.append((x, y))
                    break
    for x, y in outline_pts:
        buf[y][x] = INK

    # Export as compact color-grouped RLE SVG <path> elements!
    by_color: dict[str, list[str]] = {}
    for y in range(h):
        row = buf[y]
        py = oy + y * px
        x = 0
        while x < w:
            col = row[x]
            if col is None:
                x += 1
                continue
            x_end = x + 1
            while x_end < w and row[x_end] == col:
                x_end += 1
            rw = (x_end - x) * px
            rx = ox + x * px
            by_color.setdefault(col, []).append(f"M{rx} {py}h{rw}v{px}h-{rw}z")
            x = x_end
    return "\n".join(
        f'{indent}<path fill="{col}" d="{"".join(cmds)}" />'
        for col, cmds in by_color.items()
    )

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

    # High-detail Heroic Sir Saba Banana Knight standing at the center of the sunlit castle steps!
    # 40x42 @ px=2 -> 80x84px (x=400..480, y=344..428, boots planted cleanly on the steps at y=422)
    knight_svg = build_sir_saba_svg(ox=400, oy=344, px=2)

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
      <rect x="420" y="422" width="40" height="4" fill="#0b101d" fill-opacity="0.58" />
{knight_svg}
    </g>

    <!-- Compact Medieval Greeting Scroll Beside Sir Saba -->
    <g shape-rendering="crispEdges" class="greetingBubble">
      <rect x="480" y="326" width="118" height="22" fill="#0d1324" fill-opacity="0.92" stroke="#facc15" stroke-width="1.5" />
      <rect x="483" y="329" width="112" height="16" fill="none" stroke="#3b82f6" stroke-width="1" />
      <rect x="474" y="336" width="6" height="4" fill="#facc15" />
      <rect x="478" y="336" width="4" height="4" fill="#0d1324" />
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
  <text x="539" y="340" text-anchor="middle" class="mono greetingBubble" font-size="8.4" font-weight="800" fill="#fef08a">WELCOME, TRAVELER!</text>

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
