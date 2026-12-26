#!/usr/bin/env python3
"""
Generates a high-definition animated 16-bit/32-bit pixel-art SVG of the
IJN Battleship Yamato (assets/yamato.svg) sailing heroically at a dynamic
3/4 bow-on angle with all six 46cm main battery guns elevated skyward:
  - 288x112 logical HD pixel canvas (px=3 -> 864x336px) compressed with
    horizontal run-length encoding (RLE) for razor-sharp crisp pixels & small SVG size
  - Glorious sunlit Pacific cerulean sky with sweeping layered clouds (zero text on sky)
  - Iconic flared Yamato bow with golden Imperial Chrysanthemum crest, bow jackstaff
    & sweeping rigging cables
  - Superfiring triple 46cm main turrets #1 & #2 with all 6 barrels elevated skyward
  - Towering pagoda bridge superstructure with wide horizontal Type 21 radar wings
  - Raked funnel with animated billowing pixel smoke plumes
  - Violent whitewater bow wave & rolling emerald-navy Pacific swells with subtle ship heave
  - Naval steel & polished brass outer frame with light-mode contrast rim
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, get_theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YAMATO_SVG_PATH = os.path.join(ROOT, "assets", "yamato.svg")

# Logical HD pixel canvas dimensions (px=3 -> 864 x 336 inside 880 x 384 frame)
GW = 288
GH = 112
PX = 3
CANVAS_OX = 8
CANVAS_OY = 40


class PixelCanvas:
    """Crisp logical pixel buffer with Bresenham lines, filled polygons, dithered gradients & RLE export."""

    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.buf: list[list[str | None]] = [[None] * w for _ in range(h)]

    def px(self, x: int, y: int, col: str | None):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = col

    def get(self, x: int, y: int) -> str | None:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return None

    def rect(self, x: int, y: int, w: int, h: int, col: str):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            row = self.buf[yy]
            for xx in range(x0, x1):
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
        """Scanline-fills a polygon onto the crisp logical pixel grid."""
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
                x_start = max(0, int(math.floor(xs[i])))
                x_end = min(self.w - 1, int(math.ceil(xs[i + 1])))
                row = self.buf[y]
                for x in range(x_start, x_end + 1):
                    row[x] = col

    def poly_outline(self, pts: list[tuple[float, float]], col: str):
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            self.line(round(x1), round(y1), round(x2), round(y2), col, 1)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: str, dither_edge: bool = False):
        x0 = max(0, int(cx - rx - 1))
        x1 = min(self.w - 1, int(cx + rx + 1))
        y0 = max(0, int(cy - ry - 1))
        y1 = min(self.h - 1, int(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d = ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2
                if d <= 1.0:
                    if dither_edge and d > 0.72 and ((x + y) & 1):
                        continue
                    self.buf[y][x] = col

    def to_rle_svg(self, ox: int, oy: int, px: int, indent: str = "    ") -> str:
        """Exports non-empty pixels using color-grouped horizontal RLE SVG <path> elements.
        Produces 100% identical razor-sharp pixels at ~6x smaller file size than individual <rect>s!"""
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
        out = []
        for col, cmds in by_color.items():
            out.append(f'{indent}<path fill="{col}" d="{"".join(cmds)}" />')
        return "\n".join(out)


def horizon_y(x: int) -> float:
    """Heroic slightly tilted maritime horizon (rising gently from left to right)."""
    return 94.0 - (x / GW) * 20.0


def paint_sky_and_clouds(c: PixelCanvas):
    """Paints a glorious radiant cerulean Pacific sky with dithered bands and organic sunlit clouds."""
    sky_bands = [
        "#1d4ed8",  # zenith heroic cobalt
        "#2563eb",  # deep Pacific blue
        "#3b82f6",  # bright azure
        "#60a5fa",  # sunlit cerulean
        "#93c5fd",  # soft sky mist
        "#bae6fd",  # pale horizon blue
        "#e0f2fe",  # bright maritime haze
    ]
    bayer2 = ((0, 2), (3, 1))

    for y in range(GH):
        for x in range(GW):
            hy = horizon_y(x)
            if y > hy + 2:
                continue
            t = (y / max(hy, 1.0)) * 0.86 + (x / GW) * 0.24
            t = max(0.0, min(0.999, t))
            scaled = t * (len(sky_bands) - 1)
            idx = int(scaled)
            frac = scaled - idx
            threshold = (bayer2[y & 1][x & 1] + 0.5) / 4.0
            if frac > threshold and idx + 1 < len(sky_bands):
                idx += 1
            c.px(x, y, sky_bands[idx])

    # Organic horizontal-swept Pacific marine clouds & bright horizon haze (ZERO text!)
    for y in range(0, 92):
        for x in range(GW):
            hy = horizon_y(x)
            if y >= hy - 1:
                continue
            h_dist = hy - y
            # Wide horizontal-drifting marine cirrus & cumulus shelves
            u = x * 0.020 + y * 0.022
            v = y * 0.145 - x * 0.010
            n1 = math.sin(u * 1.5 + math.cos(v * 1.1))
            n2 = math.cos(u * 3.1 + v * 1.6) * 0.48
            n3 = math.sin(x * 0.09 - y * 0.22) * 0.22
            density = n1 + n2 + n3

            # Bright sunlit cloud bank near the horizon & softly glowing behind stern
            horizon_boost = max(0.0, (34.0 - h_dist) / 34.0) * 1.25
            right_boost = max(0.0, (x - 170) / 118.0) * 0.42
            # Keep upper-left zenith clean deep radiant cobalt blue like the photo
            top_suppress = max(0.0, (38.0 - y) / 38.0) * 1.45
            val = density + horizon_boost + right_boost - top_suppress

            if val > 1.38:
                c.px(x, y, "#f8fafc")
            elif val > 1.02:
                c.px(x, y, "#e0f2fe")
            elif val > 0.74:
                if (x + y) & 1:
                    c.px(x, y, "#e0f2fe")
                else:
                    c.px(x, y, "#bae6fd")
            elif val > 0.54 and ((x + y) % 2 == 0):
                c.px(x, y, "#93c5fd")


def paint_ocean_back(c: PixelCanvas):
    """Paints sweeping distant Pacific ocean swells behind and beneath the Yamato."""
    for y in range(GH):
        for x in range(GW):
            hy = horizon_y(x)
            if y < hy:
                continue
            depth = (y - hy) / max(GH - hy, 1.0)
            # Sweeping horizon-parallel ocean ripples (no polka-dots!)
            sw = math.sin((y + x * 0.07) * 0.95 + 0.8 * math.sin(x * 0.04))
            if y < hy + 2.0:
                col = "#cbd5e1" if ((x + y) & 1) else "#94a3b8"
            elif depth < 0.24:
                col = "#94a3b8" if sw > 0.55 else "#5b7382"
            elif depth < 0.55:
                col = "#5a7c8c" if sw > 0.65 else ("#2f4f5f" if sw > -0.15 else "#1d3847")
            else:
                col = "#3d6373" if sw > 0.65 else ("#1a3545" if sw > -0.2 else "#0e2230")
            c.px(x, y, col)


def draw_gun_barrel(c: PixelCanvas, x0: int, y0: int, x1: int, y1: int):
    """Draws a crisp shaded 46cm battleship gun barrel with dark outline, sunlit top ridge,
    stepped heavy breech taper, canvas blast bag, and dark muzzle bore."""
    # Outline shadow below & above
    c.line(x0, y0 + 2, x1, y1 + 1, "#090d14", 1)
    c.line(x0, y0 - 2, x1, y1 - 2, "#090d14", 1)
    # Main dark gunmetal barrel
    c.line(x0, y0, x1, y1, "#334155", 1)
    c.line(x0, y0 + 1, x1, y1 + 1, "#1e293b", 1)
    # Sunlit upper barrel steel ridge
    c.line(x0, y0 - 1, x1, y1 - 1, "#94a3b8", 1)
    # Thicker armored breech section (first 46% from turret face)
    xm = int(x0 + (x1 - x0) * 0.46)
    ym = int(y0 + (y1 - y0) * 0.46)
    c.line(x0, y0 - 1, xm, ym - 1, "#cbd5e1", 1)
    c.line(x0, y0 + 1, xm, ym + 1, "#0f172a", 1)
    # Canvas blast-bag collar at turret root
    c.rect(x0 - 2, y0 - 2, 4, 4, "#475569")
    c.rect(x0 - 1, y0 - 1, 2, 2, "#a6b6c7")
    # Crisp muzzle rim & dark bore tip
    c.px(x1, y1, "#090d14")
    c.px(x1, y1 - 1, "#e2e8f0")


def paint_yamato_ship(c: PixelCanvas):
    """Paints the high-definition pixel-art IJN Battleship Yamato sailing dynamically bow-left,
    with golden Chrysanthemum bow crest, elevated 6-gun 46cm superfiring turrets, towering pagoda
    bridge mast with wide radar arrays, raked funnel, secondary batteries, and rigging."""

    K = "#090d14"     # crisp dark ink outline
    S0 = "#18202c"    # deepest hull shadow
    S1 = "#293545"    # dark hull steel
    S2 = "#404e60"    # mid hull battleship gray
    S3 = "#5b6b7e"    # standard Kure naval gray
    S4 = "#7d8fa3"    # lit armor plate gray
    S5 = "#a6b6c7"    # bright sunlit steel highlight
    S6 = "#d6e0ea"    # specular edge glint
    DK = "#9a8a74"    # weathered teak deck accent

    # =========================================================================
    # 1. AFT SUPERSTRUCTURE, RAKED FUNNEL & WAIST AA BATTERIES
    # =========================================================================
    # Solid armored midships citadel bulkhead sealing funnel base to aft superstructure
    c.rect(200, 48, 22, 18, S1)
    c.rect(202, 50, 14, 14, S2)
    funnel_poly = [(194, 52), (206, 26), (218, 28), (214, 54)]
    c.poly(funnel_poly, S2)
    c.poly([(194, 52), (206, 26), (211, 27), (202, 52)], S4)
    c.poly([(205, 29), (207, 25), (218, 27), (217, 31)], S0)
    c.poly_outline(funnel_poly, K)
    c.line(214, 32, 210, 50, S5, 1)

    # Aft bridge tower, searchlight decks & stern crane mast
    c.poly([(212, 64), (216, 44), (232, 46), (236, 62)], S2)
    c.poly([(214, 62), (217, 46), (224, 47), (222, 62)], S4)
    c.poly_outline([(212, 64), (216, 44), (232, 46), (236, 62)], K)
    c.line(238, 60, 232, 40, S1, 1)
    c.line(232, 40, 241, 58, S3, 1)
    c.line(230, 44, 238, 44, S4, 1)

    # Secondary 15.5cm wing turret & clustered 12.7cm twin AA mounts along waist
    for mx, my, mw, mh in [(216, 56, 14, 8), (228, 57, 11, 7), (239, 58, 10, 6), (250, 57, 13, 6)]:
        c.rect(mx, my, mw, mh, S3)
        c.rect(mx + 1, my, mw - 2, 2, S5)
        c.rect(mx, my + mh - 2, mw, 2, S1)
        c.rect(mx, my, mw, 1, K)
        c.rect(mx, my, 1, mh, K)
        c.rect(mx + mw - 1, my, 1, mh, K)
    c.line(216, 58, 206, 54, S1, 1)
    c.line(226, 58, 217, 54, S1, 1)
    c.line(222, 50, 234, 49, S1, 1)
    c.line(222, 48, 233, 47, S2, 1)

    # =========================================================================
    # 2. ICONIC TOWERING PAGODA MAST BRIDGE SUPERSTRUCTURE
    # =========================================================================
    bridge_base = [(168, 66), (171, 46), (205, 44), (208, 64)]
    c.poly(bridge_base, S2)
    c.poly([(169, 65), (172, 47), (188, 46), (186, 65)], S4)
    c.poly_outline(bridge_base, K)

    tiers = [
        (170, 40, 32, 7, 16),
        (166, 33, 36, 7, 18),
        (169, 27, 29, 6, 14),
        (164, 21, 37, 6, 19),   # Main Admiral's Compass Bridge Deck
        (171, 16, 23, 5, 11),   # Upper Fire-Control Tower
        (175, 11, 15, 5, 7),    # Rangefinder Summit Cap
    ]
    for tx, ty, tw, th, lw in tiers:
        c.rect(tx, ty, tw, th, S2)
        c.rect(tx, ty, lw, th, S4)
        c.rect(tx, ty, tw, 1, S6)
        c.rect(tx, ty + th - 1, tw, 1, S0)
        c.rect(tx - 1, ty, 1, th, K)
        c.rect(tx + tw, ty, 1, th, K)
        for wx in range(tx + 2, tx + tw - 2, 4):
            c.rect(wx, ty + 2, 2, 2, S0)

    # Wide Horizontal 15m Optical Rangefinder & Twin Type 21 Radar Wings
    c.rect(155, 17, 16, 3, S3)
    c.rect(155, 17, 16, 1, S5)
    c.rect(154, 14, 12, 6, S1)
    for rx in range(155, 165, 2):
        for ry in range(15, 19, 2):
            c.px(rx, ry, "#93c5fd")
    c.rect(154, 13, 12, 1, K)
    c.rect(154, 20, 12, 1, K)

    c.rect(194, 15, 15, 3, S2)
    c.rect(194, 15, 15, 1, S4)
    c.rect(198, 12, 11, 5, S1)
    for rx in range(199, 208, 2):
        for ry in range(13, 16, 2):
            c.px(rx, ry, "#93c5fd")
    c.rect(198, 11, 11, 1, K)
    c.rect(198, 17, 11, 1, K)

    for sx, sy, sw, sh in [(164, 41, 8, 5), (167, 48, 9, 5), (199, 36, 7, 5), (197, 45, 9, 5)]:
        c.rect(sx, sy, sw, sh, S3)
        c.rect(sx + 1, sy, sw - 2, 2, S5)
        c.rect(sx, sy + sh - 1, sw, 1, K)
        c.rect(sx, sy, sw, 1, K)

    # Summit director cupola & slender needle mast finial
    c.rect(178, 8, 9, 3, S4)
    c.rect(179, 8, 4, 1, S6)
    c.line(182, 8, 182, 2, S1, 1)
    c.line(179, 5, 185, 5, S3, 1)

    # =========================================================================
    # 3. SUPERFIRING TRIPLE 46CM MAIN BATTERY TURRETS #2 & #1 (ALL 6 GUNS UP!)
    # =========================================================================
    c.rect(149, 60, 24, 9, S2)
    c.rect(149, 60, 10, 9, S4)
    t2_body = [(146, 62), (150, 54), (168, 53), (176, 56), (176, 63), (146, 64)]
    c.poly(t2_body, S3)
    c.poly([(146, 62), (150, 54), (164, 53), (161, 63), (146, 64)], S5)
    c.poly([(164, 53), (176, 56), (176, 63), (161, 63)], S2)
    c.poly([(150, 54), (168, 53), (166, 55), (151, 56)], S6)
    c.poly_outline(t2_body, K)
    c.rect(164, 55, 5, 2, S1)
    # 3 MASSIVE 46cm Barrels Elevated Skyward from Turret #2!
    draw_gun_barrel(c, 164, 56, 140, 39)
    draw_gun_barrel(c, 158, 58, 132, 41)
    draw_gun_barrel(c, 152, 60, 124, 43)

    t1_body = [(118, 71), (123, 62), (144, 60), (154, 63), (154, 71), (118, 73)]
    c.poly(t1_body, S3)
    c.poly([(118, 71), (123, 62), (139, 61), (136, 72), (118, 73)], S5)
    c.poly([(139, 61), (154, 63), (154, 71), (136, 72)], S2)
    c.poly([(123, 62), (144, 60), (142, 63), (124, 64)], S6)
    c.poly_outline(t1_body, K)
    # 3 MASSIVE 46cm Barrels Elevated Skyward from Turret #1!
    draw_gun_barrel(c, 139, 64, 112, 46)
    draw_gun_barrel(c, 131, 66, 103, 48)
    draw_gun_barrel(c, 123, 68, 94, 50)

    # =========================================================================
    # 4. COLOSSAL YAMATO HULL (SEATED DEEP IN THE ROARING PACIFIC SWELLS)
    # =========================================================================
    deck_poly = [
        (32, 72), (50, 71), (86, 74), (138, 72), (206, 65), (266, 59),
        (266, 62), (206, 68), (138, 75), (86, 77), (46, 75), (32, 74),
    ]
    c.poly(deck_poly, S5)
    c.poly([(46, 72), (86, 74), (138, 72), (206, 66), (206, 67), (138, 73), (86, 75), (46, 73)], DK)

    # Extended deeper stern waterline so zero gap appears between keel and sea wake!
    hull_pts = [
        (32, 74), (50, 75), (86, 77), (138, 75), (206, 68), (266, 62),
        (262, 78), (218, 84), (162, 92), (104, 99), (64, 102), (52, 89), (38, 80),
    ]
    c.poly(hull_pts, S2)

    upper_belt = [
        (34, 74), (50, 75), (86, 77), (138, 75), (206, 68), (265, 62),
        (264, 68), (206, 73), (138, 80), (86, 82), (48, 79), (37, 77),
    ]
    c.poly(upper_belt, S3)
    sheer = [(32, 72), (50, 71), (86, 74), (138, 72), (206, 65), (266, 59)]
    for i in range(len(sheer) - 1):
        c.line(sheer[i][0], sheer[i][1], sheer[i + 1][0], sheer[i + 1][1], S6, 1)

    bow_shadow = [
        (38, 79), (56, 82), (88, 84), (138, 82), (206, 75), (263, 70),
        (262, 78), (218, 84), (162, 92), (104, 99), (64, 102), (52, 89),
    ]
    c.poly(bow_shadow, S1)

    # Heavy horizontal armor belt seams & vertical hull plate ribbing
    c.line(60, 86, 262, 68, S0, 1)
    c.line(62, 92, 261, 72, S3, 1)
    c.line(64, 93, 261, 73, S0, 1)
    for rx in range(62, 256, 7):
        top_y = int(77 - (rx - 60) * 0.075)
        bot_y = int(99 - (rx - 60) * 0.12)
        for ry in range(top_y + 2, bot_y - 1):
            if c.get(rx, ry) in (S1, S2, S3):
                c.px(rx, ry, S0 if ry > top_y + 7 else S2)
        if rx % 14 == 6 and rx < 246:
            c.px(rx + 2, top_y + 3, S0)

    c.poly_outline(hull_pts, K)

    # Heavy Dark Pixel Bow Anchor tucked in hawsepipe
    c.rect(72, 78, 6, 4, S0)
    c.rect(73, 79, 4, 2, S4)
    c.line(71, 80, 77, 82, K, 1)
    c.rect(31, 77, 7, 3, S0)
    c.rect(32, 78, 5, 1, S4)

    # GOLDEN IMPERIAL CHRYSANTHEMUM CREST (菊花紋章) gleaming proudly on the bow!
    crest_cx, crest_cy = 48, 75
    c.rect(crest_cx - 3, crest_cy - 3, 7, 7, "#1e1204")
    c.rect(crest_cx - 2, crest_cy - 2, 5, 5, "#ca8a04")
    c.rect(crest_cx - 2, crest_cy, 5, 1, "#facc15")
    c.rect(crest_cx, crest_cy - 2, 1, 5, "#facc15")
    c.px(crest_cx - 1, crest_cy - 1, "#fef08a")
    c.px(crest_cx + 1, crest_cy - 1, "#fef08a")
    c.px(crest_cx - 1, crest_cy + 1, "#fde047")
    c.px(crest_cx + 1, crest_cy + 1, "#fde047")
    c.px(crest_cx, crest_cy, "#ffffff")

    # Bow Jackstaff (Flagpole), Forecastle Deck Railings & Sweeping Antenna Rigging Cables
    c.line(48, 71, 44, 47, S0, 1)
    c.line(43, 55, 49, 55, S1, 1)
    c.line(48, 71, 52, 62, S2, 1)
    c.line(48, 71, 43, 63, S2, 1)
    for rx in range(62, 114, 5):
        c.px(rx, 71, S2)
        c.px(rx, 72, S3)
    c.line(62, 71, 114, 71, S3, 1)

    def draw_cable(x0: float, y0: float, x1: float, y1: float, sag: float, col: str):
        steps = int(abs(x1 - x0)) + 1
        for i in range(steps + 1):
            t = i / max(steps, 1)
            xx = round(x0 + (x1 - x0) * t)
            yy = round(y0 + (y1 - y0) * t + sag * 4.0 * t * (1.0 - t))
            if c.get(xx, yy) not in (S0, S1, S2, S3, S4, S5, S6, K):
                c.px(xx, yy, col)

    draw_cable(46, 55, 165, 23, 8.5, "#1e293b")
    draw_cable(46, 56, 167, 29, 11.0, "#334155")
    draw_cable(204, 16, 232, 41, 4.0, "#334155")


def paint_ocean_foreground_and_wake(c: PixelCanvas):
    """Paints the violent foaming whitewater bow wave, roaring hull wake, and sweeping diagonal
    Pacific ocean swells flowing dramatically parallel to the Yamato's speeding hull!"""
    # Explosive frothy whitewater bow wave cresting up against the prow cutwater
    foam_blobs = [
        (68, 97, 13, 8), (82, 97, 15, 6), (98, 96, 17, 5),
        (118, 94, 19, 4), (144, 91, 21, 4), (174, 87, 21, 4),
        (206, 83, 23, 4), (238, 79, 20, 3), (264, 76, 15, 3),
    ]
    for fx, fy, rx, ry in foam_blobs:
        c.ellipse(fx, fy + 2, rx + 2, ry + 1, "#5c8594", dither_edge=True)
        c.ellipse(fx, fy + 1, rx, ry, "#cbd5e1", dither_edge=True)
        c.ellipse(fx - 1, fy, rx * 0.78, ry * 0.72, "#f1f5f9", dither_edge=True)
        c.ellipse(fx - 2, fy - 1, rx * 0.50, ry * 0.48, "#ffffff", dither_edge=True)

    # Crashing upward bow spray splash right at the prow stem
    spray_pts = [
        (58, 91), (61, 87), (64, 84), (67, 86), (70, 83), (73, 87),
        (76, 85), (79, 89), (63, 90), (68, 89), (74, 90), (56, 94),
        (60, 84), (66, 82), (72, 84),
    ]
    for sx, sy in spray_pts:
        c.rect(sx, sy, 2, 2, "#f8fafc")
        c.px(sx + 1, sy - 1, "#ffffff")

    # Sweeping dramatic diagonal Pacific ocean wave bands & frothy curved surf streaks!
    for y in range(74, GH):
        for x in range(GW):
            wake_y = 103.5 - (x - 56) * 0.128
            if x < 56:
                wake_y = 104.5
            if y < wake_y:
                continue
            # Continuous diagonal rolling swells parallel to the ship's wake & tilted horizon
            swell_phase = (y + x * 0.135) * 0.68 + 1.45 * math.sin(x * 0.042 - y * 0.05)
            wave = math.sin(swell_phase)
            rip = math.sin(x * 0.16 + y * 0.55) * 0.28
            val = wave + rip

            if y < wake_y + 2.0:
                col = "#e2e8f0" if ((x + y) & 1) else "#94b8c4"
            elif val > 0.96:
                col = "#f1f5f9" if ((x + y) & 1) else "#cbd5e1"
            elif val > 0.68:
                col = "#8ab0bd" if ((x + y) & 1) else "#5a8291"
            elif val > 0.25:
                col = "#3b6575"
            elif val > -0.25:
                col = "#224454"
            elif val > -0.68:
                col = "#15303f"
            else:
                col = "#0c202d"
            c.px(x, y, col)


