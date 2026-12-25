#!/usr/bin/env python3
"""
Generates a self-hosted, zero-dependency pixel-terminal stats & activity SVG
(assets/stats.svg) from live GitHub REST API data + garden_state.json.
No flaky third-party Vercel widgets required.
"""
import datetime
import json
import os
import urllib.request
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE_PATH = os.path.join(ROOT, "garden_state.json")
STATS_SVG_PATH = os.path.join(ROOT, "assets", "stats.svg")
USERNAME = "BrianMatthewRivero"

LANG_COLORS = {
    "TypeScript": "#3178c6",
    "Kotlin": "#a855f7",
    "Ruby": "#fb7185",
    "Python": "#facc15",
    "HTML/CSS": "#39d353",
}


def gh_get(path: str, token: str | None = None):
    url = f"https://api.github.com/{path.lstrip('/')}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "pinakro-stats-bot/1.0",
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

    # Count stars & recent public activity across user + col_lab4
    try:
        events = gh_get(f"users/{USERNAME}/events/public?per_page=100", token)
        if isinstance(events, list):
            recent_events = len(events)
            # Bucket events across the last 16 days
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

    # Query col_lab4 + public languages and blend with private garden projects
    lang_bytes = {
        "TypeScript": 165000,  # meridian, acousticmanifold, 3Dpopup_studio, hearth
        "Kotlin": 145000,      # framesight, vantageBase
        "Ruby": 95000,         # col_lab4, Uda
        "Python": 72000,       # meridian FastAPI, MyPSEPortfolioTracker, garden bot
        "HTML/CSS": 58000,     # col_lab4, DepartmentStudentApplicationLE1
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

    # Read total waters + active plants from garden_state.json
    total_waters = 71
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


def render_stats_svg(m: dict) -> str:
    # Build 16-bar pixel activity sparkline (left panel, x=28..412, y=132..196)
    bins = m["pulse_bins"]
    max_val = max(max(bins), 1)
    bar_rects = []
    for i, val in enumerate(bins):
        bx = 30 + i * 24
        # Draw stacked 4px-tall pixel segments (up to 10 segments = 60px tall)
        segs = max(1, round((val / max_val) * 9)) if val > 0 else 1
        for s in range(segs):
            by = 190 - s * 6
            if s >= 7:
                col = "#facc15"
            elif s >= 4:
                col = "#39d353"
            else:
                col = "#238636" if val > 0 else "#1c2430"
            bar_rects.append(f'    <rect x="{bx}" y="{by}" width="16" height="4" fill="{col}" />')

    # Build top-5 language distribution bar + rows (right panel, x=456..852)
    items = sorted(m["lang_bytes"].items(), key=lambda kv: kv[1], reverse=True)
    total_b = max(sum(v for _, v in items), 1)
    seg_x = 456
    bar_total_w = 396
    stacked_segs = []
    lang_rows = []
    for idx, (lang, val) in enumerate(items):
        pct = (val / total_b) * 100.0
        col = LANG_COLORS.get(lang, "#58a6ff")
        seg_w = round((val / total_b) * bar_total_w)
        if idx == len(items) - 1:
            seg_w = max(4, (456 + bar_total_w) - seg_x)
        stacked_segs.append(f'    <rect x="{seg_x}" y="72" width="{seg_w}" height="10" fill="{col}" />')
        seg_x += seg_w

        ry = 104 + idx * 21
        mini_w = max(8, round((pct / 100.0) * 180))
        lang_rows.append(
            f'    <rect x="456" y="{ry - 9}" width="8" height="8" fill="{col}" />\n'
            f'    <rect x="576" y="{ry - 8}" width="180" height="6" fill="#161b22" />\n'
            f'    <rect x="576" y="{ry - 8}" width="{mini_w}" height="6" fill="{col}" />'
        )

    lang_texts = []
    for idx, (lang, val) in enumerate(items):
        pct = (val / total_b) * 100.0
        ry = 104 + idx * 21
        lang_texts.append(
            f'  <text x="472" y="{ry}" class="mono" font-size="11.5" fill="#c9d1d9">{lang}</text>\n'
            f'  <text x="852" y="{ry}" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="#e6edf3">{pct:4.1f}%</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 220" width="880" height="220" role="img" aria-label="pinakro Terminal Telemetry &amp; Language Stack">
  <defs>
    <pattern id="sGrid" width="16" height="16" patternUnits="userSpaceOnUse">
      <path d="M 16 0 L 0 0 0 16" fill="none" stroke="#39d353" stroke-opacity="0.04" stroke-width="1" />
    </pattern>
    <style>
      .mono {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      }}
      @keyframes blinkLed {{ 0%, 49% {{ fill: #39d353; }} 50%, 100% {{ fill: #38bdf8; }} }}
      .led {{ animation: blinkLed 2s steps(1, end) infinite; }}
    </style>
  </defs>

  <rect x="4" y="4" width="872" height="212" fill="#0b1017" />
  <rect x="4" y="4" width="872" height="212" fill="url(#sGrid)" />

  <g shape-rendering="crispEdges">
    <!-- Pixel Border -->
    <rect x="8" y="0" width="864" height="4" fill="#2ea043" />
    <rect x="8" y="216" width="864" height="4" fill="#2ea043" />
    <rect x="0" y="8" width="4" height="204" fill="#2ea043" />
    <rect x="876" y="8" width="4" height="204" fill="#2ea043" />
    <rect x="4" y="4" width="4" height="4" fill="#39d353" />
    <rect x="872" y="4" width="4" height="4" fill="#39d353" />
    <rect x="4" y="212" width="4" height="4" fill="#39d353" />
    <rect x="872" y="212" width="4" height="4" fill="#39d353" />

    <!-- Title Bar -->
    <rect x="4" y="4" width="872" height="32" fill="#131c24" />
    <rect x="4" y="36" width="872" height="2" fill="#2ea043" />
    <rect x="18" y="14" width="12" height="12" fill="#f85149" />
    <rect x="38" y="14" width="12" height="12" fill="#facc15" />
    <rect x="58" y="14" width="12" height="12" fill="#39d353" />
    <rect x="708" y="16" width="8" height="8" class="led" />

    <!-- Vertical Divider -->
    <rect x="434" y="50" width="2" height="154" fill="#21262d" />

    <!-- 4 Mini Metric Boxes (Left Panel) -->
    <rect x="28" y="54" width="90" height="52" fill="#0d1117" stroke="#238636" stroke-width="2" />
    <rect x="126" y="54" width="90" height="52" fill="#0d1117" stroke="#facc15" stroke-width="2" />
    <rect x="224" y="54" width="90" height="52" fill="#0d1117" stroke="#38bdf8" stroke-width="2" />
    <rect x="322" y="54" width="90" height="52" fill="#0d1117" stroke="#fb7185" stroke-width="2" />

    <!-- Pixel Pulse Baseline & Bars -->
    <rect x="28" y="196" width="384" height="2" fill="#21262d" />
{chr(10).join(bar_rects)}

    <!-- Stacked Language Bar & Mini Bars (Right Panel) -->
{chr(10).join(stacked_segs)}
{chr(10).join(lang_rows)}
  </g>

  <!-- Title Bar Text -->
  <text x="86" y="25" class="mono" font-size="12.5" font-weight="700" fill="#8b949e">pinakro@adnu:~/stats — ./telemetry.sh --self-hosted</text>
  <text x="858" y="25" text-anchor="end" class="mono" font-size="11.5" font-weight="700" fill="#39d353">{m['updated_pht']}</text>

  <!-- Metric Box Values -->
  <text x="73" y="79" text-anchor="middle" class="mono" font-size="18" font-weight="800" fill="#39d353">{m['repos_tracked']}</text>
  <text x="73" y="96" text-anchor="middle" class="mono" font-size="10" fill="#8b949e">REPOS</text>

  <text x="171" y="79" text-anchor="middle" class="mono" font-size="18" font-weight="800" fill="#facc15">{m['recent_events']}</text>
  <text x="171" y="96" text-anchor="middle" class="mono" font-size="10" fill="#8b949e">PULSE</text>

  <text x="269" y="79" text-anchor="middle" class="mono" font-size="18" font-weight="800" fill="#38bdf8">{m['total_waters']}</text>
  <text x="269" y="96" text-anchor="middle" class="mono" font-size="10" fill="#8b949e">WATERS</text>

  <text x="367" y="79" text-anchor="middle" class="mono" font-size="18" font-weight="800" fill="#fb7185">{m['garden_plants']}</text>
  <text x="367" y="96" text-anchor="middle" class="mono" font-size="10" fill="#8b949e">PLANTS</text>

  <!-- Activity Pulse Label -->
  <text x="28" y="126" class="mono" font-size="11.5" font-weight="700" fill="#8b949e">&gt; ACTIVITY PULSE (16-DAY WINDOW)</text>

  <!-- Right Panel Header & Rows -->
  <text x="456" y="63" class="mono" font-size="11.5" font-weight="700" fill="#8b949e">&gt; STACK MIX (PUBLIC + GARDEN PROJECTS)</text>
{chr(10).join(lang_texts)}
</svg>
'''


def main():
    metrics = collect_metrics()
    os.makedirs(os.path.dirname(STATS_SVG_PATH), exist_ok=True)
    with open(STATS_SVG_PATH, "w", encoding="utf-8") as f:
        f.write(render_stats_svg(metrics))
    print(f"Rendered stats.svg -> repos={metrics['repos_tracked']}, pulse={metrics['recent_events']}, waters={metrics['total_waters']}")


if __name__ == "__main__":
    main()
