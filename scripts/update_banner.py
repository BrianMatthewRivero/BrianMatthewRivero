#!/usr/bin/env python3
"""
Generates a grand, mystical, high-detail 16-bit/32-bit pixel-art
"Medieval Mystical Cathedral Citadel Entrance Gate" hero banner (assets/banner.svg)
synced with holiday_themes.py:
  - Towering Gothic cathedral citadel with 4 soaring slate-roofed spires,
    flying stone buttresses, glowing stained-glass lancet & rose windows,
    weathered ashlar masonry, creeping ivy, and draped crimson-gold royal banners
  - Monumental pointed Gothic archway framing a swirling golden-violet mystical
    realm portal with rotating arcane astrolabe rings & rising magic embers
  - Starry twilight sky with radiant celestial god-rays, giant luminous astral moon,
    constellation ring, and Mt. Isarog volcanic ridge in atmospheric depth
  - Grand descending royal stone staircase with crimson-gold carpet runner &
    twin blazing stone fire braziers flanking the entrance
  - Detailed armored Pixel Saba Banana Knight ("Sir Saba") with flowing cape,
    plumed helm, kite shield & glowing enchanted runeblade greeting travelers
  - Ornate carved stone & gilded-gold medieval Gothic outer frame with holiday sync
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, get_theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANNER_SVG_PATH = os.path.join(ROOT, "assets", "banner.svg")

SVG_W = 880
SVG_H = 408
# High-detail logical pixel grid for architectural art (px=2 -> 864x360 inside 880x408!)
GW = 432
GH = 180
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

    def get(self, x: int, y: int) -> str | None:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return None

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


# =============================================================================
# HIGH-DETAIL SIR SABA — ROYAL BANANA KNIGHT OF THE ABB ORDER (28x27 @ px=3 -> 84x81px)
# =============================================================================
KNIGHT_PALETTE = {
    "K": "#05070b",  # crisp ink outline
    "P": "#7e22ce",  # royal mystic purple cape
    "p": "#4c1d95",  # deep cape shadow
    "L": "#c084fc",  # cape moonlit rim
    "R": "#e11d48",  # crimson helm plume & shield field
    "r": "#9f1239",  # deep crimson shadow
    "M": "#e2e8f0",  # gleaming knight helmet steel
    "m": "#94a3b8",  # steel midtone
    "d": "#475569",  # dark iron visor slit
    "W": "#ffffff",  # radiant blade core / gleam
    "H": "#fef08a",  # bright banana & enchanted blade gold
    "Y": "#facc15",  # Saba banana gold / royal trim
    "S": "#eab308",  # banana midtone
    "D": "#ca8a04",  # antique gold shadow
    "C": "#38bdf8",  # arcane runeblade cyan-gold aura
    "G": "#84cc16",  # green banana neck
    "b": "#5c3a1e",  # dark leather knight boots
}

SIR_SABA_GRID = [
    "...........KKKK.............",
    "..........KRRrK.............",
    "...........KRRRK........CK..",
    "..........KKMMMKK......KWCK.",
    ".........KMMWWMMmK....KWHWK.",
    ".........KMdKKKdMK...KWHYK..",
    ".........KMMmmmMMK..KWHYK...",
    "..........KYYYYYK..KWHYK....",
    "........KKPPGGPPK.KWHYK.....",
    ".......KLPpKHYKKPKKYDK......",
    "......KLPppKWHYYPKYDK.......",
    ".....KLPppKWHYYYSKDK........",
    "..KKKKLPpKWHYYYSSKK.........",
    ".KYRRYKPpKWHYYYYSDPK........",
    ".KYWWYKPpKWHYYYYSDpK........",
    ".KYRRYKPpKWHYYYSSDpK........",
    ".KYRRYKPpKHYYYYSSDpK........",
    "..KYYKKPppKYYYYSSDDK........",
    "...KK.KPPppKYYSSDDpK........",
    "......KPPpppKKDDKKpK........",
    ".......KKPppK.KK.KpK........",
    ".........KKKbKKbKKK.........",
    "...........KKKKKK...........",
]

# Blazing Ornate Stone Fire Brazier Flame (9x9 at px=2 -> 18x18px)
BRAZIER_FLAME_PAL = {"W": "#ffffff", "Y": "#fef08a", "O": "#f97316", "R": "#ef4444", "P": "#c084fc"}
BRAZIER_FLAME_GRID = [
    "....R....",
    "...ROR...",
    "..ROYYR..",
    ".ROYYWYR.",
    ".OYYWWYO.",
    ".OYYWWYO.",
    "..OYYYO..",
    "...OOO...",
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


def paint_cathedral_citadel(c: PixelCanvas, holiday: str):
    """Paints a breathtaking 432x180 logical HD pixel-art Medieval Mystical Cathedral Citadel
    with 4 soaring Gothic spires, flying buttresses, stained-glass rose & lancet windows,
    a monumental pointed Gothic archway, creeping moss/ivy, Mt. Isarog mountains,
    and a grand descending royal stone staircase."""

    # Carved Castle Stone & Gothic Slate Palette
    K = "#080712"     # deep architectural ink
    S0 = "#151424"    # deepest recess shadow
    S1 = "#232238"    # dark medieval ashlar stone
    S2 = "#353554"    # mid castle masonry
    S3 = "#4d4e73"    # lit weathered stone
    S4 = "#6e719c"    # moonlit stone ridge
    S5 = "#9aa0c9"    # silver moonlight specular edge

    R0 = "#1a1738"    # dark cathedral slate spire shadow
    R1 = "#2d255e"    # deep royal indigo-slate roof
    R2 = "#433487"    # lit mystical slate roof
    R3 = "#6750b8"    # moonlit spire bevel

    G0 = "#92400e"    # antique bronze shadow
    G1 = "#ca8a04"    # royal medieval gold trim
    G2 = "#facc15"    # gleaming gold crest
    G3 = "#fef08a"    # bright gold highlight

    CR0 = "#7f1d1d"   # deep royal tapestry crimson
    CR1 = "#b91c1c"   # royal banner crimson
    CR2 = "#e11d48"   # bright velvet crimson

    V0 = "#2e1065"    # deep arcane violet
    V1 = "#6b21a8"    # stained glass amethyst
    V2 = "#c084fc"    # glowing arcane glass

    # =========================================================================
    # 1. DISTANT MT. ISAROG VOLCANIC RIDGE & MISTY MOUNTAIN CITADEL SILHOUETTES
    # =========================================================================
    # Sweeping distant Mt. Isarog volcanic ridges on left & right horizons
    c.poly([(0, 146), (34, 114), (78, 92), (124, 102), (168, 86), (216, 72),
            (264, 86), (312, 102), (356, 90), (400, 112), (432, 146)], "#130f2b")
    # Moonlit rim along distant volcanic shoulders
    c.line(34, 114, 78, 92, "#251c52", 2)
    c.line(168, 86, 216, 72, "#2d2263", 2)
    c.line(356, 90, 400, 112, "#251c52", 2)

    # Distant background fairytale castle silhouette spires rising into the mist (far left & right)
    for sx, sy, sw, sh in [(24, 76, 14, 52), (42, 86, 12, 42), (394, 74, 14, 54), (376, 86, 12, 42)]:
        c.rect(sx, sy, sw, sh, "#191536")
        c.poly([(sx - 2, sy), (sx + sw // 2, sy - 20), (sx + sw + 2, sy)], "#211b47")
        c.line(sx + sw // 2, sy - 20, sx + sw // 2, sy - 26, "#4c3b8c", 1)
        # Tiny warm distant tower light
        c.rect(sx + sw // 2 - 1, sy + 12, 3, 5, "#f59e0b")

    # Dark enchanted pine forest flanking the fortress approach
    for tx in [6, 18, 32, 46, 62, 366, 380, 396, 410, 422]:
        th = 20 + ((tx * 11) % 14)
        ty = 148 - th
        c.poly([(tx, 148), (tx + 7, ty), (tx + 14, 148)], "#0d1b24")
        c.poly([(tx + 2, 148), (tx + 7, ty + 3), (tx + 9, 148)], "#162d38")

    # =========================================================================
    # 2. OUTER CURTAIN WALLS & FLYING GOTHIC STONE BUTTRESSES
    # =========================================================================
    # Outer fortified walls on far left & right
    c.rect(0, 124, 66, 28, S1)
    c.rect(366, 124, 66, 28, S1)
    c.rect(0, 124, 66, 2, S4)
    c.rect(366, 124, 66, 2, S4)
    for mx in range(4, 62, 11):
        c.rect(mx, 118, 6, 6, S2)
        c.rect(mx, 118, 6, 2, S4)
    for mx in range(370, 428, 11):
        c.rect(mx, 118, 6, 6, S2)
        c.rect(mx, 118, 6, 2, S4)

    # Graceful Flying Stone Buttresses arching between outer turrets & inner cathedral towers!
    # Left flying buttress arch (x=86..126)
    for step in range(42):
        t = step / 41.0
        bx = 84 + step
        by = int(112 - 22 * (t ** 0.7))
        c.rect(bx, by, 2, 6, S2)
        c.px(bx, by, S4)
        c.px(bx, by + 6, K)
    # Right flying buttress arch (x=306..348)
    for step in range(42):
        t = step / 41.0
        bx = 348 - step
        by = int(112 - 22 * (t ** 0.7))
        c.rect(bx, by, 2, 6, S2)
        c.px(bx, by, S4)
        c.px(bx, by + 6, K)

    # =========================================================================
    # 3. CENTRAL MONUMENTAL GOTHIC GATEHOUSE & POINTED ARCHWAY (x=122..310)
    # =========================================================================
    # Main central stone citadel facade
    c.rect(122, 56, 188, 96, S1)
    c.rect(124, 58, 184, 92, S2)
    # Weathered ashlar masonry horizontal courses & alternating brick joints
    for by in range(64, 148, 8):
        c.line(124, by, 308, by, S1, 1)
        offset = 8 if ((by // 8) % 2 == 0) else 0
        for bx in range(132 + offset, 304, 16):
            c.line(bx, by, bx, by + 7, S1, 1)

    # Ornate Gothic gable pediment & crenellations above the central facade
    c.rect(120, 52, 192, 5, S3)
    c.rect(120, 52, 192, 2, S5)
    c.rect(122, 57, 188, 2, G1)
    for mx in range(126, 302, 14):
        c.rect(mx, 44, 8, 8, S2)
        c.rect(mx, 44, 8, 2, S5)
        c.rect(mx + 3, 46, 2, 3, S0)

    # POINTED GOTHIC CATHEDRAL ARCHWAY (x=152..280, y=72..152) — cut deep & grand!
    # Outer gilded & carved Gothic arch molding + recessed dark mystic interior
    arch_cx = 216
    for y in range(74, 152):
        if y < 106:
            # Pointed Gothic ogive curve!
            t = (y - 74) / 32.0
            half_w = int(62 * (t ** 0.62))
        else:
            half_w = 62
        # Outer carved stone arch rim
        c.rect(arch_cx - half_w - 6, y, 6, 1, S3)
        c.px(arch_cx - half_w - 6, y, S5)
        c.rect(arch_cx + half_w + 1, y, 6, 1, S1)
        c.px(arch_cx + half_w + 6, y, K)
        # Inner gilded golden rune arch trim!
        c.rect(arch_cx - half_w - 2, y, 2, 1, G1 if (y % 4 != 0) else G2)
        c.rect(arch_cx + half_w + 1, y, 2, 1, G0 if (y % 4 != 0) else G1)
        # Clear portal opening (leave None so the glowing SVG radial/rotating portal shines right through!)
        for xx in range(arch_cx - half_w, arch_cx + half_w + 1):
            c.px(xx, y, None)

    # Raised Medieval Iron Portcullis Grille at top of pointed arch (y=80..98)
    for gx in range(166, 268, 12):
        # Only draw portcullis teeth inside the arch interior
        for gy in range(82, 99):
            if c.get(gx, gy) is None:
                c.px(gx, gy, "#2a2d45")
                c.px(gx + 1, gy, "#141624")
        if c.get(gx, 99) is None:
            c.px(gx, 99, "#94a3b8")  # gleaming iron spike tip
    for gy in (86, 93):
        for gx in range(160, 272):
            if c.get(gx, gy) is None:
                c.px(gx, gy, "#1e2033")

    # Carved Amethyst & Gold Gothic Keystone Crest at the Arch Apex (x=216, y=70)
    c.rect(209, 67, 15, 9, K)
    c.rect(210, 68, 13, 7, G1)
    c.rect(211, 68, 11, 2, G3)
    c.rect(214, 70, 5, 4, V1)
    c.rect(215, 71, 3, 2, V2)

    # =========================================================================
    # 4. FOUR SOARING GOTHIC CATHEDRAL SPIRES (2 GRAND INNER + 2 OUTER TURRETS)
    # =========================================================================
    def draw_gothic_tower(tx: int, ty: int, tw: int, th: int, spire_h: int, is_inner: bool):
        # Tower stone shaft with 3D cylindrical/chamfered lighting
        c.rect(tx, ty, tw, th, S2)
        c.rect(tx, ty, max(5, tw // 4), th, S3)
        c.rect(tx, ty, 2, th, S4)
        c.rect(tx + tw - max(5, tw // 4), ty, max(5, tw // 4), th, S1)
        c.rect(tx + tw - 2, ty, 2, th, S0)
        # Subtle stone courses
        for by in range(ty + 8, ty + th, 9):
            c.line(tx, by, tx + tw - 1, by, S1, 1)

        # Ornate corbelled stone crown & crenellated parapet gallery
        c.rect(tx - 4, ty - 4, tw + 8, 5, S3)
        c.rect(tx - 4, ty - 4, tw + 8, 2, S5)
        c.rect(tx - 3, ty + 1, tw + 6, 2, G1)
        for mx in range(tx - 4, tx + tw + 1, 8):
            c.rect(mx, ty - 9, 5, 5, S2)
            c.rect(mx, ty - 9, 5, 2, S5)

        # Soaring Pointed Medieval Slate Cathedral Spire Roof!
        cx = tx + tw // 2
        roof_base_y = ty - 9
        c.poly([(tx - 4, roof_base_y), (cx, roof_base_y - spire_h), (tx + tw + 4, roof_base_y)], R1)
        # Sunlit/moonlit left facet of spire
        c.poly([(tx - 4, roof_base_y), (cx, roof_base_y - spire_h), (cx - 2, roof_base_y)], R2)
        c.line(tx - 4, roof_base_y, cx, roof_base_y - spire_h, R3, 1)
        # Deep shadowed right facet of spire
        c.poly([(cx + 3, roof_base_y), (cx, roof_base_y - spire_h), (tx + tw + 4, roof_base_y)], R0)
        # Golden spire bands & gleaming finial cross/spire tip!
        c.line(tx - 3, roof_base_y, tx + tw + 3, roof_base_y, G1, 1)
        c.line(cx, roof_base_y - spire_h, cx, roof_base_y - spire_h - 7, G2, 1)
        c.line(cx - 2, roof_base_y - spire_h - 4, cx + 2, roof_base_y - spire_h - 4, G3, 1)
        c.px(cx, roof_base_y - spire_h - 8, G3)

        if is_inner:
            # Glowing Stained-Glass Gothic Rose Window (upper chamber!)
            rcx, rcy = cx, ty + 17
            c.ellipse(rcx, rcy, 9, 9, K)
            c.ellipse(rcx, rcy, 8, 8, G1)
            c.ellipse(rcx, rcy, 7, 7, V1)
            c.ellipse(rcx, rcy, 5, 5, "#f59e0b")
            c.ellipse(rcx, rcy, 3, 3, "#fef08a")
            # Rose window stone tracery cross
            c.line(rcx - 7, rcy, rcx + 7, rcy, S0, 1)
            c.line(rcx, rcy - 7, rcx, rcy + 7, S0, 1)
            c.px(rcx, rcy, "#ffffff")

            # Tall Pointed Gothic Stained-Glass Lancet Window (mid chamber!)
            lx, ly = cx - 5, ty + 35
            c.rect(lx - 1, ly + 4, 12, 22, K)
            c.poly([(lx - 1, ly + 4), (cx, ly - 3), (lx + 11, ly + 4)], K)
            c.rect(lx, ly + 4, 10, 21, "#f59e0b")
            c.poly([(lx, ly + 4), (cx, ly - 2), (lx + 10, ly + 4)], V2)
            c.rect(lx + 2, ly + 6, 6, 16, "#fef08a")
            c.rect(lx + 4, ly + 8, 2, 12, "#ffffff")
            # Window stone mullion & gold sill
            c.line(cx, ly, cx, ly + 24, S1, 1)
            c.line(lx, ly + 13, lx + 9, ly + 13, S1, 1)
            c.rect(lx - 2, ly + 25, 14, 2, G1)

            # Long Draped Royal Crimson & Gold Tapestry Banner hanging from lower cornice!
            bx, by = cx - 7, ty + 66
            c.rect(bx - 1, by, 16, 2, G2)
            c.poly([(bx, by + 2), (bx + 14, by + 2), (bx + 14, by + 27), (cx, by + 34), (bx, by + 27)], CR1)
            c.rect(bx, by + 2, 4, 25, CR2)
            c.rect(bx + 11, by + 2, 3, 25, CR0)
            # Golden banana/fleur-de-lis crest stitched onto tapestry!
            c.rect(cx - 1, by + 7, 3, 13, G2)
            c.rect(cx - 4, by + 12, 9, 3, G2)
            c.px(cx, by + 13, G3)
            # Gold trim along banner hem
            c.line(bx, by + 27, cx, by + 34, G1, 1)
            c.line(bx + 14, by + 27, cx, by + 34, G1, 1)
        else:
            # Outer Flanking Turret: Narrow glowing arched lancet windows + ivy
            for wy in (ty + 14, ty + 46):
                c.rect(cx - 3, wy, 7, 14, K)
                c.rect(cx - 2, wy + 1, 5, 12, "#f59e0b")
                c.rect(cx - 1, wy + 2, 3, 8, "#fef08a")
                c.px(cx, wy + 1, V2)
            # Creeping ancient ivy clinging to outer turret stonework
            for iy in range(ty + 62, ty + th - 2, 4):
                ix = tx + 2 if (tx < 200) else tx + tw - 8
                dx = (iy // 4) % 3
                c.rect(ix + dx, iy, 5, 3, "#15803d")
                c.rect(ix + dx + 1, iy, 2, 2, "#22c55e")

    # Outer Flanking Turrets (x=62..94 & x=338..370)
    draw_gothic_tower(62, 68, 32, 84, spire_h=34, is_inner=False)
    draw_gothic_tower(338, 68, 32, 84, spire_h=34, is_inner=False)

    # Colossal Twin Inner Cathedral Gate Towers (x=102..148 & x=284..330)
    draw_gothic_tower(102, 48, 46, 104, spire_h=22, is_inner=True)
    draw_gothic_tower(284, 48, 46, 104, spire_h=22, is_inner=True)

    # =========================================================================
    # 5. GRAND DESCENDING ROYAL STONE STAIRCASE, CARPET & BLAZING BRAZIERS
    # =========================================================================
    # Lush moonlit castle grounds flanking the grand steps (y=150..180)
    c.rect(0, 150, 432, 30, "#0d1f1a")
    c.rect(0, 150, 432, 2, "#15803d")

    # 5-Tier Grand Widening Royal Stone Staircase Descending Out of the Portal!
    stairs = [
        (150, 132, 150, 6),
        (140, 152, 156, 6),
        (128, 176, 162, 6),
        (114, 204, 168, 6),
        (98, 236, 174, 6),
    ]
    for sx, sw, sy, sh in stairs:
        c.rect(sx, sy, sw, sh, S2)
        c.rect(sx, sy, sw, 2, S4)       # Moonlit step tread
        c.rect(sx, sy + sh - 1, sw, 1, S0)
        # Flanking carved stone balustrades
        c.rect(sx - 6, sy, 6, sh, S3)
        c.rect(sx - 6, sy, 6, 2, S5)
        c.rect(sx + sw, sy, 6, sh, S1)
        c.rect(sx + sw, sy, 6, 2, S4)

    # Royal Velvet Crimson-and-Gold Carpet Runner Flowing Down the Center of the Grand Staircase!
    c.poly([(194, 150), (238, 150), (254, 180), (178, 180)], CR1)
    c.poly([(197, 150), (235, 150), (249, 180), (183, 180)], CR2)
    # Gold braided border along carpet edges
    c.line(195, 150, 180, 180, G2, 1)
    c.line(237, 150, 252, 180, G2, 1)

    # Twin Ornate Carved Stone Fire Brazier Pedestals Flanking the Portal Steps (x=144 & x=276)
    for bx in (144, 276):
        c.rect(bx, 132, 12, 20, S2)
        c.rect(bx, 132, 3, 20, S4)
        c.rect(bx - 2, 128, 16, 4, S3)
        c.rect(bx - 2, 128, 16, 1, G2)
        c.rect(bx - 3, 123, 18, 5, "#1e1b2e")
        c.rect(bx - 2, 124, 16, 2, G1)
        c.rect(bx, 122, 12, 2, "#f97316")  # Glowing embers bed

    # Outer Carved Stone Lantern Pillars flanking the approach (x=72 & x=348)
    for lx in (72, 348):
        c.rect(lx, 138, 10, 18, S2)
        c.rect(lx, 138, 3, 18, S4)
        c.rect(lx - 1, 134, 12, 4, S3)
        c.rect(lx + 1, 126, 8, 8, K)
        c.rect(lx + 2, 127, 6, 6, "#facc15")
        c.rect(lx + 3, 128, 4, 4, "#fefce8")
        c.poly([(lx - 2, 126), (lx + 5, 121), (lx + 12, 126)], S3)

    # =========================================================================
    # 6. HOLIDAY-SYNCED CATHEDRAL DECORATIONS
    # =========================================================================
    if holiday == "christmas":
        # Twinkling fairy lights draped gracefully along battlements & arch cornice
        lcols = ["#f43f5e", "#facc15", "#4ade80", "#38bdf8"]
        for i, lx in enumerate(range(64, 368, 12)):
            if 152 < lx < 280:
                ly = 56
            elif 102 <= lx <= 148 or 284 <= lx <= 330:
                ly = 49
            else:
                ly = 69
            c.rect(lx, ly, 2, 2, lcols[i % 4])
    elif holiday == "independence":
        bunt = ["#2563eb", "#dc2626", "#facc15", "#ffffff"]
        for i, lx in enumerate(range(126, 304, 12)):
            c.rect(lx, 58, 6, 3, bunt[i % 4])
    elif holiday == "halloween":
        # Glowing pumpkins on outer staircase balustrades
        for jx in (134, 288):
            c.rect(jx, 148, 9, 8, "#ea580c")
            c.rect(jx + 3, 146, 3, 2, "#16a34a")
            c.px(jx + 2, 150, "#fef08a")
            c.px(jx + 6, 150, "#fef08a")
            c.rect(jx + 2, 153, 5, 1, "#fef08a")


def build_gothic_border(border_col: str, corner_col: str) -> str:
    """Renders an ornate carved medieval obsidian, antique-gold & amethyst Gothic border."""
    h = SVG_H
    lines = ['    <!-- Ornate Medieval Gothic Carved Stone and Gilded Gold Outer Frame -->']
    lines.extend([
        f'    <rect x="1" y="1" width="878" height="7" fill="#141122" />',
        f'    <rect x="1" y="{h - 8}" width="878" height="7" fill="#141122" />',
        f'    <rect x="1" y="1" width="7" height="{h - 2}" fill="#141122" />',
        f'    <rect x="872" y="1" width="7" height="{h - 2}" fill="#141122" />',

        # Dual gilded medieval gold + holiday accent outer rails
        f'    <rect x="12" y="2" width="856" height="2" fill="#ca8a04" />',
        f'    <rect x="12" y="5" width="856" height="2" fill="{border_col}" fill-opacity="0.85" />',
        f'    <rect x="12" y="{h - 4}" width="856" height="2" fill="#ca8a04" />',
        f'    <rect x="12" y="{h - 7}" width="856" height="2" fill="{border_col}" fill-opacity="0.85" />',

        f'    <rect x="2" y="12" width="2" height="{h - 24}" fill="#ca8a04" />',
        f'    <rect x="5" y="12" width="2" height="{h - 24}" fill="{border_col}" fill-opacity="0.85" />',
        f'    <rect x="876" y="12" width="2" height="{h - 24}" fill="#ca8a04" />',
        f'    <rect x="873" y="12" width="2" height="{h - 24}" fill="{border_col}" fill-opacity="0.85" />',
    ])

    # Medieval gold filigree studs along top & bottom rails
    for x in range(56, 836, 64):
        lines.append(f'    <rect x="{x}" y="2" width="12" height="2" fill="#facc15" />')
        lines.append(f'    <rect x="{x + 5}" y="1" width="2" height="4" fill="#fef08a" />')
        lines.append(f'    <rect x="{x}" y="{h - 4}" width="12" height="2" fill="#facc15" />')
        lines.append(f'    <rect x="{x + 5}" y="{h - 5}" width="2" height="4" fill="#fef08a" />')

    # Ornate Royal Corner Medallions with Holiday Corner Gem
    for cx, cy in [(1, 1), (867, 1), (1, h - 13), (867, h - 13)]:
        lines.append(f'    <rect x="{cx}" y="{cy}" width="12" height="12" fill="#090714" />')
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

    canvas = PixelCanvas(GW, GH)
    paint_cathedral_citadel(canvas, hol_key)
    citadel_svg = canvas.to_rle_svg(OX, OY, PX, indent="    ")

    border_svg = build_gothic_border(border, corner)

    # Blazing animated fire brazier flames flanking the grand portal steps (x=144 & x=276 -> svg 296 & 560)
    flame_l = grid_to_rects(BRAZIER_FLAME_GRID, BRAZIER_FLAME_PAL, ox=299, oy=266, px=2)
    flame_r = grid_to_rects(BRAZIER_FLAME_GRID, BRAZIER_FLAME_PAL, ox=563, oy=266, px=2)

    # Sir Saba — Armored Pixel Saba Banana Knight standing heroically on the royal carpet!
    knight_svg = grid_to_rects(SIR_SABA_GRID, KNIGHT_PALETTE, ox=398, oy=268, px=3)

    # Holiday-specific animated celestial/portal accent (e.g. Pasko Parol suspended in the Gothic arch!)
    holiday_overlay = ""
    if hol_key == "christmas":
        parol_svg = grid_to_rects(PAROL_GRID, PAROL_PAL, ox=424, oy=198, px=3)
        holiday_overlay = f'''    <!-- Glowing Pasko Parol Star Lantern Suspended in the Cathedral Arch -->
    <rect x="439" y="190" width="2" height="10" fill="#facc15" />
    <g class="parolGlow">
{parol_svg}
    </g>
    <!-- Soft Falling Starlight Snowflakes -->
    <g class="snowFall" fill="#fefce8" fill-opacity="0.75">
      <rect x="64" y="64" width="2" height="2" /><rect x="172" y="88" width="3" height="3" />
      <rect x="330" y="54" width="2" height="2" /><rect x="546" y="72" width="2" height="2" />
      <rect x="698" y="60" width="3" height="3" /><rect x="812" y="96" width="2" height="2" />
      <rect x="112" y="138" width="2" height="2" /><rect x="762" y="142" width="2" height="2" />
    </g>'''
    elif hol_key == "new_year":
        holiday_overlay = '''    <!-- New Year Golden & Cyan Starburst Fireworks Over Citadel Spires -->
    <g class="tw1" fill="#facc15">
      <rect x="86" y="76" width="4" height="4" fill="#ffffff" />
      <rect x="72" y="76" width="4" height="4" /><rect x="100" y="76" width="4" height="4" />
      <rect x="86" y="62" width="4" height="4" /><rect x="86" y="90" width="4" height="4" />
    </g>
    <g class="tw2" fill="#38bdf8">
      <rect x="790" y="72" width="4" height="4" fill="#ffffff" />
      <rect x="776" y="72" width="4" height="4" /><rect x="804" y="72" width="4" height="4" />
      <rect x="790" y="58" width="4" height="4" /><rect x="790" y="86" width="4" height="4" />
    </g>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SVG_W} {SVG_H}" width="{SVG_W}" height="{SVG_H}" role="img" aria-label="Welcome to Pinakro's Realm — Grand Mystical Medieval Cathedral Entrance Gate">
  <defs>
    <linearGradient id="citadelSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#050412" />
      <stop offset="36%" stop-color="#110b2e" />
      <stop offset="72%" stop-color="#281652" />
      <stop offset="92%" stop-color="#4c1d59" />
      <stop offset="100%" stop-color="#6b2b4a" />
    </linearGradient>
    <radialGradient id="astralMoonGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fef9c3" stop-opacity="0.58" />
      <stop offset="35%" stop-color="#c084fc" stop-opacity="0.28" />
      <stop offset="70%" stop-color="#6b21a8" stop-opacity="0.10" />
      <stop offset="100%" stop-color="#110b2e" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="portalRadiance" cx="50%" cy="62%" r="55%">
      <stop offset="0%" stop-color="#fef9c3" stop-opacity="0.88" />
      <stop offset="28%" stop-color="#facc15" stop-opacity="0.52" />
      <stop offset="56%" stop-color="#a855f7" stop-opacity="0.42" />
      <stop offset="85%" stop-color="#3b0764" stop-opacity="0.30" />
      <stop offset="100%" stop-color="#0a0618" stop-opacity="0.95" />
    </radialGradient>
    <radialGradient id="brazierLight" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fde047" stop-opacity="0.58" />
      <stop offset="48%" stop-color="#f97316" stop-opacity="0.22" />
      <stop offset="100%" stop-color="#110b2e" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="godRay" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0%" stop-color="#facc15" stop-opacity="0.24" />
      <stop offset="45%" stop-color="#c084fc" stop-opacity="0.12" />
      <stop offset="100%" stop-color="#c084fc" stop-opacity="0" />
    </linearGradient>
    <clipPath id="realmClip">
      <rect x="8" y="40" width="864" height="360" />
    </clipPath>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes knightIdle {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-3px); }}
      }}
      @keyframes brazierFlicker {{
        0%, 100% {{ transform: translateY(0px) scaleY(1); opacity: 1; }}
        50% {{ transform: translateY(-2px) scaleY(1.16); opacity: 0.86; }}
      }}
      @keyframes ringSpinCW {{
        from {{ transform: rotate(0deg); }}
        to {{ transform: rotate(360deg); }}
      }}
      @keyframes ringSpinCCW {{
        from {{ transform: rotate(360deg); }}
        to {{ transform: rotate(0deg); }}
      }}
      @keyframes emberRise {{
        0% {{ transform: translateY(24px); opacity: 0; }}
        25% {{ opacity: 0.95; }}
        80% {{ opacity: 0.7; }}
        100% {{ transform: translateY(-36px); opacity: 0; }}
      }}
      @keyframes twinkle {{
        0%, 100% {{ opacity: 0.95; }}
        50% {{ opacity: 0.28; }}
      }}
      @keyframes bubbleFloat {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-3px); }}
      }}
      @keyframes promptBlink {{
        0%, 58% {{ opacity: 1; }}
        59%, 100% {{ opacity: 0.42; }}
      }}
      @keyframes snowDrift {{
        0% {{ transform: translate(0px, -14px); opacity: 0; }}
        20% {{ opacity: 0.85; }}
        85% {{ opacity: 0.7; }}
        100% {{ transform: translate(12px, 34px); opacity: 0; }}
      }}
      @keyframes statusDot {{
        0%, 49% {{ fill: #facc15; }}
        50%, 100% {{ fill: #c084fc; }}
      }}

      .sirSaba {{ animation: knightIdle 1.8s steps(2, end) infinite; }}
      .flameA {{ animation: brazierFlicker 0.65s steps(2, end) infinite; transform-box: fill-box; transform-origin: bottom; }}
      .flameB {{ animation: brazierFlicker 0.80s steps(2, end) -0.3s infinite; transform-box: fill-box; transform-origin: bottom; }}
      .portalRing1 {{ animation: ringSpinCW 22s linear infinite; transform-origin: 440px 278px; }}
      .portalRing2 {{ animation: ringSpinCCW 16s linear infinite; transform-origin: 440px 278px; }}
      .astralRing {{ animation: ringSpinCW 48s linear infinite; transform-origin: 440px 104px; }}
      .ember1 {{ animation: emberRise 3.4s linear infinite; }}
      .ember2 {{ animation: emberRise 4.2s linear -1.5s infinite; }}
      .ember3 {{ animation: emberRise 3.8s linear -2.6s infinite; }}
      .tw1 {{ animation: twinkle 2.0s steps(2, end) infinite; }}
      .tw2 {{ animation: twinkle 2.8s steps(2, end) -0.9s infinite; }}
      .parolGlow {{ animation: twinkle 2.2s ease-in-out infinite; }}
      .greetingBubble {{ animation: bubbleFloat 2.4s ease-in-out infinite; }}
      .scrollHint {{ animation: promptBlink 1.8s steps(1, end) infinite; }}
      .snowFall {{ animation: snowDrift 5.5s linear infinite; }}
      .gateLed {{ animation: statusDot 2.0s steps(1, end) infinite; }}
    </style>
  </defs>

  <!-- Crisp dark outer contrast halo for GitHub Light Mode -->
  <rect x="0" y="0" width="{SVG_W}" height="{SVG_H}" fill="#0d1117" />

  <!-- Clipped Grand Mystical Medieval Citadel Panorama -->
  <g clip-path="url(#realmClip)">
    <!-- Radiant Twilight Celestial Sky -->
    <rect x="8" y="40" width="864" height="360" fill="url(#citadelSky)" />

    <!-- Ethereal Mystical God-Rays Streaming Skyward Behind the Grand Citadel -->
    <polygon points="340,340 210,40 310,40 420,340" fill="url(#godRay)" />
    <polygon points="400,340 400,40 480,40 480,340" fill="url(#godRay)" />
    <polygon points="460,340 570,40 670,40 540,340" fill="url(#godRay)" />

    <!-- Giant Luminous Astral Moon Halo & Rotating Celestial Astrolabe Ring Behind Citadel -->
    <circle cx="440" cy="104" r="118" fill="url(#astralMoonGlow)" />
    <g class="astralRing" opacity="0.42">
      <circle cx="440" cy="104" r="88" fill="none" stroke="#facc15" stroke-width="1.5" stroke-dasharray="6 8" />
      <circle cx="440" cy="104" r="72" fill="none" stroke="#c084fc" stroke-width="1.5" stroke-dasharray="3 7" />
    </g>

    <!-- Glowing Swirling Mystical Portal Inside the Pointed Gothic Archway (seen through arch opening!) -->
    <rect x="306" y="184" width="268" height="162" fill="url(#portalRadiance)" />
    <g class="portalRing1" opacity="0.68">
      <circle cx="440" cy="278" r="64" fill="none" stroke="#fef08a" stroke-width="2" stroke-dasharray="8 6" />
      <circle cx="440" cy="278" r="46" fill="none" stroke="#e9d5ff" stroke-width="1.5" stroke-dasharray="4 6" />
    </g>
    <g class="portalRing2" opacity="0.58">
      <circle cx="440" cy="278" r="55" fill="none" stroke="#c084fc" stroke-width="1.5" stroke-dasharray="10 5" />
    </g>

    <!-- Crisp HD Pixel-Art Cathedral Citadel, 4 Spires, Flying Buttresses, Stained Glass & Grand Stairs -->
    <g shape-rendering="crispEdges">
      <!-- Twinkling Mystical Twilight Stars & 4-Point Diamond Glints -->
      <rect x="44" y="56" width="3" height="3" fill="#fef08a" class="tw1" />
      <rect x="114" y="72" width="2" height="2" fill="#e0f2fe" class="tw2" />
      <rect x="208" y="58" width="2" height="2" fill="#c084fc" class="tw1" />
      <rect x="668" y="56" width="3" height="3" fill="#fef08a" class="tw2" />
      <rect x="762" y="68" width="2" height="2" fill="#ffffff" class="tw1" />
      <rect x="832" y="84" width="3" height="3" fill="#c084fc" class="tw2" />
      <g class="tw1" fill="#fef08a">
        <rect x="82" y="84" width="2" height="10" /><rect x="78" y="88" width="10" height="2" />
        <rect x="82" y="88" width="2" height="2" fill="#ffffff" />
      </g>
      <g class="tw2" fill="#c084fc">
        <rect x="794" y="92" width="2" height="10" /><rect x="790" y="96" width="10" height="2" />
        <rect x="794" y="96" width="2" height="2" fill="#ffffff" />
      </g>

      <!-- Pixel-Art Cathedral Citadel & Grand Staircase -->
{citadel_svg}

      <!-- Rising Arcane Golden-Violet Magic Embers Inside the Mystical Portal -->
      <rect x="358" y="294" width="4" height="4" fill="#fef08a" class="ember1" />
      <rect x="386" y="274" width="3" height="3" fill="#c084fc" class="ember2" />
      <rect x="492" y="286" width="4" height="4" fill="#facc15" class="ember3" />
      <rect x="524" y="268" width="3" height="3" fill="#e9d5ff" class="ember1" />
      <rect x="440" y="250" width="3" height="3" fill="#ffffff" class="ember2" />

      <!-- Holiday Overlay (Pasko Parol / New Year Fireworks) -->
{holiday_overlay}
    </g>

    <!-- Warm Amber Fire Brazier Glow Halos -->
    <circle cx="308" cy="276" r="46" fill="url(#brazierLight)" class="tw1" />
    <circle cx="572" cy="276" r="46" fill="url(#brazierLight)" class="tw2" />

    <g shape-rendering="crispEdges">
      <!-- Blazing Animated Stone Brazier Flames -->
      <g class="flameA">
{flame_l}
      </g>
      <g class="flameB">
{flame_r}
      </g>

      <!-- Ornate Medieval Carved Gilded-Scroll Welcome Plaque Above the Cathedral Arch -->
      <!-- Stepped Gothic Wing Brackets -->
      <rect x="294" y="66" width="10" height="30" fill="#18122b" stroke="#ca8a04" stroke-width="1.5" />
      <rect x="576" y="66" width="10" height="30" fill="#18122b" stroke="#ca8a04" stroke-width="1.5" />
      <rect x="288" y="75" width="6" height="12" fill="#ca8a04" />
      <rect x="586" y="75" width="6" height="12" fill="#ca8a04" />
      <!-- Central Illuminated Obsidian-Gold Plaque -->
      <rect x="304" y="52" width="272" height="58" fill="#0b0818" fill-opacity="0.94" stroke="#facc15" stroke-width="2" />
      <rect x="309" y="57" width="262" height="48" fill="none" stroke="#7e22ce" stroke-width="1.5" />
      <!-- Crown Crest Studs -->
      <rect x="416" y="45" width="48" height="9" fill="#0b0818" stroke="#facc15" stroke-width="1.5" />
      <rect x="434" y="47" width="12" height="5" fill="#a855f7" />
      <rect x="438" y="48" width="4" height="3" fill="#ffffff" />
      <!-- Ornate Gold Corner Rivets -->
      <rect x="309" y="57" width="5" height="5" fill="#facc15" />
      <rect x="566" y="57" width="5" height="5" fill="#facc15" />
      <rect x="309" y="100" width="5" height="5" fill="#facc15" />
      <rect x="566" y="100" width="5" height="5" fill="#facc15" />

      <!-- Sir Saba — Armored Pixel Banana Knight Greeting Visitors on the Royal Carpet! -->
      <g class="sirSaba">
{knight_svg}
      </g>

      <!-- Ornate Medieval Parchment Speech Scroll Beside Sir Saba -->
      <g class="greetingBubble">
        <rect x="444" y="236" width="116" height="22" fill="#0d0a1a" stroke="#facc15" stroke-width="1.5" />
        <rect x="447" y="239" width="110" height="16" fill="none" stroke="#6b21a8" stroke-width="1" />
        <rect x="456" y="258" width="6" height="4" fill="#facc15" />
        <rect x="458" y="256" width="4" height="4" fill="#0d0a1a" />
      </g>
    </g>
  </g>

  <g shape-rendering="crispEdges">
    <!-- Medieval Terminal Title Bar -->
    <rect x="8" y="8" width="864" height="30" fill="#120c22" />
    <rect x="8" y="38" width="864" height="2" fill="#ca8a04" />
    <rect x="20" y="17" width="12" height="12" fill="#dc2626" />
    <rect x="40" y="17" width="12" height="12" fill="#facc15" />
    <rect x="60" y="17" width="12" height="12" fill="#a855f7" />
    <rect x="748" y="19" width="8" height="8" class="gateLed" />

    <!-- Ornate Medieval Gothic Carved Stone and Gilded Gold Outer Frame -->
{border_svg}
  </g>

  <!-- Title Bar Text -->
  <text x="86" y="28" class="mono" font-size="12.5" font-weight="700" fill="#e9d5ff">pinakro@adnu:~/citadel — ./enter_realm.sh</text>
  <text x="858" y="28" text-anchor="end" class="mono" font-size="11.5" font-weight="800" fill="{tag_col}">[{tag}]</text>

  <!-- Grand Royal Welcome Plaque Typography (Zero Repeated Bio!) -->
  <text x="440" y="68" text-anchor="middle" class="mono" font-size="8.6" font-weight="800" fill="#c084fc">✦ ENTER THE SANCTUM OF ✦</text>
  <text x="442" y="92" text-anchor="middle" class="mono" font-size="23" font-weight="900" letter-spacing="5" fill="#4c1d95">PINAKRO</text>
  <text x="440" y="90" text-anchor="middle" class="mono" font-size="23" font-weight="900" letter-spacing="5" fill="#fef08a">PINAKRO</text>
  <text x="440" y="102" text-anchor="middle" class="mono" font-size="7.6" font-weight="700" fill="#cbd5e1">GARDEN · RUINS · DRAGON · STYX · COSMOS · FLEET</text>

  <!-- Sir Saba Greeting Speech Text (synchronized float with scroll bubble) -->
  <text x="502" y="250" text-anchor="middle" class="mono greetingBubble" font-size="8.4" font-weight="800" fill="#fef08a">WELCOME, TRAVELER!</text>

  <!-- Grand Approach Prompt Along Royal Carpet -->
  <text x="441" y="394" text-anchor="middle" class="mono scrollHint" font-size="10.5" font-weight="800" fill="#0d0a1a">▼  DESCEND INTO THE REALM  ▼</text>
  <text x="440" y="393" text-anchor="middle" class="mono scrollHint" font-size="10.5" font-weight="800" fill="#fef08a">▼  DESCEND INTO THE REALM  ▼</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render Grand Mystical Medieval Cathedral Entrance Gate banner.svg.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(BANNER_SVG_PATH), exist_ok=True)
    with open(BANNER_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_banner_svg(args.holiday))
    hol, _ = get_theme(args.holiday)
    print(f"Rendered Grand Mystical Medieval Citadel banner.svg (holiday={hol}).")


if __name__ == "__main__":
    main()