def build_animated_smoke() -> str:
    """Renders dramatic organic billowing dark naval fuel-oil smoke streaming up-right from the funnel
    using color-grouped RLE paths for crisp pixels & compact SVG."""
    pal = {
        "D": "#111317",  # thick black bunker-oil core
        "M": "#23272e",  # dark charcoal smoke
        "L": "#3f4652",  # mid billowing smoke
        "H": "#646d7a",  # sunlit outer smoke wisps
    }

    def smoke_layer(blobs):
        sc = PixelCanvas(GW, GH)
        for cx, cy, rx, ry, col_key in blobs:
            sc.ellipse(cx, cy, rx, ry, pal[col_key], dither_edge=True)
        return sc.to_rle_svg(CANVAS_OX, CANVAS_OY, PX, indent="      ")

    # Lower dense billowing plume rising straight off the funnel mouth (u=204..234, v=12..29)
    p1 = smoke_layer([
        (213, 24, 9, 6, "L"), (220, 20, 11, 7, "H"),
        (214, 24, 7, 5, "M"), (221, 20, 9, 6, "M"), (218, 22, 7, 5, "M"),
        (213, 25, 5, 4, "D"), (219, 21, 6, 4, "D"),
    ])
    # Upper sweeping massive cloud of naval smoke billowing organically toward top-right!
    p2 = smoke_layer([
        (231, 14, 14, 9, "H"), (242, 9, 15, 9, "H"), (252, 5, 13, 7, "H"),
        (230, 15, 12, 8, "L"), (241, 10, 13, 8, "L"), (251, 6, 10, 6, "L"),
        (229, 16, 10, 6, "M"), (239, 11, 10, 6, "M"), (248, 7, 8, 5, "M"),
        (228, 17, 7, 4, "D"), (236, 12, 7, 4, "D"),
    ])

    return f'''    <!-- Animated Billowing Naval Funnel Smoke Plumes -->
    <g class="smokeA" opacity="0.93">
{p1}
    </g>
    <g class="smokeB" opacity="0.88">
{p2}
    </g>'''


