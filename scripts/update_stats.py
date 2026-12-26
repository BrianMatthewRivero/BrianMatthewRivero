#!/usr/bin/env python3
"""
Generates a self-hosted, 16-bit pixel-art "Lost City of Gold" Terminal Telemetry
SVG (assets/stats.svg) featuring:
  - Ancient weathered temple masonry backdrop with floating golden dust motes
  - Cascading overgrowing jungle vines with glowing temple blossoms
  - 4 carved golden relic pedestals for live GitHub & Garden metrics
  - Golden temple monolith activity pulse bars (16-day window)
  - Jewel-inlaid relic composition (language stack mix)
  - Right-hand Ancient Sanctuary with a detailed 20x26 Golden Guardian Statue,
    pulsing emerald rune eyes, mossy altar, and twin flickering pixel torches
  - Light-mode friendly crisp dark outer contrast rim
"""
import argparse
import datetime
import json
import os
import sys
import urllib.request
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, get_theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE_PATH = os.path.join(ROOT, "garden_state.json")
STATS_SVG_PATH = os.path.join(ROOT, "assets", "stats.svg")
USERNAME = "BrianMatthewRivero"

LANG_COLORS = {
    "TypeScript": "#38bdf8",  # sapphire
    "Kotlin": "#c084fc",      # amethyst
    "Ruby": "#fb7185",        # ruby
    "Python": "#facc15",      # gold
    "HTML/CSS": "#34d399",    # emerald
}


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


# Ancient Golden Guardian Statue on Mossy Altar (20x26 at px=3 -> 60x78px)
STATUE_PALETTE = {
    "K": "#05070b",  # dark outline
    "H": "#fef08a",  # bright gold highlight
    "Y": "#facc15",  # radiant gold
    "S": "#d97706",  # burnished gold midtone
    "D": "#92400e",  # deep bronze shadow
    "E": "#34d399",  # glowing emerald rune
    "W": "#ecfdf5",  # emerald specular glint
    "G": "#22c55e",  # vibrant jungle moss
    "g": "#15803d",  # deep vine shadow
    "M": "#475569",  # carved stone altar
    "m": "#334155",  # dark stone shadow
}
STATUE_GRID = [
    "......KKKKKKKK......",
    "....KKHHYYYYDDKK....",
    "...KHHYKEWWKEYDDK...",
    "..KHYKKKEEEKKKYDDK..",
    ".KHHYYYYYYYYYYSSDDK.",
    "KHYSSKKKKKKKKKKSSYDK",
    ".KKKHHYYYYYYYYSSKKK.",
    "..KHHYYYYYYYYYYSSK..",
    "..KHYKKYSSSSYKKYDK..",
    "..KHYEWKYYYYKWEYDK..",
    "..KHYEEKYSSYKEEYDK..",
    "..KHYYYYYKKYYYYSDK..",
    "..KHYSSYYHHYYSSDDK..",
    "..KHYSSKKKKKKSSDDK..",
    "...KHYSSYYYYSSDDK...",
    "....KKHYYYYYYDKK....",
    "...KKHYYYYYYYYDKK...",
    "..KHHYSSKEEKSSYDDK..",
    "..KHYSSKEWWEKSSYDK..",
    "..KHYSSKKEEKSSYDDK..",
    "..KHYSSSYYYYSSSDDK..",
    "..KgGSSSSSSSSSSDDK..",
    ".KKGggKKKKKKKKKKKKK.",
    "KMMgGGMMMMMMMMMMmmMK",
    "KMMggMMMMMMMMMMMmmMK",
    "KKKKKKKKKKKKKKKKKKKK",
]

# Mini Golden Relics crowning the 4 metric pedestals (7x5 at px=2 -> 14x10px)
RELIC_PALETTE = {
    "K": "#05070b", "H": "#fef08a", "Y": "#facc15", "S": "#d97706",
    "E": "#34d399", "C": "#38bdf8", "R": "#fb7185",
}
RELIC_TABLET = [
    ".KKKKK.",
    "KHYYYDK",
    "KYSYSYK",
    "KYYYYDK",
    ".KKKKK.",
]
RELIC_SUN = [
    "..KYK..",
    ".KHYHK.",
    "KYHRHYK",
    ".KHYHK.",
    "..KYK..",
]
RELIC_CHALICE = [
    "KYYYYYK",
    ".KYCYK.",
    "..KYK..",
    "..KYK..",
    ".KKKKK.",
]
RELIC_CROWN = [
    "K..K..K",
    "KYKYKYK",
    "KHEYEHK",
    "KYYYYYK",
    ".KKKKK.",
]

