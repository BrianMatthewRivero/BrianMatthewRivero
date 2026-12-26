#!/usr/bin/env python3
"""
Procedurally paints a 100% original, high-detail 32-bit RPG pixel-art Medieval Castle
Courtyard Entrance (288x156 -> scripts/citadel_pixel_art.png) inspired by classic
1-point perspective fantasy RPG fortresses:
  - Dramatic 1-point perspective courtyard with deep shadowed foreground cloister arches
  - Twin towering cylindrical crenellated stone turrets with 3D lighting & weathered ashlar
  - Central stepped Gothic keep gable with sunlit sky, billowing clouds, glowing upper
    lancet window, royal sapphire-blue crest banner, pointed wooden castle double doors,
    recessed stone blind arches, and twin potted shrubs
  - Physically modeled warm golden-amber lantern lighting from 4 medieval wall sconces
    pooling realistically across cool slate-blue weathered castle masonry
  - Sunlit 6-tier stone staircase descending onto a perspective-tiled flagstone plaza
    with a wooden courtyard bench and foreground oak barrels
"""
import math
import os
import random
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
    """Floating-point RGB pixel buffer with masonry shading & multi-source lantern lighting."""

    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.rgb = [[(16.0, 22.0, 38.0) for _ in range(w)] for _ in range(h)]
        # Tag mask so lantern lighting only illuminates masonry/wood/floor (not sky/clouds)
        self.lit_mask = [[0.0 for _ in range(w)] for _ in range(h)]

    def set_px(self, x: int, y: int, col: tuple[float, float, float], lit: float = 1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.rgb[y][x] = col
            self.lit_mask[y][x] = lit

    def blend_px(self, x: int, y: int, col: tuple[float, float, float], alpha: float, lit: float | None = None):
        if 0 <= x < self.w and 0 <= y < self.h:
            r0, g0, b0 = self.rgb[y][x]
            self.rgb[y][x] = (
                r0 * (1.0 - alpha) + col[0] * alpha,
                g0 * (1.0 - alpha) + col[1] * alpha,
                b0 * (1.0 - alpha) + col[2] * alpha,
            )
            if lit is not None:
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
        cool_shift: float = 0.0,
        vertical_seam_bias: int = 0,
    ) -> tuple[float, float, float]:
        """Computes richly weathered medieval blue-grey ashlar stone RGB at (x, y)."""
        row = y // bh
        x_off = (bw // 2) if (row % 2 == 1) else 0
        bx = (x + x_off + vertical_seam_bias) // bw
        lx = (x + x_off + vertical_seam_bias) % bw
        ly = y % bh

        # Per-block natural stone tone variation
        block_var = (hash2(bx + 17, row + 31) - 0.5) * 0.20
        micro = (hash2(x * 3, y * 5) - 0.5) * 0.07

        shade = base_shade + block_var + micro

        # Crisp mortar seams & top bevel highlight
        if ly == 0:
            shade += 0.10  # sunlit top bevel edge
        elif ly == bh - 1:
            shade -= 0.18  # recessed horizontal mortar line
        if lx == 0:
            shade += 0.05
        elif lx == bw - 1:
            shade -= 0.16  # vertical mortar seam

        # Occasional chipped stone weathering pits
        if hash2(x + 99, y + 73) > 0.965:
            shade -= 0.18

        shade = max(0.04, min(1.05, shade))
        # Rich 32-bit RPG cool slate-blue stone color ramp (deep indigo shadow -> steel blue -> sunlit ice-grey)
        if shade < 0.35:
            t = shade / 0.35
            c = lerp_rgb((14, 18, 34), (42, 56, 86), t)
        elif shade < 0.72:
            t = (shade - 0.35) / 0.37
            c = lerp_rgb((42, 56, 86), (98, 128, 166), t)
        else:
            t = (shade - 0.72) / 0.33
            c = lerp_rgb((98, 128, 166), (174, 206, 236), t)

        if cool_shift != 0.0:
            c = (
                clamp(c[0] + cool_shift * 14),
                clamp(c[1] + cool_shift * 6),
                clamp(c[2] - cool_shift * 8),
            )
        return c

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
):
    """Draws a carved Gothic pointed stone arch with recessed interior & voussoir molding."""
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

        # Outer carved voussoir stone arch molding
        for x in range(cx - outer_hw, cx + outer_hw + 1):
            if inner_hw >= 0 and (cx - inner_hw) <= x <= (cx + inner_hw):
                continue
            dist = abs(x - cx) - max(0, inner_hw)
            # Dark shadow crease right around outer edge and inner lip
            if dist <= 1:
                sh = 0.22
            elif dist == 2:
                sh = 0.68 if x < cx else 0.56
            elif dist == rim_width:
                sh = 0.16
            else:
                sh = 0.48
            # Subtle radial stone joint ticks
            if ((x + y) % 5 == 0) and dist > 1:
                sh -= 0.14
            p.set_px(x, y, p.stone_block_color(x, y, sh, bw=4, bh=4), lit=lit)

        # Recessed arch interior
        if inner_hw >= 0:
            for x in range(cx - inner_hw, cx + inner_hw + 1):
                col = fill_fn(x, y, cx, inner_hw)
                if col is not None:
                    p.set_px(x, y, col, lit=lit)


