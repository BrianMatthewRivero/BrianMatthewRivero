#!/usr/bin/env python3
"""
Generates the holiday-synced, light-mode-friendly tmux pixel status bar
(assets/footer.svg).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from holiday_themes import HOLIDAY_META, get_theme

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOOTER_SVG_PATH = os.path.join(ROOT, "assets", "footer.svg")


def render_footer_svg(holiday: str | None = None) -> str:
    hol, theme = get_theme(holiday)
    border = theme["border"]
    corner = theme["corner"]
    tag_col = theme["tag_color"]
    right_label = f"AdNU · {theme['short']}" if hol != "regular" else "AdNU // ABB"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 46" width="880" height="46" role="img" aria-label="tmux status bar footer">
  <defs>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes pulse {{
        0%, 100% {{ fill: {border}; }}
        50% {{ fill: {corner}; }}
      }}
      .led {{ animation: pulse 2s steps(2, end) infinite; }}
    </style>
  </defs>

  <!-- Crisp dark outer contrast halo for GitHub Light Mode -->
  <rect x="0" y="0" width="880" height="46" fill="#0d1117" />

  <g shape-rendering="crispEdges">
    <rect x="1" y="5" width="878" height="36" fill="#0d1117" />
    <rect x="5" y="1" width="870" height="4" fill="{border}" />
    <rect x="5" y="41" width="870" height="4" fill="{border}" />
    <rect x="1" y="5" width="4" height="36" fill="{border}" />
    <rect x="875" y="5" width="4" height="36" fill="{border}" />

    <rect x="5" y="5" width="124" height="36" fill="{border}" />
    <rect x="129" y="11" width="6" height="24" fill="{border}" />
    <rect x="135" y="17" width="6" height="12" fill="{border}" />

    <rect x="150" y="9" width="106" height="28" fill="#161b22" stroke="{corner}" stroke-width="2" />

    <rect x="720" y="5" width="155" height="36" fill="#131c24" />
    <rect x="718" y="5" width="2" height="36" fill="{border}" />
    <rect x="730" y="19" width="8" height="8" class="led" />
  </g>

  <text x="67" y="28" text-anchor="middle" class="mono" font-size="12" font-weight="800" fill="#0b1017">[0] pinakro</text>
  <text x="203" y="27" text-anchor="middle" class="mono" font-size="11.5" font-weight="700" fill="#facc15">1:framesight*</text>
  <text x="306" y="27" text-anchor="middle" class="mono" font-size="11.5" fill="#8b949e">2:meridian</text>
  <text x="414" y="27" text-anchor="middle" class="mono" font-size="11.5" fill="#8b949e">3:vantageBase</text>
  <text x="546" y="27" text-anchor="middle" class="mono" font-size="11.5" fill="#8b949e">4:acousticmanifold</text>
  <text x="668" y="27" text-anchor="middle" class="mono" font-size="11.5" fill="#fb7185">5:col_lab4</text>
  <text x="808" y="27" text-anchor="middle" class="mono" font-size="11.5" font-weight="700" fill="{tag_col}">{right_label}</text>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description="Render holiday-synced footer.svg.")
    parser.add_argument("--holiday", choices=list(HOLIDAY_META.keys()))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(FOOTER_SVG_PATH), exist_ok=True)
    with open(FOOTER_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_footer_svg(args.holiday))
    hol, _ = get_theme(args.holiday)
    print(f"Rendered holiday-synced footer.svg (holiday={hol}).")


if __name__ == "__main__":
    main()