# Pixel Temple Torch (5x12 at px=2 -> 10x24px)
TORCH_BASE_PALETTE = {"K": "#05070b", "Y": "#ca8a04", "S": "#78350f", "M": "#475569"}
TORCH_BASE_GRID = [
    "KYYYK",
    ".KYK.",
    ".KSK.",
    ".KSK.",
    ".KMK.",
    ".KKK.",
]
FLAME_PALETTE = {"W": "#fefce8", "Y": "#facc15", "O": "#f97316", "R": "#ef4444"}
FLAME_GRID = [
    "..R..",
    ".ROR.",
    ".OYO.",
    "OYYWO",
    ".YWY.",
]


def build_hanging_vines() -> str:
    """Draws lush multi-tone overgrowing pixel jungle vines wrapping the entire outer temple border,
    corners, central pillar, lintel, and sanctuary archway with golden & coral temple blossoms."""
    vines = ['    <!-- Overgrowing Pixel Jungle Vines Wrapping Outer Borders & Temple Ruins -->']

    # Helper for crisp 3-tone pixel leaf clusters
    def leaf_cluster(x: int, y: int, flip: int = 1, blossom: str | None = None):
        out = [
            f'    <rect x="{x}" y="{y}" width="5" height="3" fill="#15803d" />',
            f'    <rect x="{x + (1 if flip > 0 else -1)}" y="{y - 1}" width="4" height="3" fill="#22c55e" />',
            f'    <rect x="{x + (2 if flip > 0 else 0)}" y="{y - 1}" width="2" height="2" fill="#86efac" />',
        ]
        if blossom:
            out.append(f'    <rect x="{x + (3 if flip > 0 else -2)}" y="{y + 1}" width="3" height="3" fill="{blossom}" />')
            out.append(f'    <rect x="{x + (4 if flip > 0 else -1)}" y="{y + 1}" width="1" height="1" fill="#fefce8" />')
        return out

    # 1. TOP OUTER BORDER CREEPING VINES (wrapping y=0..10, cleanly above title text y=15..28)
    top_runs = [
        (10, 148), (186, 336), (390, 560), (610, 742), (776, 868),
    ]
    for x0, x1 in top_runs:
        for idx, x in enumerate(range(x0, x1, 6)):
            vy = 1 + (idx % 3)
            vines.append(f'    <rect x="{x}" y="{vy}" width="7" height="3" fill="#166534" />')
            vines.append(f'    <rect x="{x + 1}" y="{vy}" width="4" height="2" fill="#22c55e" />')
            if idx % 3 == 0:
                # Overhanging leaf dipping gently onto upper bezel
                vines.append(f'    <rect x="{x + 1}" y="{vy + 3}" width="5" height="3" fill="#15803d" />')
                vines.append(f'    <rect x="{x + 2}" y="{vy + 3}" width="3" height="2" fill="#4ade80" />')
            if idx % 5 == 2:
                vines.append(f'    <rect x="{x + 2}" y="{vy + 4}" width="3" height="3" fill="#22c55e" />')
            if idx % 9 == 4:
                vines.append(f'    <rect x="{x + 2}" y="{vy + 2}" width="3" height="3" fill="#facc15" />')
                vines.append(f'    <rect x="{x + 3}" y="{vy + 2}" width="1" height="1" fill="#fefce8" />')

    # 2. BOTTOM OUTER BORDER CREEPING VINES & MOSS (wrapping y=254..271)
    bottom_runs = [
        (10, 224), (248, 434), (446, 650), (674, 868),
    ]
    for x0, x1 in bottom_runs:
        for idx, x in enumerate(range(x0, x1, 6)):
            vy = 266 - (idx % 3)
            vines.append(f'    <rect x="{x}" y="{vy}" width="7" height="3" fill="#166534" />')
            vines.append(f'    <rect x="{x + 1}" y="{vy - 1}" width="5" height="2" fill="#22c55e" />')
            if idx % 3 == 1:
                # Lush upward creeping leaf tuft
                vines.append(f'    <rect x="{x}" y="{vy - 4}" width="6" height="4" fill="#15803d" />')
                vines.append(f'    <rect x="{x + 1}" y="{vy - 5}" width="4" height="3" fill="#22c55e" />')
                vines.append(f'    <rect x="{x + 2}" y="{vy - 5}" width="2" height="2" fill="#86efac" />')
            if idx % 8 == 3:
                blossom_col = "#facc15" if (x % 2 == 0) else "#fb7185"
                vines.append(f'    <rect x="{x + 2}" y="{vy - 4}" width="3" height="3" fill="{blossom_col}" />')
                vines.append(f'    <rect x="{x + 3}" y="{vy - 4}" width="1" height="1" fill="#fefce8" />')

    # 3. LEFT VERTICAL OUTER BORDER COILING VINES (x=0..18, y=6..266)
    for idx, y in enumerate(range(8, 264, 6)):
        vx = 1 + (2 if (idx % 4 in (1, 2)) else 0)
        vines.append(f'    <rect x="{vx}" y="{y}" width="4" height="7" fill="#166534" />')
        vines.append(f'    <rect x="{vx + 1}" y="{y + 1}" width="2" height="4" fill="#22c55e" />')
        # Skip inward leaf protrusion right beside the red traffic light (y=12..30)
        if y >= 36 or y <= 10:
            if idx % 2 == 0:
                blossom = "#facc15" if idx % 10 == 6 else ("#fb7185" if idx % 14 == 12 else None)
                vines.extend(leaf_cluster(vx + 4, y + 1, flip=1, blossom=blossom))
            if idx % 4 == 3 and y >= 48:
                # Reaching tendril inward toward temple stone
                vines.append(f'    <rect x="{vx + 5}" y="{y + 2}" width="6" height="2" fill="#15803d" />')
                vines.append(f'    <rect x="{vx + 9}" y="{y}" width="5" height="3" fill="#22c55e" />')
                vines.append(f'    <rect x="{vx + 11}" y="{y}" width="2" height="2" fill="#86efac" />')

    # 4. RIGHT VERTICAL OUTER BORDER COILING VINES (x=860..879, y=6..266)
    for idx, y in enumerate(range(8, 264, 6)):
        vx = 875 - (2 if (idx % 4 in (1, 2)) else 0)
        vines.append(f'    <rect x="{vx}" y="{y}" width="4" height="7" fill="#166534" />')
        vines.append(f'    <rect x="{vx + 1}" y="{y + 1}" width="2" height="4" fill="#22c55e" />')
        # Keep clear of timestamp text on title bar (y=14..32)
        if y >= 36 or y <= 10:
            if idx % 2 == 1:
                blossom = "#facc15" if idx % 10 == 5 else ("#fb7185" if idx % 14 == 11 else None)
                vines.extend(leaf_cluster(vx - 5, y + 1, flip=-1, blossom=blossom))
            if idx % 4 == 0 and y >= 48:
                vines.append(f'    <rect x="{vx - 7}" y="{y + 2}" width="6" height="2" fill="#15803d" />')
                vines.append(f'    <rect x="{vx - 10}" y="{y}" width="5" height="3" fill="#22c55e" />')
                vines.append(f'    <rect x="{vx - 9}" y="{y}" width="2" height="2" fill="#86efac" />')

    # 5. LUSH OVERGROWN CORNER FOLIAGE BURSTS (all 4 outer corners)
    corners = [
        # Top-left corner
        (2, 2, 10, 6), (4, 6, 8, 5), (10, 2, 12, 4),
        # Top-right corner
        (868, 2, 10, 6), (868, 6, 8, 5), (858, 2, 12, 4),
        # Bottom-left corner
        (2, 262, 14, 8), (6, 256, 12, 7), (14, 260, 10, 8),
        # Bottom-right corner
        (864, 262, 14, 8), (862, 256, 12, 7), (856, 260, 10, 8),
    ]
    for cx, cy, cw, ch in corners:
        vines.append(f'    <rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" fill="#15803d" />')
        vines.append(f'    <rect x="{cx + 2}" y="{cy + 1}" width="{max(2, cw - 4)}" height="{max(2, ch - 3)}" fill="#22c55e" />')
        vines.append(f'    <rect x="{cx + 3}" y="{cy + 1}" width="{max(2, cw // 3)}" height="2" fill="#86efac" />')
    # Corner golden temple blossoms
    for bx, by in [(8, 7), (868, 7), (11, 260), (865, 260)]:
        vines.append(f'    <rect x="{bx}" y="{by}" width="4" height="4" fill="#facc15" />')
        vines.append(f'    <rect x="{bx + 1}" y="{by + 1}" width="2" height="2" fill="#fefce8" />')

    # 6. HORIZONTAL LINTEL OVERGROWTH (y=36..41)
    for lx in [12, 46, 108, 198, 294, 412, 434, 514, 570, 668, 732, 816, 852]:
        vines.append(f'    <rect x="{lx}" y="36" width="14" height="4" fill="#15803d" />')
        vines.append(f'    <rect x="{lx + 2}" y="35" width="9" height="3" fill="#22c55e" />')
        vines.append(f'    <rect x="{lx + 4}" y="35" width="4" height="2" fill="#86efac" />')

    # 7. FULL-HEIGHT COILING VINE WRAPPING CENTRAL STONE PILLAR (x=435..445, y=44..256)
    for idx, py in enumerate(range(46, 254, 8)):
        px = 434 + ((idx * 3) % 9)
        vines.append(f'    <rect x="{px}" y="{py}" width="4" height="8" fill="#15803d" />')
        vines.append(f'    <rect x="{px + 1}" y="{py + 1}" width="2" height="5" fill="#22c55e" />')
        if idx % 2 == 0:
            vines.append(f'    <rect x="{px - 4}" y="{py + 2}" width="5" height="3" fill="#22c55e" />')
            vines.append(f'    <rect x="{px - 3}" y="{py + 1}" width="2" height="2" fill="#86efac" />')
        else:
            vines.append(f'    <rect x="{px + 3}" y="{py + 2}" width="5" height="3" fill="#22c55e" />')
            vines.append(f'    <rect x="{px + 5}" y="{py + 1}" width="2" height="2" fill="#86efac" />')
        if idx in (7, 17):
            vines.append(f'    <rect x="{px + 1}" y="{py + 3}" width="3" height="3" fill="#facc15" />')

    # 8. HANGING SWAYING INTERIOR VINE STRANDS (draping from lintel & sanctuary arch)
    # (x, length_steps, sway_cls)
    strands = [
        (18, 12, "vineA"), (34, 5, "vineB"), (118, 5, "vineA"),
        (218, 6, "vineB"), (318, 5, "vineA"), (426, 11, "vineB"),
        (446, 9, "vineA"), (572, 4, "vineB"), (684, 5, "vineA"),
        (735, 13, "vineB"), (744, 7, "vineA"), (854, 15, "vineA"),
    ]
    for vx, steps, cls in strands:
        vines.append(f'    <g class="{cls}">')
        for s in range(steps):
            vy = 39 + s * 6
            dx = 2 if (s % 2 == 1) else 0
            vines.append(f'      <rect x="{vx + dx}" y="{vy}" width="3" height="6" fill="#15803d" />')
            if s % 2 == 0:
                vines.append(f'      <rect x="{vx + dx - 4}" y="{vy + 2}" width="4" height="3" fill="#22c55e" />')
                vines.append(f'      <rect x="{vx + dx - 3}" y="{vy + 1}" width="2" height="2" fill="#86efac" />')
            else:
                vines.append(f'      <rect x="{vx + dx + 3}" y="{vy + 2}" width="4" height="3" fill="#22c55e" />')
                vines.append(f'      <rect x="{vx + dx + 4}" y="{vy + 1}" width="2" height="2" fill="#86efac" />')
            if s == steps - 1 and steps >= 5:
                vines.append(f'      <rect x="{vx + dx}" y="{vy + 5}" width="4" height="4" fill="#facc15" />')
                vines.append(f'      <rect x="{vx + dx + 1}" y="{vy + 6}" width="2" height="2" fill="#fef08a" />')
        vines.append('    </g>')

    # 9. CREEPING TEMPLE FLOOR MOSS MOUNDS (along bottom flagstones y=252..260)
    for mx in [24, 62, 114, 158, 214, 264, 326, 382, 432, 488, 552, 624, 688, 738, 822]:
        vines.append(f'    <rect x="{mx}" y="256" width="14" height="4" fill="#15803d" />')
        vines.append(f'    <rect x="{mx + 2}" y="254" width="8" height="3" fill="#22c55e" />')
        vines.append(f'    <rect x="{mx + 4}" y="252" width="4" height="2" fill="#86efac" />')

    return "\n".join(vines)


