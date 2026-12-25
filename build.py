"""Generate V4 minimal, smoothly animated Graphite Amber GitHub Profile SVGs.

Keeps V3's calm Graphite Amber restraint while adding tasteful pure-SVG CSS
@keyframes animations (slide/fade reveals, blinking cursor, drawing donut
ring, growing monthly bars, heatmap wave, and smooth layered wave footer).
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

# Strict Graphite Amber palette
CARD = "#141416"
CARD2 = "#1c1c1f"
BORDER = "#2a2a2e"
AMBER = "#f59e0b"
AMBER_LT = "#fbbf24"
AMBER_DIM = "#2b1f09"
TEXT = "#f4f4f5"
SUB = "#a1a1aa"
MUTED = "#71717a"
HEAT = ["#1c1c1f", "#452908", "#92400e", "#d97706", "#f59e0b"]
LANG_COLORS = [AMBER, "#d4d4d8", "#71717a", "#52525b"]

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, sans-serif"


def _request(url: str, data: dict | None = None) -> dict | list:
    headers = {
        "User-Agent": f"{USERNAME}-profile-v4",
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
    repos: list[dict] = []
    lang_bytes: dict[str, int] = {}
    contributions: list[tuple[str, int]] = []
    total_contribs = 0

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
        "repos": repos,
        "lang_bytes": lang_bytes,
        "contributions": contributions,
        "total_contribs": total_contribs,
    }


def write_svg(name: str, content: str) -> None:
    (IMG_DIR / name).write_text(content.strip() + "\n", encoding="utf-8")


def build_hero() -> None:
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="214" viewBox="0 0 900 214" role="img" aria-label="I'm Jakaria Tanim — Full-Stack Web Developer">
  <defs>
    <clipPath id="typeClip">
      <rect class="type-mask" x="0" y="52" width="560" height="30"/>
    </clipPath>
    <linearGradient id="sheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="pillClip">
      <rect x="70" y="-4" width="290" height="50" rx="8" transform="rotate(-1 215 21)"/>
    </clipPath>
    <style>
      .mono {{ font-family: {MONO}; }}
      .sans {{ font-family: {SANS}; }}
      @keyframes typeLoop {{
        0%   {{ width: 0px; }}
        50%  {{ width: 495px; }}
        86%  {{ width: 495px; }}
        96%  {{ width: 0px; }}
        100% {{ width: 0px; }}
      }}
      @keyframes curMove {{
        0%   {{ transform: translateX(0px); }}
        50%  {{ transform: translateX(476px); }}
        86%  {{ transform: translateX(476px); }}
        96%  {{ transform: translateX(0px); }}
        100% {{ transform: translateX(0px); }}
      }}
      @keyframes floatY {{
        0%, 100% {{ transform: translateY(0px); }}
        50%      {{ transform: translateY(-4px); }}
      }}
      @keyframes glowBorder {{
        0%, 100% {{ stroke-opacity: 0.35; }}
        50%      {{ stroke-opacity: 0.95; }}
      }}
      @keyframes sheenMove {{
        0%   {{ transform: translateX(-220px); }}
        45%  {{ transform: translateX(460px); }}
        100% {{ transform: translateX(460px); }}
      }}
      @keyframes pillPulse {{
        0%, 100% {{ opacity: 0.72; }}
        50%      {{ opacity: 1; }}
      }}
      @keyframes blink {{
        0%, 49%  {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
      .type-mask {{ animation: typeLoop 7s steps(56, end) infinite; }}
      .sheen-bar {{ animation: sheenMove 4.5s ease-in-out infinite; }}
      .icon-box  {{ animation: floatY 3.4s ease-in-out infinite; }}
      .icon-rect {{ animation: glowBorder 2.6s ease-in-out infinite; }}
      .tag-float {{ animation: floatY 4.2s ease-in-out 0.6s infinite; }}
      .p1 {{ animation: pillPulse 3s ease-in-out 0.0s infinite; }}
      .p2 {{ animation: pillPulse 3s ease-in-out 0.9s infinite; }}
      .p3 {{ animation: pillPulse 3s ease-in-out 1.8s infinite; }}
      .cur {{ animation: blink 0.9s step-end infinite; }}
      .frame {{ animation: glowBorder 5s ease-in-out infinite; }}
    </style>
  </defs>
  <rect class="frame" x="0.75" y="0.75" width="898.5" height="212.5" rx="16" fill="{CARD}" stroke="{AMBER}" stroke-width="1.2"/>

  <!-- Minimal floating & glowing code icon badge -->
  <g class="icon-box">
    <rect class="icon-rect" x="38" y="44" width="64" height="64" rx="14" fill="{CARD2}" stroke="{AMBER}" stroke-width="1.6"/>
    <path d="M 59 66 L 50 76 L 59 86" fill="none" stroke="{AMBER}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M 81 66 L 90 76 L 81 86" fill="none" stroke="{AMBER}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M 74 62 L 66 90" fill="none" stroke="{AMBER_LT}" stroke-width="2.8" stroke-linecap="round"/>
  </g>

  <!-- Title: I'm Jakaria Tanim (continuous sheen sweep on amber pill) -->
  <g transform="translate(126, 50)">
    <text class="sans" x="0" y="34" fill="{TEXT}" font-size="40" font-weight="800" letter-spacing="-0.8">I'm</text>
    <rect x="70" y="-4" width="290" height="50" rx="8" fill="{AMBER}" transform="rotate(-1 215 21)"/>
    <g clip-path="url(#pillClip)">
      <rect class="sheen-bar" x="70" y="-10" width="90" height="64" fill="url(#sheen)"/>
    </g>
    <text class="sans" x="215" y="34" text-anchor="middle" fill="#111111" font-size="38" font-weight="900" letter-spacing="-0.8" transform="rotate(-1 215 21)">Jakaria Tanim</text>

    <!-- Continuous looping typewriter subtitle with cursor glued to text -->
    <g clip-path="url(#typeClip)">
      <text class="sans" x="0" y="72" fill="{SUB}" font-size="16">Building web apps, AI workflows &amp; automated marketing systems.<tspan class="cur" fill="{AMBER}">|</tspan></text>
    </g>

    <!-- Minimal pills with gentle staggered breathing -->
    <g transform="translate(0, 96)">
      <g class="p1">
        <rect x="0" y="0" width="194" height="28" rx="14" fill="{CARD2}" stroke="{AMBER}" stroke-opacity="0.55"/>
        <text class="mono" x="97" y="18" text-anchor="middle" fill="{AMBER_LT}" font-size="11">Full-Stack Web Developer</text>
      </g>
      <g class="p2">
        <rect x="204" y="0" width="132" height="28" rx="14" fill="{CARD2}" stroke="{BORDER}"/>
        <text class="mono" x="270" y="18" text-anchor="middle" fill="{SUB}" font-size="11">AI &amp; Automation</text>
      </g>
      <g class="p3">
        <rect x="346" y="0" width="126" height="28" rx="14" fill="{CARD2}" stroke="{BORDER}"/>
        <text class="mono" x="409" y="18" text-anchor="middle" fill="{SUB}" font-size="11">Meta Marketing</text>
      </g>
    </g>
  </g>

  <!-- Right subtle floating tag -->
  <g class="tag-float" transform="translate(862, 54)" text-anchor="end">
    <rect x="-152" y="-12" width="152" height="30" rx="7" fill="{AMBER_DIM}" stroke="{AMBER}" stroke-opacity="0.55" transform="rotate(2 -76 3)"/>
    <text class="mono" x="-76" y="7" text-anchor="middle" fill="{AMBER_LT}" font-size="11" font-weight="700" transform="rotate(2 -76 3)">Bangladesh · UTC+6</text>
  </g>
</svg>
"""
    write_svg("hero.svg", svg)


