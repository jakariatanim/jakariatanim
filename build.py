"""Generate V2 Graphite Amber GitHub Profile SVGs for jakariatanim.

Inspired by iberezh (bento stats, peak bar chart, numbered heatmap, workflow
strip) and lamiakajal (colored ASCII portrait hero, framed headers with
blinking cursor, 2x2 glowing cards, donut ring chart, social cards, CTA).
"""

from __future__ import annotations

import json
import math
import os
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

USERNAME = os.environ.get("GH_USERNAME", "jakariatanim")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ROOT = Path(__file__).parent
IMG_DIR = ROOT / "img"
IMG_DIR.mkdir(parents=True, exist_ok=True)
PORTRAIT_JSON = ROOT / "ascii_portrait.json"

# Graphite Amber palette + subtle card tints (lamiakajal-inspired variety)
BG = "#0d1117"
CARD = "#141416"
CARD2 = "#1b1b1e"
BORDER = "#2d2a25"
AMBER = "#f59e0b"
AMBER_LT = "#fbbf24"
AMBER_DIM = "#3a2707"
AMBER_TXT = "#fef3c7"
TEXT = "#fafaf9"
SUB = "#a8a29e"
MUTED = "#78716c"

BLUE = "#38bdf8"
GREEN = "#34d399"
PURPLE = "#a78bfa"
ORANGE = "#fb923c"
PINK = "#f472b6"

HEAT_COLORS = ["#1b1b1e", "#452908", "#92400e", "#d97706", "#f59e0b"]
LANG_COLORS = [AMBER, BLUE, GREEN, PURPLE, ORANGE]

FONT_MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, sans-serif"


def _request(url: str, data: dict | None = None) -> dict | list:
    headers = {
        "User-Agent": f"{USERNAME}-profile-v2",
        "Accept": "application/vnd.github+json",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    body = json.dumps(data).encode("utf-8") if data is not None else None
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_github_data() -> dict:
    user: dict = {}
    repos: list[dict] = []
    lang_bytes: dict[str, int] = {}
    lang_repos: dict[str, int] = {}
    contributions: list[tuple[str, int]] = []
    total_contribs = 0
    total_stars = 0

    try:
        user = _request(f"https://api.github.com/users/{USERNAME}")  # type: ignore[assignment]
    except Exception as exc:
        print(f"[warn] user fetch: {exc}")

    try:
        raw_repos = _request(
            f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=pushed"
        )
        if isinstance(raw_repos, list):
            repos = [
                r for r in raw_repos
                if not r.get("fork")
                and not r.get("private")
                and r.get("name", "").lower() != USERNAME.lower()
            ]
    except Exception as exc:
        print(f"[warn] repos fetch: {exc}")

    for repo in repos:
        total_stars += int(repo.get("stargazers_count", 0))
        pl = repo.get("language")
        if pl:
            lang_repos[pl] = lang_repos.get(pl, 0) + 1
        lang_url = repo.get("languages_url")
        if not lang_url:
            continue
        try:
            langs = _request(lang_url)
            if isinstance(langs, dict):
                for name, b in langs.items():
                    lang_bytes[name] = lang_bytes.get(name, 0) + int(b)
        except Exception as exc:
            print(f"[warn] lang fetch {repo.get('name')}: {exc}")

    if TOKEN:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays { date contributionCount }
                }
              }
            }
          }
        }
        """
        try:
            gql = _request(
                "https://api.github.com/graphql",
                {"query": query, "variables": {"login": USERNAME}},
            )
            cal = (
                gql.get("data", {})
                .get("user", {})
                .get("contributionsCollection", {})
                .get("contributionCalendar", {})
            )
            total_contribs = int(cal.get("totalContributions", 0))
            for week in cal.get("weeks", []):
                for day in week.get("contributionDays", []):
                    contributions.append((day["date"], int(day["contributionCount"])))
        except Exception as exc:
            print(f"[warn] graphql fetch: {exc}")

    return {
        "user": user,
        "repos": repos,
        "lang_bytes": lang_bytes,
        "lang_repos": lang_repos,
        "contributions": contributions,
        "total_contribs": total_contribs,
        "total_stars": total_stars,
    }


def write_svg(name: str, content: str) -> None:
    (IMG_DIR / name).write_text(content.strip() + "\n", encoding="utf-8")


def _sparkles() -> str:
    pts = [
        (36, 18, 1.5, AMBER_LT), (112, 34, 1.0, SUB), (210, 14, 1.2, BLUE),
        (740, 18, 1.4, PINK), (822, 30, 1.0, GREEN), (868, 16, 1.6, AMBER),
    ]
    out = []
    for x, y, r, c in pts:
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity="0.55"/>')
    # two tiny 4-point stars
    out.append(f'<path d="M 164 26 L 166 21 L 168 26 L 173 28 L 168 30 L 166 35 L 164 30 L 159 28 Z" fill="{AMBER_LT}" opacity="0.5"/>')
    out.append(f'<path d="M 790 22 L 791.5 18 L 793 22 L 797 23.5 L 793 25 L 791.5 29 L 790 25 L 786 23.5 Z" fill="{SUB}" opacity="0.45"/>')
    return "\n  ".join(out)


def build_section_header(filename: str, title: str, accent: str = AMBER) -> None:
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="52" viewBox="0 0 900 52" role="img" aria-label="{escape(title)}">
  <defs>
    <linearGradient id="bdr" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.7"/>
      <stop offset="50%" stop-color="{PURPLE}" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="{BLUE}" stop-opacity="0.7"/>
    </linearGradient>
    <style>
      .t {{ font-family: {FONT_MONO}; font-size: 19px; font-weight: 700; letter-spacing: 0.6px; }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      .cur {{ animation: blink 1s step-end infinite; }}
    </style>
  </defs>
  <rect x="0.75" y="0.75" width="898.5" height="50.5" rx="12" fill="{CARD}" stroke="url(#bdr)" stroke-width="1.4"/>
  {_sparkles()}
  <text class="t" x="450" y="32" text-anchor="middle" fill="{accent}">{escape(title)}<tspan class="cur" fill="{GREEN}">|</tspan></text>
</svg>
"""
    write_svg(filename, svg)