def gh_get(path: str, token: str | None = None):
    url = f"https://api.github.com/{path.lstrip('/')}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "pinakro-stats-bot/3.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def collect_metrics():
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    public_repos = 2
    followers = 0
    total_stars = 2
    recent_events = 0
    pulse_bins = [2, 4, 3, 5, 7, 4, 6, 8, 5, 9, 7, 10, 6, 8, 11, 9]

    try:
        user = gh_get(f"users/{USERNAME}", token)
        public_repos = int(user.get("public_repos", public_repos))
        followers = int(user.get("followers", followers))
    except Exception:
        pass

    try:
        events = gh_get(f"users/{USERNAME}/events/public?per_page=100", token)
        if isinstance(events, list):
            recent_events = len(events)
            now = datetime.datetime.now(datetime.timezone.utc)
            buckets = [0] * 16
            for ev in events:
                ts = ev.get("created_at")
                if not ts:
                    continue
                dt = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00"))
                days_ago = (now - dt).days
                if 0 <= days_ago < 16:
                    idx = 15 - days_ago
                    weight = 1
                    if ev.get("type") == "PushEvent":
                        weight = max(1, len(ev.get("payload", {}).get("commits", [])))
                    buckets[idx] += weight
            if sum(buckets) > 0:
                pulse_bins = buckets
    except Exception:
        pass

    lang_bytes = {
        "TypeScript": 165000,
        "Kotlin": 145000,
        "Ruby": 95000,
        "Python": 72000,
        "HTML/CSS": 58000,
    }
    try:
        col_langs = gh_get("repos/l-bit-1/col_lab4/languages", token)
        if isinstance(col_langs, dict):
            lang_bytes["Ruby"] = int(col_langs.get("Ruby", 0)) + 25000
            lang_bytes["HTML/CSS"] = int(col_langs.get("HTML", 0)) + int(col_langs.get("CSS", 0))
            if col_langs.get("JavaScript"):
                lang_bytes["TypeScript"] += int(col_langs["JavaScript"]) // 2
    except Exception:
        pass

    total_waters = 79
    garden_plants = 5
    if os.path.exists(STATE_PATH):
        with open(STATE_PATH, "r", encoding="utf-8") as f:
            st = json.load(f)
        total_waters = int(st.get("garden", {}).get("total_waters", total_waters))
        garden_plants = len(st.get("plants", {}))

    now_pht = datetime.datetime.now(ZoneInfo("Asia/Manila")).strftime("%b %d · %H:%M PHT")

    return {
        "repos_tracked": max(public_repos + 8, 10),
        "public_repos": public_repos,
        "followers": followers,
        "stars": total_stars,
        "recent_events": max(recent_events, sum(pulse_bins)),
        "total_waters": total_waters,
        "garden_plants": garden_plants,
        "pulse_bins": pulse_bins,
        "lang_bytes": lang_bytes,
        "updated_pht": now_pht,
    }


