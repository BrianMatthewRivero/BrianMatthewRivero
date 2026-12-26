#!/usr/bin/env python3
"""
Procedurally paints a 100% original, ultra-detailed 32-bit RPG pixel-art Medieval Castle
Courtyard Entrance (288x156 -> scripts/citadel_pixel_art.png):
  - 1-point perspective stone courtyard with vaulted dark foreground cloister arches
  - Twin cylindrical crenellated stone turrets with corbelled battlements, weathered ashlar
    masonry, knightly pennants, and physically modeled 3D lighting
  - Central stepped Gothic keep gable with carved pinnacles, distant fairytale kingdom
    spires, sunlit billowing cumulus clouds, glowing lancet window, gilded sapphire-blue
    royal banner, recessed triple-archivolt oak double doors, blind stone arches, and
    lush emerald topiary planters with golden blossoms
  - Rich cascading emerald-and-moss creeping castle vines draped across the foreground
    arches, cylindrical turrets, battlements, side cloister ledges, blind arches, and
    moss-lined courtyard flagstones
  - Detailed side cloister arched doors (warm-grated oak door, iron-strapped guard door,
    riveted steel-blue gate), wrought-iron lantern brackets, carved medieval oak bench,
    and coopered oak barrels
  - Physically modeled warm golden-amber illumination from 4 medieval wall sconces pooling
    realistically across cool slate-blue masonry and lush green vines
"""
import math
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_PNG = os.path.join(ROOT, "scripts", "citadel_pixel_art.png")

W, H = 288, 156


