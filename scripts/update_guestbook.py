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


def build_hd_charon_gondola() -> str:
    """Draws a sleek, iconic pixel-art Charon inspired by classic Grim Reaper imagery:
      - Tall, slender figure in pitch-black Death-like robes with a sharp pointy hood
        and long pointed draping sleeves
      - Two piercing glowing crimson-red eyes peering from the deep black cowl
      - Two stark-white skeletal hands gripping a clean diagonal dark ferryman's pole
        angled from upper-left down-right into the misty River Styx
      - Simple, graceful dark curved wooden ferry boat with a sleek tall curled prow
        carrying wax-sealed parchment visitor notes
    """
    s = PixelSprite(96, 74)

    # Clean, high-contrast Gothic Black-Robe & Dark-Timber Palette
    K = "#030407"     # pure obsidian ink
    B0 = "#090b10"    # pitch-black death robe core
    B1 = "#141923"    # deep midnight cloak shadow
    B2 = "#232c3d"    # subtle icy-blue moonlit cloth fold
    B3 = "#3b4963"    # crisp cold rim highlight along hood & sleeves

    W0 = "#161212"    # dark boat timber shadow
    W1 = "#2d2420"    # weathered dark hull wood
    W2 = "#473932"    # mid dark oak plank
    W3 = "#6b584d"    # moonlit wood gunwale edge

    P0 = "#1e2430"    # dark wood/iron punting pole
    P1 = "#475569"    # pole moonlit highlight
    P2 = "#94a3b8"    # crisp pole top glint

    # =========================================================================
    # 1. SLEEK DARK CURVED WOODEN FERRY BOAT (clean minimalist silhouette)
    # =========================================================================
    # Tall graceful sweeping prow curving up to a simple curled spiral finial on the right
    prow_pts = [
        (74, 52), (79, 36), (80, 24), (82, 20), (86, 20), (88, 23),
        (87, 27), (84, 27), (84, 24), (83, 25), (84, 36), (85, 50),
        (80, 62), (70, 68),
    ]
    s.poly(prow_pts, W1)
    s.line(80, 24, 82, 20, W3, 1)
    s.line(82, 20, 86, 20, W3, 1)
    s.line(79, 25, 78, 44, W2, 1)
    s.poly_outline(prow_pts, K)

    # Smooth curved dark wooden boat hull (back interior rim first, then foreground planked hull)
    hull_pts = [
        (8, 56), (22, 58), (44, 59), (64, 56), (76, 48), (83, 40),
        (85, 50), (79, 61), (68, 67), (48, 69), (24, 68), (11, 63), (7, 58),
    ]
    s.poly(hull_pts, W1)
    # Subtle moonlit upper gunwale rim
    s.poly([
        (8, 56), (22, 58), (44, 59), (64, 56), (76, 48), (83, 40),
        (83, 43), (76, 51), (64, 59), (44, 61), (22, 60), (8, 58),
    ], W2)
    s.line(8, 56, 44, 59, W3, 1)
    s.line(44, 59, 64, 56, W3, 1)
    s.line(64, 56, 76, 48, W3, 1)
    # Dark shadowed hull belly & clean subtle plank lines
    s.poly([
        (12, 62), (32, 65), (56, 65), (74, 58), (82, 51),
        (79, 61), (68, 67), (48, 69), (24, 68), (11, 63),
    ], W0)
    s.line(11, 60, 74, 58, W0, 1)
    s.line(14, 64, 72, 62, W2, 1)
    s.poly_outline(hull_pts, K)

    # =========================================================================
    # 2. WAX-SEALED PARCHMENT VISITOR NOTES NESTLED IN THE BOAT BOW
    # =========================================================================
    for nx, ny in [(54, 51), (62, 50), (59, 53), (67, 51)]:
        s.rect(nx, ny, 7, 6, K)
        s.rect(nx + 1, ny + 1, 5, 4, "#fef3c7")
        s.rect(nx + 1, ny + 4, 5, 1, "#d6c096")
        s.rect(nx + 3, ny + 2, 2, 2, "#dc2626")
        s.px(nx + 3, ny + 2, "#f87171")

    # =========================================================================
    # 3. TALL SLENDER CHARON IN POINTY BLACK DEATH-LIKE ROBES (x=18..56, y=3..59)
    # =========================================================================
    # Main slender black death robe body + iconic hanging pointy sleeves on left & right!
    robe_pts = [
        (36, 14), (44, 14), (48, 19), (51, 29),
        # Right hanging pointy sleeve tip
        (55, 46), (53, 47), (49, 36),
        # Slender floor-length robe skirt flowing cleanly into the boat
        (49, 58), (27, 58), (30, 36),
        # Left hanging pointy sleeve tip (sweeping dramatically downward!)
        (25, 44), (23, 43), (24, 29), (22, 24), (29, 17),
    ]
    s.poly(robe_pts, B0)

    # Crisp icy-blue moonlit rim folds so his pitch-black silhouette reads clearly against dark cavern!
    s.line(29, 18, 24, 29, B2, 2)
    s.line(23, 25, 24, 42, B3, 1)   # Left pointy sleeve moonlit edge
    s.line(48, 19, 51, 29, B2, 2)
    s.line(51, 29, 54, 46, B3, 1)   # Right pointy sleeve moonlit edge
    s.line(31, 32, 28, 57, B1, 2)
    s.line(30, 36, 28, 57, B2, 1)
    s.line(48, 36, 48, 57, B2, 1)
    # Subtle vertical center drape shadow
    s.line(39, 22, 38, 57, B1, 2)
    s.poly_outline(robe_pts, K)

    # Iconic SHARP POINTY DEATH HOOD (peaked cowl!)
    hood_pts = [
        (40, 3), (44, 7), (46, 13), (45, 17), (34, 17), (34, 12), (36, 7),
    ]
    s.poly(hood_pts, B0)
    # Subtle moonlit contour tracing the sharp peak of his hood
    s.line(40, 3, 36, 7, B3, 1)
    s.line(36, 7, 34, 12, B2, 1)
    s.line(40, 3, 44, 7, B2, 1)
    s.line(44, 7, 46, 13, B1, 1)
    s.poly_outline(hood_pts, K)

    # Pitch-black shadowed cowl interior + TWO PIERCING GLOWING RED EYES!
    s.poly([(37, 8), (43, 8), (44, 15), (36, 15)], K)
    s.rect(38, 11, 2, 2, "#ef4444")
    s.px(38, 11, "#fca5a5")
    s.rect(42, 11, 2, 2, "#ef4444")
    s.px(42, 11, "#fca5a5")

    # =========================================================================
    # 4. CLEAN DIAGONAL FERRYMAN'S POLE (UPPER-LEFT -> DOWN-RIGHT INTO STYX)
    # =========================================================================
    # Angled just like image.png: top-left (26, 5) slicing diagonally down-right into water (90, 72)
    s.line(26, 5, 90, 72, K, 3)
    s.line(26, 5, 90, 72, P0, 2)
    s.line(26, 4, 89, 71, P1, 1)
    # Bright moonlit highlight along upper shaft
    s.line(27, 5, 58, 37, P2, 1)

    # =========================================================================
    # 5. TWO STARK-WHITE SKELETAL HANDS GRIPPING THE DIAGONAL POLE
    # =========================================================================
    # Upper skeletal hand at (38, 19)
    s.rect(37, 17, 6, 6, K)
    s.rect(38, 18, 4, 1, "#f8fafc")
    s.rect(38, 20, 4, 1, "#e2e8f0")
    s.rect(38, 22, 3, 1, "#cbd5e1")
    # Lower skeletal hand at (46, 27)
    s.rect(45, 25, 6, 6, K)
    s.rect(46, 26, 4, 1, "#f8fafc")
    s.rect(46, 28, 4, 1, "#e2e8f0")
    s.rect(46, 30, 3, 1, "#cbd5e1")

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
    <radialGradient id="styxMistAura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#bae6fd" stop-opacity="0.44" />
      <stop offset="48%" stop-color="#38bdf8" stop-opacity="0.18" />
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
      @keyframes batFlutter {{
        0%, 100% {{ transform: translate(0px, 0px); }}
        50% {{ transform: translate(14px, -6px); }}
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
      .batA {{ animation: batFlutter 3.2s ease-in-out infinite; }}
      .batB {{ animation: batFlutter 4.0s ease-in-out -1.4s infinite; }}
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

    <!-- Subtle Fluttering Pixel Cavern Bats -->
    <g class="batA" fill="#030407">
      <rect x="342" y="68" width="4" height="2" /><rect x="346" y="70" width="4" height="2" /><rect x="350" y="68" width="4" height="2" />
      <rect x="498" y="62" width="4" height="2" /><rect x="502" y="64" width="4" height="2" /><rect x="506" y="62" width="4" height="2" />
    </g>
    <g class="batB" fill="#0f172a">
      <rect x="394" y="56" width="3" height="2" /><rect x="397" y="58" width="3" height="2" /><rect x="400" y="56" width="3" height="2" />
    </g>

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

    <!-- SLEEK POINTY BLACK-ROBED CHARON Rowing Notes Across the Misty River Styx -->
    <g class="charonFerry">
      <!-- Cold Misty Blue Cavern Backlight Behind Charon so His Black Death Robes Pop -->
      <ellipse cx="86" cy="68" rx="76" ry="56" fill="url(#styxMistAura)" />
      <!-- Spectral Rippling Wake Behind Charon's Boat -->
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