def draw_glowing_window(p: Painter, cx: int, top_y: int, bot_y: int, half_w: int):
    """Warm candlelit mullioned Gothic arched window."""
    spring_y = top_y + max(3, (bot_y - top_y) // 2)

    def win_fill(x, y, cx0, hw):
        # Dark wooden mullions (cross + arched frame)
        if abs(x - cx0) <= 0 and (y > top_y + 1):
            return (36, 26, 28)
        if y == spring_y + 1:
            return (36, 26, 28)
        # Warm glowing interior glass gradient (bright golden core -> warm amber edges)
        nx = abs(x - cx0) / max(1.0, half_w)
        ny = (y - top_y) / max(1.0, bot_y - top_y)
        warm = max(0.0, 1.0 - 0.55 * nx - 0.35 * abs(ny - 0.58))
        return lerp_rgb((152, 94, 58), (255, 224, 152), warm)

    draw_pointed_arch(p, cx, top_y, bot_y, half_w, spring_y, win_fill, rim_width=3, lit=0.25)


def draw_wall_lantern(p: Painter, cx: int, cy: int):
    """Draws an ornate forged-iron medieval hanging wall lantern at (cx, cy)."""
    # Dark iron bracket arm
    p.rect(cx - 1, cy - 7, 3, 2, (20, 18, 28), lit=0.1)
    p.rect(cx - 1, cy - 5, 2, 2, (38, 32, 42), lit=0.1)
    # Lantern cap
    p.rect(cx - 3, cy - 4, 7, 1, (22, 18, 28), lit=0.1)
    p.rect(cx - 4, cy - 3, 9, 1, (32, 26, 36), lit=0.1)
    # Glowing lantern glass cage
    for dy in range(-2, 4):
        hw = 3 if dy < 2 else 2
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw:
                p.set_px(cx + dx, cy + dy, (42, 28, 22), lit=0.1)
            else:
                d = math.hypot(dx * 0.8, (dy - 0.2) * 0.7)
                c = lerp_rgb((255, 252, 218), (248, 166, 62), min(1.0, d / 3.2))
                p.set_px(cx + dx, cy + dy, c, lit=0.0)
    # Bottom wrought-iron finial
    p.rect(cx - 2, cy + 4, 5, 1, (24, 18, 26), lit=0.1)
    p.rect(cx - 1, cy + 5, 3, 2, (18, 14, 22), lit=0.1)
    p.set_px(cx, cy + 7, (14, 12, 20), lit=0.1)


def build_citadel_courtyard() -> Image.Image:
    p = Painter(W, H)

    # =========================================================================
    # 1. BRIGHT SUNLIT FANTASY SKY, BILLOWING CLOUDS & DISTANT BLUE SPIRE
    # =========================================================================
    for y in range(0, 62):
        t = y / 61.0
        col = lerp_rgb((20, 104, 198), (104, 192, 246), t)
        for x in range(W):
            p.set_px(x, y, col, lit=0.0)

    # Billowing sunlit RPG pixel clouds behind the central keep gable!
    cloud_puffs = [
        (108, 16, 17, 11), (126, 9, 21, 14), (146, 7, 25, 15), (168, 14, 19, 12),
        (182, 21, 17, 11), (118, 25, 22, 11), (156, 23, 24, 12),
        (68, 15, 13, 9), (220, 13, 15, 10),
    ]
    # Rich azure-grey cloud undersides first
    for cx, cy, rx, ry in cloud_puffs:
        for y in range(max(0, cy - ry), min(58, cy + ry + 1)):
            for x in range(max(0, cx - rx), min(W, cx + rx + 1)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    p.set_px(x, y, (116, 186, 232), lit=0.0)
    # Creamy sunlit cloud bodies
    for cx, cy, rx, ry in cloud_puffs:
        for y in range(max(0, cy - ry), min(56, cy + ry)):
            for x in range(max(0, cx - rx), min(W, cx + rx)):
                d = ((x - cx) / max(1, rx - 2)) ** 2 + ((y - (cy - 2)) / max(1, ry - 2)) ** 2
                if d <= 1.0:
                    c = (245, 252, 255) if y < cy - 2 else (196, 232, 250)
                    p.set_px(x, y, c, lit=0.0)

    # Distant blue mountain/spire silhouette peeking between left turret & central gable
    p.poly([(103, 42), (110, 11), (117, 42)], (58, 132, 202), lit=0.0)
    p.poly([(110, 11), (113, 42), (117, 42)], (40, 96, 164), lit=0.0)

    # =========================================================================
    # 2. CENTRAL KEEP FACADE, STEPPED GOTHIC GABLE & ROYAL BANNER (x=96..192)
    # =========================================================================
    # Main recessed central stone facade wall (x=96..192, y=28..124)
    p.draw_stone_wall(
        96, 28, 96, 96,
        lambda x, y: 0.50 - 0.14 * ((y - 28) / 96.0) + (0.06 if 126 <= x <= 162 else -0.05),
        bw=8, bh=5,
    )
    # Upper battlement cornice across central keep wall
    p.rect(96, 27, 96, 2, (144, 178, 212))
    p.rect(96, 29, 96, 2, (42, 58, 88))
    for mx in range(100, 188, 10):
        if 124 <= mx <= 164:
            continue
        p.rect(mx, 23, 6, 4, (84, 114, 152))
        p.rect(mx, 23, 6, 1, (156, 188, 222))

    # Central Raised Stepped Gothic Gable Pavilion (x=126..162, rising up to y=5!)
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
        p.rect(gx0, gy0, gx1 - gx0, 1, (176, 210, 240))
        p.rect(gx0, gy0, 1, gy1 - gy0, (124, 154, 190))
        p.rect(gx1 - 1, gy0, 1, gy1 - gy0, (32, 42, 68))

    # Horizontal carved entablature lintel separating upper keep & ground floor (y=64..74)
    p.rect(96, 64, 96, 2, (164, 196, 228))
    p.rect(96, 66, 96, 4, (74, 98, 134))
    p.rect(96, 70, 96, 2, (26, 34, 54))
    p.rect(122, 62, 44, 2, (186, 216, 244))
    p.rect(122, 64, 44, 6, (94, 122, 158))
    p.rect(122, 70, 44, 2, (22, 28, 46))

    # Glowing Upper Gothic Arched Window in the Central Gable (cx=144, y=14..28)
    draw_glowing_window(p, 144, 14, 28, 5)

    # Royal Sapphire-Blue & Gold Hanging Castle Banner beneath the upper gable window (x=137..151, y=31..60)
    for y in range(31, 61):
        for x in range(137, 152):
            if y >= 57 and abs(x - 144) > (60 - y) * 2 + 2:
                continue
            if x in (137, 151):
                col = (18, 30, 68)
            elif x in (138, 150):
                col = (94, 144, 218)  # silver-blue braided trim
            else:
                fold = math.sin((x - 137) * 0.95) * 14
                depth = (y - 31) / 30.0
                col = (clamp(24 + fold), clamp(58 + fold - 10 * depth), clamp(138 + fold - 18 * depth))
            p.set_px(x, y, col, lit=0.65)
    # Ornate silver-gold royal diamond & crescent filigree stitched down center of the banner!
    for dy, hw in [(-7, 1), (-6, 2), (-5, 3), (-4, 2), (-3, 1), (-1, 1), (0, 2), (1, 3), (2, 4), (3, 3), (4, 2), (5, 1), (7, 2), (8, 1)]:
        cy = 44 + dy
        for dx in range(-hw, hw + 1):
            if abs(dx) == hw or dy in (-5, 2):
                p.set_px(144 + dx, cy, (206, 232, 255), lit=0.55)
            elif dy in (0, 1, 3):
                p.set_px(144 + dx, cy, (246, 206, 98), lit=0.55)
    p.rect(136, 30, 16, 1, (190, 214, 240))
    p.rect(137, 61, 15, 2, (20, 26, 46))

    # Twin Flanking Narrow Gothic Lancet Windows / Blue Niches on Central Keep (cx=117 & cx=171, y=49..67)
    for nx in (117, 171):
        draw_pointed_arch(
            p, nx, 48, 66, 3, 54,
            lambda x, y, cx0, hw: (48, 92, 168) if abs(x - cx0) <= 1 and 52 <= y <= 63 else (28, 38, 66),
            rim_width=2,
        )

    # =========================================================================
    # 3. GROUND FLOOR GRAND ENTRANCE PORTAL, WOODEN DOUBLE DOORS & BLIND ARCHES
    # =========================================================================
    # Twin Flanking Recessed Blind Stone Arches (cx=115 & cx=173, y=80..122)
    for ax in (115, 173):
        draw_pointed_arch(
            p, ax, 80, 122, 9, 94,
            lambda x, y, cx0, hw: p.stone_block_color(
                x, y,
                0.32 - 0.10 * abs(x - cx0) / 10.0 - (0.12 if y < 90 else 0.0),
                bw=6, bh=4,
            ),
            rim_width=3,
        )

    # Twin Carved Stone Entrance Columns Flanking the Main Double Doors (x=128..133 & x=155..160)
    for col_x in (128, 155):
        p.draw_stone_wall(col_x, 73, 6, 48, lambda x, y, cx0=col_x: 0.44 + 0.16 * (1.0 - abs(x - (cx0 + 2.5)) / 3.5), bw=6, bh=5)
        p.rect(col_x - 1, 72, 8, 2, (124, 148, 182))
        p.rect(col_x - 1, 119, 8, 2, (92, 112, 144))

    # Monumental Pointed Gothic Wooden Double Doors (cx=144, y=76..121, half_w=10)
    def door_fill(x, y, cx0, hw):
        # Deep arched shadow near apex + subtle recessed stone lip shadow
        edge_sh = 0.56 if (abs(x - cx0) >= hw - 1 or y < 86) else (0.76 if y < 92 else 1.0)
        if x == cx0:
            return (20, 12, 12)
        plank = -11 if ((x - cx0) % 3 == 0) else 0
        # Wrought-iron decorative cross brace, hinge straps & brass ring pulls
        if y == 100 and abs(x - cx0) <= 6:
            return (30, 20, 22)
        if y in (94, 114) and abs(x - cx0) >= hw - 4:
            return (32, 22, 24)
        if abs(x - cx0) == 2 and y in (105, 106, 107):
            return (24, 16, 18)
        if abs(x - cx0) == 3 and y == 106:
            return (182, 144, 92)
        grain = (hash2(x, y // 2) - 0.5) * 12
        r = clamp((96 + plank + grain) * edge_sh)
        g = clamp((62 + plank * 0.7 + grain * 0.7) * edge_sh)
        b = clamp((46 + plank * 0.5 + grain * 0.5) * edge_sh)
        return (r, g, b)

    draw_pointed_arch(p, 144, 76, 121, 10, 91, door_fill, rim_width=4, lit=0.90)

    # Twin Potted Courtyard Shrubs Flanking the Grand Steps (x=107 & x=180, y=112..123)
    for sx in (107, 180):
        p.rect(sx - 4, 118, 9, 6, (108, 76, 62))
        p.rect(sx - 5, 117, 11, 2, (132, 98, 82))
        for dy in range(-5, 2):
            for dx in range(-6, 7):
                if (dx / 6.0) ** 2 + ((dy + 2) / 4.2) ** 2 <= 1.0:
                    n = hash2(sx + dx, 115 + dy)
                    col = (84, 76, 48) if (dy < -2 and n > 0.4) else ((56, 52, 36) if n > 0.35 else (34, 32, 26))
                    p.set_px(sx + dx, 115 + dy, col, lit=0.85)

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

        for ry, rh in [(66, 4), (121, 5)]:
            for y in range(ry, ry + rh):
                for x in range(tx0 - 2, tx0 + tw + 2):
                    nx = (x - cx) / ((tw + 4) / 2.0)
                    cyl = max(0.12, math.cos(nx * 1.35))
                    sh = (0.78 if y == ry else (0.18 if y == ry + rh - 1 else 0.50)) * cyl + 0.10
                    p.set_px(x, y, p.stone_block_color(x, y, sh, bw=6, bh=4), lit=1.0)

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

    draw_cylindrical_turret(73, 29, is_left=True)
    draw_cylindrical_turret(186, 29, is_left=False)

    # =========================================================================
    # 5. 1-POINT PERSPECTIVE SIDE CLOISTER WALLS, UPPER WINDOWS & ARCHED DOORS
    # =========================================================================
    for side in (-1, 1):
        for dist in range(0, 74):  # 0 = touching turret (far), 73 = outer edge (near)
            x = (72 - dist) if side == -1 else (215 + dist)
            t = dist / 73.0
            wall_top = int(lerp(24, 0, t))
            ledge_y = int(lerp(66, 40, t))
            floor_y = int(lerp(127, 146, t))
            side_shade_base = lerp(0.46, 0.22, t)
            for y in range(wall_top, min(H, floor_y + 1)):
                # True 1-point perspective masonry course slope converging toward vanishing point (144, 72)!
                persp_y = int(72 + (y - 72) / lerp(1.0, 1.48, t))
                persp_x = int(dist / lerp(0.82, 1.15, t))
                sh = side_shade_base - 0.08 * ((y - wall_top) / max(1, floor_y - wall_top))
                if abs(y - ledge_y) <= 2:
                    sh = 0.66 * (1.0 - 0.42 * t) if y == ledge_y - 2 else (0.14 if y == ledge_y + 2 else 0.36)
                elif abs(y - (ledge_y + 4)) <= 1:
                    sh -= 0.18
                p.set_px(x, y, p.stone_block_color(persp_x, persp_y, sh, bw=6, bh=5), lit=1.0)

    # Warm-Lit Upper Gallery Windows on Left & Right Perspective Walls (100% unobstructed!)
    draw_glowing_window(p, 60, 32, 46, 4)
    draw_glowing_window(p, 35, 22, 37, 5)
    draw_glowing_window(p, 226, 32, 46, 4)
    draw_glowing_window(p, 253, 22, 37, 5)

    # Vertical stone pilasters framing the side cloister bays (drawn BEFORE lanterns so lanterns sit cleanly!)
    for px0 in (46, 236):
        p.draw_stone_wall(px0, 10, 6, 120, lambda x, y, c0=px0: 0.32 + 0.22 * (1.0 - abs(x - (c0 + 2.5)) / 3.5), bw=6, bh=5)

    # Recessed Side Cloister Arched Doors
    draw_pointed_arch(
        p, 34, 76, 134, 9, 92,
        lambda x, y, cx0, hw: (
            (184, 126, 78) if (102 <= y <= 122 and abs(x - cx0) <= 4 and (x != cx0 and y != 112))
            else lerp_rgb((58, 42, 42), (112, 82, 64), max(0.0, (y - 76) / 56.0))
        ),
        rim_width=3,
    )
    # Right inner timber guard door (cx=222, y=92..128) with angled rustic bolt bar
    draw_pointed_arch(
        p, 222, 92, 128, 7, 101,
        lambda x, y, cx0, hw: (
            (32, 24, 24) if abs((y - 110) + (x - cx0) * 0.45) < 1.3
            else ((68, 48, 42) if (x - cx0) % 3 != 0 else (40, 28, 26))
        ),
        rim_width=2,
    )
    # Right outer dark iron-blue fortress door (cx=255, y=76..136)
    draw_pointed_arch(
        p, 255, 76, 136, 9, 92,
        lambda x, y, cx0, hw: (42, 66, 106) if (x - cx0) % 3 != 0 else (22, 36, 62),
        rim_width=3,
    )

    # =========================================================================
    # 6. SLEEK VAULTED DARK FOREGROUND STONE CLOISTER ARCHES (Left & Right)
    # =========================================================================
    for side in (-1, 1):
        for y in range(0, H):
            # Sweeping graceful Gothic foreground arch leaving the upper windows 100% visible!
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
    # 7. GRAND SUNLIT 6-TIER STONE STAIRCASE & PERSPECTIVE COURTYARD FLAGSTONES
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
                sh -= 0.26

            cool_c = p.stone_block_color(x, y, max(0.06, sh), bw=99, bh=99)
            warm_sun = lerp_rgb(cool_c, (228, 214, 192), center_sun * 0.44 * (1.0 - 0.32 * t))
            p.set_px(x, y, warm_sun, lit=0.85)

    # 6-Tier Ascending Sunlit Royal Stone Staircase (y=121..133)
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

    # Left wooden bench / medieval chair
    p.rect(59, 114, 4, 16, (94, 62, 44))
    p.rect(60, 115, 2, 13, (124, 86, 58))
    p.rect(58, 127, 17, 3, (116, 78, 52))
    p.rect(59, 127, 15, 1, (158, 114, 78))
    p.rect(59, 130, 2, 6, (56, 36, 28))
    p.rect(72, 130, 2, 6, (56, 36, 28))
    p.rect(56, 135, 22, 2, (24, 26, 42))

    # Right courtyard low wooden bench
    p.rect(212, 126, 22, 2, (86, 64, 52))
    p.rect(214, 128, 2, 5, (44, 34, 32))
    p.rect(230, 128, 2, 5, (44, 34, 32))

    # Coopered Rounded Oak Courtyard Barrels tucked into dark foreground corners
    for bx, by in [(22, 138), (242, 138), (258, 141)]:
        p.rect(bx + 1, by, 11, 12, (34, 30, 38))
        p.rect(bx, by + 2, 13, 8, (46, 40, 48))
        p.rect(bx + 2, by + 1, 9, 10, (58, 50, 58))
        p.rect(bx + 1, by + 3, 11, 1, (22, 20, 30))
        p.rect(bx + 1, by + 8, 11, 1, (22, 20, 30))
        p.rect(bx + 2, by, 9, 1, (82, 78, 92))

    # =========================================================================
    # 8. PHYSICALLY MODELED MULTI-SOURCE WARM GOLDEN LANTERN ILLUMINATION!!
    # =========================================================================
    lanterns = [
        (55, 85, 28.0, 0.94),   # Far-left cloister lantern
        (88, 86, 34.0, 1.00),   # Left cylindrical turret lantern
        (199, 86, 34.0, 1.00),  # Right cylindrical turret lantern
        (232, 85, 28.0, 0.94),  # Far-right cloister lantern
    ]
    # Also warm subtle golden bounce light from the grand central doorway/steps
    warm_glows = lanterns + [
        (144, 106, 42.0, 0.36),  # Warm central portal amber ambience
        (60, 39, 16.0, 0.30),    # Upper left window spill
        (226, 39, 16.0, 0.30),   # Upper right window spill
        (144, 21, 14.0, 0.28),   # Upper gable window spill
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
                    fall = (1.0 - math.sqrt(d2) / rad) ** 1.75
                    w_int = fall * strength * mask
                    # Warm medieval torchlight shifts cool blue stone to rich golden-amber sandstone!
                    add_r += 168.0 * w_int
                    add_g += 92.0 * w_int
                    add_b += 14.0 * w_int
                    # Slightly neutralize cold blue channel right under warm torchlight
                    b = b * (1.0 - 0.32 * w_int)
            p.rgb[y][x] = (clamp(r + add_r), clamp(g + add_g), clamp(b + add_b))

    # Paint the 4 crisp wrought-iron glowing lanterns on top of the light pools!
    for lx, ly, _, _ in lanterns:
        draw_wall_lantern(p, lx, ly)

    # Convert floating-point pixel buffer into crisp quantized 64-color 32-bit RPG PNG
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        for x in range(W):
            r, g, b = p.rgb[y][x]
            px[x, y] = (int(r), int(g), int(b))

    # Crisp 64-color RPG palette quantization (zero dithering -> clean pixel clusters!)
    pal = img.quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)
    pal.save(OUT_PNG, optimize=True)
    return pal


if __name__ == "__main__":
    pal = build_citadel_courtyard()
    print(f"Built original 288x156 pixel-art courtyard: {OUT_PNG} ({os.path.getsize(OUT_PNG)} bytes)")