def build_button(filename: str, label: str, sub: str, delay: float, primary: bool = False) -> None:
    fill = AMBER if primary else CARD
    stroke = AMBER if primary else BORDER
    tcol = "#111111" if primary else TEXT
    scol = "#291a03" if primary else MUTED
    width = 212
    h = 56
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" viewBox="0 0 {width} {h}" role="img" aria-label="{escape(label)}">
  <style>
    @keyframes breathe {{
      0%, 100% {{ transform: translateY(0px); }}
      50%      {{ transform: translateY(-3px); }}
    }}
    @keyframes bdrPulse {{
      0%, 100% {{ stroke-opacity: 0.45; }}
      50%      {{ stroke-opacity: 1; }}
    }}
    .wrap {{ animation: breathe 3s ease-in-out {delay:.2f}s infinite; }}
    .box  {{ animation: bdrPulse 3s ease-in-out {delay:.2f}s infinite; }}
  </style>
  <g class="wrap">
    <rect class="box" x="0.75" y="0.75" width="{width - 1.5}" height="{h - 1.5}" rx="10" fill="{fill}" stroke="{AMBER}" stroke-width="1.3"/>
    <text x="20" y="25" font-family="{SANS}" font-size="13.5" font-weight="700" fill="{tcol}">{escape(label)}</text>
    <text x="20" y="42" font-family="{MONO}" font-size="10.5" fill="{scol}">{escape(sub)}</text>
  </g>
