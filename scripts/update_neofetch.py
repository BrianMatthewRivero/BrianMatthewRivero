#!/usr/bin/env python3
"""
Generates an animated 16-bit pixel-art "Medieval Mystical Banana Codex"
neofetch profile SVG (assets/neofetch.svg) featuring:
  - Gothic medieval stone archway shrine with stained-glass violet-gold aura
  - The Sacred Crowned Mystical Saba Banana floating magically above a carved
    stone altar inside a glowing arcane rune halo
  - Twin flickering medieval wall candle sconces & rising arcane rune sparkles
  - Illuminated dark-parchment terminal panel preserving all neofetch --profile
    contents, topped with a medieval sword & arcane crest and stamped with a
    crimson royal wax seal
  - Holiday-synced outer pixel frame + light-mode crisp dark contrast rim
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, get_theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEOFETCH_SVG_PATH = os.path.join(ROOT, "assets", "neofetch.svg")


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


# 24x22 High-Detail Mystical Enchanted Saba Banana (px=5 -> 120x110px)
BANANA_PALETTE = {
    "K": "#05070b", "b": "#5c3a1e", "B": "#8c5a32",
    "g": "#4d7c0f", "G": "#84cc16", "L": "#bef264",
    "W": "#fefce8", "H": "#fef08a", "Y": "#facc15",
    "S": "#eab308", "D": "#ca8a04", "O": "#a16207",
}
BANANA_GRID = [
    "................KKK.....",
    "...............KbBBK....",
    "...............KbBBK....",
    "..............KKgGGK....",
    ".............KgGLGGK....",
    ".............KgLHYGK....",
    "............KgWHYYYK....",
    "............KWHYYYSK....",
    "...........KWHYYYSSK....",
    "...........KWHYYYSDK....",
    "..........KWHYYYYSDK....",
    ".........KWHYYYYSSDK....",
    "........KWHYYYYYSSDK....",
    ".......KWHYYYYYSSDDK....",
    "......KWHYYYYYSSDDDK....",
    "....KKKHYYYYYSSDDDOK....",
    "...KbggYYYYYSSDDDOK.....",
    "..KbBgYYYYYSSDDDOK......",
    ".KbbBYYYYSSSDDDOK.......",
    "..KKKYSSSSDDDOOK........",
    "....KKSSDDDOOKK.........",
    "......KKKKKKK...........",
]

# Royal Medieval Golden Crown (11x7 at px=3 -> 33x21px) hovering atop the Sacred Banana!
CROWN_PALETTE = {
    "K": "#05070b", "H": "#fef08a", "Y": "#facc15", "S": "#ca8a04",
    "R": "#ef4444", "C": "#38bdf8", "P": "#c084fc", "W": "#ffffff",
}
CROWN_GRID = [
    ".K...K...K.",
    "KHK.KWK.KHK",
    "KYKKHYHKKYK",
    "KYYHYYYHYYK",
    "KYCRYYYPCYK",
    "KSSSSSSSSSK",
    ".KKKKKKKKK.",
]

# Medieval Stone Pedestal Altar (26x7 at px=3 -> 78x21px)
ALTAR_PALETTE = {
    "K": "#05070b", "L": "#64748b", "M": "#475569", "D": "#334155",
    "Y": "#facc15", "P": "#a855f7", "H": "#e9d5ff",
}
ALTAR_GRID = [
    ".KKKKKKKKKKKKKKKKKKKKKKKK.",
    "KLLLLLLLLLLLLLLLLLLLLLLDDK",
    "KMMYYYYYMMMPHHPMMMYYYYYMDK",
    ".KKKKKKKMMMMMMMMMMKKKKKKK.",
    "....KMMMLLMMMMMMDDDMMK....",
    "..KKMMLLLLMMMMMMDDDDMMKK..",
    ".KKKKKKKKKKKKKKKKKKKKKKKK.",
]

# Medieval Wall Candle Sconce (7x12 at px=2 -> 14x24px)
CANDLE_PALETTE = {
    "K": "#05070b", "W": "#fefce8", "C": "#e2e8f0", "S": "#94a3b8",
    "Y": "#facc15", "D": "#ca8a04",
}
CANDLE_BASE_GRID = [
    "..KWWK.",
    "..KCCK.",
    "..KCCK.",
    "..KSCK.",
    "KYYYYYK",
    ".KDDDK.",
    "..KDK..",
    "..KKK..",
]
CFLAME_PALETTE = {"W": "#ffffff", "Y": "#fef08a", "O": "#f59e0b", "P": "#c084fc"}
CFLAME_GRID = [
    "..P..",
    ".OYO.",
    ".YWO.",
    "..Y..",
]

# Crimson Medieval Royal Wax Seal (15x15 at px=3 -> 45x45px) with mini gold banana crest!
SEAL_PALETTE = {
    "K": "#2e0610", "R": "#9f1239", "B": "#be123c", "H": "#f43f5e",
    "Y": "#facc15", "W": "#fef08a",
}
SEAL_GRID = [
    "....KKKKKKK....",
    "..KKHHBBBBKK...",
    ".KHHBBBBBBBRK..",
    ".KHBBBBBBYBRK..",
    "KHHBBBBBYWBRRK.",
    "KHBBRBBYWBBRRK.",
    "KHBBRBYWBBBRRK.",
    "KHBBRYYBBBBRRK.",
    "KHBBRYBBBBBRRK.",
    "KHHBBBBBBBBRRK.",
    ".KHBBBBBBBRRRK.",
    ".KBBBRRRRRRRK..",
    "..KKRRRRRRKK...",
    "....KKKKKKK....",
]

# Tiny Pixel Sword Crest next to pinakro@adnu (11x11 at px=2 -> 22x22px)
SWORD_PALETTE = {"K": "#05070b", "W": "#f8fafc", "S": "#94a3b8", "Y": "#facc15", "P": "#a855f7"}
SWORD_GRID = [
    "........KKK",
    ".......KWWK",
    "......KWWWK",
    ".....KWWWSK",
    "....KWWWSK.",
    ".KKKWWWSK..",
    "..KYYWSK...",
    "..KPYKK....",
    ".KYYYK.....",
    "KPK.K......",
    "KK.........",
]

PROFILE_ROWS = [
    ("NAME", "Brian Matthew Rivero (pinakro)", "#fef08a"),
    ("ROLE", "Computer Engineering Student", "#f3f0ff"),
    ("SCHOOL", "Ateneo de Naga University", "#f3f0ff"),
    ("SPECIMEN", "Musa acuminata × balbisiana, ABB Group 🍌", "#fde047"),
    ("FOCUS", "On-device AI, Quant Terminals & Web Apps", "#bae6fd"),
    ("COPILOTS", "Antigravity · Claude · & the AI crew", "#e9d5ff"),
    ("SHELL", "bash / tmux / caffeine-powered", "#d1fae5"),
    ("STATUS", "[ONLINE] shipping ideas under Mt. Isarog", "#4ade80"),
]


def render_neofetch_svg(holiday: str | None = None) -> str:
    _, theme = get_theme(holiday)
    border = theme["border"]
    corner = theme["corner"]

    # Sacred Banana floating centered in Left Shrine (x=22..264 -> center=143)
    banana_svg = grid_to_rects(BANANA_GRID, BANANA_PALETTE, ox=78, oy=100, px=5)
    crown_svg = grid_to_rects(CROWN_GRID, CROWN_PALETTE, ox=145, oy=78, px=3)
    altar_svg = grid_to_rects(ALTAR_GRID, ALTAR_PALETTE, ox=104, oy=234, px=3)

    candle_l = grid_to_rects(CANDLE_BASE_GRID, CANDLE_PALETTE, ox=42, oy=152, px=2)
    flame_l = grid_to_rects(CFLAME_GRID, CFLAME_PALETTE, ox=44, oy=144, px=2)
    candle_r = grid_to_rects(CANDLE_BASE_GRID, CANDLE_PALETTE, ox=230, oy=152, px=2)
    flame_r = grid_to_rects(CFLAME_GRID, CFLAME_PALETTE, ox=232, oy=144, px=2)

    seal_svg = grid_to_rects(SEAL_GRID, SEAL_PALETTE, ox=796, oy=214, px=3)
    sword_svg = grid_to_rects(SWORD_GRID, SWORD_PALETTE, ox=298, oy=60, px=2)

    # Render all 8 neofetch profile rows cleanly
    row_texts = []
    for idx, (key, val, val_col) in enumerate(PROFILE_ROWS):
        ry = 112 + idx * 22
        escaped_val = val.replace("&", "&amp;")
        row_texts.append(
            f'  <text x="300" y="{ry}" class="mono" font-size="12.5" font-weight="800" fill="#facc15">{key}</text>\n'
            f'  <text x="376" y="{ry}" class="mono" font-size="12.5" font-weight="700" fill="#a855f7">::</text>\n'
            f'  <text x="400" y="{ry}" class="mono" font-size="12.5" fill="{val_col}">{escaped_val}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 296" width="880" height="296" role="img" aria-label="pinakro Medieval Mystical Banana Codex — Neofetch Profile">
  <defs>
    <linearGradient id="codexBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#090714" />
      <stop offset="50%" stop-color="#130d24" />
      <stop offset="100%" stop-color="#1a112b" />
    </linearGradient>
    <radialGradient id="mysticAura" cx="16.5%" cy="54%" r="28%">
      <stop offset="0%" stop-color="#facc15" stop-opacity="0.38" />
      <stop offset="42%" stop-color="#a855f7" stop-opacity="0.28" />
      <stop offset="100%" stop-color="#090714" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="candleGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.55" />
      <stop offset="55%" stop-color="#f59e0b" stop-opacity="0.18" />
      <stop offset="100%" stop-color="#f59e0b" stop-opacity="0" />
    </radialGradient>
    <pattern id="castleStone" width="32" height="16" patternUnits="userSpaceOnUse">
      <rect width="32" height="16" fill="none" stroke="#c084fc" stroke-opacity="0.06" stroke-width="1" />
      <line x1="16" y1="0" x2="16" y2="8" stroke="#c084fc" stroke-opacity="0.06" stroke-width="1" />
      <line x1="0" y1="8" x2="32" y2="8" stroke="#c084fc" stroke-opacity="0.06" stroke-width="1" />
    </pattern>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes mysticLevitate {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-6px); }}
      }}
      @keyframes runePulse {{
        0%, 100% {{ opacity: 0.92; }}
        50% {{ opacity: 0.30; }}
      }}
      @keyframes ringSpin {{
        from {{ transform: rotate(0deg); }}
        to {{ transform: rotate(360deg); }}
      }}
      @keyframes candleFlick {{
        0%, 100% {{ transform: translateY(0px) scaleY(1); opacity: 1; }}
        50% {{ transform: translateY(-2px) scaleY(1.12); opacity: 0.82; }}
      }}
      @keyframes moteRise {{
        0% {{ transform: translateY(14px); opacity: 0; }}
        25% {{ opacity: 0.95; }}
        80% {{ opacity: 0.7; }}
        100% {{ transform: translateY(-22px); opacity: 0; }}
      }}
      @keyframes orbGlow {{
        0%, 49% {{ fill: #facc15; }}
        50%, 100% {{ fill: #c084fc; }}
      }}

      .sacredBanana {{ animation: mysticLevitate 3.0s steps(3, end) infinite; }}
      .rune1 {{ animation: runePulse 2.2s steps(2, end) infinite; }}
      .rune2 {{ animation: runePulse 2.8s steps(2, end) infinite 0.7s; }}
      .arcaneRing {{ animation: ringSpin 24s linear infinite; transform-origin: 143px 154px; }}
      .candleA {{ animation: candleFlick 0.75s steps(2, end) infinite; transform-box: fill-box; transform-origin: bottom; }}
      .candleB {{ animation: candleFlick 0.9s steps(2, end) infinite 0.35s; transform-box: fill-box; transform-origin: bottom; }}
      .mote1 {{ animation: moteRise 3.8s linear infinite; }}
      .mote2 {{ animation: moteRise 4.6s linear infinite 1.3s; }}
      .codexLed {{ animation: orbGlow 2.0s steps(1, end) infinite; }}
    </style>
  </defs>

  <!-- Crisp dark outer contrast halo for GitHub Light Mode -->
  <rect x="0" y="0" width="880" height="296" fill="#0d1117" />
  <rect x="5" y="5" width="870" height="286" fill="url(#codexBg)" />
  <rect x="5" y="39" width="870" height="252" fill="url(#mysticAura)" />
  <rect x="5" y="39" width="870" height="252" fill="url(#castleStone)" />

  <!-- Glowing Arcane Summoning Circle Behind the Sacred Banana -->
  <g class="arcaneRing" opacity="0.58">
    <circle cx="143" cy="154" r="68" fill="none" stroke="#a855f7" stroke-width="1.5" stroke-dasharray="6 4" />
    <circle cx="143" cy="154" r="58" fill="none" stroke="#facc15" stroke-width="1.5" stroke-dasharray="3 6" />
  </g>
  <!-- Warm Amber Candlelight Halos -->
  <circle cx="49" cy="148" r="24" fill="url(#candleGlow)" class="rune1" />
  <circle cx="237" cy="148" r="24" fill="url(#candleGlow)" class="rune2" />
  <!-- Altar Levitation Glow -->
  <ellipse cx="143" cy="233" rx="34" ry="6" fill="#c084fc" fill-opacity="0.34" class="rune1" />

  <g shape-rendering="crispEdges">
    <!-- Ornate Holiday-Synced Pixel Frame -->
    <rect x="9" y="1" width="862" height="4" fill="{border}" />
    <rect x="9" y="291" width="862" height="4" fill="{border}" />
    <rect x="1" y="9" width="4" height="278" fill="{border}" />
    <rect x="875" y="9" width="4" height="278" fill="{border}" />
    <rect x="5" y="5" width="4" height="4" fill="{corner}" />
    <rect x="871" y="5" width="4" height="4" fill="{corner}" />
    <rect x="5" y="287" width="4" height="4" fill="{corner}" />
    <rect x="871" y="287" width="4" height="4" fill="{corner}" />

    <!-- Medieval Title Bar -->
    <rect x="5" y="5" width="870" height="32" fill="#150e26" />
    <rect x="5" y="37" width="870" height="2" fill="#ca8a04" />
    <rect x="18" y="15" width="12" height="12" fill="#f85149" />
    <rect x="38" y="15" width="12" height="12" fill="#facc15" />
    <rect x="58" y="15" width="12" height="12" fill="#a855f7" />
    <rect x="684" y="17" width="8" height="8" class="codexLed" />

    <!-- LEFT: Gothic Medieval Sacred Banana Shrine Archway (x=22..264) -->
    <rect x="22" y="52" width="242" height="226" fill="none" stroke="#6b21a8" stroke-width="2" />
    <!-- Gothic Carved Stone Pillars (Left & Right) -->
    <rect x="24" y="54" width="12" height="222" fill="#1e1633" />
    <rect x="26" y="54" width="4" height="222" fill="#31244f" />
    <rect x="34" y="54" width="2" height="222" fill="#090714" />
    <rect x="250" y="54" width="12" height="222" fill="#1e1633" />
    <rect x="252" y="54" width="4" height="222" fill="#31244f" />
    <rect x="250" y="54" width="2" height="222" fill="#090714" />
    <!-- Stepped Gothic Pointed Stone Spandrels (Upper Left & Right Corners) -->
    <rect x="36" y="54" width="48" height="8" fill="#1e1633" />
    <rect x="36" y="62" width="32" height="8" fill="#1e1633" />
    <rect x="36" y="70" width="18" height="8" fill="#1e1633" />
    <rect x="36" y="78" width="8" height="8" fill="#1e1633" />
    <rect x="202" y="54" width="48" height="8" fill="#1e1633" />
    <rect x="218" y="62" width="32" height="8" fill="#1e1633" />
    <rect x="232" y="70" width="18" height="8" fill="#1e1633" />
    <rect x="242" y="78" width="8" height="8" fill="#1e1633" />
    <!-- Golden Arch Trim Following Gothic Steps -->
    <rect x="84" y="54" width="2" height="8" fill="#ca8a04" />
    <rect x="68" y="62" width="18" height="2" fill="#ca8a04" />
    <rect x="54" y="70" width="16" height="2" fill="#ca8a04" />
    <rect x="44" y="78" width="12" height="2" fill="#ca8a04" />
    <rect x="200" y="54" width="2" height="8" fill="#ca8a04" />
    <rect x="200" y="62" width="18" height="2" fill="#ca8a04" />
    <rect x="216" y="70" width="16" height="2" fill="#ca8a04" />
    <rect x="230" y="78" width="12" height="2" fill="#ca8a04" />
    <!-- Stepped Gothic Gold Arch Keystone -->
    <rect x="84" y="52" width="118" height="4" fill="#ca8a04" />
    <rect x="114" y="48" width="58" height="6" fill="#facc15" />
    <rect x="136" y="50" width="14" height="4" fill="#a855f7" />
    <!-- Pillar Gold Capitals & Base Bands -->
    <rect x="24" y="88" width="12" height="3" fill="#ca8a04" />
    <rect x="250" y="88" width="12" height="3" fill="#ca8a04" />
    <rect x="24" y="252" width="12" height="3" fill="#ca8a04" />
    <rect x="250" y="252" width="12" height="3" fill="#ca8a04" />

    <!-- Arcane Diamond Corner Sparkles & Rising Runes -->
    <g class="rune1" fill="#fef08a">
      <rect x="66" y="92" width="3" height="13" />
      <rect x="61" y="97" width="13" height="3" />
      <rect x="66" y="97" width="3" height="3" fill="#ffffff" />
    </g>
    <g class="rune2" fill="#c084fc">
      <rect x="216" y="102" width="3" height="13" />
      <rect x="211" y="107" width="13" height="3" />
      <rect x="216" y="107" width="3" height="3" fill="#ffffff" />
    </g>
    <rect x="64" y="206" width="4" height="4" fill="#facc15" class="mote1" />
    <rect x="216" y="198" width="4" height="4" fill="#c084fc" class="mote2" />
    <rect x="142" y="68" width="3" height="3" fill="#fef08a" class="mote1" />

    <!-- Twin Medieval Wall Candle Sconces -->
{candle_l}
{candle_r}
    <g class="candleA">
{flame_l}
    </g>
    <g class="candleB">
{flame_r}
    </g>

    <!-- Carved Stone Pedestal Altar -->
{altar_svg}

    <!-- Levitating Sacred Crowned Saba Banana -->
    <g class="sacredBanana">
{banana_svg}
{crown_svg}
    </g>

    <!-- RIGHT: Illuminated Medieval Codex Panel (x=280..858) -->
    <rect x="280" y="52" width="578" height="226" fill="#0d0a1a" fill-opacity="0.86" stroke="#ca8a04" stroke-width="2" />
    <!-- Ornate Gold Corner Filigree -->
    <rect x="284" y="56" width="12" height="3" fill="#facc15" />
    <rect x="284" y="56" width="3" height="12" fill="#facc15" />
    <rect x="292" y="64" width="3" height="3" fill="#a855f7" />
    <rect x="842" y="56" width="12" height="3" fill="#facc15" />
    <rect x="851" y="56" width="3" height="12" fill="#facc15" />
    <rect x="843" y="64" width="3" height="3" fill="#a855f7" />
    <rect x="284" y="271" width="12" height="3" fill="#facc15" />
    <rect x="284" y="262" width="3" height="12" fill="#facc15" />
    <rect x="292" y="263" width="3" height="3" fill="#a855f7" />
    <rect x="842" y="271" width="12" height="3" fill="#facc15" />
    <rect x="851" y="262" width="3" height="12" fill="#facc15" />

    <!-- Mini Medieval Pixel Sword Crest -->
{sword_svg}

    <!-- Illuminated Gold Header Divider Bar with Amethyst Gem -->
    <rect x="300" y="88" width="538" height="2" fill="#4c1d95" />
    <rect x="300" y="88" width="146" height="2" fill="#facc15" />
    <rect x="454" y="86" width="6" height="6" fill="#c084fc" />
    <rect x="456" y="88" width="2" height="2" fill="#ffffff" />

    <!-- Royal Ribbon Tails Behind Crimson Wax Seal -->
    <rect x="805" y="250" width="9" height="18" fill="#881337" />
    <rect x="808" y="250" width="3" height="15" fill="#be123c" />
    <rect x="805" y="265" width="3" height="3" fill="#0d0a1a" />
    <rect x="823" y="250" width="9" height="18" fill="#881337" />
    <rect x="826" y="250" width="3" height="15" fill="#be123c" />
    <rect x="829" y="265" width="3" height="3" fill="#0d0a1a" />

    <!-- Crimson Royal Wax Seal (with Mini Gold Banana Emblem!) -->
{seal_svg}
  </g>

  <!-- Title Bar Text -->
  <text x="86" y="26" class="mono" font-size="12.5" font-weight="700" fill="#d8b4fe">pinakro@adnu:~/codex — ./neofetch.sh --arcane-banana</text>
  <text x="858" y="26" text-anchor="end" class="mono" font-size="11.5" font-weight="800" fill="#facc15">[ARCANE CODEX · LVL 99]</text>

  <!-- Shrine Plinth Inscription -->
  <text x="143" y="270" text-anchor="middle" class="mono" font-size="10" font-weight="800" fill="#facc15">✦ RELIC OF THE ABB ORDER ✦</text>

  <!-- Codex Header -->
  <text x="328" y="77" class="mono" font-size="15" font-weight="800" fill="#fef08a">pinakro@adnu</text>
  <text x="838" y="77" text-anchor="end" class="mono" font-size="11" font-weight="700" fill="#c084fc">ORDER OF THE SABA</text>

  <!-- All 8 Original Neofetch Profile Contents -->
{chr(10).join(row_texts)}
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render Medieval Mystical Banana neofetch.svg.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(NEOFETCH_SVG_PATH), exist_ok=True)
    with open(NEOFETCH_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_neofetch_svg(args.holiday))
    hol, _ = get_theme(args.holiday)
    print(f"Rendered Medieval Mystical Banana neofetch.svg (holiday={hol}).")


if __name__ == "__main__":
    main()