def build_animated_spray() -> str:
    """Adds animated sparkling bow-spray droplets & ocean crest glints."""
    ox, oy, px = CANVAS_OX, CANVAS_OY, PX
    drops_a = [(55, 88), (60, 81), (66, 79), (74, 82), (83, 88), (112, 92), (168, 86), (222, 78)]
    drops_b = [(58, 84), (63, 78), (71, 80), (78, 85), (92, 91), (138, 89), (194, 82), (246, 74)]
    glints = [(42, 103), (96, 106), (146, 101), (188, 97), (232, 92), (266, 86), (212, 105), (124, 107)]

    out = ['    <!-- Animated Bow Spray Droplets & Sunlit Wave Glints -->']
    out.append('    <g class="sprayA">')
    for dx, dy in drops_a:
        out.append(f'      <rect x="{ox + dx * px}" y="{oy + dy * px}" width="{px}" height="{px}" fill="#ffffff" />')
    out.append('    </g>')
    out.append('    <g class="sprayB">')
    for dx, dy in drops_b:
        out.append(f'      <rect x="{ox + dx * px}" y="{oy + dy * px}" width="{px}" height="{px}" fill="#e0f2fe" />')
    out.append('    </g>')
    out.append('    <g class="waveGlint">')
    for gx, gy in glints:
        out.append(f'      <rect x="{ox + gx * px}" y="{oy + gy * px}" width="{px * 3}" height="{px}" fill="#e0f2fe" fill-opacity="0.75" />')
    out.append('    </g>')
    return "\n".join(out)


