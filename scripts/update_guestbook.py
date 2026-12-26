#!/usr/bin/env python3
"""
Appends a sanitized visitor entry to guestbook.json and renders an animated
high-definition 16-bit/32-bit pixel-art "Charon the Ferryman — River Styx Note
Delivery" SVG (assets/guestbook.svg) synced with guestbook.json:
  - HD px=2 pixel-art Charon sculpted in tattered bronze-charcoal hooded robes,
    pitch-black shadowed cowl, bony skeletal hands gripping a diagonal crimson-wood
    staff crowned with skulls, glowing red-sand hourglass at his belt, and a curved
    weathered-oak gondola with a spiral scroll prow encrusted with skulls & hanging
    golden brass lantern
  - Wax-sealed parchment visitor notes stacked inside Charon's boat as he glides
    across the shimmering River Styx toward the ancient Greek Note Pier
  - Live Ferryman's Manifest panel rendering entries from guestbook.json
"""
import argparse
import datetime
import html
import json
import math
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


def sanitize(text: str, max_len: int = 74) -> str:
    cleaned = re.sub(r"[\r\n\t`]+", " ", text or "")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if len(cleaned) > max_len:
        cleaned = cleaned[: max_len - 1].rstrip() + "…"
    return cleaned


class PixelSprite:
    """Crisp logical pixel buffer exported via compact color-grouped RLE SVG <path>s."""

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
                x_s = max(0, int(math.floor(xs[i])))
                x_e = min(self.w - 1, int(math.ceil(xs[i + 1])))
                row = self.buf[y]
                for x in range(x_s, x_e + 1):
                    row[x] = col

    def poly_outline(self, pts: list[tuple[float, float]], col: str):
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            self.line(round(x1), round(y1), round(x2), round(y2), col, 1)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: str):
        for y in range(max(0, int(cy - ry - 1)), min(self.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(self.w, int(cx + rx + 2))):
                if ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2 <= 1.0:
                    self.buf[y][x] = col

    def to_rle_svg(self, ox: int, oy: int, px: int, indent: str = "      ") -> str:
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


def draw_mini_skull(s: PixelSprite, cx: int, cy: int, scale: int = 1):
    """Draws a crisp gothic pixel bone skull (5x5 or 7x7) with dark hollow eye sockets & jaw."""
    K = "#07070c"
    B0 = "#8c7b68"  # bone shadow
    B1 = "#c7b69e"  # antique bone
    B2 = "#ede3cf"  # bright bone highlight
    if scale == 1:
        # 5x5 mini carved skull
        s.rect(cx - 2, cy - 2, 5, 4, B1)
        s.rect(cx - 1, cy - 2, 3, 2, B2)
        s.rect(cx - 1, cy + 2, 3, 1, B0)
        s.px(cx - 1, cy, K)   # Left eye socket
        s.px(cx + 1, cy, K)   # Right eye socket
        s.px(cx, cy + 1, K)   # Nasal cavity
        # Dark contour pixels
        s.px(cx - 2, cy - 2, K)
        s.px(cx + 2, cy - 2, K)
        s.px(cx - 2, cy + 1, B0)
        s.px(cx + 2, cy + 1, B0)
    else:
        # 7x7 detailed prow skull
        s.rect(cx - 3, cy - 3, 7, 5, B1)
        s.rect(cx - 2, cy - 3, 5, 2, B2)
        s.rect(cx - 2, cy + 2, 5, 2, B0)
        s.rect(cx - 1, cy + 2, 3, 1, B1)
        # Eye sockets
        s.rect(cx - 2, cy - 1, 2, 2, K)
        s.rect(cx + 1, cy - 1, 2, 2, K)
        # Nose & teeth
        s.px(cx, cy + 1, K)
        s.px(cx - 1, cy + 3, K)
        s.px(cx + 1, cy + 3, K)
        # Crisp corner rounding
        s.px(cx - 3, cy - 3, K)
        s.px(cx + 3, cy - 3, K)
        s.px(cx - 3, cy + 1, K)
        s.px(cx + 3, cy + 1, K)


def build_hd_charon_gondola() -> str:
    """Draws a high-definition 96x74 (px=2 -> 192x148px) pixel-art sculpture of Charon the
    Ferryman standing tall in tattered hooded robes with a skull-crowned crimson staff,
    skeletal hands, red-sand belt hourglass, wax-sealed visitor notes, and a spiral-prow
    weathered wooden gondola encrusted with skulls and a hanging golden brass lantern."""
    s = PixelSprite(96, 74)

    # Gothic Bronze-Umber, Antique Oak & Crimson Staff Palette
    K = "#07070c"     # deep ink outline
    R0 = "#151419"    # darkest cloak shadow / hollow hood void
    R1 = "#2a2524"    # deep charcoal-umber robe
    R2 = "#473e39"    # mid weathered bronze-gray cloth
    R3 = "#6e6155"    # lit bronze-pewter robe fold
    R4 = "#9c8b78"    # bright tattered cloak edge highlight
    R5 = "#cbbba4"    # specular bone/bronze rim

    W0 = "#2d1e14"    # dark boat oak shadow
    W1 = "#523a28"    # weathered dark oak plank
    W2 = "#7d5e45"    # antique warm wood midtone
    W3 = "#a88768"    # sunlit carved oak highlight
    W4 = "#d4b996"    # polished scroll prow glint

    ST0 = "#450a0a"   # dark mahogany staff shadow
    ST1 = "#7f1d1d"   # crimson-mahogany ferryman staff
    ST2 = "#b91c1c"   # lit crimson wood highlight
    ST3 = "#dc2626"   # bright crimson accent

    G0 = "#854d0e"    # antique brass shadow
    G1 = "#ca8a04"    # warm brass lantern body
    G2 = "#facc15"    # glowing golden lantern light
    G3 = "#fef08a"    # bright lantern core
    GW = "#ffffff"    # white-hot candle sparkle

    # =========================================================================
    # 1. TALL DRAPED HOODED CHARON STANDING IN TATTERED ROBES (x=14..54, y=6..60)
    # =========================================================================
    # Sweeping outer tattered robe silhouette (wind-blown leftward like the sculpture!)
    robe_pts = [
        (34, 13), (44, 13), (47, 16), (49, 20), (50, 32), (48, 42),
        (52, 54), (53, 59), (20, 59), (16, 53), (20, 48), (15, 46),
        (23, 38), (27, 34), (18, 34), (22, 28), (26, 20), (22, 16), (30, 14),
    ]
    s.poly(robe_pts, R1)

    # Wind-swept ragged upper shoulder mantle & dramatic draped cloth folds
    s.poly([(22, 16), (32, 14), (47, 17), (46, 26), (25, 29), (20, 26), (24, 21)], R2)
    # Flowing diagonal draped highlight ridges down the robes (catching warm golden lantern light!)
    fold_lines = [
        ((31, 18), (22, 31), R3),
        ((35, 19), (26, 33), R4),
        ((38, 22), (24, 48), R3),
        ((42, 25), (30, 56), R2),
        ((44, 34), (36, 57), R3),
        ((47, 38), (44, 57), R4),
        ((48, 45), (49, 57), R3),
        ((27, 38), (19, 55), R3),
        ((32, 42), (25, 57), R4),
    ]
    for (x0, y0), (x1, y1), col in fold_lines:
        s.line(x0, y0, x1, y1, col, 2)
    # Deep shadow creases between draped folds
    for (x0, y0), (x1, y1) in [((34, 21), (22, 42)), ((40, 28), (29, 55)), ((45, 39), (40, 57))]:
        s.line(x0, y0, x1, y1, R0, 1)
    # Subtle pale hem highlights catching light along lower skirt folds
    s.line(24, 57, 35, 57, R4, 1)
    s.line(39, 57, 50, 57, R4, 1)
    s.poly_outline(robe_pts, K)

    # Smooth Draped Gothic Overhanging Hood & Pitch-Black Hollow Cowl Face
    hood_pts = [(36, 5), (41, 5), (44, 7), (46, 11), (45, 16), (33, 16), (33, 10), (34, 7)]
    s.poly(hood_pts, R2)
    s.poly([(36, 6), (41, 6), (44, 8), (45, 11), (36, 10), (34, 8)], R3)
    s.line(36, 6, 41, 6, R5, 1)
    s.line(35, 7, 43, 8, R4, 1)
    s.poly_outline(hood_pts, K)
    # Pitch-black shadowed hollow hood cavity (just like the sculpture!)
    s.poly([(38, 10), (43, 10), (44, 15), (39, 17), (36, 14)], R0)
    # Two very subtle eerie glowing spectral glints deep inside the shadow hood
    s.px(39, 13, "#2dd4bf")
    s.px(42, 13, "#2dd4bf")

    # =========================================================================
    # 2. GLOWING RED-SAND HOURGLASS HANGING AT CHARON'S BELT (x=42..47, y=31..40)
    # =========================================================================
    s.rect(42, 31, 6, 10, K)
    s.rect(42, 31, 6, 1, R4)     # Top bronze cap
    s.rect(42, 40, 6, 1, R4)     # Bottom bronze cap
    s.rect(43, 32, 4, 8, "#1e1b24")
    # Glowing crimson sand in upper & lower bulbs
    s.rect(44, 33, 2, 2, "#ef4444")
    s.px(44, 33, "#fca5a5")
    s.px(45, 35, "#dc2626")
    s.px(44, 36, "#ef4444")
    s.rect(43, 38, 4, 2, "#dc2626")
    s.px(44, 38, "#f87171")

    # =========================================================================
    # 3. WAX-SEALED PARCHMENT VISITOR NOTES NESTLED INSIDE THE BOAT (x=51..72, y=47..58)
    # =========================================================================
    for nx, ny in [(53, 50), (61, 49), (58, 52), (66, 51)]:
        s.rect(nx, ny, 7, 6, K)
        s.rect(nx + 1, ny + 1, 5, 4, "#fef3c7")
        s.rect(nx + 1, ny + 4, 5, 1, "#d6c096")
        # Tiny crimson royal wax seal on each visitor note!
        s.rect(nx + 3, ny + 2, 2, 2, "#dc2626")
        s.px(nx + 3, ny + 2, "#f87171")

    # =========================================================================
    # 4. CURVED WEATHERED-OAK GONDOLA SKIFF + SPIRAL SCROLL PROW (x=4..91, y=22..70)
    # =========================================================================
    # Tall Curved Spiral Scroll Prow Neck on Right (x=72..91, y=22..64)
    prow_pts = [
        (76, 48), (79, 34), (79, 25), (82, 22), (88, 22), (91, 26),
        (90, 31), (86, 31), (85, 28), (87, 27), (85, 25), (83, 26),
        (83, 35), (86, 46), (86, 54), (79, 64), (71, 68),
    ]
    s.poly(prow_pts, W2)
    # Sunlit wood ridge along spiral volute curl
    s.line(80, 24, 86, 22, W4, 1)
    s.line(87, 23, 90, 26, W3, 1)
    s.line(79, 26, 79, 38, W3, 1)
    # Spiral inner eye of the wooden volute
    s.rect(85, 26, 2, 2, W0)
    s.px(86, 26, W4)
    s.poly_outline(prow_pts, K)

    # Main Sweeping Wooden Gondola Hull (x=5..84, y=51..69)
    hull_pts = [
        (5, 53), (18, 56), (38, 58), (60, 57), (73, 52), (83, 45),
        (85, 53), (78, 63), (68, 68), (48, 69), (24, 68), (11, 64), (5, 57),
    ]
    s.poly(hull_pts, W2)
    # Bright sunlit upper gunwale rim
    s.poly([(5, 53), (18, 56), (38, 58), (60, 57), (73, 52), (83, 45),
            (83, 48), (73, 55), (60, 60), (38, 61), (18, 59), (5, 56)], W3)
    # Deep shadowed lower hull belly
    s.poly([(10, 62), (26, 65), (50, 66), (70, 64), (82, 55),
            (78, 63), (68, 68), (48, 69), (24, 68), (11, 64)], W1)
    # Carved oak plank seams & bronze hull rivets (matching sculpture planks!)
    for (x0, y0), (x1, y1) in [
        ((7, 56), (74, 59)),
        ((9, 60), (76, 62)),
        ((12, 63), (72, 65)),
    ]:
        s.line(x0, y0, x1, y1, W0, 1)
    for rx in [16, 29, 43, 58, 70]:
        s.line(rx, 58, rx - 1, 66, W0, 1)
        s.px(rx + 1, 60, W4)
        s.px(rx + 1, 64, W4)
    s.poly_outline(hull_pts, K)

    # =========================================================================
    # 5. SKULL-ENCRUSTED PROW FIGUREHEAD & HANGING GOLDEN BRASS LANTERN!
    # =========================================================================
    # Cluster of 3 weathered bone skulls cascading down the tall curved prow (matching image.png!)
    draw_mini_skull(s, 82, 43, scale=1)
    draw_mini_skull(s, 87, 47, scale=1)
    draw_mini_skull(s, 81, 52, scale=2)
    draw_mini_skull(s, 75, 57, scale=1)

    # Hanging Warm Golden Brass Lantern suspended right inside the curled prow scroll!
    s.px(85, 29, K)          # Iron hanging ring
    s.rect(83, 30, 5, 1, G0) # Lantern dome cap
    s.rect(82, 31, 7, 7, K)
    s.rect(83, 31, 5, 6, G1)
    s.rect(84, 32, 3, 4, G2)
    s.rect(85, 33, 1, 2, G3)
    s.px(85, 33, GW)         # Bright lantern flame heart
    s.rect(83, 37, 5, 1, G0) # Brass base rim

    # =========================================================================
    # 6. DIAGONAL CRIMSON-MAHOGANY STAFF CROWNED WITH SKULLS + SKELETAL HANDS!
    # =========================================================================
    # Tall diagonal wooden staff slicing from top-right (52, 9) straight down-left into Styx (18, 72)
    s.line(53, 9, 19, 72, K, 3)
    s.line(52, 9, 18, 72, ST1, 2)
    s.line(52, 9, 18, 71, ST2, 1)
    # Subtle wood grain highlights along staff
    for t in [0.18, 0.36, 0.56, 0.78]:
        gx = round(52 + (18 - 52) * t)
        gy = round(9 + (72 - 9) * t)
        s.px(gx, gy, ST3)

    # Cluster of 3 Carved Bone Skulls Crowning the Top of Charon's Staff (x=49..57, y=2..12)
    draw_mini_skull(s, 54, 4, scale=1)   # Topmost crown skull
    draw_mini_skull(s, 51, 8, scale=1)   # Left cluster skull
    draw_mini_skull(s, 55, 9, scale=1)   # Right cluster skull

    # Charon's TWO Skeletal Bony Hands gripping the diagonal staff (just like the sculpture!)
    # Upper right skeletal hand gripping at (41, 28)
    s.rect(40, 26, 5, 5, K)
    s.rect(41, 27, 3, 1, "#e7dec8")
    s.rect(41, 29, 3, 1, "#c7b69e")
    s.px(42, 28, "#8c7b68")
    # Lower left skeletal hand gripping at (32, 43)
    s.rect(31, 41, 5, 5, K)
    s.rect(32, 42, 3, 1, "#e7dec8")
    s.rect(32, 44, 3, 1, "#c7b69e")
    s.px(33, 43, "#8c7b68")

    return s.to_rle_svg(ox=0, oy=0, px=2, indent="      ")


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


# Ancient Cracked Greek Stone Delivery Pier + Glowing Note Lectern (Right Shore)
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
        '    <rect x="1" y="341" width="878" height="6" fill="#131622" />',
        '    <rect x="1" y="1" width="6" height="346" fill="#131622" />',
        '    <rect x="873" y="1" width="6" height="346" fill="#131622" />',

        '    <rect x="12" y="2" width="856" height="2" fill="#2dd4bf" />',
        '    <rect x="12" y="5" width="856" height="1" fill="#ca8a04" />',
        '    <rect x="12" y="344" width="856" height="2" fill="#2dd4bf" />',
        '    <rect x="12" y="342" width="856" height="1" fill="#ca8a04" />',

        '    <rect x="2" y="12" width="2" height="324" fill="#2dd4bf" />',
        '    <rect x="5" y="12" width="1" height="324" fill="#ca8a04" />',
        '    <rect x="876" y="12" width="2" height="324" fill="#2dd4bf" />',
        '    <rect x="874" y="12" width="1" height="324" fill="#ca8a04" />',
    ])

    for x in range(44, 836, 48):
        lines.append(f'    <rect x="{x}" y="2" width="10" height="2" fill="#facc15" />')
        lines.append(f'    <rect x="{x}" y="344" width="10" height="2" fill="#facc15" />')

    for cx, cy in [(1, 1), (869, 1), (1, 337), (869, 337)]:
        lines.append(f'    <rect x="{cx}" y="{cy}" width="10" height="10" fill="#090b12" />')
        lines.append(f'    <rect x="{cx + 1}" y="{cy + 1}" width="8" height="8" fill="#ca8a04" />')
        lines.append(f'    <rect x="{cx + 2}" y="{cy + 2}" width="6" height="6" fill="#facc15" />')
        lines.append(f'    <rect x="{cx + 4}" y="{cy + 4}" width="2" height="2" fill="#fefce8" />')

    return "\n".join(lines)