def clamp(v: float, lo: float = 0.0, hi: float = 255.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_rgb(c1: tuple[float, float, float], c2: tuple[float, float, float], t: float) -> tuple[float, float, float]:
    t = max(0.0, min(1.0, t))
    return (c1[0] + (c2[0] - c1[0]) * t, c1[1] + (c2[1] - c1[1]) * t, c1[2] + (c2[2] - c1[2]) * t)


def hash2(x: int, y: int) -> float:
    n = (x * 374761393 + y * 668265263) ^ ((x * y) * 1274126177)
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


class Painter:
    """Floating-point RGB pixel buffer with masonry shading, lush vines & multi-source lantern lighting."""

    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.rgb = [[(16.0, 22.0, 38.0) for _ in range(w)] for _ in range(h)]
        self.lit_mask = [[0.0 for _ in range(w)] for _ in range(h)]

    def set_px(self, x: int, y: int, col: tuple[float, float, float], lit: float = 1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.rgb[y][x] = col
            self.lit_mask[y][x] = lit

    def rect(self, x: int, y: int, rw: int, rh: int, col: tuple[float, float, float], lit: float = 1.0):
        for yy in range(max(0, y), min(self.h, y + rh)):
            for xx in range(max(0, x), min(self.w, x + rw)):
                self.rgb[yy][xx] = col
                self.lit_mask[yy][xx] = lit

    def poly(self, pts: list[tuple[float, float]], col: tuple[float, float, float], lit: float = 1.0):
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
                    xs.append(x1 + (yc - y1) / (y2 - y1) * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(max(0, int(math.floor(xs[i]))), min(self.w - 1, int(math.ceil(xs[i + 1]))) + 1):
                    self.rgb[y][x] = col
                    self.lit_mask[y][x] = lit

    def stone_block_color(
        self,
        x: int,
        y: int,
        base_shade: float,
        bw: int = 8,
        bh: int = 5,
        vertical_seam_bias: int = 0,
    ) -> tuple[float, float, float]:
        """Richly weathered medieval blue-grey ashlar stone RGB at (x, y)."""
        row = y // bh
        x_off = (bw // 2) if (row % 2 == 1) else 0
        bx = (x + x_off + vertical_seam_bias) // bw
        lx = (x + x_off + vertical_seam_bias) % bw
        ly = y % bh

        block_var = (hash2(bx + 17, row + 31) - 0.5) * 0.21
        micro = (hash2(x * 3, y * 5) - 0.5) * 0.06
        shade = base_shade + block_var + micro

        if ly == 0:
            shade += 0.11
        elif ly == bh - 1:
            shade -= 0.19
        if lx == 0:
            shade += 0.05
        elif lx == bw - 1:
            shade -= 0.17

        # Weathered surface pits & subtle cracks
        if hash2(x + 99, y + 73) > 0.964:
            shade -= 0.18

        shade = max(0.04, min(1.06, shade))
        if shade < 0.34:
            t = shade / 0.34
            return lerp_rgb((13, 18, 34), (42, 56, 86), t)
        elif shade < 0.72:
            t = (shade - 0.34) / 0.38
            return lerp_rgb((42, 56, 86), (98, 128, 166), t)
        else:
            t = (shade - 0.72) / 0.34
            return lerp_rgb((98, 128, 166), (176, 208, 238), t)

    def draw_stone_wall(
        self,
        x0: int,
        y0: int,
        rw: int,
        rh: int,
        shade_fn,
        bw: int = 8,
        bh: int = 5,
        lit: float = 1.0,
    ):
        for y in range(max(0, y0), min(self.h, y0 + rh)):
            for x in range(max(0, x0), min(self.w, x0 + rw)):
                sh = shade_fn(x, y)
                self.set_px(x, y, self.stone_block_color(x, y, sh, bw=bw, bh=bh), lit=lit)


def draw_leaf_cluster(p: Painter, cx: int, cy: int, rad: float, bright: float = 1.0, blossom: bool = False):
    """Paints an organic shaded emerald/moss pixel foliage cluster with dark outline shadow."""
    r_int = int(math.ceil(rad)) + 1
    for dy in range(-r_int, r_int + 1):
        for dx in range(-r_int, r_int + 1):
            d = math.hypot(dx * 0.95, dy * 1.05)
            n = hash2(cx + dx * 3, cy + dy * 5)
            if d <= rad + (n - 0.45) * 0.9:
                x, y = cx + dx, cy + dy
                # Cast subtle dark shadow on bottom-right edge
                if dy > rad * 0.35 or (d > rad * 0.78 and dx > 0):
                    col = (18, 46, 32)
                elif dy < -rad * 0.15 and n > 0.35:
                    col = (94, 174, 82) if bright >= 1.0 else (64, 132, 68)
                elif n > 0.45:
                    col = (52, 126, 62) if bright >= 0.9 else (36, 94, 52)
                else:
                    col = (30, 78, 46)
                p.set_px(x, y, col, lit=0.82)
                # Tiny warm golden/white castle ivy blossom accent
                if blossom and abs(dx) <= 1 and abs(dy) <= 1 and n > 0.86:
                    p.set_px(x, y, (242, 224, 134), lit=0.45)


def draw_hanging_vine(
    p: Painter,
    x0: int,
    y0: int,
    length: int,
    sway: float = 1.5,
    phase: float = 0.0,
    bright: float = 1.0,
    blossoms: bool = False,
):
    """Drapes a cascading pixel-art medieval ivy vine with organic alternating leaves."""
    for step in range(length):
        t = step / max(1.0, length - 1)
        vx = int(round(x0 + math.sin(step * 0.32 + phase) * sway))
        vy = y0 + step
        # Dark woody/mossy vine stem + subtle drop shadow
        p.set_px(vx + 1, vy + 1, (14, 28, 24), lit=0.75)
        p.set_px(vx, vy, (28, 72, 42) if bright >= 0.85 else (20, 52, 34), lit=0.82)
        # Alternating lush leaf tufts (fuller near top, delicate taper toward tip)
        if step % 3 == 0:
            side = -1 if ((step // 3) % 2 == 0) else 1
            lx = vx + side * (1 if t < 0.75 else 0)
            leaf_r = 2.0 if t < 0.35 else (1.4 if t < 0.78 else 0.9)
            draw_leaf_cluster(p, lx, vy, leaf_r, bright=bright, blossom=(blossoms and step % 9 == 0))


def draw_creeping_ledge_moss(p: Painter, x0: int, x1: int, y: int, density: float = 0.75, bright: float = 1.0):
    """Paints lush creeping moss & hanging ivy tufts clinging along a horizontal stone ledge."""
    for x in range(x0, x1 + 1, 2):
        h = hash2(x * 7, y * 13)
        if h > (1.0 - density):
            drop = 1 + int(h * 4)
            for dy in range(drop):
                col = (84, 162, 76) if (dy == 0 and bright >= 0.95) else ((44, 112, 56) if dy < drop - 1 else (22, 58, 36))
                p.set_px(x, y + dy, col, lit=0.82)
                if dy == 0 and h > 0.55:
                    p.set_px(x + 1, y, (56, 134, 66) if bright >= 0.95 else (34, 86, 48), lit=0.82)


def draw_pointed_arch(
    p: Painter,
    cx: int,
    top_y: int,
    bot_y: int,
    half_w: int,
    spring_y: int,
    fill_fn,
    rim_width: int = 4,
    lit: float = 1.0,
    keystone_gold: bool = False,
):
    """Draws a carved Gothic pointed stone arch with alternating voussoirs & recessed shadow."""
    for y in range(top_y - rim_width, bot_y + 1):
        if y < spring_y:
            if y < top_y:
                inner_hw = -1
            else:
                t = (y - top_y) / max(1.0, (spring_y - top_y))
                inner_hw = int(round(half_w * (t ** 0.60)))
            rt = max(0.0, (y - (top_y - rim_width)) / max(1.0, (spring_y - (top_y - rim_width))))
            outer_hw = int(round((half_w + rim_width) * (rt ** 0.60)))
        else:
            inner_hw = half_w
            outer_hw = half_w + rim_width

        for x in range(cx - outer_hw, cx + outer_hw + 1):
            if inner_hw >= 0 and (cx - inner_hw) <= x <= (cx + inner_hw):
                continue
            dist = abs(x - cx) - max(0, inner_hw)
            if dist <= 1:
                sh = 0.20
            elif dist == 2:
                sh = 0.72 if x < cx else 0.58
            elif dist == rim_width:
                sh = 0.14
            else:
                sh = 0.50
            # Alternating carved stone voussoir wedges around the arch curve
            if y < spring_y and dist > 1:
                angle_band = int(math.atan2(spring_y - y, x - cx) * 7.5)
                sh += 0.08 if (angle_band % 2 == 0) else -0.09
            elif ((y % 5) == 0) and dist > 1:
                sh -= 0.15
            p.set_px(x, y, p.stone_block_color(x, y, sh, bw=4, bh=4), lit=lit)

        if inner_hw >= 0:
            for x in range(cx - inner_hw, cx + inner_hw + 1):
                col = fill_fn(x, y, cx, inner_hw)
                if col is not None:
                    p.set_px(x, y, col, lit=lit)

    # Carved golden Gothic keystone badge at arch apex
    if keystone_gold:
        p.rect(cx - 2, top_y - rim_width, 5, rim_width, (48, 62, 92), lit=lit)
        p.rect(cx - 1, top_y - rim_width + 1, 3, max(1, rim_width - 2), (218, 174, 72), lit=0.6)
        p.set_px(cx, top_y - rim_width + 1, (252, 236, 152), lit=0.5)


def draw_glowing_window(p: Painter, cx: int, top_y: int, bot_y: int, half_w: int):
    """Warm candlelit mullioned Gothic arched window with carved stone sill."""
    spring_y = top_y + max(3, (bot_y - top_y) // 2)

    def win_fill(x, y, cx0, hw):
        if abs(x - cx0) == 0 and (y > top_y + 1):
            return (34, 24, 26)
        if y == spring_y + 1 or (bot_y - top_y >= 12 and y == spring_y + 5):
            return (34, 24, 26)
        nx = abs(x - cx0) / max(1.0, half_w)
        ny = (y - top_y) / max(1.0, bot_y - top_y)
        warm = max(0.0, 1.0 - 0.52 * nx - 0.34 * abs(ny - 0.56))
        return lerp_rgb((152, 92, 54), (255, 228, 158), warm)

    draw_pointed_arch(p, cx, top_y, bot_y, half_w, spring_y, win_fill, rim_width=3, lit=0.25)
    # Carved stone windowsill
    p.rect(cx - half_w - 3, bot_y + 1, (half_w + 3) * 2 + 1, 1, (148, 178, 210), lit=0.95)
    p.rect(cx - half_w - 3, bot_y + 2, (half_w + 3) * 2 + 1, 1, (26, 34, 54), lit=0.95)


def draw_wall_lantern(p: Painter, cx: int, cy: int, bracket_dir: int = 0):
    """Forged-iron medieval hanging wall lantern with scroll bracket & glass panes."""
    # Decorative wrought-iron wall mounting plate & scroll bracket
    if bracket_dir != 0:
        bx = cx + bracket_dir * 4
        p.rect(bx, cy - 8, 2, 11, (24, 20, 30), lit=0.2)
        p.rect(min(cx, bx), cy - 7, 5, 2, (28, 24, 34), lit=0.2)
        p.set_px(cx + bracket_dir * 2, cy - 5, (38, 34, 46), lit=0.2)
        p.set_px(cx + bracket_dir * 3, cy - 4, (24, 20, 30), lit=0.2)
    else:
        p.rect(cx - 1, cy - 8, 3, 3, (22, 18, 28), lit=0.2)
        p.rect(cx - 2, cy - 6, 5, 1, (38, 34, 46), lit=0.2)

    # Ornate lantern hood & roof cap
    p.rect(cx - 2, cy - 5, 5, 1, (22, 18, 28), lit=0.1)
    p.rect(cx - 4, cy - 4, 9, 1, (32, 26, 36), lit=0.1)
    p.set_px(cx, cy - 6, (164, 134, 88), lit=0.1)  # tiny brass ring glint
    # Glowing lantern glass cage
    for dy in range(-3, 4):
        hw = 3 if dy < 2 else 2
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw or (dy == 0 and abs(dx) == hw - 1 and False):
                p.set_px(cx + dx, cy + dy, (38, 26, 22), lit=0.1)
            else:
                d = math.hypot(dx * 0.78, (dy - 0.1) * 0.68)
                c = lerp_rgb((255, 254, 226), (248, 162, 54), min(1.0, d / 3.2))
                p.set_px(cx + dx, cy + dy, c, lit=0.0)
    # Bottom wrought-iron cradle & pointed finial
    p.rect(cx - 2, cy + 4, 5, 1, (24, 18, 26), lit=0.1)
    p.rect(cx - 1, cy + 5, 3, 2, (18, 14, 22), lit=0.1)
    p.set_px(cx, cy + 7, (14, 12, 20), lit=0.1)


def build_citadel_courtyard() -> Image.Image:
    p = Painter(W, H)

    # =========================================================================
    # 1. BRIGHT SUNLIT FANTASY SKY, CUMULUS CLOUDS, DISTANT SPIRES & BIRDS
    # =========================================================================
    for y in range(0, 62):
        t = y / 61.0
        col = lerp_rgb((18, 98, 194), (112, 198, 248), t)
        for x in range(W):
            p.set_px(x, y, col, lit=0.0)

    # Layered sunlit billowing RPG pixel clouds!
    cloud_puffs = [
        (106, 17, 17, 11), (125, 10, 22, 14), (146, 7, 25, 15), (168, 13, 20, 13),
        (184, 21, 17, 11), (118, 26, 22, 11), (156, 24, 24, 12),
        (66, 15, 13, 9), (222, 13, 15, 10),
    ]
    for cx, cy, rx, ry in cloud_puffs:
        for y in range(max(0, cy - ry), min(58, cy + ry + 1)):
            for x in range(max(0, cx - rx), min(W, cx + rx + 1)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    p.set_px(x, y, (112, 182, 232), lit=0.0)
    for cx, cy, rx, ry in cloud_puffs:
        for y in range(max(0, cy - ry), min(56, cy + ry)):
            for x in range(max(0, cx - rx), min(W, cx + rx)):
                d = ((x - cx) / max(1, rx - 2)) ** 2 + ((y - (cy - 2)) / max(1, ry - 2)) ** 2
                if d <= 1.0:
                    c = (248, 252, 255) if y < cy - 3 else (200, 234, 252)
                    p.set_px(x, y, c, lit=0.0)

    # Distant fairytale castle spires & misty ridge peeking in BOTH sky gaps!
    p.poly([(102, 42), (109, 10), (116, 42)], (58, 132, 202), lit=0.0)
    p.poly([(109, 10), (112, 42), (116, 42)], (38, 94, 162), lit=0.0)
    p.poly([(115, 42), (120, 20), (125, 42)], (72, 146, 210), lit=0.0)
    p.poly([(171, 42), (177, 16), (183, 42)], (66, 140, 208), lit=0.0)
    p.poly([(177, 16), (180, 42), (183, 42)], (44, 102, 170), lit=0.0)
    # Tiny distant soaring sky birds
    for bx, by in [(120, 8), (165, 6), (172, 10)]:
        p.set_px(bx - 1, by, (38, 72, 128), lit=0.0)
        p.set_px(bx, by + 1, (38, 72, 128), lit=0.0)
        p.set_px(bx + 1, by, (38, 72, 128), lit=0.0)

    # =========================================================================
    # 2. CENTRAL KEEP FACADE, STEPPED GOTHIC GABLE, PINNACLES & ROYAL BANNER
    # =========================================================================
    p.draw_stone_wall(
        96, 28, 96, 96,
        lambda x, y: 0.50 - 0.14 * ((y - 28) / 96.0) + (0.06 if 126 <= x <= 162 else -0.05),
        bw=8, bh=5,
    )
    # Upper battlement cornice & merlons across central keep wall
    p.rect(96, 27, 96, 2, (148, 182, 216))
    p.rect(96, 29, 96, 2, (38, 52, 82))
    for mx in range(100, 188, 10):
        if 124 <= mx <= 164:
            continue
        p.rect(mx, 23, 6, 4, (84, 114, 152))
        p.rect(mx, 23, 6, 1, (162, 194, 226))
        p.rect(mx + 2, 24, 2, 2, (28, 38, 62))  # tiny arrow embrasure slit

    # Central Raised Stepped Gothic Gable Pavilion (x=126..162, rising up to y=4!)
    gable_steps = [
        (126, 162, 16, 70),
        (131, 157, 10, 22),
        (137, 151, 5, 14),
    ]
    for gx0, gx1, gy0, gy1 in gable_steps:
        p.draw_stone_wall(
            gx0, gy0, gx1 - gx0, gy1 - gy0,
            lambda x, y: 0.56 - 0.08 * abs(x - 144) / 22.0,
            bw=6, bh=4,
        )
        p.rect(gx0, gy0, gx1 - gx0, 1, (182, 214, 244))
        p.rect(gx0, gy0, 1, gy1 - gy0, (128, 158, 194))
        p.rect(gx1 - 1, gy0, 1, gy1 - gy0, (30, 40, 66))

    # Carved Gothic Stone Pinnacles & Golden Finial Cross crowning the central gable!
    p.rect(143, 1, 2, 4, (198, 222, 246))
    p.rect(142, 2, 4, 1, (238, 198, 94))  # golden gable finial cross
    for px_pin in (127, 160):
        p.rect(px_pin, 12, 2, 4, (144, 176, 210))
        p.set_px(px_pin, 11, (206, 228, 248))

    # Ornate Horizontal Entablature Lintel with Carved Corbel Brackets (y=62..74)
    p.rect(96, 64, 96, 2, (166, 198, 230))
    p.rect(96, 66, 96, 4, (74, 98, 134))
    p.rect(96, 70, 96, 2, (24, 32, 52))
    p.rect(122, 62, 44, 2, (190, 218, 246))
    p.rect(122, 64, 44, 6, (96, 124, 160))
    p.rect(122, 70, 44, 2, (20, 26, 44))
    # Carved stone corbel teeth under the entablature ledge
    for cx_corb in range(100, 190, 6):
        p.rect(cx_corb, 71, 3, 2, (56, 74, 106))
        p.set_px(cx_corb, 71, (124, 152, 188))

    # Glowing Upper Gothic Arched Window in Central Gable (cx=144, y=14..28)
    draw_glowing_window(p, 144, 14, 28, 5)

    # Royal Sapphire-Blue & Gold Embroidered Hanging Banner (x=137..151, y=31..60)
    for y in range(31, 61):
        for x in range(137, 152):
            if y >= 57 and abs(x - 144) > (60 - y) * 2 + 2:
                continue
            if x in (137, 151):
                col = (16, 28, 64)
            elif x in (138, 150):
                col = (218, 176, 76) if (y % 4 == 0) else (98, 148, 222)  # gold-beaded silver trim
            else:
                fold = math.sin((x - 137) * 0.95) * 14
                depth = (y - 31) / 30.0
                col = (clamp(22 + fold), clamp(56 + fold - 10 * depth), clamp(138 + fold - 18 * depth))
            p.set_px(x, y, col, lit=0.65)
    # Golden filigree crown & diamond crest stitched on the sapphire banner
    for dy, hw in [(-7, 2), (-6, 3), (-5, 2), (-3, 1), (-2, 2), (-1, 3), (0, 4), (1, 3), (2, 2), (3, 1), (5, 2), (6, 1)]:
        cy = 45 + dy
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw:
                p.set_px(144 + dx, cy, (214, 236, 255), lit=0.55)
            else:
                p.set_px(144 + dx, cy, (248, 210, 96), lit=0.55)
    # Gold fringe tassels at bottom tip of banner + brass hanging crossbar
    p.rect(136, 30, 16, 1, (226, 186, 88))
    p.set_px(136, 30, (254, 240, 164))
    p.set_px(151, 30, (254, 240, 164))
    p.rect(143, 60, 3, 2, (238, 198, 86))

    # Twin Flanking Narrow Gothic Lancet Windows / Stained-Blue Niches (cx=117 & cx=171)
    for nx in (117, 171):
        draw_pointed_arch(
            p, nx, 48, 66, 3, 54,
            lambda x, y, cx0, hw: (
                (148, 198, 248) if (x == cx0 and y in (55, 59))
                else ((48, 94, 172) if abs(x - cx0) <= 1 and 52 <= y <= 63 else (26, 36, 62))
            ),
            rim_width=2,
        )

    # =========================================================================
    # 3. GROUND FLOOR GRAND ENTRANCE PORTAL, OAK DOUBLE DOORS & BLIND ARCHES
    # =========================================================================
    # Twin Flanking Recessed Blind Stone Arches (cx=115 & cx=173, y=80..122)
    for ax in (115, 173):
        draw_pointed_arch(
            p, ax, 80, 122, 9, 94,
            lambda x, y, cx0, hw: p.stone_block_color(
                x, y,
                0.32 - 0.10 * abs(x - cx0) / 10.0 - (0.14 if y < 90 else 0.0),
                bw=6, bh=4,
            ),
            rim_width=3,
        )

    # Twin Fluted Stone Entrance Columns Flanking Main Double Doors (x=128..133 & x=155..160)
    for col_x in (128, 155):
        p.draw_stone_wall(col_x, 73, 6, 48, lambda x, y, cx0=col_x: 0.44 + 0.18 * (1.0 - abs(x - (cx0 + 2.5)) / 3.5), bw=6, bh=5)
        p.rect(col_x - 1, 72, 8, 2, (136, 162, 196))
        p.rect(col_x - 1, 74, 8, 1, (34, 46, 72))
        p.rect(col_x - 1, 119, 8, 2, (98, 118, 152))

    # Monumental Pointed Gothic Oak Double Doors with Iron Hinges, Studs & Golden Keystone
    def door_fill(x, y, cx0, hw):
        edge_sh = 0.52 if (abs(x - cx0) >= hw - 1 or y < 86) else (0.74 if y < 92 else 1.0)
        if x == cx0:
            return (18, 10, 10)
        # Subtle warm interior torchlight seeping under the threshold
        if y == 121:
            return (168, 118, 56) if abs(x - cx0) <= 6 else (48, 34, 28)
        plank = -11 if ((x - cx0) % 3 == 0) else 0
        # Forged iron strapwork hinges & rivets
        if y in (93, 113) and abs(x - cx0) >= hw - 5:
            return (26, 20, 24)
        if y == 100 and abs(x - cx0) <= 7:
            return (28, 20, 22)
        if y in (93, 100, 113) and abs(x - cx0) in (5, 8):
            return (148, 128, 96)  # iron rivet head glint
        # Twin medieval brass ring knockers
        if abs(x - cx0) == 2 and y in (105, 106, 107):
            return (22, 14, 16)
        if abs(x - cx0) == 3 and y in (106, 107):
            return (206, 166, 94)
        grain = (hash2(x, y // 2) - 0.5) * 12
        r = clamp((98 + plank + grain) * edge_sh)
        g = clamp((62 + plank * 0.7 + grain * 0.7) * edge_sh)
        b = clamp((44 + plank * 0.5 + grain * 0.5) * edge_sh)
        return (r, g, b)

    draw_pointed_arch(p, 144, 76, 121, 10, 91, door_fill, rim_width=4, lit=0.90, keystone_gold=True)

    # =========================================================================
    # 4. TWIN TOWERING CYLINDRICAL CASTLE TURRETS (x=73..102 & x=186..215)
    # =========================================================================
    def draw_cylindrical_turret(tx0: int, tw: int, is_left: bool):
        cx = tx0 + tw / 2.0
        for y in range(18, 127):
            for x in range(tx0, tx0 + tw):
                nx = (x - cx) / (tw / 2.0)
                light_dir = 0.28 if is_left else -0.28
                cyl = max(0.08, math.cos((nx - light_dir) * 1.38))
                base_sh = 0.14 + 0.64 * cyl - 0.08 * (y / 130.0)
                col = p.stone_block_color(x, y, base_sh, bw=7, bh=5, vertical_seam_bias=tx0)
                p.set_px(x, y, col, lit=1.0)

        # Narrow arrow-slit embrasure window on upper turret shaft!
        sx = int(cx)
        p.rect(sx - 1, 34, 3, 12, (16, 20, 34))
        p.rect(sx, 36, 1, 8, (10, 12, 22))
        p.rect(sx - 2, 34, 1, 12, (122, 152, 188))

        # Horizontal projecting stone stringcourse rings
        for ry, rh in [(66, 4), (121, 5)]:
            for y in range(ry, ry + rh):
                for x in range(tx0 - 2, tx0 + tw + 2):
                    nx = (x - cx) / ((tw + 4) / 2.0)
                    cyl = max(0.12, math.cos(nx * 1.35))
                    sh = (0.78 if y == ry else (0.18 if y == ry + rh - 1 else 0.50)) * cyl + 0.10
                    p.set_px(x, y, p.stone_block_color(x, y, sh, bw=6, bh=4), lit=1.0)

        # Corbelled Overhanging Battlement Parapet Crown (y=0..20)
        for y in range(0, 20):
            over = 4 if y < 14 else (2 if y < 17 else 0)
            for x in range(tx0 - over, tx0 + tw + over):
                if y < 4 and (((x - (tx0 - over)) // 6) % 2 == 1):
                    continue
                nx = (x - cx) / ((tw + 8) / 2.0)
                cyl = max(0.12, math.cos(nx * 1.32))
                sh = 0.22 + 0.58 * cyl
                if y == 14:
                    sh -= 0.24
                elif y == 15 and ((x % 4) == 0):
                    sh -= 0.20
                elif y == 0 or (y == 4 and (((x - (tx0 - over)) // 6) % 2 == 1)):
                    sh += 0.22
                p.set_px(x, y, p.stone_block_color(x, y, sh, bw=6, bh=4), lit=1.0)

        # Small Royal Crimson-and-Gold Knightly Pennant draped from inner turret parapet!
        px_b = (tx0 + tw - 8) if is_left else (tx0 + 2)
        p.rect(px_b - 1, 16, 8, 1, (226, 186, 88))
        for dy in range(16):
            hw = 3 if dy < 11 else max(0, 3 - (dy - 10))
            for dx in range(3 - hw, 3 + hw + 1):
                col = (232, 192, 82) if (dx == 3 and 3 <= dy <= 9) else ((176, 36, 48) if dx < 3 else (128, 22, 34))
                p.set_px(px_b + dx, 17 + dy, col, lit=0.75)

    draw_cylindrical_turret(73, 29, is_left=True)
    draw_cylindrical_turret(186, 29, is_left=False)

    # =========================================================================
    # 5. 1-POINT PERSPECTIVE SIDE CLOISTER WALLS, WINDOWS & DETAILED SIDE DOORS
    # =========================================================================
    for side in (-1, 1):
        for dist in range(0, 74):
            x = (72 - dist) if side == -1 else (215 + dist)
            t = dist / 73.0
            wall_top = int(lerp(24, 0, t))
            ledge_y = int(lerp(66, 40, t))
            floor_y = int(lerp(127, 146, t))
            side_shade_base = lerp(0.46, 0.22, t)
            for y in range(wall_top, min(H, floor_y + 1)):
                persp_y = int(72 + (y - 72) / lerp(1.0, 1.48, t))
                persp_x = int(dist / lerp(0.82, 1.15, t))
                sh = side_shade_base - 0.08 * ((y - wall_top) / max(1, floor_y - wall_top))
                if abs(y - ledge_y) <= 2:
                    sh = 0.66 * (1.0 - 0.42 * t) if y == ledge_y - 2 else (0.14 if y == ledge_y + 2 else 0.36)
                elif abs(y - (ledge_y + 4)) <= 1:
                    sh -= 0.18
                p.set_px(x, y, p.stone_block_color(persp_x, persp_y, sh, bw=6, bh=5), lit=1.0)

    # Warm-Lit Upper Gallery Windows on Left & Right Perspective Walls
    draw_glowing_window(p, 60, 32, 46, 4)
    draw_glowing_window(p, 35, 22, 37, 5)
    draw_glowing_window(p, 226, 32, 46, 4)
    draw_glowing_window(p, 253, 22, 37, 5)

    # Vertical fluted stone cloister pilasters
    for px0 in (46, 236):
        p.draw_stone_wall(px0, 10, 6, 120, lambda x, y, c0=px0: 0.32 + 0.22 * (1.0 - abs(x - (c0 + 2.5)) / 3.5), bw=6, bh=5)

    # Detailed Left Side Arched Oak Door with Warm Glowing Interior Window Grate
    def left_side_door(x, y, cx0, hw):
        if 101 <= y <= 122 and abs(x - cx0) <= 4:
            if abs(x - cx0) == 4 or y in (101, 122):
                return (34, 24, 24)
            if x == cx0 or y in (108, 115):
                return (42, 28, 24)
            return lerp_rgb((172, 110, 64), (242, 194, 122), 1.0 - abs(y - 112) / 14.0)
        edge = 0.62 if (y < 86 or abs(x - cx0) >= hw - 1) else 1.0
        plank = -12 if ((x - cx0) % 3 == 0) else 0
        if y in (94, 127):
            return (30, 22, 24)
        return (clamp((92 + plank) * edge), clamp((62 + plank * 0.7) * edge), clamp((48 + plank * 0.5) * edge))

    draw_pointed_arch(p, 34, 76, 134, 9, 92, left_side_door, rim_width=3)

    # Detailed Right Inner Timber Guard Door with Diagonal Iron Cross-Bracing
    def right_guard_door(x, y, cx0, hw):
        if abs((y - 110) + (x - cx0) * 0.45) < 1.3 or y in (99, 121):
            return (26, 20, 24)
        if abs(x - cx0) == 4 and y in (99, 121):
            return (132, 122, 110)
        edge = 0.65 if (y < 98 or abs(x - cx0) >= hw - 1) else 1.0
        plank = -10 if ((x - cx0) % 3 == 0) else 0
        return (clamp((78 + plank) * edge), clamp((54 + plank * 0.7) * edge), clamp((44 + plank * 0.5) * edge))

    draw_pointed_arch(p, 222, 92, 128, 7, 101, right_guard_door, rim_width=2)

    # Detailed Right Outer Riveted Steel-Blue Fortress Gate
    def right_steel_gate(x, y, cx0, hw):
        if y in (96, 112, 126):
            return (20, 30, 52)
        if y in (97, 113, 127) and (x - cx0) % 3 == 0:
            return (112, 148, 196)  # steel bolt studs
        if abs(x - cx0) == 0:
            return (18, 28, 48)
        edge = 0.64 if (y < 86 or abs(x - cx0) >= hw - 1) else 1.0
        plank = -10 if ((x - cx0) % 3 == 0) else 0
        return (clamp((46 + plank) * edge), clamp((72 + plank) * edge), clamp((114 + plank) * edge))

    draw_pointed_arch(p, 255, 76, 136, 9, 92, right_steel_gate, rim_width=3)

    # =========================================================================
    # 6. SLEEK VAULTED DARK FOREGROUND STONE CLOISTER ARCHES (Left & Right)
    # =========================================================================
    for side in (-1, 1):
        for y in range(0, H):
            if y < 52:
                arch_reach = int(42 * ((1.0 - y / 52.0) ** 1.75)) + 13
            else:
                arch_reach = 13
            for d in range(arch_reach):
                x = d if side == -1 else (W - 1 - d)
                edge_dist = arch_reach - 1 - d
                if edge_dist <= 2:
                    sh = 0.36 if edge_dist == 1 else 0.14
                else:
                    sh = 0.08 + 0.05 * (edge_dist / max(1, arch_reach))
                p.set_px(x, y, p.stone_block_color(x, y, sh, bw=6, bh=5), lit=0.40)

    # =========================================================================
    # 7. GRAND SUNLIT 6-TIER STONE STAIRCASE & MOSS-LINED COURTYARD FLAGSTONES
    # =========================================================================
    for y in range(126, H):
        t = (y - 126) / 30.0
        tile_row = int((t ** 0.72) * 10)
        row_seam = abs(((t ** 0.72) * 10) - round((t ** 0.72) * 10)) < 0.08
        for x in range(W):
            persp_x = (x - 144) / lerp(0.55, 1.45, t)
            tile_col = int(math.floor(persp_x / 11.0)) + (tile_row % 2)
            col_seam = abs((persp_x / 11.0) - round(persp_x / 11.0)) < 0.07

            center_sun = max(0.0, 1.0 - ((x - 144) / 112.0) ** 2)
            base = lerp(0.30, 0.84, center_sun) * lerp(1.05, 0.78, t)
            var = (hash2(tile_col + 51, tile_row + 19) - 0.5) * 0.18
            sh = base + var
            if row_seam or col_seam:
                # Subtle emerald moss peeking out of outer flagstone seams!
                if abs(x - 144) > 54 and hash2(x * 3, y * 7) > 0.72:
                    p.set_px(x, y, (34, 86, 48) if t < 0.6 else (26, 68, 40), lit=0.75)
                    continue
                sh -= 0.26

            cool_c = p.stone_block_color(x, y, max(0.06, sh), bw=99, bh=99)
            warm_sun = lerp_rgb(cool_c, (228, 214, 192), center_sun * 0.44 * (1.0 - 0.32 * t))
            p.set_px(x, y, warm_sun, lit=0.85)

    # 6-Tier Ascending Sunlit Royal Stone Staircase (y=121..133) with weathered joints
    for step in range(6):
        sy = 121 + step * 2
        sx0 = 104 - step * 3
        sw = 80 + step * 6
        for x in range(sx0, sx0 + sw):
            center_sun = max(0.0, 1.0 - ((x - 144) / 56.0) ** 2)
            tread = lerp_rgb((116, 128, 154), (232, 216, 192), 0.35 + 0.48 * center_sun)
            riser = lerp_rgb((34, 42, 62), (72, 64, 64), 0.34 * center_sun)
            if (x % 12) == 0:
                tread = lerp_rgb(tread, (42, 46, 64), 0.38)
            p.set_px(x, sy, tread, lit=0.72)
            p.set_px(x, sy + 1, riser, lit=0.72)
        # Subtle green moss tufts clinging to the shadowed outer stair edges!
        if step in (1, 3, 5):
            p.rect(sx0 + 1, sy, 3, 1, (54, 124, 60), lit=0.80)
            p.rect(sx0 + sw - 4, sy, 3, 1, (54, 124, 60), lit=0.80)

    # =========================================================================
    # 8. LUSH CREEPING CASTLE VINES, MOSS & EMERALD TOPIARY PLANTERS!!
    # =========================================================================
    # Twin Lush Emerald Courtyard Topiary Planters Flanking the Grand Steps (x=106 & x=181)
    for sx in (106, 181):
        # Carved fluted stone urn planter
        p.rect(sx - 5, 117, 11, 2, (162, 134, 110))
        p.rect(sx - 5, 117, 11, 1, (206, 180, 148))
        p.rect(sx - 4, 119, 9, 5, (116, 86, 68))
        p.rect(sx - 2, 119, 5, 4, (142, 108, 86))
        p.rect(sx - 5, 123, 11, 1, (58, 44, 42))
        # Multi-layered lush emerald topiary shrub with tiny golden flowers!
        draw_leaf_cluster(p, sx, 112, 6.2, bright=1.05, blossom=True)
        draw_leaf_cluster(p, sx - 3, 114, 3.6, bright=0.95, blossom=False)
        draw_leaf_cluster(p, sx + 3, 114, 3.6, bright=1.0, blossom=True)
        draw_leaf_cluster(p, sx, 109, 3.8, bright=1.1, blossom=True)

    # Cascading Emerald Vines Draped Down the Vaulted Dark Foreground Cloister Arches!
    for vx, vy, vlen, sw, ph in [
        (16, 20, 38, 1.8, 0.2), (24, 12, 28, 1.4, 1.4), (36, 4, 18, 1.2, 2.3),
        (14, 68, 34, 1.5, 0.8),
        (271, 20, 38, 1.8, 1.1), (263, 12, 28, 1.4, 2.6), (251, 4, 18, 1.2, 0.4),
        (273, 68, 34, 1.5, 1.9),
    ]:
        draw_hanging_vine(p, vx, vy, vlen, sway=sw, phase=ph, bright=0.92, blossoms=True)

    # Creeping Ivy Cascading Down Both Cylindrical Castle Turrets & Parapets!
    for vx, vy, vlen, sw, ph in [
        (75, 15, 36, 1.6, 0.5), (81, 16, 22, 1.2, 1.9), (90, 34, 24, 1.3, 2.8),
        (76, 68, 28, 1.5, 0.9), (98, 69, 22, 1.2, 2.1),
        (212, 15, 36, 1.6, 1.4), (206, 16, 22, 1.2, 0.3), (197, 34, 24, 1.3, 2.2),
        (211, 68, 28, 1.5, 1.7), (189, 69, 22, 1.2, 0.6),
    ]:
        draw_hanging_vine(p, vx, vy, vlen, sway=sw, phase=ph, bright=1.02, blossoms=True)

    # Overgrowing Ivy Framing the Central Keep Cornice, Stepped Gable & Blind Stone Arches!
    draw_creeping_ledge_moss(p, 98, 124, 28, density=0.68, bright=1.0)
    draw_creeping_ledge_moss(p, 164, 190, 28, density=0.68, bright=1.0)
    draw_creeping_ledge_moss(p, 98, 122, 65, density=0.62, bright=0.95)
    draw_creeping_ledge_moss(p, 166, 190, 65, density=0.62, bright=0.95)
    # Delicate hanging ivy tendrils curling around the flanking blind arches & side cloister doors
    for vx, vy, vlen, sw, ph in [
        (104, 66, 24, 1.5, 0.4), (124, 67, 18, 1.2, 1.7),
        (184, 66, 24, 1.5, 2.1), (164, 67, 18, 1.2, 0.9),
        (48, 52, 26, 1.4, 1.2), (66, 60, 20, 1.2, 2.4),
        (238, 52, 26, 1.4, 0.7), (221, 62, 22, 1.3, 1.8),
    ]:
        draw_hanging_vine(p, vx, vy, vlen, sway=sw, phase=ph, bright=0.96, blossoms=True)

    # Moss & Ground Ivy Clinging Around the Base of Turrets and Cloister Walls
    for mx, my in [(68, 126), (76, 126), (96, 125), (190, 125), (208, 126), (218, 126), (38, 134), (248, 135)]:
        draw_leaf_cluster(p, mx, my, 2.4, bright=0.90, blossom=False)

    # =========================================================================
    # 9. COURTYARD PROPS: CARVED OAK BENCH, RIGHT BENCH & COOPERED BARRELS
    # =========================================================================
    # Detailed Carved Medieval Oak Bench (Left, x=56..77, y=114..136)
    p.rect(58, 114, 5, 16, (88, 56, 38))   # paneled backrest
    p.rect(59, 115, 3, 13, (124, 84, 56))
    p.rect(58, 114, 5, 1, (168, 124, 84))  # top carved finial cap
    p.rect(59, 121, 15, 2, (112, 74, 50))  # wooden armrest rail
    p.rect(72, 122, 2, 6, (88, 56, 38))    # front vertical armrest post
    p.rect(57, 127, 19, 3, (118, 78, 52))  # thick oak bench seat
    p.rect(58, 127, 17, 1, (166, 120, 82))
    p.rect(59, 130, 2, 6, (54, 34, 26))    # carved legs
    p.rect(72, 130, 2, 6, (54, 34, 26))
    p.rect(61, 132, 11, 1, (44, 28, 22))   # lower stretcher bar
    p.rect(56, 135, 22, 2, (22, 24, 40))   # contact shadow

    # Right low courtyard oak bench (shifted slightly forward so guard door reads cleanly!)
    p.rect(210, 129, 22, 2, (98, 70, 52))
    p.rect(211, 129, 20, 1, (142, 106, 78))
    p.rect(212, 131, 2, 5, (46, 32, 28))
    p.rect(228, 131, 2, 5, (46, 32, 28))
    p.rect(209, 135, 24, 2, (20, 24, 38))

    # Coopered Rounded Oak Courtyard Barrels tucked into dark foreground corners
    for bx, by in [(21, 138), (242, 138), (258, 141)]:
        p.rect(bx + 1, by, 11, 12, (36, 30, 38))
        p.rect(bx, by + 2, 13, 8, (54, 44, 50))
        p.rect(bx + 2, by + 1, 9, 10, (72, 58, 60))
        p.rect(bx + 4, by + 1, 2, 10, (94, 76, 74))  # lit barrel stave highlight
        p.rect(bx + 1, by + 3, 11, 1, (22, 20, 30))  # iron barrel hoops
        p.rect(bx + 1, by + 8, 11, 1, (22, 20, 30))
        p.rect(bx + 2, by, 9, 1, (98, 90, 102))

    # =========================================================================
    # 10. PHYSICALLY MODELED MULTI-SOURCE WARM GOLDEN LANTERN ILLUMINATION!!
    # =========================================================================
    lanterns = [
        (55, 85, 29.0, 0.96, -1),   # Far-left cloister lantern
        (88, 86, 35.0, 1.02, 0),    # Left cylindrical turret lantern
        (199, 86, 35.0, 1.02, 0),   # Right cylindrical turret lantern
        (232, 85, 29.0, 0.96, 1),   # Far-right cloister lantern
    ]
    warm_glows = [(lx, ly, rad, st) for lx, ly, rad, st, _ in lanterns] + [
        (144, 106, 44.0, 0.38),  # Warm central portal amber ambience
        (60, 39, 16.0, 0.30),
        (226, 39, 16.0, 0.30),
        (144, 21, 14.0, 0.28),
    ]

    for y in range(H):
        for x in range(W):
            mask = p.lit_mask[y][x]
            if mask <= 0.01:
                continue
            r, g, b = p.rgb[y][x]
            add_r = add_g = add_b = 0.0
            for lx, ly, rad, strength in warm_glows:
                dx = x - lx
                dy = (y - ly) * 0.92
                d2 = dx * dx + dy * dy
                if d2 < rad * rad:
                    fall = (1.0 - math.sqrt(d2) / rad) ** 1.72
                    w_int = fall * strength * mask
                    add_r += 170.0 * w_int
                    add_g += 94.0 * w_int
                    add_b += 14.0 * w_int
                    b = b * (1.0 - 0.30 * w_int)
            p.rgb[y][x] = (clamp(r + add_r), clamp(g + add_g), clamp(b + add_b))

    # Paint all 4 wrought-iron glowing lanterns with scroll brackets on top of the light pools!
    for lx, ly, _, _, bdir in lanterns:
        draw_wall_lantern(p, lx, ly, bracket_dir=bdir)

    # Convert floating-point pixel buffer into crisp quantized 76-color 32-bit RPG PNG
    # (extra 12 colors preserve rich emerald vine greens alongside the slate-blue & amber stone ramp!)
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        for x in range(W):
            r, g, b = p.rgb[y][x]
            px[x, y] = (int(r), int(g), int(b))

    pal = img.quantize(colors=76, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)
    pal.save(OUT_PNG, optimize=True)
    return pal


if __name__ == "__main__":
    build_citadel_courtyard()
    print(f"Built enhanced vine-draped 288x156 pixel-art courtyard: {OUT_PNG} ({os.path.getsize(OUT_PNG)} bytes)")