</svg>
"""
    write_svg(filename, svg)


def build_heading(filename: str, title: str, width_px: int = 180) -> None:
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="44" viewBox="0 0 900 44" role="img" aria-label="{escape(title)}">
  <defs>
    <clipPath id="hc">
      <rect class="hmask" x="4" y="4" width="{width_px}" height="36"/>
    </clipPath>
    <style>
      .hmask {{ animation: htype 4.6s steps(20, end) infinite; }}
      .cur   {{ animation: blink 0.9s step-end infinite; }}
      .line  {{ animation: lineGlow 3.2s ease-in-out infinite; }}
      @keyframes htype {{
        0%   {{ width: 0px; }}
        45%  {{ width: {width_px}px; }}
        82%  {{ width: {width_px}px; }}
        96%  {{ width: 0px; }}
        100% {{ width: 0px; }}
      }}
      @keyframes blink {{
        0%, 49%  {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
      @keyframes lineGlow {{
        0%, 100% {{ stroke-opacity: 0.25; }}
        50%      {{ stroke-opacity: 0.75; }}
      }}
    </style>
  </defs>
  <g clip-path="url(#hc)">
    <text x="4" y="29" font-family="{MONO}" font-size="19" font-weight="800" fill="{TEXT}">{escape(title)}<tspan class="cur" fill="{AMBER}">|</tspan></text>
  </g>
  <line class="line" x1="4" y1="40" x2="896" y2="40" stroke="{AMBER}" stroke-width="1"/>
</svg>
"""
    write_svg(filename, svg)