def build_cavern_stalactites() -> str:
    lines = ['    <!-- Underworld Cavern Ceiling Stalactites -->']
    specs = [
        (16, 18, 18), (48, 12, 12), (96, 22, 22), (144, 14, 12), (206, 20, 18),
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
    """Renders dark shimmering River Styx surface (y=170..206) with glowing spectral ripples."""
    lines = ['    <!-- Shimmering River Styx Waters -->']
    lines.append('    <rect x="7" y="170" width="866" height="36" fill="#06141f" />')
    lines.append('    <rect x="7" y="170" width="866" height="3" fill="#0f3443" />')
    lines.append('    <rect x="7" y="180" width="866" height="26" fill="#040d15" />')

    lines.append('    <g class="styxWaveA">')
    for wx, wy, ww in [
        (24, 174, 42), (120, 178, 56), (228, 174, 48), (344, 182, 64),
        (468, 176, 52), (590, 184, 58), (706, 175, 46), (802, 180, 44),
        (76, 192, 48), (290, 194, 54), (522, 192, 62), (748, 194, 42),
    ]:
        lines.append(f'      <rect x="{wx}" y="{wy}" width="{ww}" height="2" fill="#14b8a6" fill-opacity="0.55" />')
        lines.append(f'      <rect x="{wx + 6}" y="{wy}" width="{ww // 3}" height="2" fill="#5eead4" fill-opacity="0.75" />')
    lines.append('    </g>')

    lines.append('    <g class="styxWaveB">')
    for wx, wy, ww in [
        (68, 184, 44), (178, 188, 50), (398, 175, 46), (512, 182, 52),
        (648, 178, 48), (766, 188, 42), (240, 198, 44), (618, 198, 46),
    ]:
        lines.append(f'      <rect x="{wx}" y="{wy}" width="{ww}" height="2" fill="#0d9488" fill-opacity="0.5" />')
    lines.append('    </g>')
    return "\n".join(lines)


def render_guestbook_svg(entries: list) -> str:
    charon_svg = build_hd_charon_gondola()
    pier_svg = grid_to_rects(PIER_GRID, PIER_PALETTE, ox=780, oy=132, px=3)
    col_l_svg = grid_to_rects(COLUMN_GRID, PIER_PALETTE, ox=16, oy=134, px=3)

    stalactites_svg = build_cavern_stalactites()
    waves_svg = build_river_styx_waves()
    border_svg = build_styx_border()

    shown = entries[:DISPLAY_ENTRIES]
    note_rows = []
    note_coins = []
    for idx, entry in enumerate(shown):
        ry = 242 + idx * 21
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
        ry = 242 + idx * 21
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

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 348" width="880" height="348" role="img" aria-label="Charon the Ferryman Delivering Visitor Notes Across the River Styx">
  <defs>
    <linearGradient id="styxSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#05070e" />
      <stop offset="50%" stop-color="#0a1322" />
      <stop offset="100%" stop-color="#0d2633" />
    </linearGradient>
    <radialGradient id="goldLanternAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fef08a" stop-opacity="0.72" />
      <stop offset="42%" stop-color="#f59e0b" stop-opacity="0.30" />
      <stop offset="100%" stop-color="#0a1322" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="pierGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#facc15" stop-opacity="0.36" />
      <stop offset="55%" stop-color="#2dd4bf" stop-opacity="0.14" />
      <stop offset="100%" stop-color="#0a1322" stop-opacity="0" />
    </radialGradient>
    <clipPath id="styxClip">
      <rect x="7" y="39" width="866" height="167" />
    </clipPath>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes ferryCross {{
        0% {{ transform: translate(74px, 50px); }}
        25% {{ transform: translate(224px, 47px); }}
        50% {{ transform: translate(380px, 51px); }}
        75% {{ transform: translate(524px, 47px); }}
        90% {{ transform: translate(566px, 49px); }}
        100% {{ transform: translate(74px, 50px); }}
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
        50% {{ transform: translateY(-10px); opacity: 0.35; }}
      }}
      @keyframes styxLed {{
        0%, 49% {{ fill: #2dd4bf; }}
        50%, 100% {{ fill: #facc15; }}
      }}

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
  <rect x="0" y="0" width="880" height="348" fill="#0d1117" />
  <rect x="7" y="7" width="866" height="334" fill="#080c14" />
  <rect x="7" y="39" width="866" height="167" fill="url(#styxSky)" />

  <!-- Clipped River Styx Cavern Scene -->
  <g clip-path="url(#styxClip)">
    <circle cx="804" cy="154" r="48" fill="url(#pierGlow)" />
  </g>

  <g clip-path="url(#styxClip)" shape-rendering="crispEdges">
    <!-- Distant Underworld Cavern Mist Horizon -->
    <rect x="7" y="148" width="866" height="22" fill="#0e2a38" fill-opacity="0.45" />
    <rect x="7" y="162" width="866" height="8" fill="#14b8a6" fill-opacity="0.16" />

    <!-- Hanging Cavern Stalactites -->
{stalactites_svg}

    <!-- Ghostly Spectral Will-o'-the-Wisp Soul Embers -->
    <g class="wisp1">
      <rect x="138" y="88" width="4" height="4" fill="#2dd4bf" />
      <rect x="139" y="89" width="2" height="2" fill="#ccfbf1" />
    </g>
    <g class="wisp2">
      <rect x="278" y="72" width="4" height="4" fill="#5eead4" />
      <rect x="279" y="73" width="2" height="2" fill="#ffffff" />
    </g>
    <g class="wisp3">
      <rect x="598" y="80" width="4" height="4" fill="#2dd4bf" />
      <rect x="599" y="81" width="2" height="2" fill="#ccfbf1" />
    </g>
    <g class="wisp1">
      <rect x="708" y="74" width="4" height="4" fill="#facc15" />
      <rect x="709" y="75" width="2" height="2" fill="#fefce8" />
    </g>
    <g class="wisp2">
      <rect x="196" y="114" width="3" height="3" fill="#5eead4" />
    </g>

    <!-- Shimmering River Styx Waters -->
{waves_svg}

    <!-- Left Ruined Greek Column & Right Ancient Note-Delivery Pier Rising From the Styx -->
{col_l_svg}
{pier_svg}

    <!-- HD PIXEL-ART CHARON THE FERRYMAN Rowing His Skull-Prow Gondola Across the Styx! -->
    <g class="charonFerry">
      <!-- Warm Golden Brass Lantern Glow Halo Traveling with the Spiral Prow -->
      <circle cx="170" cy="68" r="42" fill="url(#goldLanternAura)" />
      <!-- Spectral Rippling Wake Behind Charon's Gondola -->
      <rect x="-38" y="136" width="42" height="3" fill="#2dd4bf" fill-opacity="0.45" />
      <rect x="-64" y="140" width="32" height="2" fill="#5eead4" fill-opacity="0.30" />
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
    <rect x="7" y="206" width="866" height="2" fill="#1e293b" />
    <rect x="7" y="208" width="866" height="1" fill="#ca8a04" fill-opacity="0.65" />

    <!-- Illuminated Obsidian Ferryman's Manifest Panel (y=216..332) -->
    <rect x="18" y="216" width="844" height="116" fill="#0a0f1a" stroke="#1e3a4c" stroke-width="1.5" />
    <rect x="18" y="216" width="844" height="2" fill="#2dd4bf" fill-opacity="0.55" />

    <!-- Golden Obol Note Bullets -->
{chr(10).join(note_coins)}

    <!-- Ornate Underworld Obsidian, Bronze-Gold & Spectral-Teal Frame -->
{border_svg}
  </g>

  <!-- Title Bar Text -->
  <text x="86" y="27" class="mono" font-size="12.5" font-weight="700" fill="#99f6e4">pinakro@styx:~/ferry — tail -n {DISPLAY_ENTRIES} /var/log/visitors.log</text>
  <text x="858" y="27" text-anchor="end" class="mono" font-size="11.5" font-weight="800" fill="#facc15">[CHARON'S FERRY · {count_label}]</text>

  <!-- Subtle River Pier Inscription -->
  <text x="774" y="122" text-anchor="end" class="mono" font-size="9.5" font-weight="700" fill="#5eead4" opacity="0.85">NOTE PIER →</text>

  <!-- Delivered Visitor Notes from guestbook.json -->
{chr(10).join(note_rows)}

  <!-- Bottom Manifest Status Whisper -->
  <text x="850" y="325" text-anchor="end" class="mono" font-size="9.5" font-weight="700" fill="#ca8a04">✦ FARE: 1 OBOL — CLICK BELOW TO FERRY YOUR NOTE ACROSS THE STYX ✦</text>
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
    print(f"Synced HD Charon guestbook SVG ({len(entries)} entries).")


if __name__ == "__main__":
    main()