def build_naval_border() -> str:
    """Renders an armored Imperial Battleship Steel & Polished Naval Brass outer frame."""
    lines = ['    <!-- Armored Battleship Steel & Naval Brass Outer Frame -->']
    lines.extend([
        # Outer dark battleship steel plate
        '    <rect x="1" y="1" width="878" height="7" fill="#1e293b" />',
        '    <rect x="1" y="376" width="878" height="7" fill="#1e293b" />',
        '    <rect x="1" y="1" width="7" height="382" fill="#1e293b" />',
        '    <rect x="872" y="1" width="7" height="382" fill="#1e293b" />',

        # Polished Naval Brass inlay rails
        '    <rect x="12" y="3" width="856" height="2" fill="#ca8a04" />',
        '    <rect x="12" y="379" width="856" height="2" fill="#ca8a04" />',
        '    <rect x="3" y="12" width="2" height="360" fill="#ca8a04" />',
        '    <rect x="875" y="12" width="2" height="360" fill="#ca8a04" />',

        # Crisp steel inner bevel
        '    <rect x="7" y="7" width="866" height="1" fill="#475569" />',
        '    <rect x="7" y="376" width="866" height="1" fill="#475569" />',
        '    <rect x="7" y="7" width="1" height="370" fill="#475569" />',
        '    <rect x="872" y="7" width="1" height="370" fill="#475569" />',
    ])

    # Riveted Naval Armor Plates along top & bottom rails
    for rx in range(52, 840, 64):
        lines.append(f'    <rect x="{rx}" y="2" width="4" height="4" fill="#facc15" />')
        lines.append(f'    <rect x="{rx + 1}" y="2" width="2" height="2" fill="#fef08a" />')
        lines.append(f'    <rect x="{rx}" y="378" width="4" height="4" fill="#facc15" />')
        lines.append(f'    <rect x="{rx + 1}" y="378" width="2" height="2" fill="#fef08a" />')

    # Corner Naval Brass Armor Studs
    for cx, cy in [(1, 1), (869, 1), (1, 373), (869, 373)]:
        lines.append(f'    <rect x="{cx}" y="{cy}" width="10" height="10" fill="#0f172a" />')
        lines.append(f'    <rect x="{cx + 1}" y="{cy + 1}" width="8" height="8" fill="#ca8a04" />')
        lines.append(f'    <rect x="{cx + 2}" y="{cy + 2}" width="6" height="6" fill="#facc15" />')
        lines.append(f'    <rect x="{cx + 4}" y="{cy + 4}" width="2" height="2" fill="#fefce8" />')

    return "\n".join(lines)