def build_hero() -> None:
    ascii_lines = []
    if PORTRAIT_JSON.exists():
        rows = json.loads(PORTRAIT_JSON.read_text(encoding="utf-8-sig"))
        for r_idx, row in enumerate(rows):
            if isinstance(row, dict):
                row = row.get("value", [])
            y = 48 + r_idx * 10.4
            spans = []
            for cell in row:
                ch = cell.get("c", " ")
                hx = cell.get("h", "#888888")
                lum = float(cell.get("l", 0.0))
                if lum < 0.14 or ch == " ":
                    spans.append(" ")
                    continue
                # Slight amber-warmth tint on highlights while keeping real portrait look
                spans.append(f'<tspan fill="{hx}">{escape(ch)}</tspan>')
            ascii_lines.append(
                f'<text x="38" y="{y:.1f}" xml:space="preserve" font-family="{FONT_MONO}" font-size="9.2">{"".join(spans)}</text>'
            )

    bd_tz = timezone(timedelta(hours=6))
    today_str = datetime.now(bd_tz).strftime("%d %b %Y")

    # Styled outlined block letters banner for JAKARIA TANIM
    ascii_name = [
        "   ██╗ █████╗ ██╗  ██╗ █████╗ ██████╗ ██╗ █████╗ ",
        "   ██║██╔══██╗██║ ██╔╝██╔══██╗██╔══██╗██║██╔══██╗",
        "   ██║███████║█████╔╝ ███████║██████╔╝██║███████║",
        "██ ██║██╔══██║██╔═██╗ ██╔══██║██╔══██╗██║██╔══██║",
        "╚████║██║  ██║██║  ██╗██║  ██║██║  ██║██║██║  ██║",
        " ╚═══╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝╚═╝  ╚═╝",
    ]
    name_svg = "\n    ".join(
        f'<text x="450" y="{400 + i * 16}" text-anchor="middle" xml:space="preserve" font-family="{FONT_MONO}" font-size="13.5" font-weight="700" fill="url(#nameGrad)">{escape(line)}</text>'
        for i, line in enumerate(ascii_name)
    )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="545" viewBox="0 0 900 545" role="img" aria-label="Jakaria Tanim — Full-Stack Web Developer">
  <defs>
    <linearGradient id="frame" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{AMBER}"/>
      <stop offset="50%" stop-color="{PURPLE}"/>
      <stop offset="100%" stop-color="{BLUE}"/>
    </linearGradient>
    <linearGradient id="nameGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{AMBER}"/>
      <stop offset="40%" stop-color="{AMBER_LT}"/>
      <stop offset="70%" stop-color="{ORANGE}"/>
      <stop offset="100%" stop-color="{BLUE}"/>
    </linearGradient>
    <style>
      .mono {{ font-family: {FONT_MONO}; }}
      .sans {{ font-family: {FONT_SANS}; }}
      @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
      .dot {{ animation: pulse 2s ease-in-out infinite; }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      .cur {{ animation: blink 1s step-end infinite; }}
    </style>
  </defs>

  <rect x="0.75" y="0.75" width="898.5" height="543.5" rx="18" fill="{CARD}" stroke="url(#frame)" stroke-width="1.6"/>
  {_sparkles()}

  <!-- Colored ASCII portrait frame -->
  <rect x="28" y="28" width="388" height="332" rx="14" fill="#0b0b0d" stroke="{BORDER}" stroke-width="1.2"/>
  {''.join(ascii_lines)}

  <!-- Right: neofetch info panel (iberezh + lamiakajal hybrid) -->
  <g transform="translate(454, 48)">
    <!-- Highlighted Name pill (iberezh style) -->
    <text class="sans" x="0" y="34" fill="{TEXT}" font-size="34" font-weight="800">Hi, I'm</text>
    <rect x="122" y="2" width="160" height="44" rx="8" fill="{AMBER}" transform="rotate(-1.2 202 24)"/>
    <text class="sans" x="202" y="34" text-anchor="middle" fill="#111111" font-size="30" font-weight="900" transform="rotate(-1.2 202 24)">Jakaria</text>

    <!-- Status badge -->
    <rect x="0" y="60" width="194" height="24" rx="12" fill="{AMBER_DIM}" stroke="{AMBER}" stroke-opacity="0.5"/>
    <circle class="dot" cx="14" cy="72" r="4" fill="{AMBER_LT}"/>
    <text class="mono" x="26" y="76" fill="{AMBER_TXT}" font-size="10.5" font-weight="700" letter-spacing="0.8">OPEN FOR PROJECTS</text>

    <text class="mono" x="0" y="114" fill="{BLUE}" font-size="13.5" font-weight="700">jakariatanim@github ────────────────</text>

    <text class="mono" x="0" y="146" font-size="13.5"><tspan fill="{AMBER_LT}">Role:</tspan>       <tspan fill="{TEXT}">Full-Stack Web Developer</tspan></text>
    <text class="mono" x="0" y="172" font-size="13.5"><tspan fill="{BLUE}">Focus:</tspan>      <tspan fill="{TEXT}">AI Workflows &amp; Automation</tspan></text>
    <text class="mono" x="0" y="198" font-size="13.5"><tspan fill="{PURPLE}">Marketing:</tspan>  <tspan fill="{TEXT}">Meta Ads, Pixel &amp; CAPI</tspan></text>
    <text class="mono" x="0" y="224" font-size="13.5"><tspan fill="{GREEN}">Location:</tspan>   <tspan fill="{TEXT}">Bangladesh (UTC+06:00)</tspan></text>

    <text class="mono" x="0" y="256" fill="{PURPLE}" font-size="13.5" font-weight="700">Contact ────────────────────────────</text>
    <text class="mono" x="0" y="284" font-size="13"><tspan fill="{ORANGE}">Email:</tspan>      <tspan fill="{TEXT}">jakaria.learn@gmail.com</tspan></text>
    <text class="mono" x="0" y="308" font-size="13"><tspan fill="{GREEN}">WhatsApp:</tspan>   <tspan fill="{TEXT}">+880 1640-026177</tspan></text>
  </g>

  <!-- Subtle dotted divider -->
  <line x1="36" y1="376" x2="864" y2="376" stroke="url(#nameGrad)" stroke-width="1.5" stroke-dasharray="3 6" opacity="0.65"/>

  <!-- Big ASCII name banner -->
  {name_svg}

  <text class="mono" x="450" y="520" text-anchor="middle" fill="{AMBER_LT}" font-size="17" font-weight="700">Full-Stack Web Developer · AI &amp; Automation · Meta Marketing<tspan class="cur" fill="{GREEN}">|</tspan></text>
</svg>
"""
    write_svg("hero.svg", svg)


def build_about() -> None:
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="205" viewBox="0 0 900 205" role="img" aria-label="About Jakaria Tanim">
  <defs>
    <linearGradient id="bdr" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{BLUE}" stop-opacity="0.65"/>
      <stop offset="50%" stop-color="{AMBER}" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="{PINK}" stop-opacity="0.65"/>
    </linearGradient>
    <style>
      .mono {{ font-family: {FONT_MONO}; font-size: 14.5px; }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      .cur {{ animation: blink 1s step-end infinite; }}
    </style>
  </defs>
  <rect x="0.75" y="0.75" width="898.5" height="203.5" rx="14" fill="{CARD}" stroke="url(#bdr)" stroke-width="1.4"/>
  {_sparkles()}
  <g text-anchor="middle" class="mono">
    <text x="450" y="44" fill="{TEXT}">Hi, I'm <tspan fill="{AMBER_LT}" font-weight="700">Jakaria Tanim</tspan> — a <tspan fill="{BLUE}" font-weight="700">Full-Stack Web Developer</tspan>.</text>
    <text x="450" y="76" fill="{SUB}">I ship fast, responsive web apps using modern frameworks &amp; <tspan fill="{AMBER}" font-weight="700">AI-powered workflows</tspan>.</text>
    <text x="450" y="108" fill="{SUB}">Daily stack: <tspan fill="{BLUE}">TypeScript</tspan>, <tspan fill="{TEXT}">Next.js</tspan>, <tspan fill="{GREEN}">React</tspan>, <tspan fill="{AMBER_LT}">Tailwind CSS</tspan>, <tspan fill="{PURPLE}">Node.js</tspan> &amp; <tspan fill="{ORANGE}">Python</tspan>.</text>
    <text x="450" y="140" fill="{SUB}">I also build <tspan fill="{GREEN}">Business Automation</tspan> &amp; <tspan fill="{PINK}">Meta Ads / Pixel / CAPI</tspan> tracking systems.</text>
    <text x="450" y="176" fill="{AMBER_LT}" font-weight="700">Let's build something impactful together.<tspan class="cur" fill="{GREEN}">|</tspan></text>
  </g>
</svg>
"""
    write_svg("about.svg", svg)


def build_what_i_do() -> None:
    cards = [
        (0, 0, BLUE, "Full-Stack Web Dev", "Fast, responsive web apps built with React,", "Next.js, TypeScript, Tailwind & Node.js.", "WEB"),
        (460, 0, GREEN, "AI-Powered Development", "Rapid building & debugging powered by", "Google Antigravity, Gemini, Claude & GPT.", "AI"),
        (0, 128, AMBER, "Business Automation", "Python scripts, WhatsApp & Telegram bots,", "Playwright, FFmpeg, Sheets API & Webhooks.", "AUTO"),
        (460, 128, PURPLE, "Meta Marketing & Tracking", "Ads Manager funnels, Meta Pixel, Server-Side", "Conversions API (CAPI) & Meta Graph API.", "ADS"),
    ]
    blocks = []
    for x, y, color, title, l1, l2, badge in cards:
        blocks.append(f"""
  <g transform="translate({x}, {y})">
    <rect x="0.75" y="0.75" width="438.5" height="114.5" rx="14" fill="{CARD}" stroke="{color}" stroke-opacity="0.55" stroke-width="1.4"/>
    <rect x="22" y="22" width="48" height="24" rx="6" fill="{color}" fill-opacity="0.16" stroke="{color}" stroke-opacity="0.5"/>
    <text class="mono" x="46" y="38" text-anchor="middle" fill="{color}" font-size="10.5" font-weight="700">{badge}</text>
    <text class="sans" x="82" y="40" fill="{color}" font-size="17" font-weight="700">{escape(title)}</text>
    <text class="mono" x="22" y="70" fill="{SUB}" font-size="12.5">{escape(l1)}</text>
    <text class="mono" x="22" y="92" fill="{SUB}" font-size="12.5">{escape(l2)}</text>
  </g>""")

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="244" viewBox="0 0 900 244" role="img" aria-label="What I Do">
  <style>
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
  </style>
  {''.join(blocks)}
</svg>
"""
    write_svg("what-i-do.svg", svg)


def _donut_svg(cx: float, cy: float, r: float, items: list[tuple[str, int]], center_val: str, center_sub: str) -> str:
    total = sum(v for _, v in items) or 1
    circ = 2 * math.pi * r
    offset = 0.0
    parts = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{CARD2}" stroke-width="18"/>']
    for i, (_, val) in enumerate(items):
        dash = circ * (val / total)
        color = LANG_COLORS[i % len(LANG_COLORS)]
        parts.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="18" '
            f'stroke-dasharray="{dash:.2f} {circ - dash:.2f}" stroke-dashoffset="{-offset:.2f}" '
            f'transform="rotate(-90 {cx} {cy})"/>'
        )
        offset += dash
    parts.append(f'<text class="sans" x="{cx}" y="{cy + 4}" text-anchor="middle" fill="{TEXT}" font-size="22" font-weight="800">{escape(center_val)}</text>')
    parts.append(f'<text class="mono" x="{cx}" y="{cy + 22}" text-anchor="middle" fill="{SUB}" font-size="10.5">{escape(center_sub)}</text>')
    return "\n  ".join(parts)


def build_stats_bento(data: dict) -> None:
    contribs: list[tuple[str, int]] = data["contributions"]
    total_contribs = data["total_contribs"]
    repos = data["repos"]
    lang_bytes: dict[str, int] = data["lang_bytes"]
    lang_repos: dict[str, int] = data["lang_repos"]

    # Monthly totals (last 12 months)
    monthly: dict[str, int] = defaultdict(int)
    for d_str, cnt in contribs:
        ym = d_str[:7]
        monthly[ym] += cnt
    months_sorted = sorted(monthly.items())[-12:]
    if not months_sorted:
        months_sorted = [("2026-12", total_contribs)]

    best_ym, best_val = max(months_sorted, key=lambda kv: kv[1])
    best_label = datetime.strptime(best_ym + "-01", "%Y-%m-%d").strftime("%b %Y")
    max_day = max(contribs, key=lambda kv: kv[1]) if contribs else ("—", 0)

    bd_tz = timezone(timedelta(hours=6))
    updated = datetime.now(bd_tz).strftime("%d %b %Y")

    # Donut 1: by repo count, Donut 2: by code bytes
    top_repos = sorted(lang_repos.items(), key=lambda kv: kv[1], reverse=True)[:4] or [("TypeScript", 1)]
    top_bytes = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:4] or [("TypeScript", 1)]
    total_kb = max(1, round(sum(v for _, v in top_bytes) / 1024))

    def _legend(items: list[tuple[str, int]], x0: int, y0: int) -> str:
        tot = sum(v for _, v in items) or 1
        rows = []
        for i, (name, val) in enumerate(items):
            y = y0 + i * 26
            pct = (val / tot) * 100
            c = LANG_COLORS[i % len(LANG_COLORS)]
            rows.append(
                f'<circle cx="{x0}" cy="{y - 4}" r="4.5" fill="{c}"/>'
                f'<text class="mono" x="{x0 + 13}" y="{y}" fill="{TEXT}" font-size="12">{escape(name)}</text>'
                f'<text class="mono" x="{x0 + 188}" y="{y}" text-anchor="end" fill="{c}" font-size="12" font-weight="700">{pct:.1f}%</text>'
            )
        return "\n  ".join(rows)

    # Monthly bar chart (iberezh style)
    max_m = max(v for _, v in months_sorted) or 1
    bar_svg = []
    n = len(months_sorted)
    slot = 804 / max(1, n)
    bw = min(44, slot - 12)
    for i, (ym, val) in enumerate(months_sorted):
        bx = 48 + i * slot + (slot - bw) / 2
        bh = max(4, (val / max_m) * 96)
        by = 492 - bh
        is_peak = ym == best_ym and val > 0
        fill = AMBER if is_peak else "#3b3b42"
        lbl_color = AMBER_LT if is_peak else SUB
        m_lbl = datetime.strptime(ym + "-01", "%Y-%m-%d").strftime("%b")
        bar_svg.append(
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="5" fill="{fill}"/>'
            f'<text class="mono" x="{bx + bw / 2:.1f}" y="{by - 6:.1f}" text-anchor="middle" fill="{lbl_color}" font-size="10.5" font-weight="700">{val}</text>'
            f'<text class="mono" x="{bx + bw / 2:.1f}" y="510" text-anchor="middle" fill="{MUTED}" font-size="10.5">{m_lbl}</text>'
        )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="540" viewBox="0 0 900 540" role="img" aria-label="GitHub Stats Bento Dashboard">
  <style>
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
  </style>

  <!-- Row 1: iberezh "On GitHub" highlight bento -->
  <text class="sans" x="2" y="22" fill="{TEXT}" font-size="20" font-weight="800">On GitHub</text>
  <text class="mono" x="898" y="20" text-anchor="end" fill="{MUTED}" font-size="11">redrawn daily by GitHub Actions · {updated}</text>

  <!-- Highlighted Amber Card -->
  <rect x="0" y="34" width="290" height="126" rx="14" fill="{AMBER}"/>
  <text class="sans" x="24" y="92" fill="#111111" font-size="48" font-weight="900">{total_contribs}</text>
  <text class="mono" x="24" y="122" fill="#291a03" font-size="12" font-weight="700">contributions in the</text>
  <text class="mono" x="24" y="139" fill="#291a03" font-size="12" font-weight="700">last 12 months</text>

  <!-- Card 2: Best month -->
  <rect x="305" y="34" width="290" height="126" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.4"/>
  <text class="sans" x="329" y="92" fill="{TEXT}" font-size="44" font-weight="800">{best_val}</text>
  <text class="mono" x="329" y="122" fill="{SUB}" font-size="12">most productive month</text>
  <text class="mono" x="329" y="139" fill="{AMBER_LT}" font-size="12">{escape(best_label)}</text>

  <!-- Card 3: Public repos & record day -->
  <rect x="610" y="34" width="290" height="126" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.4"/>
  <text class="sans" x="634" y="92" fill="{TEXT}" font-size="44" font-weight="800">{len(repos):02d}</text>
  <text class="mono" x="634" y="122" fill="{SUB}" font-size="12">public project repos</text>
  <text class="mono" x="634" y="139" fill="{MUTED}" font-size="11.5">peak day: {max_day[1]} ({escape(max_day[0])})</text>

  <!-- Row 2: Two Donut Ring Charts (lamiakajal style) -->
  <rect x="0" y="178" width="442" height="168" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.4"/>
  <text class="sans" x="22" y="204" fill="{TEXT}" font-size="14" font-weight="700">Top Languages by Repository</text>
  {_donut_svg(98, 276, 48, top_repos, str(len(repos)), "repos")}
  {_legend(top_repos, 194, 248)}

  <rect x="458" y="178" width="442" height="168" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.4"/>
  <text class="sans" x="480" y="204" fill="{TEXT}" font-size="14" font-weight="700">Top Languages by Code Size</text>
  {_donut_svg(556, 276, 48, top_bytes, f"{total_kb}K", "bytes")}
  {_legend(top_bytes, 652, 248)}

  <!-- Row 3: 12-Month Contribution Bar Chart (iberezh style) -->
  <rect x="0" y="364" width="900" height="168" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.4"/>
  <text class="sans" x="24" y="392" fill="{TEXT}" font-size="15" font-weight="700">Monthly Activity · Peak <tspan fill="{AMBER_LT}">{best_val}</tspan> in {escape(best_label)}</text>
  {''.join(bar_svg)}
</svg>
"""
    write_svg("stats-bento.svg", svg)


def build_heatmap(data: dict) -> None:
    contribs: list[tuple[str, int]] = data["contributions"]
    # Last 26 weeks (~6 months) so cells are big enough to hold numbers (iberezh style!)
    recent = contribs[-(26 * 7):] if contribs else []
    if not recent:
        bd_tz = timezone(timedelta(hours=6))
        today = datetime.now(bd_tz).date()
        recent = [((today - timedelta(days=i)).isoformat(), 0) for i in reversed(range(26 * 7))]

    total_6m = sum(c for _, c in recent)

    def lvl(c: int) -> int:
        if c <= 0:
            return 0
        if c == 1:
            return 1
        if c <= 3:
            return 2
        if c <= 6:
            return 3
        return 4

    size, gap = 28, 4.5
    sx, sy = 26, 62
    cells = []
    months: dict[str, int] = {}

    for i, (d_str, cnt) in enumerate(recent):
        col = i // 7
        row = i % 7
        x = sx + col * (size + gap)
        y = sy + row * (size + gap)
        lv = lvl(cnt)
        fill = HEAT_COLORS[lv]
        txt_fill = "#111111" if lv >= 3 else "#fef3c7"
        num = f'<text class="mono" x="{x + size / 2:.1f}" y="{y + 18:.1f}" text-anchor="middle" fill="{txt_fill}" font-size="10.5" font-weight="700">{cnt}</text>' if cnt > 0 else ""
        cells.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="5" fill="{fill}"><title>{escape(d_str)}: {cnt}</title></rect>{num}')
        if row == 0:
            m = datetime.strptime(d_str, "%Y-%m-%d").strftime("%b")
            if m not in months:
                months[m] = int(x)

    m_labels = "\n  ".join(f'<text class="mono" x="{x}" y="48" fill="{MUTED}" font-size="11">{m}</text>' for m, x in months.items())

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="318" viewBox="0 0 900 318" role="img" aria-label="6-Month Contribution Heatmap">
  <style>
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
  </style>
  <rect x="0.75" y="0.75" width="898.5" height="316.5" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.4"/>
  <text class="sans" x="26" y="30" fill="{TEXT}" font-size="16" font-weight="800"><tspan fill="{AMBER_LT}">{total_6m}</tspan> contributions in the last 6 months</text>
  {m_labels}
  {''.join(cells)}
  <text class="mono" x="26" y="300" fill="{MUTED}" font-size="10.5">contributions per day</text>
  <g transform="translate(768, 289)">
    <text class="mono" x="-34" y="10" fill="{MUTED}" font-size="10">less</text>
    <rect x="0" y="0" width="12" height="12" rx="3" fill="{HEAT_COLORS[0]}"/>
    <rect x="16" y="0" width="12" height="12" rx="3" fill="{HEAT_COLORS[1]}"/>
    <rect x="32" y="0" width="12" height="12" rx="3" fill="{HEAT_COLORS[2]}"/>
    <rect x="48" y="0" width="12" height="12" rx="3" fill="{HEAT_COLORS[3]}"/>
    <rect x="64" y="0" width="12" height="12" rx="3" fill="{HEAT_COLORS[4]}"/>
    <text class="mono" x="84" y="10" fill="{MUTED}" font-size="10">more</text>
  </g>
</svg>
"""
    write_svg("heatmap.svg", svg)


def build_project_card(filename: str, name: str, desc1: str, desc2: str, tags: list[str], color: str) -> None:
    tx = 22
    tag_svg = []
    for t in tags:
        tw = max(56, len(t) * 7.8 + 18)
        tag_svg.append(
            f'<rect x="{tx}" y="112" width="{tw:.0f}" height="24" rx="12" fill="{color}" fill-opacity="0.14" stroke="{color}" stroke-opacity="0.5"/>'
            f'<text class="mono" x="{tx + tw / 2:.1f}" y="128" text-anchor="middle" fill="{color}" font-size="10.5">{escape(t)}</text>'
        )
        tx += tw + 8

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="440" height="162" viewBox="0 0 440 162" role="img" aria-label="{escape(name)}">
  <style>
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
  </style>
  <rect x="0.75" y="0.75" width="438.5" height="160.5" rx="14" fill="{CARD}" stroke="{color}" stroke-opacity="0.55" stroke-width="1.4"/>
  <!-- Folder icon -->
  <path d="M 22 28 C 22 25 24 23 27 23 L 35 23 L 38 27 L 48 27 C 50.5 27 52 29 52 31 L 52 44 C 52 46.5 50 48 48 48 L 27 48 C 24 48 22 46.5 22 44 Z" fill="{color}"/>
  <text class="mono" x="62" y="42" fill="{color}" font-size="17" font-weight="700">{escape(name)}</text>
  <text class="mono" x="22" y="72" fill="{SUB}" font-size="12.5">{escape(desc1)}</text>
  <text class="mono" x="22" y="92" fill="{SUB}" font-size="12.5">{escape(desc2)}</text>
  {''.join(tag_svg)}
  <text class="mono" x="418" y="148" text-anchor="end" fill="{color}" font-size="11.5" font-weight="700">View project →</text>
</svg>
"""
    write_svg(filename, svg)


def build_social_card(filename: str, platform: str, handle: str, icon_txt: str, color: str) -> None:
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="214" height="72" viewBox="0 0 214 72" role="img" aria-label="{escape(platform)}">
  <rect x="0.75" y="0.75" width="212.5" height="70.5" rx="12" fill="{CARD}" stroke="{color}" stroke-opacity="0.55" stroke-width="1.4"/>
  <rect x="16" y="18" width="36" height="36" rx="9" fill="{color}"/>
  <text x="34" y="41" text-anchor="middle" font-family="{FONT_SANS}" font-size="15" font-weight="900" fill="#111111">{escape(icon_txt)}</text>
  <text x="64" y="33" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{color}">{escape(platform)}</text>
  <text x="64" y="51" font-family="{FONT_MONO}" font-size="10.5" fill="{SUB}">{escape(handle)}</text>
</svg>
"""
    write_svg(filename, svg)


def build_workflow() -> None:
    steps = [
        ("01", "Plan", "scope & specs", False),
        ("02", "Build", "AI + full-stack", True),
        ("03", "Automate", "bots & APIs", False),
        ("04", "Track", "Pixel & CAPI", False),
        ("05", "Scale", "ship & optimize", False),
    ]
    cards = []
    for i, (num, title, sub, active) in enumerate(steps):
        x = 24 + i * 172
        stroke = AMBER if active else BORDER
        fill = AMBER_DIM if active else CARD2
        tcol = AMBER_LT if active else TEXT
        cards.append(f"""
  <rect x="{x}" y="84" width="160" height="62" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>
  <text class="mono" x="{x + 14}" y="109" fill="{MUTED}" font-size="10.5">{num}</text>
  <text class="sans" x="{x + 34}" y="110" fill="{tcol}" font-size="14" font-weight="700">{title}</text>
  <text class="mono" x="{x + 14}" y="131" fill="{SUB}" font-size="10.5">{sub}</text>""")

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="172" viewBox="0 0 900 172" role="img" aria-label="How I Build Products">
  <style>
    .mono {{ font-family: {FONT_MONO}; }}
    .sans {{ font-family: {FONT_SANS}; }}
  </style>
  <rect x="0.75" y="0.75" width="898.5" height="170.5" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.4"/>
  <text class="mono" x="24" y="30" fill="{AMBER}" font-size="10.5" font-weight="700" letter-spacing="1.2">HOW I BUILD &amp; SHIP</text>
  <text class="sans" x="24" y="59" fill="{TEXT}" font-size="22" font-weight="800">From idea to production — fast &amp; automated</text>
  {''.join(cards)}
</svg>
"""
    write_svg("workflow.svg", svg)


def build_cta() -> None:
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="148" viewBox="0 0 900 148" role="img" aria-label="Let's Work Together">
  <defs>
    <linearGradient id="ctab" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{AMBER}"/>
      <stop offset="50%" stop-color="{PINK}"/>
      <stop offset="100%" stop-color="{BLUE}"/>
    </linearGradient>
    <style>
      .mono {{ font-family: {FONT_MONO}; }}
      .sans {{ font-family: {FONT_SANS}; }}
    </style>
  </defs>
  <rect x="0.75" y="0.75" width="898.5" height="146.5" rx="14" fill="{CARD}" stroke="url(#ctab)" stroke-width="1.4"/>
  {_sparkles()}
  <text class="sans" x="450" y="52" text-anchor="middle" fill="{AMBER_LT}" font-size="26" font-weight="800">Have a project in mind?</text>
  <text class="mono" x="450" y="86" text-anchor="middle" fill="{TEXT}" font-size="14">Open to freelance web apps, AI automation &amp; Meta marketing setups.</text>
  <text class="mono" x="450" y="116" text-anchor="middle" fill="{GREEN}" font-size="13.5" font-weight="700">Message me on WhatsApp, LinkedIn or Email — let's build it together.</text>
</svg>
"""
    write_svg("cta.svg", svg)


def main() -> None:
    print(f"Building V2 Graphite Amber SVGs for {USERNAME}...")
    data = fetch_github_data()

    build_hero()
    build_section_header("sec-about.svg", "About Me", AMBER)
    build_about()
    build_section_header("sec-whatido.svg", "What I Do", BLUE)
    build_what_i_do()
    build_section_header("sec-skills.svg", "Tech Stack & Tools", GREEN)
    build_section_header("sec-projects.svg", "Featured Projects", PINK)
    build_project_card("proj-bengal.svg", "bengal-brews", "Modern TypeScript web application", "built for clean UX & performance.", ["TypeScript", "Full-Stack", "Web App"], BLUE)
    build_project_card("proj-nexora.svg", "Nexora", "Scalable TypeScript web platform", "with modern frontend architecture.", ["TypeScript", "Next.js", "Platform"], GREEN)
    build_project_card("proj-hasaan.svg", "Hasaan-Bazaar", "E-commerce storefront designed for", "speed & Meta marketing conversion.", ["JavaScript", "E-Commerce", "Meta Ads"], AMBER)
    build_project_card("proj-profile.svg", "jakariatanim", "Auto-updating GitHub profile built", "with Python SVGs & GitHub Actions.", ["Python", "SVG", "GitHub Actions"], PURPLE)
    build_section_header("sec-stats.svg", "GitHub Stats", ORANGE)
    build_stats_bento(data)
    build_heatmap(data)
    build_workflow()
    build_section_header("sec-socials.svg", "Find Me Online", AMBER_LT)
    build_social_card("social-linkedin.svg", "LinkedIn", "in/jakaria-tanim", "in", BLUE)
    build_social_card("social-facebook.svg", "Facebook", "JakariaAhmodTanim", "f", "#60a5fa")
    build_social_card("social-whatsapp.svg", "WhatsApp", "+880 1640-026177", "W", GREEN)
    build_social_card("social-email.svg", "Email", "jakaria.learn@gmail", "@", AMBER)
    build_cta()

    print(f"Done. V2 SVGs written to {IMG_DIR}")


if __name__ == "__main__":
    main()