def build_tech_stack() -> None:
    rows = [
        ("Full-Stack Web", ["TypeScript", "JavaScript", "React", "Next.js", "HTML/CSS", "Tailwind", "Node.js", "Python", "REST APIs"]),
        ("DB & Payments", ["PostgreSQL", "MongoDB", "SQLite", "Prisma", "Supabase", "Firebase", "bKash", "SSLCommerz", "Stripe"]),
        ("AI & Automation", ["Claude", "Google Antigravity", "Gemini", "ChatGPT", "Playwright", "FFmpeg", "Sheets API", "Bots"]),
        ("Meta & Cloud", ["Meta Ads Manager", "Meta Pixel", "CAPI", "Graph API", "Cloudflare Workers", "D1", "Vercel", "Docker"]),
    ]
    body = []
    idx = 0
    for r_i, (label, items) in enumerate(rows):
        y = 38 + r_i * 44
        body.append(f'<text x="24" y="{y + 18}" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{AMBER_LT}">{escape(label)}</text>')
        x = 166
        for item in items:
            pw = max(50, len(item) * 6.8 + 16)
            if x + pw > 880:
                break
            delay = (idx * 0.14) % 2.8
            body.append(
                f'<g style="animation:pillWave 2.8s ease-in-out {delay:.2f}s infinite;">'
                f'<rect x="{x:.1f}" y="{y}" width="{pw:.1f}" height="26" rx="6" fill="{CARD2}" stroke="{AMBER}" stroke-width="1" stroke-opacity="0.35"/>'
                f'<text x="{x + pw/2:.1f}" y="{y + 17}" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{TEXT}">{escape(item)}</text>'
                f'</g>'
            )
            x += pw + 7
            idx += 1

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="222" viewBox="0 0 900 222" role="img" aria-label="Tech Stack">
  <style>
    @keyframes pillWave {{
      0%, 100% {{ opacity: 0.65; transform: translateY(0px); }}
      50%      {{ opacity: 1; transform: translateY(-2.5px); }}
    }}
    @keyframes frameGlow {{
      0%, 100% {{ stroke-opacity: 0.35; }}
      50%      {{ stroke-opacity: 1; }}
    }}
    .frm {{ animation: frameGlow 3.2s ease-in-out infinite; }}
  </style>
  <rect class="frm" x="0.75" y="0.75" width="898.5" height="220.5" rx="14" fill="{CARD}" stroke="{AMBER}" stroke-width="1.2"/>
  {''.join(body)}