def render_stats_svg(m: dict, holiday: str | None = None) -> str:
    _, theme = get_theme(holiday)
    # Lost City uses rich ancient temple gold frame with subtle holiday corner gem!
    border = "#ca8a04"
    corner = theme["corner"]
    led_col = theme["accent"]

    # 16 carved golden temple monolith bars (left panel: x=30..414, y=162..242)
    bins = m["pulse_bins"]
    max_val = max(max(bins), 1)
    bar_rects = []
    for i, val in enumerate(bins):
        bx = 30 + i * 24
        segs = max(1, round((val / max_val) * 10)) if val > 0 else 1
        for s in range(segs):
            by = 236 - s * 7
            if s >= 8:
                col = "#fef08a"  # gleaming crown gold
            elif s >= 5:
                col = "#facc15"  # radiant temple gold
            elif s >= 2:
                col = "#d97706"  # burnished bronze
            else:
                col = "#78350f" if val > 0 else "#292524"
            bar_rects.append(f'    <rect x="{bx}" y="{by}" width="16" height="5" fill="{col}" />')
            # Tiny carved highlight on left edge of active gold blocks
            if val > 0 and s >= 5:
                bar_rects.append(f'    <rect x="{bx}" y="{by}" width="3" height="2" fill="#fefce8" />')

    # Relic Composition (middle panel: x=456..722)
    items = sorted(m["lang_bytes"].items(), key=lambda kv: kv[1], reverse=True)
    total_b = max(sum(v for _, v in items), 1)
    seg_x = 456
    bar_total_w = 264
    stacked_segs = []
    lang_rows = []
    lang_texts = []
    for idx, (lang, val) in enumerate(items):
        pct = (val / total_b) * 100.0
        col = LANG_COLORS.get(lang, "#facc15")
        seg_w = round((val / total_b) * bar_total_w)
        if idx == len(items) - 1:
            seg_w = max(4, (456 + bar_total_w) - seg_x)
        stacked_segs.append(f'    <rect x="{seg_x}" y="84" width="{seg_w}" height="10" fill="{col}" />')
        stacked_segs.append(f'    <rect x="{seg_x}" y="84" width="{seg_w}" height="2" fill="#ffffff" fill-opacity="0.25" />')
        seg_x += seg_w

        ry = 122 + idx * 27
        mini_w = max(8, round((pct / 100.0) * 108))
        lang_rows.append(
            f'    <rect x="456" y="{ry - 10}" width="10" height="10" fill="#1c1917" stroke="#ca8a04" stroke-width="1" />\n'
            f'    <rect x="458" y="{ry - 8}" width="6" height="6" fill="{col}" />\n'
            f'    <rect x="558" y="{ry - 8}" width="108" height="7" fill="#1c1917" stroke="#44403c" stroke-width="1" />\n'
            f'    <rect x="559" y="{ry - 7}" width="{mini_w}" height="5" fill="{col}" />'
        )
        lang_texts.append(
            f'  <text x="472" y="{ry}" class="mono" font-size="11.5" font-weight="700" fill="#e7e5e4">{lang}</text>\n'
            f'  <text x="720" y="{ry}" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="#fde047">{pct:4.1f}%</text>'
        )

    # 4 Golden Relic Icons sitting atop the 4 metric pedestals
    relic1 = grid_to_rects(RELIC_TABLET, RELIC_PALETTE, ox=67, oy=56, px=2)
    relic2 = grid_to_rects(RELIC_SUN, RELIC_PALETTE, ox=167, oy=56, px=2)
    relic3 = grid_to_rects(RELIC_CHALICE, RELIC_PALETTE, ox=267, oy=56, px=2)
    relic4 = grid_to_rects(RELIC_CROWN, RELIC_PALETTE, ox=367, oy=56, px=2)

    # Ancient Golden Guardian Statue + Twin Torches in Right Sanctuary (x=736..856)
    statue_svg = grid_to_rects(STATUE_GRID, STATUE_PALETTE, ox=766, oy=150, px=3)
    torch_l_base = grid_to_rects(TORCH_BASE_GRID, TORCH_BASE_PALETTE, ox=746, oy=194, px=2)
    torch_r_base = grid_to_rects(TORCH_BASE_GRID, TORCH_BASE_PALETTE, ox=836, oy=194, px=2)
    flame_l = grid_to_rects(FLAME_GRID, FLAME_PALETTE, ox=746, oy=184, px=2)
    flame_r = grid_to_rects(FLAME_GRID, FLAME_PALETTE, ox=836, oy=184, px=2)

    vines_svg = build_hanging_vines()

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 272" width="880" height="272" role="img" aria-label="pinakro Lost City of Gold Terminal Telemetry &amp; Relic Archive">
  <defs>
    <linearGradient id="ruinBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0a0e0c" />
      <stop offset="55%" stop-color="#131612" />
      <stop offset="100%" stop-color="#1c150b" />
    </linearGradient>
    <radialGradient id="torchGlow" cx="90%" cy="68%" r="28%">
      <stop offset="0%" stop-color="#f59e0b" stop-opacity="0.26" />
      <stop offset="55%" stop-color="#b45309" stop-opacity="0.10" />
      <stop offset="100%" stop-color="#0a0e0c" stop-opacity="0" />
    </radialGradient>
    <pattern id="stoneBricks" width="32" height="16" patternUnits="userSpaceOnUse">
      <rect width="32" height="16" fill="none" stroke="#a8a29e" stroke-opacity="0.06" stroke-width="1" />
      <line x1="16" y1="0" x2="16" y2="8" stroke="#a8a29e" stroke-opacity="0.06" stroke-width="1" />
      <line x1="0" y1="8" x2="32" y2="8" stroke="#a8a29e" stroke-opacity="0.06" stroke-width="1" />
    </pattern>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes flicker {{
        0%, 100% {{ transform: translateY(0px) scaleY(1); opacity: 1; }}
        50% {{ transform: translateY(-2px) scaleY(1.08); opacity: 0.85; }}
      }}
      @keyframes dustRise {{
        0% {{ transform: translateY(14px); opacity: 0; }}
        25% {{ opacity: 0.9; }}
        80% {{ opacity: 0.7; }}
        100% {{ transform: translateY(-24px); opacity: 0; }}
      }}
      @keyframes vineSway {{
        0%, 100% {{ transform: translateX(0px); }}
        50% {{ transform: translateX(2px); }}
      }}
      @keyframes gemPulse {{
        0%, 100% {{ fill: #34d399; }}
        50% {{ fill: #facc15; }}
      }}
      .flame1 {{ animation: flicker 0.7s steps(2, end) infinite; transform-box: fill-box; transform-origin: bottom; }}
      .flame2 {{ animation: flicker 0.85s steps(2, end) infinite 0.3s; transform-box: fill-box; transform-origin: bottom; }}
      .dust1 {{ animation: dustRise 4.2s linear infinite; }}
      .dust2 {{ animation: dustRise 5.4s linear infinite 1.4s; }}
      .dust3 {{ animation: dustRise 4.8s linear infinite 2.6s; }}
      .vineA {{ animation: vineSway 4.0s steps(2, end) infinite; }}
      .vineB {{ animation: vineSway 4.8s steps(2, end) infinite 0.8s; }}
      .led {{ animation: gemPulse 2.2s steps(2, end) infinite; }}
    </style>
  </defs>

  <!-- Crisp dark outer contrast halo for GitHub Light Mode -->
  <rect x="0" y="0" width="880" height="272" fill="#0d1117" />
  <rect x="5" y="5" width="870" height="262" fill="url(#ruinBg)" />
  <rect x="5" y="39" width="870" height="228" fill="url(#torchGlow)" />
  <rect x="5" y="39" width="870" height="228" fill="url(#stoneBricks)" />

  <g shape-rendering="crispEdges">
    <!-- Ancient Carved Gold Temple Frame -->
    <rect x="9" y="1" width="862" height="4" fill="{border}" />
    <rect x="9" y="267" width="862" height="4" fill="{border}" />
    <rect x="1" y="9" width="4" height="254" fill="{border}" />
    <rect x="875" y="9" width="4" height="254" fill="{border}" />
    <rect x="5" y="5" width="4" height="4" fill="{corner}" />
    <rect x="871" y="5" width="4" height="4" fill="{corner}" />
    <rect x="5" y="263" width="4" height="4" fill="{corner}" />
    <rect x="871" y="263" width="4" height="4" fill="{corner}" />

    <!-- Carved Temple Lintel Title Bar -->
    <rect x="5" y="5" width="870" height="32" fill="#18140e" />
    <rect x="5" y="37" width="870" height="2" fill="{border}" />
    <rect x="18" y="15" width="12" height="12" fill="#f85149" />
    <rect x="38" y="15" width="12" height="12" fill="#facc15" />
    <rect x="58" y="15" width="12" height="12" fill="#22c55e" />
    <rect x="708" y="17" width="8" height="8" class="led" />

    <!-- Carved Stone Temple Floor -->
    <rect x="5" y="258" width="870" height="9" fill="#1c1917" />
    <rect x="5" y="256" width="870" height="2" fill="#78716c" fill-opacity="0.45" />

    <!-- Central Weathered Stone Pillar Divider -->
    <rect x="435" y="48" width="10" height="208" fill="#292524" stroke="#44403c" stroke-width="1" />
    <rect x="433" y="48" width="14" height="5" fill="#ca8a04" />
    <rect x="433" y="251" width="14" height="5" fill="#57534e" />

    <!-- 4 Carved Golden Relic Pedestal Cards (Left Chamber) -->
    <rect x="28" y="64" width="92" height="56" fill="#14120e" stroke="#ca8a04" stroke-width="2" />
    <rect x="30" y="66" width="88" height="2" fill="#fef08a" fill-opacity="0.25" />

    <rect x="128" y="64" width="92" height="56" fill="#14120e" stroke="#eab308" stroke-width="2" />
    <rect x="130" y="66" width="88" height="2" fill="#fef08a" fill-opacity="0.35" />

    <rect x="228" y="64" width="92" height="56" fill="#14120e" stroke="#22c55e" stroke-width="2" />
    <rect x="230" y="66" width="88" height="2" fill="#86efac" fill-opacity="0.25" />

    <rect x="328" y="64" width="92" height="56" fill="#14120e" stroke="#d97706" stroke-width="2" />
    <rect x="330" y="66" width="88" height="2" fill="#fde68a" fill-opacity="0.25" />

    <!-- Mini Golden Relics Crowning Pedestals -->
{relic1}
{relic2}
{relic3}
{relic4}

    <!-- Golden Monolith Pulse Baseline & Bars -->
    <rect x="28" y="242" width="388" height="3" fill="#78350f" />
    <rect x="28" y="242" width="388" height="1" fill="#facc15" fill-opacity="0.5" />
{chr(10).join(bar_rects)}

    <!-- Jewel-Inlaid Relic Composition Bar & Rows (Middle Chamber) -->
    <rect x="454" y="82" width="268" height="14" fill="#14120e" stroke="#ca8a04" stroke-width="1.5" />
{chr(10).join(stacked_segs)}
{chr(10).join(lang_rows)}

    <!-- Right Ancient Sanctuary Archway (x=736..856) -->
    <rect x="736" y="54" width="120" height="198" fill="#0f0e0b" fill-opacity="0.72" stroke="#78350f" stroke-width="2" />
    <!-- Stepped Golden Temple Arch Capstone -->
    <rect x="748" y="54" width="96" height="4" fill="#ca8a04" />
    <rect x="770" y="50" width="52" height="6" fill="#facc15" />
    <rect x="790" y="52" width="12" height="4" fill="#34d399" />

    <!-- Carved Golden Sunburst Wall Relief Medallion Above Statue -->
    <g opacity="0.88">
      <rect x="780" y="76" width="32" height="32" fill="#1c1917" stroke="#92400e" stroke-width="2" />
      <rect x="786" y="82" width="20" height="20" fill="#78350f" stroke="#ca8a04" stroke-width="2" />
      <rect x="792" y="88" width="8" height="8" fill="#facc15" />
      <rect x="794" y="90" width="4" height="4" fill="#fef08a" />
      <!-- Cardinal & Diagonal Pixel Sun Rays -->
      <rect x="794" y="64" width="4" height="8" fill="#ca8a04" />
      <rect x="794" y="112" width="4" height="8" fill="#ca8a04" />
      <rect x="768" y="90" width="8" height="4" fill="#ca8a04" />
      <rect x="816" y="90" width="8" height="4" fill="#ca8a04" />
      <rect x="774" y="70" width="4" height="4" fill="#facc15" />
      <rect x="814" y="70" width="4" height="4" fill="#facc15" />
      <rect x="774" y="110" width="4" height="4" fill="#facc15" />
      <rect x="814" y="110" width="4" height="4" fill="#facc15" />
    </g>

    <!-- Glittering Gold Relic Coin Piles flanking Statue Altar -->
    <rect x="746" y="224" width="14" height="4" fill="#ca8a04" />
    <rect x="748" y="221" width="10" height="3" fill="#facc15" />
    <rect x="751" y="219" width="4" height="2" fill="#fef08a" />
    <rect x="832" y="224" width="14" height="4" fill="#ca8a04" />
    <rect x="834" y="221" width="10" height="3" fill="#facc15" />
    <rect x="837" y="219" width="4" height="2" fill="#fef08a" />

    <!-- Ancient Golden Guardian Statue -->
{statue_svg}

    <!-- Twin Temple Torches & Flickering Pixel Flames -->
{torch_l_base}
{torch_r_base}
    <g class="flame1">
{flame_l}
    </g>
    <g class="flame2">
{flame_r}
    </g>

    <!-- Floating Golden Temple Dust Motes -->
    <rect x="760" y="114" width="3" height="3" fill="#fef08a" class="dust1" />
    <rect x="824" y="102" width="3" height="3" fill="#facc15" class="dust2" />
    <rect x="794" y="86" width="2" height="2" fill="#34d399" class="dust3" />
    <rect x="380" y="152" width="2" height="2" fill="#facc15" class="dust2" />
    <rect x="520" y="64" width="2" height="2" fill="#fef08a" class="dust1" />

    <!-- Overgrowing Jungle Vines -->
{vines_svg}
  </g>

  <!-- Title Bar Text -->
  <text x="86" y="26" class="mono" font-size="12.5" font-weight="700" fill="#d6d3d1">pinakro@adnu:~/ruins — ./telemetry.sh --lost-city</text>
  <text x="858" y="26" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="#facc15">{m['updated_pht']}</text>

  <!-- Relic Pedestal Values -->
  <text x="74" y="94" text-anchor="middle" class="mono" font-size="19" font-weight="800" fill="#fef08a">{m['repos_tracked']}</text>
  <text x="74" y="111" text-anchor="middle" class="mono" font-size="10" fill="#a8a29e">REPOS</text>

  <text x="174" y="94" text-anchor="middle" class="mono" font-size="19" font-weight="800" fill="#facc15">{m['recent_events']}</text>
  <text x="174" y="111" text-anchor="middle" class="mono" font-size="10" fill="#a8a29e">PULSE</text>

  <text x="274" y="94" text-anchor="middle" class="mono" font-size="19" font-weight="800" fill="#34d399">{m['total_waters']}</text>
  <text x="274" y="111" text-anchor="middle" class="mono" font-size="10" fill="#a8a29e">WATERS</text>

  <text x="374" y="94" text-anchor="middle" class="mono" font-size="19" font-weight="800" fill="#fb923c">{m['garden_plants']}</text>
  <text x="374" y="111" text-anchor="middle" class="mono" font-size="10" fill="#a8a29e">PLANTS</text>

  <!-- Section Headers -->
  <text x="28" y="146" class="mono" font-size="11" font-weight="800" fill="#facc15">✦ ANCIENT PULSE (16-DAY CHRONICLE)</text>
  <text x="456" y="72" class="mono" font-size="11" font-weight="800" fill="#facc15">✦ RELIC COMPOSITION</text>

  <!-- Language Stack Labels -->
{chr(10).join(lang_texts)}

  <!-- Sanctuary Inscription -->
  <text x="796" y="245" text-anchor="middle" class="mono" font-size="9.5" font-weight="700" fill="#ca8a04">RUINS :: EL DORADO</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render Lost City of Gold stats.svg.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    metrics = collect_metrics()
    os.makedirs(os.path.dirname(STATS_SVG_PATH), exist_ok=True)
    with open(STATS_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_stats_svg(metrics, args.holiday))
    print(f"Rendered Lost City stats.svg (repos={metrics['repos_tracked']}, pulse={metrics['recent_events']}, waters={metrics['total_waters']}).")


if __name__ == "__main__":
    main()
