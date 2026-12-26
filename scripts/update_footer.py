#!/usr/bin/env python3
"""
Generates the Cozy RPG Campfire "Save Point" Finale + Integrated Tmux Status Bar
footer SVG (assets/footer.svg), synced with holiday_themes.py:
  - Starry midnight sky over Mt. Isarog with crescent moon, twinkling stars, fireflies,
    and a distant candlelit castle citadel silhouette callback on the far hilltop
  - Crackling animated RPG bonfire with warm pulsing firelight halo, rising sparks,
    and Sir Saba's enchanted runeblade planted upright beside the flames
  - Resting Sir Saba Banana Knight seated on a mossy oak log sipping warm Bicol coffee
    (knight helmet set beside him) & curled sleeping Ginger Tabby Cat with floating Zzz
  - Warm lantern-lit adventurer's canvas tent, mossy camp signpost with hovering golden
    JRPG Save Crystal, and classic obsidian-gold "PROGRESS SAVED" dialogue banner
  - Integrated holiday-synced tmux project status bar tucked cleanly along the bottom rail
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, get_theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOOTER_SVG_PATH = os.path.join(ROOT, "assets", "footer.svg")

SVG_W = 880
SVG_H = 248
# Logical pixel grid for campsite panorama (px=2 -> 864x196 inside y=8..204)
GW = 432
GH = 98
PX = 2
OX = 8
OY = 8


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
                    xs.append(x1 + (yc - y1) / (y2 - y1) * (x2 - x1))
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


# Crackling Campfire Flame Sprite (13x12 at px=2 -> 26x24px)
FLAME_PAL = {
    "W": "#ffffff",
    "Y": "#fef08a",
    "A": "#facc15",
    "O": "#f97316",
    "R": "#dc2626",
}
FLAME_GRID = [
    "......R......",
    ".....ROR.....",
    "....ROAOR....",
    "...ROAYOOR...",
    "..ROAAYAOOR..",
    "..OAAYYAAOR..",
    ".ROAYWWYAAOR.",
    ".OAAYWWYYAOO.",
    ".OAYWWWWYYAO.",
    "..OAYWWYYAO..",
    "...OOAAYOO...",
    "....OOOOO....",
]

# Resting Sir Saba Banana Knight Seated on Campfire Log with Coffee Mug (17x17 at px=2 -> 34x34px)
REST_SABA_PAL = {
    "K": "#07090f",
    "G": "#84cc16",
    "g": "#4d7c0f",
    "H": "#fef08a",
    "Y": "#facc15",
    "S": "#eab308",
    "D": "#ca8a04",
    "P": "#2563eb",  # royal sapphire cape wrapped cozily around shoulders
    "p": "#1e3a8a",
    "L": "#93c5fd",
    "W": "#f8fafc",  # ceramic coffee mug
    "C": "#78350f",  # hot Bicol coffee
    "e": "#111827",  # happy closed resting eyes
    "b": "#5c3a1e",
}
REST_SABA_GRID = [
    "......KKK........",
    ".....KGgK........",
    ".....KHYK........",
    "....KHHYYK.......",
    "...KHHYeYYK......",
    "...KHHYYYeK......",
    "..KKLPPYYPK......",
    ".KLPPpKHYPK.KKK..",
    ".KLPppKHYPKKWWCK.",
    ".KLPppKYYPKKWWWK.",
    ".KPpppKYSPKKWWK..",
    "..KPppKYSSPKKK...",
    "..KKppKYYSSK.....",
    "....KKKYYDDK.....",
    "......KbbKKbK....",
    "......KKKKKKK....",
]

# Curled Sleeping Ginger Tabby Cat Beside the Warm Campfire (16x10 at px=2 -> 32x20px)
CAT_PAL = {
    "K": "#090b12",
    "O": "#f97316",  # warm ginger fur
    "L": "#fdba74",  # firelit ginger rim highlight
    "D": "#c2410c",  # tabby stripes
    "W": "#fef3c7",  # cream muzzle & paws
    "P": "#fb7185",  # tiny pink nose
}
CAT_GRID = [
    "....KK..KK......",
    "...KOLKKLOK.....",
    "..KLOOOOOODKK...",
    ".KLOOWOODLOODK..",
    ".KLOOWPOOOLOODK.",
    ".KOOOKOOOOODODK.",
    "..KOOOOODLOODOK.",
    "..KWWOLLOOOOOK..",
    "...KKKKKKKKKK...",
]

# Hovering Golden JRPG Save Crystal Diamond (9x13 at px=2 -> 18x26px)
CRYSTAL_PAL = {
    "K": "#1e1b4b",
    "W": "#ffffff",
    "H": "#fef9c3",
    "Y": "#facc15",
    "A": "#f59e0b",
    "C": "#38bdf8",
}
CRYSTAL_GRID = [
    "....K....",
    "...KHK...",
    "..KHWYK..",
    ".KHWYYAK.",
    "KHWYYYAAK",
    "KHYWWYAAK",
    "KYYYYAAAK",
    ".KYYAAAK.",
    "..KYAAK..",
    "...KAK...",
    "....K....",
]


def paint_campsite_scene(c: PixelCanvas, holiday: str):
    """Paints a 432x98 cozy RPG starlit campsite under Mt. Isarog:
    - Distant Mt. Isarog volcanic ridge & glowing castle citadel silhouette callback
    - Deep moonlit pine forest framing both sides of the grassy clearing
    - Mossy stone campfire ring with charred oak logs & glowing ember bed
    - Fallen oak seating log (with Sir Saba's discarded knight helm resting on the left)
    - Enchanted runeblade planted upright into the earth beside the fire
    - Lantern-lit adventurer's canvas A-frame tent with guy ropes & wooden camp crate
    - Mossy wooden Save Point signpost with warm hanging camp lantern
    """
    K = "#070912"
    # Night forest & meadow palette
    T0 = "#071018"
    T1 = "#0d1f26"
    T2 = "#153238"
    G0 = "#0b1a16"
    G1 = "#122b20"
    G2 = "#1d422d"
    G3 = "#2e613c"
    # Warm firelit ground grass rings near campfire
    F1 = "#2d3b22"
    F2 = "#474a22"
    F3 = "#6b5424"
    # Wood & leather palette
    W0 = "#291509"
    W1 = "#4a2511"
    W2 = "#713b1c"
    W3 = "#9a5528"
    W4 = "#c2783e"
    # Stone palette
    S0 = "#1c2233"
    S1 = "#354059"
    S2 = "#5b6a8c"
    S3 = "#8b9bbf"

    # =========================================================================
    # 1. DISTANT MT. ISAROG VOLCANIC HORIZON & FAR CASTLE CITADEL SILHOUETTE
    # =========================================================================
    c.poly([
        (0, 74), (36, 56), (82, 48), (134, 58), (192, 42), (222, 34),
        (256, 44), (316, 56), (368, 46), (412, 58), (432, 68), (432, 98), (0, 98)
    ], "#0e152d")
    # Subtle moonlit eastern volcanic ridge highlight
    c.line(222, 34, 256, 44, "#23335e", 1)
    c.line(368, 46, 412, 58, "#23335e", 1)

    # Distant Callback Silhouette of Pinakro's Castle Citadel perched on the left ridge (x=66..96)!
    c.rect(72, 40, 18, 12, "#131c38")
    c.rect(68, 34, 6, 18, "#162242")
    c.rect(88, 34, 6, 18, "#162242")
    c.rect(78, 36, 6, 6, "#1a284d")
    # Tiny warm candlelit castle windows glowing across the valley!
    c.px(70, 40, "#facc15")
    c.px(90, 40, "#facc15")
    c.rect(80, 43, 2, 3, "#f59e0b")

    # =========================================================================
    # 2. MOONLIT PINE FOREST FRAMING BOTH SIDES OF THE CLEARING
    # =========================================================================
    # Background misty forest belt
    for tx in range(0, 432, 9):
        if 148 <= tx <= 292:
            th = 10 + ((tx * 7) % 6)
        else:
            th = 20 + ((tx * 13) % 18)
        ty = 72 - th
        c.poly([(tx - 5, 74), (tx + 3, ty), (tx + 11, 74)], T0)
        c.poly([(tx + 2, 74), (tx + 3, ty + 2), (tx + 7, 74)], T1)

    # Taller foreground pine trees framing far-left (x=0..110) & far-right (x=334..432)
    fg_trees = [
        (10, 32, 16), (30, 38, 14), (52, 44, 13), (84, 48, 12), (108, 52, 11),
        (338, 50, 11), (362, 44, 13), (388, 36, 15), (414, 30, 17),
    ]
    for tx, ty, half_w in fg_trees:
        # Dark trunk
        c.rect(tx - 2, 68, 4, 10, W0)
        # 3 tiered pixel pine boughs
        for tier in range(3):
            tw = int(half_w * (0.55 + tier * 0.24))
            y_top = ty + tier * 10
            y_bot = y_top + 16
            c.poly([(tx - tw, y_bot), (tx, y_top), (tx + tw, y_bot)], T1)
            c.poly([(tx, y_top), (tx + tw - 1, y_bot), (tx + 1, y_bot)], T2)

    # =========================================================================
    # 3. COZY GRASSY CAMPGROUND MEADOW & WARM FIRELIT CLEARING
    # =========================================================================
    c.rect(0, 72, 432, 26, G0)
    c.rect(0, 72, 432, 3, G1)
    # Warm circular pools of campfire light cast across the clearing meadow (centered at x=216, y=83)
    c.ellipse(216, 84, 94, 14, G1)
    c.ellipse(216, 84, 70, 11, F1)
    c.ellipse(216, 84, 46, 8, F2)
    c.ellipse(216, 84, 24, 5, F3)

    # Tiny mossy pebbles & grass blades scattered across the meadow
    for gx in range(12, 420, 17):
        gy = 76 + ((gx * 7) % 18)
        col = G3 if abs(gx - 216) < 90 else G2
        c.rect(gx, gy, 2, 1, col)
        c.px(gx + 1, gy - 1, col)

    # =========================================================================
    # 4. ADVENTURER'S LANTERN-LIT CANVAS TENT & CAMP CRATE (Right Clearing, x=284..346)
    # =========================================================================
    # Tent guy ropes staked into the grass
    c.line(284, 78, 294, 52, "#64748b", 1)
    c.line(348, 78, 336, 52, "#64748b", 1)
    # Back roof slope (deep olive canvas)
    c.poly([(290, 77), (314, 46), (344, 77)], "#1f3a2c")
    # Front warm firelit canvas wall slope
    c.poly([(290, 77), (314, 46), (324, 77)], "#2f5741")
    c.line(290, 77, 314, 46, "#659b76", 1)  # moonlit/firelit tent ridge edge
    # Open triangular tent doorway glowing warmly from an interior lantern!
    c.poly([(306, 77), (315, 55), (325, 77)], "#78350f")
    c.poly([(309, 77), (315, 60), (322, 77)], "#d97706")
    c.poly([(312, 77), (315, 66), (319, 77)], "#fef08a")
    # Wooden ridge pole & rolled back canvas flaps
    c.rect(314, 44, 2, 12, W2)
    c.line(314, 55, 305, 77, "#94a3b8", 1)
    c.line(316, 55, 326, 77, "#94a3b8", 1)

    # Small wooden adventurer supply crate & rolled blanket beside tent (x=270..285)
    c.rect(272, 71, 12, 8, W1)
    c.rect(273, 72, 10, 6, W2)
    c.line(273, 72, 282, 77, W1, 1)
    c.rect(272, 71, 12, 1, W4)

    # =========================================================================
    # 5. MOSSY SAVE-POINT WOODEN SIGNPOST & CAMP LANTERN POLE (Left Clearing, x=122..148)
    # =========================================================================
    # Wooden camp signpost (x=136, y=54..80)
    c.rect(135, 56, 3, 24, W1)
    c.rect(135, 56, 1, 24, W3)
    # Angled wooden arrow plaque pointing right toward the campfire
    c.rect(128, 59, 17, 6, W2)
    c.rect(128, 59, 17, 1, W4)
    c.rect(128, 64, 17, 1, W0)
    c.rect(130, 61, 12, 1, "#fef08a")  # tiny engraved rune line on sign
    # Moss tuft on top of signpost
    c.rect(134, 55, 5, 2, G3)

    # =========================================================================
    # 6. MOSSY OAK SEATING LOG, SIR SABA'S RESTING HELM & PLANTED RUNEBLADE
    # =========================================================================
    # Thick fallen oak log on left of campfire (x=154..194, y=76..84)
    c.rect(156, 77, 36, 7, W1)
    c.rect(156, 77, 36, 2, W3)
    c.rect(156, 79, 36, 2, W2)
    c.rect(156, 83, 36, 1, W0)
    # Cut log end rings (left face)
    c.ellipse(156, 80, 2, 3, W4)
    c.px(156, 80, W1)
    # Green moss patches on log
    c.rect(162, 76, 5, 2, G3)

    # Sir Saba's Gleaming Steel Knight Helmet & Red Plume resting peacefully on the left end of the log (x=158..168, y=70..77)!
    c.rect(161, 69, 4, 2, "#dc2626")   # red helm plume
    c.rect(160, 71, 7, 6, "#cbd5e1")   # gleaming steel helm
    c.rect(160, 71, 7, 2, "#f8fafc")
    c.rect(161, 73, 5, 2, "#334155")   # dark visor slit
    c.rect(160, 76, 7, 1, "#64748b")

    # Enchanted Runeblade Planted Upright in the Earth Beside the Bonfire! (x=200, y=58..81)
    # Classic JRPG / Bonfire coiled sword homage!
    c.rect(200, 66, 2, 15, "#e2e8f0")  # gleaming vertical blade
    c.rect(200, 66, 1, 15, "#38bdf8")  # subtle cyan arcane rune edge
    c.rect(197, 64, 8, 2, "#facc15")   # golden crossguard
    c.rect(200, 60, 2, 4, "#78350f")   # leather grip
    c.rect(199, 58, 4, 2, "#fef08a")   # golden pommel gem

    # =========================================================================
    # 7. CAMPFIRE STONE RING, CROSSED OAK LOGS & GLOWING EMBER BED (cx=216, y=82)
    # =========================================================================
    # Back stones of fire pit ring
    for sx, sy in [(206, 80), (211, 79), (218, 79), (224, 80)]:
        c.ellipse(sx, sy, 3, 2, S1)
        c.px(sx, sy - 1, S2)
    # Stacked charred campfire oak logs
    c.line(208, 84, 224, 80, W1, 3)
    c.line(208, 80, 224, 84, W2, 3)
    c.line(210, 82, 222, 82, "#ea580c", 2)  # hot glowing coals
    c.rect(213, 81, 6, 2, "#fef08a")        # white-hot ember core
    # Front firelit stones of campfire ring
    for sx, sy in [(204, 83), (209, 85), (215, 86), (221, 85), (226, 83)]:
        c.ellipse(sx, sy, 3, 2, S1)
        c.rect(sx - 1, sy - 1, 3, 1, "#fdba74")  # warm firelight rim on front stones!

    # =========================================================================
    # 8. HOLIDAY-SYNCED CAMPSITE DECORATIONS
    # =========================================================================
    if holiday == "christmas":
        # Twinkling festive fairy lights strung from tent peak to camp signpost!
        lcols = ["#f43f5e", "#facc15", "#4ade80", "#38bdf8"]
        for i, lx in enumerate(range(292, 340, 8)):
            ly = 47 + abs(lx - 314) // 2
            c.rect(lx, ly, 2, 2, lcols[i % 4])
        # Tiny red Santa cap perched on the Save Point wooden signpost!
        c.rect(134, 53, 5, 2, "#dc2626")
        c.rect(135, 51, 3, 2, "#dc2626")
        c.rect(133, 55, 7, 1, "#ffffff")
        c.px(138, 52, "#ffffff")


def render_footer_svg(holiday: str | None = None) -> str:
    hol, theme = get_theme(holiday)
    border = theme["border"]
    corner = theme["corner"]
    tag_col = theme["tag_color"]
    right_label = f"AdNU · {theme['short']}" if hol != "regular" else "AdNU // ABB"

    canvas = PixelCanvas(GW, GH)
    paint_campsite_scene(canvas, hol)
    scene_svg = canvas.to_rle_svg(OX, OY, PX, indent="    ")

    # Animated crisp pixel sprites in the cozy campsite clearing
    # Campfire center: logical (216, 82) -> SVG (440, 172). Flame sits at ox=427, oy=146 (26x24px)
    flame_svg = grid_to_rects(FLAME_GRID, FLAME_PAL, ox=427, oy=146, px=2)
    # Resting Sir Saba seated on the oak log to the left of the fire (logical x=172 -> SVG ox=352, oy=132)
    saba_svg = grid_to_rects(REST_SABA_GRID, REST_SABA_PAL, ox=352, oy=132, px=2)
    # Sleeping Ginger Tabby Cat curled beside the fire on the right (logical x=238 -> SVG ox=484, oy=156)
    cat_svg = grid_to_rects(CAT_GRID, CAT_PAL, ox=484, oy=156, px=2)
    # Hovering Golden JRPG Save Crystal above the mossy signpost (logical x=136 -> SVG ox=271, oy=86)
    crystal_svg = grid_to_rects(CRYSTAL_GRID, CRYSTAL_PAL, ox=271, oy=84, px=2)

    # Optional holiday snow overlay
    holiday_fx = ""
    if hol == "christmas":
        holiday_fx = '''    <!-- Gentle Falling Pasko Starlight Snow -->
    <g shape-rendering="crispEdges" class="snowFall" fill="#fefce8" fill-opacity="0.72">
      <rect x="62" y="28" width="2" height="2" /><rect x="174" y="42" width="3" height="3" />
      <rect x="336" y="24" width="2" height="2" /><rect x="556" y="34" width="2" height="2" />
      <rect x="708" y="26" width="3" height="3" /><rect x="822" y="46" width="2" height="2" />
    </g>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SVG_W} {SVG_H}" width="{SVG_W}" height="{SVG_H}" role="img" aria-label="Cozy RPG Campfire Save Point Finale and tmux status bar footer">
  <defs>
    <linearGradient id="campSky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#040714" />
      <stop offset="45%" stop-color="#0c1530" />
      <stop offset="82%" stop-color="#18264a" />
      <stop offset="100%" stop-color="#223556" />
    </linearGradient>
    <radialGradient id="fireHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fef08a" stop-opacity="0.62" />
      <stop offset="32%" stop-color="#f97316" stop-opacity="0.30" />
      <stop offset="68%" stop-color="#dc2626" stop-opacity="0.10" />
      <stop offset="100%" stop-color="#0c1530" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="crystalHalo" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fef08a" stop-opacity="0.58" />
      <stop offset="52%" stop-color="#38bdf8" stop-opacity="0.18" />
      <stop offset="100%" stop-color="#0c1530" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="moonGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fef9c3" stop-opacity="0.48" />
      <stop offset="48%" stop-color="#93c5fd" stop-opacity="0.16" />
      <stop offset="100%" stop-color="#0c1530" stop-opacity="0" />
    </radialGradient>
    <clipPath id="campClip">
      <rect x="8" y="8" width="864" height="196" />
    </clipPath>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes fireFlicker {{
        0%, 100% {{ transform: translateY(0px) scaleY(1); opacity: 1; }}
        33% {{ transform: translateY(-2px) scaleY(1.12); opacity: 0.90; }}
        66% {{ transform: translateY(1px) scaleY(0.94); opacity: 0.96; }}
      }}
      @keyframes haloPulse {{
        0%, 100% {{ opacity: 0.96; transform: scale(1); }}
        50% {{ opacity: 0.72; transform: scale(0.92); }}
      }}
      @keyframes sparkRise {{
        0% {{ transform: translate(0px, 8px); opacity: 0; }}
        20% {{ opacity: 0.95; }}
        80% {{ opacity: 0.70; }}
        100% {{ transform: translate(10px, -44px); opacity: 0; }}
      }}
      @keyframes crystalHover {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-5px); }}
      }}
      @keyframes steamDrift {{
        0% {{ transform: translate(0px, 2px); opacity: 0; }}
        35% {{ opacity: 0.75; }}
        100% {{ transform: translate(4px, -14px); opacity: 0; }}
      }}
      @keyframes zzzFloat {{
        0% {{ transform: translate(0px, 0px); opacity: 0; }}
        25% {{ opacity: 0.92; }}
        80% {{ opacity: 0.75; }}
        100% {{ transform: translate(8px, -16px); opacity: 0; }}
      }}
      @keyframes firefly {{
        0%, 100% {{ transform: translate(0px, 0px); opacity: 0.25; }}
        50% {{ transform: translate(8px, -6px); opacity: 0.98; }}
      }}
      @keyframes twinkle {{
        0%, 100% {{ opacity: 0.95; }}
        50% {{ opacity: 0.28; }}
      }}
      @keyframes snowDrift {{
        0% {{ transform: translate(0px, -12px); opacity: 0; }}
        20% {{ opacity: 0.85; }}
        85% {{ opacity: 0.65; }}
        100% {{ transform: translate(10px, 34px); opacity: 0; }}
      }}
      @keyframes ledPulse {{
        0%, 100% {{ fill: {border}; }}
        50% {{ fill: {corner}; }}
      }}

      .flame {{ animation: fireFlicker 0.62s steps(2, end) infinite; transform-box: fill-box; transform-origin: bottom; }}
      .glowPulse {{ animation: haloPulse 1.8s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
      .spark1 {{ animation: sparkRise 2.6s linear infinite; }}
      .spark2 {{ animation: sparkRise 3.2s linear -1.1s infinite; }}
      .spark3 {{ animation: sparkRise 2.9s linear -2.0s infinite; }}
      .saveCrystal {{ animation: crystalHover 2.4s ease-in-out infinite; }}
      .coffeeSteam {{ animation: steamDrift 2.2s linear infinite; }}
      .zzz1 {{ animation: zzzFloat 2.8s linear infinite; }}
      .zzz2 {{ animation: zzzFloat 2.8s linear -1.4s infinite; }}
      .fly1 {{ animation: firefly 3.2s ease-in-out infinite; }}
      .fly2 {{ animation: firefly 4.0s ease-in-out -1.5s infinite; }}
      .tw1 {{ animation: twinkle 2.0s steps(2, end) infinite; }}
      .tw2 {{ animation: twinkle 2.9s steps(2, end) -0.9s infinite; }}
      .snowFall {{ animation: snowDrift 5.6s linear infinite; }}
      .led {{ animation: ledPulse 2.0s steps(2, end) infinite; }}
    </style>
  </defs>

  <!-- Crisp dark outer contrast halo for GitHub Light Mode -->
  <rect x="0" y="0" width="{SVG_W}" height="{SVG_H}" fill="#0d1117" />

  <!-- Clipped Cozy RPG Campfire Save Point Panorama (y=8..204) -->
  <g clip-path="url(#campClip)">
    <!-- Starlit Night Sky Backdrop -->
    <rect x="8" y="8" width="864" height="196" fill="url(#campSky)" />

    <!-- Luminous Crescent Moon Over the Night Clearing -->
    <circle cx="774" cy="48" r="46" fill="url(#moonGlow)" />
    <path d="M 780 34 A 15 15 0 1 0 786 58 A 12 12 0 1 1 780 34 Z" fill="#fef9c3" />

    <!-- Twinkling Night Stars & Distant Sky Sparkles -->
    <g shape-rendering="crispEdges">
      <rect x="44" y="24" width="2" height="2" fill="#fef08a" class="tw1" />
      <rect x="108" y="38" width="3" height="3" fill="#e0f2fe" class="tw2" />
      <rect x="182" y="22" width="2" height="2" fill="#ffffff" class="tw1" />
      <rect x="244" y="48" width="2" height="2" fill="#fef08a" class="tw2" />
      <rect x="648" y="26" width="2" height="2" fill="#e0f2fe" class="tw1" />
      <rect x="708" y="42" width="3" height="3" fill="#fef08a" class="tw2" />
      <rect x="836" y="28" width="2" height="2" fill="#ffffff" class="tw1" />
      <!-- Full Pixel Campsite Landscape -->
{scene_svg}
    </g>

    <!-- Warm Pulsing Campfire & Save Crystal Light Halos -->
    <circle cx="440" cy="166" r="96" fill="url(#fireHalo)" class="glowPulse" />
    <circle cx="280" cy="96" r="30" fill="url(#crystalHalo)" class="glowPulse" />

    <!-- Animated Pixel Sprites: Crackling Bonfire, Resting Sir Saba, Sleeping Cat & Save Crystal -->
    <g shape-rendering="crispEdges">
      <!-- Hovering Golden JRPG Save Crystal Above the Signpost -->
      <g class="saveCrystal">
{crystal_svg}
      </g>

      <!-- Crackling Campfire Flames -->
      <g class="flame">
{flame_svg}
      </g>

      <!-- Rising Glowing Fire Sparks -->
      <rect x="434" y="142" width="3" height="3" fill="#fef08a" class="spark1" />
      <rect x="446" y="138" width="2" height="2" fill="#f97316" class="spark2" />
      <rect x="440" y="132" width="3" height="3" fill="#facc15" class="spark3" />
      <rect x="428" y="146" width="2" height="2" fill="#fb923c" class="spark2" />

      <!-- Resting Sir Saba Seated on Mossy Oak Log Sipping Hot Bicol Coffee -->
{saba_svg}
      <!-- Rising Steam Wisps Above Sir Saba's Coffee Mug -->
      <g class="coffeeSteam" fill="#e2e8f0">
        <rect x="380" y="140" width="2" height="3" />
        <rect x="384" y="136" width="2" height="3" />
      </g>

      <!-- Curled Sleeping Ginger Tabby Cat Enjoying the Warm Fire -->
{cat_svg}

      <!-- Drifting Meadow Fireflies Near the Forest Trees -->
      <g class="fly1" fill="#bef264">
        <rect x="116" y="146" width="3" height="3" /><rect x="726" y="138" width="3" height="3" />
      </g>
      <g class="fly2" fill="#fef08a">
        <rect x="184" y="162" width="2" height="2" /><rect x="768" y="158" width="2" height="2" />
      </g>
    </g>

    <!-- Floating Sleep Zzz Bubbles Above the Ginger Tabby Cat -->
    <text x="506" y="150" class="mono zzz1" font-size="9" font-weight="800" fill="#bae6fd">z</text>
    <text x="514" y="142" class="mono zzz2" font-size="11" font-weight="800" fill="#e0f2fe">Z</text>

    <!-- Holiday Snow Overlay (when Pasko is active) -->
{holiday_fx}

    <!-- Classic JRPG "PROGRESS SAVED" Dialogue Box Floating in the Night Sky -->
    <g shape-rendering="crispEdges">
      <rect x="262" y="20" width="356" height="44" fill="#090e1c" fill-opacity="0.92" stroke="#facc15" stroke-width="2" />
      <rect x="266" y="24" width="348" height="36" fill="none" stroke="#3b82f6" stroke-width="1" />
      <!-- Gold Corner Rivets -->
      <rect x="266" y="24" width="4" height="4" fill="#facc15" />
      <rect x="610" y="24" width="4" height="4" fill="#facc15" />
      <rect x="266" y="56" width="4" height="4" fill="#facc15" />
      <rect x="610" y="56" width="4" height="4" fill="#facc15" />
    </g>
    <text x="440" y="38" text-anchor="middle" class="mono" font-size="10.2" font-weight="800" letter-spacing="1.2" fill="#fef08a">★  CHECKPOINT REACHED · PROGRESS SAVED  ★</text>
    <text x="440" y="54" text-anchor="middle" class="mono" font-size="9.5" font-weight="700" fill="#cbd5e1">Thanks for wandering Pinakro's Realm — safe travels!</text>
  </g>

  <!-- Integrated Holiday-Synced Tmux Project Status Bar Rail (y=204..240) -->
  <g shape-rendering="crispEdges">
    <rect x="8" y="204" width="864" height="2" fill="#ca8a04" />
    <rect x="8" y="206" width="864" height="34" fill="#0d1117" />

    <!-- [0] pinakro Powerline Badge -->
    <rect x="8" y="206" width="122" height="34" fill="{border}" />
    <rect x="130" y="212" width="6" height="22" fill="{border}" />
    <rect x="136" y="218" width="6" height="10" fill="{border}" />

    <!-- Active Project Highlight Box (1:framesight*) -->
    <rect x="150" y="210" width="106" height="26" fill="#161b22" stroke="{corner}" stroke-width="2" />

    <!-- Right AdNU Holiday Status Segment -->
    <rect x="720" y="206" width="152" height="34" fill="#131c24" />
    <rect x="718" y="206" width="2" height="34" fill="{border}" />
    <rect x="730" y="219" width="8" height="8" class="led" />

    <!-- Outer Obsidian, Gold & Holiday-Synced Pixel Frame -->
    <rect x="1" y="1" width="878" height="7" fill="#111624" />
    <rect x="1" y="240" width="878" height="7" fill="#111624" />
    <rect x="1" y="1" width="7" height="246" fill="#111624" />
    <rect x="872" y="1" width="7" height="246" fill="#111624" />

    <rect x="12" y="2" width="856" height="2" fill="#ca8a04" />
    <rect x="12" y="5" width="856" height="2" fill="{border}" fill-opacity="0.85" />
    <rect x="12" y="244" width="856" height="2" fill="#ca8a04" />
    <rect x="12" y="241" width="856" height="2" fill="{border}" fill-opacity="0.85" />
    <rect x="2" y="12" width="2" height="224" fill="#ca8a04" />
    <rect x="5" y="12" width="2" height="224" fill="{border}" fill-opacity="0.85" />
    <rect x="876" y="12" width="2" height="224" fill="#ca8a04" />
    <rect x="873" y="12" width="2" height="224" fill="{border}" fill-opacity="0.85" />

    <!-- Ornate Gold & Holiday Corner Medallions -->
    <rect x="1" y="1" width="12" height="12" fill="#0b0e18" />
    <rect x="2" y="2" width="10" height="10" fill="#ca8a04" />
    <rect x="3" y="3" width="8" height="8" fill="#facc15" />
    <rect x="5" y="5" width="4" height="4" fill="{corner}" />
    <rect x="6" y="6" width="2" height="2" fill="#ffffff" />

    <rect x="867" y="1" width="12" height="12" fill="#0b0e18" />
    <rect x="868" y="2" width="10" height="10" fill="#ca8a04" />
    <rect x="869" y="3" width="8" height="8" fill="#facc15" />
    <rect x="871" y="5" width="4" height="4" fill="{corner}" />
    <rect x="872" y="6" width="2" height="2" fill="#ffffff" />

    <rect x="1" y="235" width="12" height="12" fill="#0b0e18" />
    <rect x="2" y="236" width="10" height="10" fill="#ca8a04" />
    <rect x="3" y="237" width="8" height="8" fill="#facc15" />
    <rect x="5" y="239" width="4" height="4" fill="{corner}" />
    <rect x="6" y="240" width="2" height="2" fill="#ffffff" />

    <rect x="867" y="235" width="12" height="12" fill="#0b0e18" />
    <rect x="868" y="236" width="10" height="10" fill="#ca8a04" />
    <rect x="869" y="237" width="8" height="8" fill="#facc15" />
    <rect x="871" y="239" width="4" height="4" fill="{corner}" />
    <rect x="872" y="240" width="2" height="2" fill="#ffffff" />
  </g>

  <!-- Tmux Status Bar Typography -->
  <text x="68" y="227" text-anchor="middle" class="mono" font-size="12" font-weight="800" fill="#0b1017">[0] pinakro</text>
  <text x="203" y="227" text-anchor="middle" class="mono" font-size="11.5" font-weight="700" fill="#facc15">1:framesight*</text>
  <text x="306" y="227" text-anchor="middle" class="mono" font-size="11.5" fill="#8b949e">2:meridian</text>
  <text x="414" y="227" text-anchor="middle" class="mono" font-size="11.5" fill="#8b949e">3:vantageBase</text>
  <text x="546" y="227" text-anchor="middle" class="mono" font-size="11.5" fill="#8b949e">4:acousticmanifold</text>
  <text x="668" y="227" text-anchor="middle" class="mono" font-size="11.5" fill="#fb7185">5:col_lab4</text>
  <text x="808" y="227" text-anchor="middle" class="mono" font-size="11.5" font-weight="700" fill="{tag_col}">{right_label}</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render Cozy RPG Campfire Save Point footer.svg.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(FOOTER_SVG_PATH), exist_ok=True)
    with open(FOOTER_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_footer_svg(args.holiday))
    hol, _ = get_theme(args.holiday)
    print(f"Rendered Cozy RPG Campfire Save Point footer.svg (holiday={hol}).")


if __name__ == "__main__":
    main()