</svg>
"""
    write_svg("tech-stack.svg", svg)


def _donut(cx: float, cy: float, r: float, items: list[tuple[str, int]], center: str, label: str) -> tuple[str, str]:
    total = sum(v for _, v in items) or 1
    circ = 2 * math.pi * r
    off = 0.0
    css = []
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{CARD2}" stroke-width="14"/>']
    for i, (_, val) in enumerate(items):
        dash = circ * (val / total)
        gap = circ - dash
        cls = f"d{i}"
        css.append(
            f"@keyframes draw{i} {{ from {{ stroke-dasharray: 0 {circ:.2f}; }} to {{ stroke-dasharray: {dash:.2f} {gap:.2f}; }} }}"
            f" .{cls} {{ animation: draw{i} 0.9s cubic-bezier(0.22,1,0.36,1) {0.15 + i * 0.12:.2f}s both; }}"
        )
        out.append(
            f'<circle class="{cls}" cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{LANG_COLORS[i % len(LANG_COLORS)]}" '
            f'stroke-width="14" stroke-dasharray="{dash:.2f} {gap:.2f}" '
            f'stroke-dashoffset="{-off:.2f}" transform="rotate(-90 {cx} {cy})"/>'
        )
        off += dash
    out.append(f'<text class="sans" x="{cx}" y="{cy + 4}" text-anchor="middle" fill="{TEXT}" font-size="18" font-weight="800">{escape(center)}</text>')
    out.append(f'<text class="mono" x="{cx}" y="{cy + 19}" text-anchor="middle" fill="{MUTED}" font-size="9.5">{escape(label)}</text>')
    return "\n  ".join(out), "\n    ".join(css)


def build_stats(data: dict) -> None:
    contribs: list[tuple[str, int]] = data["contributions"]
    total = data["total_contribs"]
    repos = data["repos"]
    lang_bytes: dict[str, int] = data["lang_bytes"]

    monthly: dict[str, int] = defaultdict(int)
    for d_str, cnt in contribs:
        monthly[d_str[:7]] += cnt
    months_sorted = sorted(monthly.items())[-12:] or [("2026-12", total)]
    best_ym, best_val = max(months_sorted, key=lambda kv: kv[1])
    best_lbl = datetime.strptime(best_ym + "-01", "%Y-%m-%d").strftime("%b %Y")
    max_day = max(contribs, key=lambda kv: kv[1]) if contribs else ("—", 0)

    bd_tz = timezone(timedelta(hours=6))
    updated = datetime.now(bd_tz).strftime("%d %b %Y")

    top_bytes = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:4] or [("TypeScript", 1)]
    tot_b = sum(v for _, v in top_bytes) or 1
    tot_kb = max(1, round(tot_b / 1024))

    donut_svg, donut_css = _donut(88, 272, 42, top_bytes, f"{tot_kb}K", "bytes")

    legend = []
    for i, (name, val) in enumerate(top_bytes):
        y = 248 + i * 24
        pct = (val / tot_b) * 100
        legend.append(
            f'<circle cx="176" cy="{y - 4}" r="4" fill="{LANG_COLORS[i % len(LANG_COLORS)]}"/>'
            f'<text class="mono" x="188" y="{y}" fill="{TEXT}" font-size="11.5">{escape(name)}</text>'
            f'<text class="mono" x="348" y="{y}" text-anchor="end" fill="{SUB}" font-size="11.5">{pct:.1f}%</text>'
        )

    max_m = max(v for _, v in months_sorted) or 1
    bars = []
    slot = 456 / max(1, len(months_sorted))
    bw = min(26, slot - 8)
    for i, (ym, val) in enumerate(months_sorted):
        bx = 414 + i * slot + (slot - bw) / 2
        bh = max(3, (val / max_m) * 74)
        by = 308 - bh
        is_peak = ym == best_ym and val > 0
        fill = AMBER if is_peak else "#2e2e33"
        m_lbl = datetime.strptime(ym + "-01", "%Y-%m-%d").strftime("%b")[0]
        delay = 0.08 + i * 0.05
        bars.append(
            f'<g style="transform-box:fill-box;transform-origin:bottom;animation:growBar 3.6s ease-in-out {delay:.2f}s infinite;">'
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="4" fill="{fill}"/>'
            f'</g>'
            f'<text class="mono" x="{bx + bw/2:.1f}" y="324" text-anchor="middle" fill="{MUTED}" font-size="9.5">{m_lbl}</text>'
        )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="346" viewBox="0 0 900 346" role="img" aria-label="On GitHub Stats">
  <style>
    .mono {{ font-family: {MONO}; }}
    .sans {{ font-family: {SANS}; }}
    @keyframes cardGlow {{
      0%, 100% {{ stroke-opacity: 0.45; }}
      50%      {{ stroke-opacity: 1; }}
    }}
    @keyframes growBar {{
      0%, 100% {{ transform: scaleY(0.88); opacity: 0.85; }}
      50%      {{ transform: scaleY(1); opacity: 1; }}
    }}
    @keyframes spinSlow {{
      from {{ transform: rotate(0deg); }}
      to   {{ transform: rotate(360deg); }}
    }}
    .c2 rect, .c3 rect, .c4 rect {{ animation: cardGlow 4s ease-in-out infinite; }}
    {donut_css}
  </style>

  <text class="sans" x="2" y="22" fill="{TEXT}" font-size="18" font-weight="800">On GitHub</text>
  <text class="mono" x="898" y="20" text-anchor="end" fill="{MUTED}" font-size="11">updated daily · {updated}</text>

  <g class="c1">
    <rect x="0" y="34" width="290" height="122" rx="14" fill="{AMBER}"/>
    <text class="sans" x="24" y="88" fill="#111111" font-size="46" font-weight="900">{total}</text>
    <text class="mono" x="24" y="116" fill="#291a03" font-size="11.5" font-weight="700">contributions in the</text>
    <text class="mono" x="24" y="132" fill="#291a03" font-size="11.5" font-weight="700">last 12 months</text>
  </g>

  <g class="c2">
    <rect x="305" y="34" width="290" height="122" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.3"/>
    <text class="sans" x="329" y="88" fill="{TEXT}" font-size="42" font-weight="800">{best_val}</text>
    <text class="mono" x="329" y="116" fill="{SUB}" font-size="11.5">most active month</text>
    <text class="mono" x="329" y="132" fill="{AMBER_LT}" font-size="11.5">{escape(best_lbl)}</text>
  </g>

  <g class="c3">
    <rect x="610" y="34" width="290" height="122" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.3"/>
    <text class="sans" x="634" y="88" fill="{TEXT}" font-size="42" font-weight="800">{len(repos):02d}</text>
    <text class="mono" x="634" y="116" fill="{SUB}" font-size="11.5">public projects</text>
    <text class="mono" x="634" y="132" fill="{MUTED}" font-size="11">peak day: {max_day[1]} ({escape(max_day[0])})</text>
  </g>

  <g class="c4">
    <rect x="0" y="174" width="374" height="168" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.3"/>
    <text class="sans" x="22" y="202" fill="{TEXT}" font-size="13.5" font-weight="700">Top Languages</text>
    {donut_svg}
    {''.join(legend)}

    <rect x="390" y="174" width="510" height="168" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.3"/>
    <text class="sans" x="414" y="202" fill="{TEXT}" font-size="13.5" font-weight="700">Monthly Activity · Peak <tspan fill="{AMBER_LT}">{best_val}</tspan> ({escape(best_lbl)})</text>
    {''.join(bars)}
  </g>
</svg>
"""
    write_svg("stats.svg", svg)