def render_yamato_svg(holiday: str | None = None) -> str:
    _, _theme = get_theme(holiday)

    # Layer 1: Radiant Sky + Clouds + Distant Ocean
    bg_canvas = PixelCanvas(GW, GH)
    paint_sky_and_clouds(bg_canvas)
    paint_ocean_back(bg_canvas)
    bg_svg = bg_canvas.to_rle_svg(CANVAS_OX, CANVAS_OY, PX, indent="    ")

    # Layer 2: Heroic Battleship Yamato (separate group so she heaves gently on the ocean swells!)
    ship_canvas = PixelCanvas(GW, GH)
    paint_yamato_ship(ship_canvas)
    ship_svg = ship_canvas.to_rle_svg(CANVAS_OX, CANVAS_OY, PX, indent="      ")

    # Layer 3: Violent Bow Wave, Surging Wake & Foreground Pacific Swells
    fg_canvas = PixelCanvas(GW, GH)
    paint_ocean_foreground_and_wake(fg_canvas)
    fg_svg = fg_canvas.to_rle_svg(CANVAS_OX, CANVAS_OY, PX, indent="    ")

    smoke_svg = build_animated_smoke()
    spray_svg = build_animated_spray()
    border_svg = build_naval_border()

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 384" width="880" height="384" role="img" aria-label="High-Definition Pixel Art of Battleship Yamato Sailing Gloriously with Turrets Raised">
  <defs>
    <clipPath id="seaClip">
      <rect x="8" y="40" width="864" height="336" />
    </clipPath>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes shipHeave {{
        0%, 100% {{ transform: translate(0px, 0px); }}
        50% {{ transform: translate(-2px, 3px); }}
      }}
      @keyframes smokeRollA {{
        0%, 100% {{ transform: translate(0px, 0px); opacity: 0.92; }}
        50% {{ transform: translate(6px, -4px); opacity: 0.80; }}
      }}
      @keyframes smokeRollB {{
        0%, 100% {{ transform: translate(0px, 0px); opacity: 0.86; }}
        50% {{ transform: translate(12px, -6px); opacity: 0.72; }}
      }}
      @keyframes sprayPopA {{
        0%, 100% {{ transform: translate(0px, 0px); opacity: 0.95; }}
        50% {{ transform: translate(-3px, -5px); opacity: 0.35; }}
      }}
      @keyframes sprayPopB {{
        0%, 100% {{ transform: translate(0px, -4px); opacity: 0.4; }}
        50% {{ transform: translate(2px, 0px); opacity: 1; }}
      }}
      @keyframes glintShimmer {{
        0%, 100% {{ opacity: 0.85; transform: translateX(0px); }}
        50% {{ opacity: 0.25; transform: translateX(6px); }}
      }}
      @keyframes bridgeLed {{
        0%, 49% {{ fill: #facc15; }}
        50%, 100% {{ fill: #38bdf8; }}
      }}

      .yamatoHull {{ animation: shipHeave 4.2s ease-in-out infinite; }}
      .smokeA {{ animation: smokeRollA 2.8s ease-in-out infinite; }}
      .smokeB {{ animation: smokeRollB 3.6s ease-in-out -0.8s infinite; }}
      .sprayA {{ animation: sprayPopA 1.4s steps(2, end) infinite; }}
      .sprayB {{ animation: sprayPopB 1.7s steps(2, end) -0.5s infinite; }}
      .waveGlint {{ animation: glintShimmer 2.6s steps(2, end) infinite; }}
      .navLed {{ animation: bridgeLed 2.0s steps(1, end) infinite; }}
    </style>
  </defs>

  <!-- Light-mode friendly crisp dark outer contrast rim -->
  <rect x="0" y="0" width="880" height="384" fill="#0d1117" />

  <!-- Clipped High-Definition Pixel Art Pacific Ocean & Battleship Scene -->
  <g clip-path="url(#seaClip)" shape-rendering="crispEdges">
    <!-- Radiant Sunlit Pacific Sky, Sweeping Clouds & Distant Ocean -->
{bg_svg}

    <!-- Animated Funnel Smoke Plumes (behind pagoda mast) -->
{smoke_svg}

    <!-- Heroic IJN Battleship Yamato (gently heaving through the swells) -->
    <g class="yamatoHull">
{ship_svg}
    </g>

    <!-- Violent Bow Wave, Roaring Waterline Wake & Foreground Ocean Swells -->
{fg_svg}

    <!-- Animated Bow Spray Droplets & Shimmering Ocean Glints -->
{spray_svg}
  </g>

  <g shape-rendering="crispEdges">
    <!-- Naval Bridge Title Bar -->
    <rect x="8" y="8" width="864" height="30" fill="#0e1726" />
    <rect x="8" y="38" width="864" height="2" fill="#ca8a04" />
    <rect x="20" y="17" width="12" height="12" fill="#dc2626" />
    <rect x="40" y="17" width="12" height="12" fill="#facc15" />
    <rect x="60" y="17" width="12" height="12" fill="#38bdf8" />
    <rect x="668" y="19" width="8" height="8" class="navLed" />

    <!-- Armored Naval Steel & Brass Outer Frame -->
{border_svg}
  </g>

  <!-- Title Bar Text (Zero text anywhere on the ship's sky/ocean background!) -->
  <text x="86" y="28" class="mono" font-size="12.5" font-weight="700" fill="#cbd5e1">pinakro@adnu:~/pacific — ./yamato.sh --full-ahead</text>
  <text x="858" y="28" text-anchor="end" class="mono" font-size="11.5" font-weight="800" fill="#facc15">[46CM SALVO · FULL AHEAD]</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render High-Definition Pixel Art Yamato SVG.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(YAMATO_SVG_PATH), exist_ok=True)
    with open(YAMATO_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_yamato_svg(args.holiday))
    hol, _ = get_theme(args.holiday)
    print(f"Rendered HD Pixel Art Yamato yamato.svg (holiday={hol}).")


if __name__ == "__main__":
    main()
