#!/usr/bin/env python3
"""
Generates a Japanese Twilight Shrine Ema Plaque SVG (assets/motd.svg) for `/etc/motd`,
synced with holiday_themes.py:
  - Deep twilight indigo-to-crimson Japanese sky with luminous full moon, distant
    snow-capped sacred mountain (Mt. Fuji / Isarog homage), and cedar ridge silhouettes
  - Vermilion Shinto Torii gate with curved black kasagi eaves, gakuzuka tablet,
    braided shimenawa sacred rope, fluttering white shide paper streamers, and mossy steps
  - Gnarled sakura cherry blossom branches with animated drifting pink petals
  - Twin flickering stone tōrō shrine lanterns with warm ambient glow halos
  - Authentic wooden hinoki-cypress shrine Ema plaque suspended by crimson silk cords
    under a dark cedar shrine roof, featuring the Saba banana taxonomy quote, a pixel
    golden Saba emblem, and a vermilion hanko seal stamp
  - Traditional vermilion-lacquer & gilded brass kanagu outer frame with terminal header
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, get_theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOTD_SVG_PATH = os.path.join(ROOT, "assets", "motd.svg")

SVG_W = 880
SVG_H = 268
# Logical pixel grid (px=2 -> 864x220 inside 880x268)
GW = 432
GH = 110
PX = 2
OX = 8
OY = 40


class PixelCanvas:
    """Crisp logical pixel buffer exporting compact color-grouped RLE SVG <path> layers."""

    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.buf: list[list[str | None]] = [[None] * w for _ in range(h)]

    def px(self, x: int, y: int, col: str | None):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = col

    def rect(self, x: int, y: int, w: int, h: int, col: str):
        for yy in range(max(0, y), min(self.h, y + h)):
            row = self.buf[yy]
            for xx in range(max(0, x), min(self.w, x + w)):
                row[xx] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: str, thickness: int = 1):
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        half = thickness // 2
        while True:
            if thickness == 1:
                self.px(x, y, col)
            else:
                for oy in range(-half, thickness - half):
                    for ox in range(-half, thickness - half):
                        self.px(x + ox, y + oy, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def poly(self, pts: list[tuple[float, float]], col: str):
        if len(pts) < 3:
            return
        min_y = max(0, int(math.floor(min(p[1] for p in pts))))
        max_y = min(self.h - 1, int(math.ceil(max(p[1] for p in pts))))
        n = len(pts)
        for y in range(min_y, max_y + 1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(max(0, int(math.floor(xs[i]))), min(self.w - 1, int(math.ceil(xs[i + 1]))) + 1):
                    self.buf[y][x] = col

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: str):
        for y in range(max(0, int(cy - ry - 1)), min(self.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(self.w, int(cx + rx + 2))):
                if ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2 <= 1.0:
                    self.buf[y][x] = col

    def to_rle_svg(self, ox: int, oy: int, px: int, indent: str = "    ") -> str:
        by_color: dict[str, list[str]] = {}
        for y in range(self.h):
            row = self.buf[y]
            py = oy + y * px
            x = 0
            while x < self.w:
                col = row[x]
                if col is None:
                    x += 1
                    continue
                x_end = x + 1
                while x_end < self.w and row[x_end] == col:
                    x_end += 1
                rw = (x_end - x) * px
                rx = ox + x * px
                by_color.setdefault(col, []).append(f"M{rx} {py}h{rw}v{px}h-{rw}z")
                x = x_end
        return "\n".join(
            f'{indent}<path fill="{col}" d="{"".join(cmds)}" />'
            for col, cmds in by_color.items()
        )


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


# Tiny Pixel Golden Saba Banana Crest for the Shrine Ema Plaque (12x12 at px=2 -> 24x24px)
SABA_SEAL_PAL = {
    "K": "#2e1908",
    "G": "#4d7c0f",
    "g": "#84cc16",
    "H": "#fef9c3",
    "Y": "#facc15",
    "S": "#eab308",
    "D": "#a16207",
}
SABA_SEAL_GRID = [
    "........KK..",
    ".......KGgK.",
    ".......KGYK.",
    "......KHYK..",
    ".....KHHYK..",
    "....KHHYSK..",
    "...KHHYSSK..",
    "..KHYSSDK...",
    ".KHYSSDK....",
    ".KYSSDK.....",
    "..KDDK......",
    "...KK.......",
]


def paint_shrine_scene(c: PixelCanvas, holiday: str):
    """Paints a 432x110 Japanese Twilight Shinto Shrine scene:
    - Distant sacred mountain & misty twilight cedar hills
    - Vermilion Shinto Torii gate with curved kasagi roof, shimenawa rope & shide streamers
    - Mossy stone shrine steps & low wooden shrine fence
    - Twin carved stone tōrō lanterns
    - Ornate wooden Ema hanging rack (emakake) with pitched cedar roof
    - Gnarled sakura branches bursting with layered pink cherry blossoms
    """
    K = "#0d0914"
    # Vermilion Torii palette
    V0 = "#7f1d1d"
    V1 = "#b91c1c"
    V2 = "#dc2626"
    V3 = "#ef4444"
    V4 = "#fca5a5"
    # Dark roof & cedar wood palette
    W0 = "#1c1210"
    W1 = "#3b2316"
    W2 = "#5c3620"
    W3 = "#854d27"
    W4 = "#b46e38"
    # Weathered shrine stone palette
    S0 = "#1f2030"
    S1 = "#36384f"
    S2 = "#545875"
    S3 = "#7e84a6"
    S4 = "#b0b6d4"
    # Moss & foliage palette
    M0 = "#143026"
    M1 = "#1e4d38"
    M2 = "#2f7350"
    # Sakura blossom palette
    P0 = "#9d174d"
    P1 = "#db2777"
    P2 = "#f472b6"
    P3 = "#fbcfe8"
    P4 = "#fff1f2"
    # Gold & sacred rope palette
    G0 = "#92400e"
    G1 = "#ca8a04"
    G2 = "#facc15"
    G3 = "#fef08a"

    # =========================================================================
    # 1. ICONIC SNOW-CAPPED MT. FUJI FRAMED BEHIND THE TORII GATE & CEDAR HILLS
    # =========================================================================
    # Classic postcard silhouette of Mt. Fuji centered cleanly below the Torii shide streamers!
    c.poly([(22, 90), (75, 56), (87, 56), (140, 90)], "#231a47")
    # Soft moonlit eastern slope tint
    c.poly([(83, 56), (87, 56), (140, 90), (108, 90)], "#2e2259")
    # Crisp snowcap with serrated Japanese woodblock ridge fingers
    c.poly([(66, 63), (75, 56), (87, 56), (96, 63), (91, 66), (85, 62), (81, 66), (76, 62), (71, 66)], "#cbd5e1")
    c.poly([(75, 56), (85, 56), (91, 61), (85, 60), (81, 63), (76, 60), (71, 62)], "#f8fafc")

    # Distant indigo mountain ridge across entire horizon (dips around Fuji so cone stands proud)
    c.poly([(0, 88), (22, 74), (62, 80), (114, 78), (168, 66), (242, 72), (326, 64), (394, 58), (432, 66), (432, 110), (0, 110)], "#16112e")
    # Closer dark shrine cedar forest treeline
    for tx in range(0, 432, 11):
        th = 13 + ((tx * 17) % 13)
        ty = 90 - th
        c.poly([(tx - 4, 92), (tx + 3, ty), (tx + 10, 92)], "#101624")
        c.poly([(tx, 92), (tx + 3, ty + 3), (tx + 5, 92)], "#182336")

    # =========================================================================
    # 2. SHRINE GROUNDS, MOSSY STONE PATH & LOW WOODEN FENCE
    # =========================================================================
    c.rect(0, 88, 432, 22, "#121c1b")
    c.rect(0, 88, 432, 2, M1)
    # Subtle dappled mossy stone foreground
    for gx in range(8, 424, 24):
        c.rect(gx, 92 + ((gx // 24) % 2) * 3, 12, 2, M0)

    # Low traditional dark cedar shrine fence (tamagaki) stretching across background
    c.rect(0, 78, 432, 2, W1)
    c.rect(0, 84, 432, 2, W1)
    for fx in range(6, 430, 14):
        c.rect(fx, 74, 3, 15, W1)
        c.rect(fx, 74, 1, 15, W2)

    # Mossy Stone Pathway Winding Under the Torii Gate (x=42..118)
    for step_i, (sx, sw, sy) in enumerate([(58, 46, 89), (52, 58, 94), (44, 74, 99), (34, 94, 104)]):
        c.rect(sx, sy, sw, 4, S1)
        c.rect(sx, sy, sw, 1, S3)
        c.rect(sx, sy + 3, sw, 1, S0)
        # Moss tufts on stone step edges
        c.rect(sx + 2, sy, 5, 2, M2)
        c.rect(sx + sw - 8, sy, 6, 2, M1)

    # =========================================================================
    # 3. VERMILION SHINTO TORII GATE (Left Hero Architecture, x=24..138)
    # =========================================================================
    # Twin Vermilion Pillars (Hashira) with cylindrical shading
    for px0 in (46, 108):
        # Black stone base (Kamebara)
        c.rect(px0 - 2, 84, 12, 8, S0)
        c.rect(px0 - 1, 84, 10, 2, S2)
        c.rect(px0, 82, 8, 3, "#14121d")
        # Vermilion pillar shaft (y=26..82)
        c.rect(px0, 26, 8, 56, V2)
        c.rect(px0, 26, 2, 56, V3)
        c.rect(px0 + 6, 26, 2, 56, V0)
        # Black iron collar ring near top
        c.rect(px0 - 1, 30, 10, 3, K)
        c.rect(px0, 30, 8, 1, S2)

    # Lower horizontal tie-beam (Nuki) extending past pillars
    c.rect(34, 36, 94, 6, V1)
    c.rect(34, 36, 94, 2, V3)
    c.rect(34, 41, 94, 1, V0)
    # Wooden wedges (Kusabi) locking the pillars
    for wx in (44, 54, 106, 116):
        c.rect(wx, 35, 2, 8, K)

    # Upper Vermilion Lintel (Shimaki) + Curved Upturned Black Roof Cap (Kasagi)
    c.rect(30, 22, 102, 5, V2)
    c.rect(30, 22, 102, 2, V3)
    # Upturned elegant Japanese curved roof tips on Kasagi
    for dx in range(-58, 59):
        cx = 81 + dx
        curve = int((abs(dx) ** 2) / 560)  # gentle upward curl at ends!
        top_y = 19 - curve
        c.rect(cx, top_y, 1, 4, "#131320")
        c.px(cx, top_y, "#475569")
        if abs(dx) > 46:
            c.rect(cx, top_y + 4, 1, 2, V2)

    # Central Sacred Name Tablet (Gakuzuka) between lintels
    c.rect(75, 27, 12, 11, K)
    c.rect(76, 28, 10, 9, "#1c1917")
    c.rect(76, 28, 10, 1, G2)
    c.rect(76, 36, 10, 1, G1)
    c.rect(76, 28, 1, 9, G1)
    c.rect(85, 28, 1, 9, G1)
    # Tiny golden kanji strokes inside tablet
    c.rect(80, 30, 2, 5, G2)
    c.rect(78, 32, 6, 1, G3)

    # Braided Sacred Straw Rope (Shimenawa) draped beneath the Nuki beam
    for dx in range(-28, 29):
        rx = 81 + dx
        sag = int(5 * (1.0 - (dx / 28.0) ** 2))
        ry = 42 + sag
        thick = 3 if abs(dx) < 16 else 2
        c.rect(rx, ry, 1, thick, "#d97706")
        c.px(rx, ry, "#fde68a")
        if dx % 4 == 0:
            c.px(rx, ry + 1, "#92400e")

    # 3 Fluttering White Zigzag Sacred Paper Streamers (Shide)
    for sx, sy in [(64, 46), (81, 49), (98, 46)]:
        c.rect(sx - 1, sy, 3, 2, "#f8fafc")
        c.rect(sx, sy + 2, 3, 2, "#e2e8f0")
        c.rect(sx - 1, sy + 4, 3, 2, "#f8fafc")
        c.rect(sx, sy + 6, 2, 2, "#cbd5e1")

    # =========================================================================
    # 4. WOODEN SHRINE EMA RACK (Emakake) FRAME & PITCHED CEDAR ROOF (Right-Center)
    #    Plaque sits cleanly inside logical x=156..378, y=20..92 (SVG x=320..764, y=80..224)
    # =========================================================================
    # Twin sturdy vertical dark cedar rack posts (x=154 & x=372)
    for rx0 in (154, 372):
        c.rect(rx0, 14, 6, 86, W1)
        c.rect(rx0, 14, 2, 86, W3)
        c.rect(rx0 + 5, 14, 1, 86, W0)
        # Carved stone post plinth
        c.rect(rx0 - 2, 95, 10, 6, S1)
        c.rect(rx0 - 2, 95, 10, 2, S3)

    # Horizontal hanging crossbeam under the roof
    c.rect(152, 16, 228, 5, W2)
    c.rect(152, 16, 228, 2, W3)
    c.rect(152, 20, 228, 1, W0)

    # Ornate Pitched Dark-Cedar & Copper-Patina Japanese Shrine Roof above Ema Rack!
    c.poly([(144, 16), (156, 7), (376, 7), (388, 16)], "#1e1b29")
    c.poly([(148, 15), (158, 9), (374, 9), (384, 15)], "#2d283e")
    # Upturned corner roof eaves & golden ridge crest
    c.rect(154, 6, 224, 3, "#14111c")
    c.rect(156, 6, 220, 1, G2)
    c.rect(142, 14, 6, 2, G1)
    c.rect(384, 14, 6, 2, G1)
    # Subtle tiled vertical ribs along roof slope
    for rx in range(158, 374, 10):
        c.line(rx, 9, rx, 15, "#171422", 1)

    # Lower horizontal wooden rail below the plaque
    c.rect(158, 94, 216, 4, W1)
    c.rect(158, 94, 216, 1, W3)

    # =========================================================================
    # 5. TWIN CARVED STONE TŌRŌ SHRINE LANTERNS (x=132 & x=394)
    # =========================================================================
    for lx in (132, 394):
        # Stepped stone pedestal base
        c.rect(lx - 2, 91, 14, 5, S1)
        c.rect(lx - 2, 91, 14, 1, S3)
        c.rect(lx, 88, 10, 3, S2)
        # Pillar shaft
        c.rect(lx + 2, 73, 6, 15, S1)
        c.rect(lx + 2, 73, 2, 15, S3)
        # Mid fire-box shelf (Chūdai)
        c.rect(lx - 1, 70, 12, 3, S2)
        c.rect(lx - 1, 70, 12, 1, S4)
        # Glowing Fire Chamber (Hibukuro)
        c.rect(lx, 61, 10, 9, S0)
        c.rect(lx + 1, 62, 8, 7, "#f59e0b")
        c.rect(lx + 2, 63, 6, 5, "#fef08a")
        c.rect(lx + 4, 64, 2, 3, "#ffffff")
        # Stone lattice frame over fire box
        c.line(lx + 5, 61, lx + 5, 69, S1, 1)
        # Curved stone umbrella roof (Kasa) & lotus finial (Hōju)
        c.poly([(lx - 4, 61), (lx + 5, 55), (lx + 14, 61)], S2)
        c.line(lx - 4, 61, lx + 5, 55, S4, 1)
        c.rect(lx + 4, 52, 2, 3, S3)
        c.px(lx + 5, 51, S4)

    # =========================================================================
    # 6. GNARLED WEEPING SAKURA (CHERRY BLOSSOM) BRANCHES (Top-Left & Far-Right)
    # =========================================================================
    # Left overarching cherry tree trunk & boughs
    c.line(0, 62, 18, 22, W1, 5)
    c.line(12, 30, 44, 10, W1, 3)
    c.line(18, 22, 62, 4, W2, 2)
    c.line(6, 44, 34, 32, W1, 2)
    # Right overarching sakura bough framing the moon & right lantern
    c.line(432, 38, 404, 14, W1, 4)
    c.line(412, 20, 378, 8, W2, 2)
    c.line(426, 52, 398, 40, W1, 2)

    # Organic Multi-Tuft Painterly Pixel Sakura Clusters (irregular petal silhouettes!)
    def draw_sakura_bough(cx: int, cy: int, scale: int):
        # Asymmetric overlapping petal lobes so blossoms look airy & organic
        lobes = [
            (-scale, 1, scale // 2 + 2),
            (scale, 0, scale // 2 + 1),
            (0, -scale // 2, scale // 2 + 2),
            (-scale // 2, scale // 2, scale // 2 + 1),
            (scale // 2, scale // 2, scale // 2),
            (0, 0, scale // 2 + 2),
        ]
        for dx, dy, r in lobes:
            c.ellipse(cx + dx, cy + dy + 2, r + 1, max(2, r - 1), P0)
        for dx, dy, r in lobes:
            c.ellipse(cx + dx, cy + dy + 1, r, max(2, r - 2), P1)
        for dx, dy, r in lobes:
            c.ellipse(cx + dx - 1, cy + dy, max(2, r - 1), max(1, r - 2), P2)
        for dx, dy, r in lobes[::2]:
            c.ellipse(cx + dx - 1, cy + dy - 1, max(1, r - 3), max(1, r - 3), P3)
        # Scattered crisp individual petal pixels around rim & bright highlights
        for sx_o, sy_o, col in [
            (-scale - 3, 2, P2), (scale + 3, -1, P3), (-2, -scale // 2 - 2, P3),
            (3, scale // 2 + 2, P1), (-scale // 2, -2, P4), (2, -1, P4), (0, 2, P3),
        ]:
            c.rect(cx + sx_o, cy + sy_o, 2, 1, col)

    left_boughs = [
        (8, 10, 9), (26, 7, 10), (46, 5, 8), (64, 4, 6),
        (14, 25, 8), (34, 19, 7), (6, 40, 7), (26, 33, 6),
    ]
    right_boughs = [
        (422, 9, 9), (402, 7, 8), (384, 5, 6),
        (418, 25, 8), (398, 23, 6), (424, 42, 7), (404, 39, 5),
    ]
    for cx, cy, sc in left_boughs + right_boughs:
        draw_sakura_bough(cx, cy, sc)

    # Fallen sakura petals scattered gently across the stone shrine steps
    for px_p, py_p in [(48, 95), (66, 100), (88, 96), (104, 104), (176, 102), (240, 105), (318, 103), (382, 100)]:
        c.rect(px_p, py_p, 2, 1, P3)

    # Holiday extra flourish
    if holiday == "christmas":
        # Subtle festive golden & red winter shrine fairy lights along the Ema roof eaves
        lcols = ["#f43f5e", "#facc15", "#4ade80", "#38bdf8"]
        for i, lx in enumerate(range(154, 378, 16)):
            c.rect(lx, 15, 2, 2, lcols[i % 4])


def build_shrine_border(border_col: str, corner_col: str) -> str:
    """Traditional Japanese vermilion-lacquer, dark cedar & antique brass kanagu border."""
    h = SVG_H
    lines = ['    <!-- Traditional Japanese Vermilion Lacquer and Brass Kanagu Outer Frame -->']
    lines.extend([
        f'    <rect x="1" y="1" width="878" height="7" fill="#180d12" />',
        f'    <rect x="1" y="{h - 8}" width="878" height="7" fill="#180d12" />',
        f'    <rect x="1" y="1" width="7" height="{h - 2}" fill="#180d12" />',
        f'    <rect x="872" y="1" width="7" height="{h - 2}" fill="#180d12" />',

        # Dual vermilion lacquer & gilded gold trim rails
        f'    <rect x="12" y="2" width="856" height="2" fill="#dc2626" />',
        f'    <rect x="12" y="5" width="856" height="2" fill="#ca8a04" />',
        f'    <rect x="12" y="{h - 4}" width="856" height="2" fill="#dc2626" />',
        f'    <rect x="12" y="{h - 7}" width="856" height="2" fill="#ca8a04" />',

        f'    <rect x="2" y="12" width="2" height="{h - 24}" fill="#dc2626" />',
        f'    <rect x="5" y="12" width="2" height="{h - 24}" fill="#ca8a04" />',
        f'    <rect x="876" y="12" width="2" height="{h - 24}" fill="#dc2626" />',
        f'    <rect x="873" y="12" width="2" height="{h - 24}" fill="#ca8a04" />',
    ])

    # Brass shrine kanagu studs along top & bottom lacquer rails
    for x in range(72, 820, 72):
        lines.append(f'    <rect x="{x}" y="2" width="10" height="2" fill="#facc15" />')
        lines.append(f'    <rect x="{x}" y="{h - 4}" width="10" height="2" fill="#facc15" />')

    # Ornate Brass Kanagu Corner Fittings with Holiday Gem
    for cx, cy in [(1, 1), (867, 1), (1, h - 13), (867, h - 13)]:
        lines.append(f'    <rect x="{cx}" y="{cy}" width="12" height="12" fill="#180d12" />')
        lines.append(f'    <rect x="{cx + 1}" y="{cy + 1}" width="10" height="10" fill="#b45309" />')
        lines.append(f'    <rect x="{cx + 2}" y="{cy + 2}" width="8" height="8" fill="#facc15" />')
        lines.append(f'    <rect x="{cx + 4}" y="{cy + 4}" width="4" height="4" fill="{corner_col}" />')
        lines.append(f'    <rect x="{cx + 5}" y="{cy + 5}" width="2" height="2" fill="#ffffff" />')

    return "\n".join(lines)


def render_motd_svg(holiday: str | None = None) -> str:
    hol_key, theme = get_theme(holiday)
    border = theme["border"]
    corner = theme["corner"]
    tag = theme["tag"]
    tag_col = theme["tag_color"]

    canvas = PixelCanvas(GW, GH)
    paint_shrine_scene(canvas, hol_key)
    scene_svg = canvas.to_rle_svg(OX, OY, PX, indent="    ")
    border_svg = build_shrine_border(border, corner)
    saba_seal_svg = grid_to_rects(SABA_SEAL_GRID, SABA_SEAL_PAL, ox=362, oy=170, px=2)

    # Ema Wooden Plaque Geometry (centered inside the emakake shrine rack x=328..752 -> center x=540)
    # Pentagonal pitched Ema board:
    # Peak at (540, 100), upper shoulders (336, 120) & (744, 120), bottom corners (336, 218) & (744, 218)
    ema_outer_pts = "540,100 744,120 744,218 336,218 336,120"
    ema_wood_pts = "540,104 740,123 740,214 340,214 340,123"
    ema_washi_pts = "540,111 730,128 730,206 350,206 350,128"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SVG_W} {SVG_H}" width="{SVG_W}" height="{SVG_H}" role="img" aria-label="Japanese Twilight Shrine Ema Plaque — /etc/motd: Musa acuminata x balbisiana, ABB Group">
  <defs>
    <linearGradient id="shrineTwilight" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0a081c" />
      <stop offset="35%" stop-color="#1e1545" />
      <stop offset="68%" stop-color="#582359" />
      <stop offset="90%" stop-color="#a83d5b" />
      <stop offset="100%" stop-color="#d97757" />
    </linearGradient>
    <radialGradient id="shrineMoonGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fef9c3" stop-opacity="0.72" />
      <stop offset="32%" stop-color="#fde68a" stop-opacity="0.28" />
      <stop offset="68%" stop-color="#f472b6" stop-opacity="0.10" />
      <stop offset="100%" stop-color="#1e1545" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="toroGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fef08a" stop-opacity="0.62" />
      <stop offset="45%" stop-color="#f59e0b" stop-opacity="0.24" />
      <stop offset="100%" stop-color="#1e1545" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="hinokiWood" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#e7bf7a" />
      <stop offset="50%" stop-color="#d9a85c" />
      <stop offset="100%" stop-color="#c0883f" />
    </linearGradient>
    <linearGradient id="washiPaper" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#fef9ec" />
      <stop offset="100%" stop-color="#f3e5c3" />
    </linearGradient>
    <clipPath id="shrineClip">
      <rect x="8" y="40" width="864" height="220" />
    </clipPath>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes lanternPulse {{
        0%, 100% {{ opacity: 0.95; transform: scale(1); }}
        50% {{ opacity: 0.68; transform: scale(0.94); }}
      }}
      @keyframes emaSway {{
        0%, 100% {{ transform: rotate(0deg); }}
        33% {{ transform: rotate(0.45deg); }}
        66% {{ transform: rotate(-0.45deg); }}
      }}
      @keyframes petalFallA {{
        0% {{ transform: translate(0px, -16px) rotate(0deg); opacity: 0; }}
        15% {{ opacity: 0.92; }}
        85% {{ opacity: 0.85; }}
        100% {{ transform: translate(-48px, 84px) rotate(140deg); opacity: 0; }}
      }}
      @keyframes petalFallB {{
        0% {{ transform: translate(0px, -12px) rotate(0deg); opacity: 0; }}
        15% {{ opacity: 0.88; }}
        85% {{ opacity: 0.8; }}
        100% {{ transform: translate(-64px, 72px) rotate(-120deg); opacity: 0; }}
      }}
      @keyframes twinkle {{
        0%, 100% {{ opacity: 0.95; }}
        50% {{ opacity: 0.30; }}
      }}
      @keyframes ledBlink {{
        0%, 49% {{ fill: #f472b6; }}
        50%, 100% {{ fill: #facc15; }}
      }}

      .toroA {{ animation: lanternPulse 2.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      .toroB {{ animation: lanternPulse 2.9s ease-in-out -1.1s infinite; transform-box: fill-box; transform-origin: center; }}
      .emaBoard {{ animation: emaSway 6.5s ease-in-out infinite; transform-origin: 540px 78px; }}
      .petal1 {{ animation: petalFallA 6.4s linear infinite; }}
      .petal2 {{ animation: petalFallB 7.8s linear -2.2s infinite; }}
      .petal3 {{ animation: petalFallA 5.8s linear -4.1s infinite; }}
      .petal4 {{ animation: petalFallB 8.2s linear -5.3s infinite; }}
      .tw1 {{ animation: twinkle 2.2s steps(2, end) infinite; }}
      .tw2 {{ animation: twinkle 3.0s steps(2, end) -1.0s infinite; }}
      .shrineLed {{ animation: ledBlink 2.2s steps(1, end) infinite; }}
    </style>
  </defs>

  <!-- Crisp dark outer halo for GitHub Light Mode -->
  <rect x="0" y="0" width="{SVG_W}" height="{SVG_H}" fill="#0d1117" />

  <!-- Clipped Japanese Twilight Shrine Panorama -->
  <g clip-path="url(#shrineClip)">
    <!-- Twilight Sky Backdrop -->
    <rect x="8" y="40" width="864" height="220" fill="url(#shrineTwilight)" />

    <!-- Luminous Full Harvest Moon Over the Sacred Mountain -->
    <circle cx="776" cy="96" r="64" fill="url(#shrineMoonGlow)" />
    <circle cx="776" cy="96" r="20" fill="#fef9c3" />
    <circle cx="771" cy="92" r="5" fill="#fde68a" opacity="0.55" />
    <circle cx="783" cy="101" r="4" fill="#fde68a" opacity="0.45" />

    <!-- Crisp Pixel-Art Shrine Landscape, Vermilion Torii Gate, Sakura & Emakake Rack -->
    <g shape-rendering="crispEdges">
      <!-- Twinkling Twilight Stars -->
      <rect x="128" y="54" width="2" height="2" fill="#fef08a" class="tw1" />
      <rect x="242" y="62" width="3" height="3" fill="#fbcfe8" class="tw2" />
      <rect x="296" y="50" width="2" height="2" fill="#ffffff" class="tw1" />
      <rect x="706" y="54" width="2" height="2" fill="#fef08a" class="tw2" />
      <rect x="826" y="58" width="3" height="3" fill="#fbcfe8" class="tw1" />

      <!-- Full Pixel Shrine Scene -->
{scene_svg}
    </g>

    <!-- Warm Flickering Stone Tōrō Lantern Light Halos -->
    <circle cx="282" cy="170" r="36" fill="url(#toroGlow)" class="toroA" />
    <circle cx="806" cy="170" r="36" fill="url(#toroGlow)" class="toroB" />

    <!-- Gently Swaying Wooden Hinoki Ema Wish Plaque & Sacred Scroll -->
    <g class="emaBoard">
      <!-- Braided Crimson Silk Hanging Cord & Knot (Kumihimo) -->
      <g shape-rendering="crispEdges">
        <rect x="537" y="76" width="6" height="28" fill="#991b1b" />
        <rect x="539" y="76" width="2" height="28" fill="#ef4444" />
        <!-- Crimson Bow Knot at the Ema Apex -->
        <rect x="528" y="88" width="24" height="5" fill="#dc2626" />
        <rect x="534" y="86" width="12" height="9" fill="#991b1b" />
        <rect x="537" y="88" width="6" height="5" fill="#facc15" />
        <!-- Subtle drop shadow behind plaque -->
        <polygon points="544,104 748,124 748,222 340,222 340,124" fill="#090612" fill-opacity="0.48" />
      </g>

      <!-- Pentagonal Hinoki Cedar Wood Ema Board -->
      <polygon points="{ema_outer_pts}" fill="#4a2810" />
      <polygon points="{ema_wood_pts}" fill="url(#hinokiWood)" />
      <!-- Subtle horizontal wood grain streaks -->
      <g stroke="#b8813b" stroke-width="1" opacity="0.38">
        <line x1="354" y1="138" x2="726" y2="138" />
        <line x1="346" y1="158" x2="734" y2="158" />
        <line x1="346" y1="184" x2="734" y2="184" />
        <line x1="348" y1="208" x2="732" y2="208" />
      </g>

      <!-- Sacred Cream Washi Parchment Inset -->
      <polygon points="{ema_washi_pts}" fill="url(#washiPaper)" stroke="#b45309" stroke-width="1.5" />
      <!-- Top brass hanging eyelet ring -->
      <circle cx="540" cy="108" r="3.5" fill="#2e1908" stroke="#facc15" stroke-width="1.5" />

      <!-- Decorative Red Shrine Accent Rules & Tiny Golden Saba Crest -->
      <g shape-rendering="crispEdges">
        <rect x="448" y="139" width="184" height="1" fill="#dc2626" opacity="0.65" />
        <rect x="416" y="199" width="248" height="1" fill="#b45309" opacity="0.45" />
        <!-- Pixel Saba Banana Crest on Left Margin of Plaque -->
{saba_seal_svg}
        <!-- Authentic Vermilion Hanko Stamp Seal on Right Margin of Plaque -->
        <rect x="698" y="168" width="22" height="28" fill="#b91c1c" />
        <rect x="700" y="170" width="18" height="24" fill="none" stroke="#fef2f2" stroke-width="1" />
        <rect x="703" y="174" width="12" height="2" fill="#fef2f2" />
        <rect x="708" y="174" width="2" height="16" fill="#fef2f2" />
        <rect x="704" y="181" width="10" height="2" fill="#fef2f2" />
        <rect x="703" y="188" width="12" height="2" fill="#fef2f2" />
      </g>

      <!-- Sacred Shrine Plaque Typography -->
      <text x="540" y="133" text-anchor="middle" class="mono" font-size="9.2" font-weight="800" letter-spacing="1.5" fill="#b91c1c">✦  SHRINE ORACLE · /etc/motd  ✦</text>
      <text x="540" y="158" text-anchor="middle" class="mono" font-size="13.8" font-weight="900" fill="#1c1208">"Musa acuminata × balbisiana, ABB Group."</text>
      <text x="540" y="177" text-anchor="middle" class="mono" font-size="10.2" font-weight="700" fill="#5c3620">— Botanically a Saba banana.</text>
      <text x="540" y="192" text-anchor="middle" class="mono" font-size="10.2" font-weight="700" fill="#5c3620">Technically compiling Kotlin &amp; TS.</text>
    </g>

    <!-- Drifting Animated Sakura Cherry Blossom Petals -->
    <g shape-rendering="crispEdges">
      <g class="petal1" fill="#fbcfe8">
        <rect x="116" y="66" width="4" height="3" /><rect x="118" y="68" width="3" height="2" fill="#f472b6" />
        <rect x="412" y="54" width="4" height="3" /><rect x="742" y="64" width="4" height="3" />
      </g>
      <g class="petal2" fill="#f472b6">
        <rect x="228" y="72" width="4" height="3" /><rect x="634" y="58" width="4" height="3" fill="#fbcfe8" />
        <rect x="836" y="76" width="4" height="3" />
      </g>
      <g class="petal3" fill="#fff1f2">
        <rect x="182" y="96" width="3" height="3" /><rect x="526" y="62" width="3" height="3" fill="#fbcfe8" />
        <rect x="794" y="98" width="4" height="3" fill="#f472b6" />
      </g>
      <g class="petal4" fill="#fbcfe8">
        <rect x="314" y="84" width="4" height="3" /><rect x="692" y="82" width="3" height="3" fill="#f472b6" />
        <rect x="854" y="114" width="4" height="3" />
      </g>
    </g>
  </g>

  <!-- Terminal Header Bar & Traditional Lacquer Outer Frame -->
  <g shape-rendering="crispEdges">
    <rect x="8" y="8" width="864" height="30" fill="#160c14" />
    <rect x="8" y="38" width="864" height="2" fill="#b91c1c" />
    <rect x="20" y="17" width="12" height="12" fill="#ef4444" />
    <rect x="40" y="17" width="12" height="12" fill="#facc15" />
    <rect x="60" y="17" width="12" height="12" fill="#f472b6" />
    <rect x="748" y="19" width="8" height="8" class="shrineLed" />

    <!-- Traditional Vermilion Lacquer and Brass Kanagu Border -->
{border_svg}
  </g>

  <!-- Title Bar Text -->
  <text x="86" y="28" class="mono" font-size="12.5" font-weight="700" fill="#fde8ef">pinakro@adnu:~/shrine — cat /etc/motd</text>
  <text x="858" y="28" text-anchor="end" class="mono" font-size="11.5" font-weight="800" fill="{tag_col}">[{tag}]</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render Japanese Twilight Shrine Ema Plaque motd.svg.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(MOTD_SVG_PATH), exist_ok=True)
    with open(MOTD_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_motd_svg(args.holiday))
    hol, _ = get_theme(args.holiday)
    print(f"Rendered Japanese Twilight Shrine Ema Plaque motd.svg (holiday={hol}).")


if __name__ == "__main__":
    main()