def build_heatmap(data: dict) -> None:
    contribs: list[tuple[str, int]] = data["contributions"]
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
    sx, sy = 26, 60
    cols: dict[int, list[str]] = defaultdict(list)
    months: dict[str, int] = {}

    for i, (d_str, cnt) in enumerate(recent):
        col, row = divmod(i, 7)
        x = sx + col * (size + gap)
        y = sy + row * (size + gap)
        lv = lvl(cnt)
        txt_fill = "#111111" if lv >= 3 else AMBER_LT
        num = f'<text class="mono" x="{x + size/2:.1f}" y="{y + 18:.1f}" text-anchor="middle" fill="{txt_fill}" font-size="10.5" font-weight="700">{cnt}</text>' if cnt > 0 else ""
        cols[col].append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="5" fill="{HEAT[lv]}"><title>{escape(d_str)}: {cnt}</title></rect>{num}')
        if row == 0:
            m = datetime.strptime(d_str, "%Y-%m-%d").strftime("%b")
            if m not in months:
                months[m] = int(x)

    col_groups = []
    for col in sorted(cols):
        delay = col * 0.09
        col_groups.append(
            f'<g style="animation:cellWave 3.6s ease-in-out {delay:.3f}s infinite;">{"".join(cols[col])}</g>'
        )

    m_labels = "\n  ".join(f'<text class="mono" x="{x}" y="46" fill="{MUTED}" font-size="10.5">{m}</text>' for m, x in months.items())

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="314" viewBox="0 0 900 314" role="img" aria-label="6-Month Contribution Heatmap">
  <style>
    .mono {{ font-family: {MONO}; }}
    .sans {{ font-family: {SANS}; }}
    @keyframes cellWave {{
      0%, 100% {{ opacity: 0.72; }}
      50%      {{ opacity: 1; }}
    }}
  </style>
  <rect x="0.75" y="0.75" width="898.5" height="312.5" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.3"/>
  <text class="sans" x="26" y="29" fill="{TEXT}" font-size="15.5" font-weight="800"><tspan fill="{AMBER_LT}">{total_6m}</tspan> contributions in the last 6 months</text>
  {m_labels}
  {''.join(col_groups)}
  <text class="mono" x="26" y="296" fill="{MUTED}" font-size="10.5">contributions per day</text>
  <g transform="translate(768, 285)">
    <text class="mono" x="-34" y="10" fill="{MUTED}" font-size="10">less</text>
    <rect x="0" y="0" width="12" height="12" rx="3" fill="{HEAT[0]}"/>
    <rect x="16" y="0" width="12" height="12" rx="3" fill="{HEAT[1]}"/>
    <rect x="32" y="0" width="12" height="12" rx="3" fill="{HEAT[2]}"/>
    <rect x="48" y="0" width="12" height="12" rx="3" fill="{HEAT[3]}"/>
    <rect x="64" y="0" width="12" height="12" rx="3" fill="{HEAT[4]}"/>
    <text class="mono" x="84" y="10" fill="{MUTED}" font-size="10">more</text>
  </g>
</svg>
"""
    write_svg("heatmap.svg", svg)


def build_project_card(filename: str, name: str, desc: str, lang: str, tag: str, delay: float) -> None:
    pill_w = max(64, len(lang) * 7.5 + 18)
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="440" height="132" viewBox="0 0 440 132" role="img" aria-label="{escape(name)}">
  <defs>
    <clipPath id="cardClip">
      <rect x="0.75" y="4" width="438.5" height="124" rx="14"/>
    </clipPath>
    <linearGradient id="sweep" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{AMBER}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{AMBER_LT}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{AMBER}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    @keyframes cardFloat {{
      0%, 100% {{ transform: translateY(0px); }}
      50%      {{ transform: translateY(-4px); }}
    }}
    @keyframes bdrGlow {{
      0%, 100% {{ stroke-opacity: 0.32; }}
      50%      {{ stroke-opacity: 1; }}
    }}
    @keyframes dotPulse {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50%      {{ opacity: 0.35; transform: scale(0.75); }}
    }}
    @keyframes arrowSlide {{
      0%, 100% {{ transform: translateX(0px); }}
      50%      {{ transform: translateX(5px); }}
    }}
    @keyframes sweepX {{
      0%   {{ transform: translateX(-180px); }}
      100% {{ transform: translateX(520px); }}
    }}
    .wrap  {{ animation: cardFloat 3.4s ease-in-out {delay:.2f}s infinite; }}
    .box   {{ animation: bdrGlow 2.8s ease-in-out {delay:.2f}s infinite; }}
    .dot   {{ animation: dotPulse 1.8s ease-in-out {delay:.2f}s infinite; transform-origin: 28px 37px; }}
    .arrow {{ animation: arrowSlide 1.4s ease-in-out {delay:.2f}s infinite; }}
    .sweep {{ animation: sweepX 4.2s ease-in-out {delay:.2f}s infinite; }}
  </style>
  <g class="wrap">
    <rect class="box" x="0.75" y="4" width="438.5" height="124" rx="14" fill="{CARD}" stroke="{AMBER}" stroke-width="1.3"/>
    <g clip-path="url(#cardClip)">
      <rect class="sweep" x="0" y="4" width="140" height="124" fill="url(#sweep)"/>
    </g>
    <text x="22" y="42" font-family="{MONO}" font-size="16" font-weight="700" fill="{TEXT}">{escape(name)}</text>
    <text x="22" y="71" font-family="{SANS}" font-size="13" fill="{SUB}">{escape(desc)}</text>
    <rect x="22" y="89" width="{pill_w:.0f}" height="22" rx="11" fill="{CARD2}" stroke="{AMBER}" stroke-opacity="0.4"/>
    <text x="{22 + pill_w/2:.1f}" y="104" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{AMBER_LT}">{escape(lang)}</text>
    <text class="arrow" x="412" y="104" text-anchor="end" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{AMBER_LT}">{escape(tag)} →</text>
  </g>
</svg>
"""
    write_svg(filename, svg)


def build_cta() -> None:
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="168" viewBox="0 0 900 168" role="img" aria-label="Have a project in mind?">
  <defs>
    <clipPath id="clipCta">
      <rect x="0.75" y="0.75" width="898.5" height="166.5" rx="14"/>
    </clipPath>
    <style>
      @keyframes waveA {{
        from {{ transform: translateX(0); }}
        to   {{ transform: translateX(-450px); }}
      }}
      @keyframes waveB {{
        from {{ transform: translateX(-450px); }}
        to   {{ transform: translateX(0); }}
      }}
      @keyframes blink {{
        0%, 49%  {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
      .wa {{ animation: waveA 9s linear infinite; }}
      .wb {{ animation: waveB 13s linear infinite; }}
      .cur {{ animation: blink 1s step-end infinite; }}
    </style>
  </defs>
  <rect x="0.75" y="0.75" width="898.5" height="166.5" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.3"/>

  <g clip-path="url(#clipCta)">
    <path class="wb" d="M 0 132 Q 112 108 225 132 T 450 132 T 675 132 T 900 132 T 1125 132 T 1350 132 L 1350 172 L 0 172 Z" fill="{AMBER}" fill-opacity="0.12"/>
    <path class="wa" d="M 0 140 Q 112 122 225 140 T 450 140 T 675 140 T 900 140 T 1125 140 T 1350 140 L 1350 172 L 0 172 Z" fill="{AMBER}" fill-opacity="0.22"/>
  </g>

  <text x="450" y="54" text-anchor="middle" font-family="{SANS}" font-size="22" font-weight="800" fill="{TEXT}">Have a project in mind? <tspan fill="{AMBER}">Let's build it together.</tspan><tspan class="cur" fill="{AMBER_LT}">|</tspan></text>
  <text x="450" y="84" text-anchor="middle" font-family="{MONO}" font-size="12.5" fill="{SUB}">Open to freelance web apps, AI automation &amp; Meta marketing setups.</text>
  <text x="450" y="108" text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="{MUTED}">Thanks for visiting · always learning, always building.</text>
</svg>
"""
    write_svg("cta.svg", svg)


def main() -> None:
    print(f"Building V4 animated Graphite Amber SVGs for {USERNAME}...")
    data = fetch_github_data()
    build_hero()
    build_button("btn-linkedin.svg", "LinkedIn", "in/jakaria-tanim", 0.05, primary=True)
    build_button("btn-whatsapp.svg", "WhatsApp", "+880 1640-026177", 0.14)
    build_button("btn-facebook.svg", "Facebook", "JakariaAhmodTanim", 0.23)
    build_button("btn-email.svg", "Email", "jakaria.learn@gmail", 0.32)
    build_stats(data)
    build_heatmap(data)
    build_heading("heading-projects.svg", "Featured Projects", 240)
    build_project_card("proj-bengal.svg", "bengal-brews", "Specialty coffee & bakery site (Uttara, Dhaka).", "Next.js", "Live", 0.06)
    build_project_card("proj-nexora.svg", "Nexora", "Official flagship store — Step into the Next Era.", "TypeScript", "Live", 0.35)
    build_project_card("proj-hasaan.svg", "Hasaan-Bazaar", "Elegance of Sunnah — PWA e-commerce store.", "PWA · JS", "Live", 0.65)
    build_project_card("proj-portfolio.svg", "creative-portfolio", "Personal creative portfolio (Next.js & Drizzle).", "TypeScript", "View", 0.95)
    build_project_card("proj-automation.svg", "hasaan-fb-automation", "Python automation & Drive sync for Meta ads.", "Python", "View", 1.25)
    build_project_card("proj-profile.svg", "jakariatanim", "Auto-updating animated GitHub profile suite.", "Python", "View", 1.55)
    build_heading("heading-stack.svg", "Tech Stack", 160)
    build_tech_stack()
    build_cta()
    print(f"Done. V4 SVGs written to {IMG_DIR}")


if __name__ == "__main__":
    main()
