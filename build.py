"""Generate V3 minimal, cohesive Graphite Amber GitHub Profile SVGs.

Focus: clean, high-contrast typography and generous breathing room —
inspired by iberezh's restraint without neon borders, sparkles, or clutter.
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

# Strict Graphite Amber monochrome + single accent palette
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
        "User-Agent": f"{USERNAME}-profile-v3",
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
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="210" viewBox="0 0 900 210" role="img" aria-label="I'm Jakaria Tanim — Full-Stack Web Developer">
  <defs>
    <style>
      .mono {{ font-family: {MONO}; }}
      .sans {{ font-family: {SANS}; }}
    </style>
  </defs>
  <rect x="0.75" y="0.75" width="898.5" height="208.5" rx="16" fill="{CARD}" stroke="{BORDER}" stroke-width="1.4"/>

  <!-- Minimal code icon badge -->
  <rect x="38" y="42" width="64" height="64" rx="14" fill="{CARD2}" stroke="{AMBER}" stroke-opacity="0.55" stroke-width="1.5"/>
  <path d="M 59 64 L 50 74 L 59 84" fill="none" stroke="{AMBER}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M 81 64 L 90 74 L 81 84" fill="none" stroke="{AMBER}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M 74 60 L 66 88" fill="none" stroke="{AMBER_LT}" stroke-width="2.8" stroke-linecap="round"/>

  <!-- Title: I'm Jakaria Tanim -->
  <g transform="translate(126, 48)">
    <text class="sans" x="0" y="34" fill="{TEXT}" font-size="40" font-weight="800" letter-spacing="-0.8">I'm</text>
    <rect x="70" y="-4" width="290" height="50" rx="8" fill="{AMBER}" transform="rotate(-1 215 21)"/>
    <text class="sans" x="215" y="34" text-anchor="middle" fill="#111111" font-size="38" font-weight="900" letter-spacing="-0.8" transform="rotate(-1 215 21)">Jakaria Tanim</text>

    <text class="sans" x="0" y="72" fill="{SUB}" font-size="16">Building web apps, AI workflows &amp; automated marketing systems.</text>

    <!-- Minimal pills -->
    <g transform="translate(0, 96)">
      <rect x="0" y="0" width="194" height="28" rx="14" fill="{CARD2}" stroke="{AMBER}" stroke-opacity="0.45"/>
      <text class="mono" x="97" y="18" text-anchor="middle" fill="{AMBER_LT}" font-size="11">Full-Stack Web Developer</text>

      <rect x="204" y="0" width="132" height="28" rx="14" fill="{CARD2}" stroke="{BORDER}"/>
      <text class="mono" x="270" y="18" text-anchor="middle" fill="{SUB}" font-size="11">AI &amp; Automation</text>

      <rect x="346" y="0" width="126" height="28" rx="14" fill="{CARD2}" stroke="{BORDER}"/>
      <text class="mono" x="409" y="18" text-anchor="middle" fill="{SUB}" font-size="11">Meta Marketing</text>
    </g>
  </g>

  <!-- Right subtle tag (iberezh style) -->
  <g transform="translate(862, 52)" text-anchor="end">
    <rect x="-152" y="-12" width="152" height="30" rx="7" fill="{AMBER_DIM}" stroke="{AMBER}" stroke-opacity="0.45" transform="rotate(2 -76 3)"/>
    <text class="mono" x="-76" y="7" text-anchor="middle" fill="{AMBER_LT}" font-size="11" font-weight="700" transform="rotate(2 -76 3)">Bangladesh · UTC+6</text>
  </g>
</svg>
"""
    write_svg("hero.svg", svg)


def build_button(filename: str, label: str, sub: str = "", primary: bool = False) -> None:
    fill = AMBER if primary else CARD
    stroke = AMBER if primary else BORDER
    tcol = "#111111" if primary else TEXT
    scol = "#291a03" if primary else MUTED
    width = 212
    content = (
        f'<text x="{width/2}" y="26" text-anchor="middle" font-family="{SANS}" font-size="14" font-weight="700" fill="{tcol}">{escape(label)}</text>'
        if not sub
        else f'<text x="20" y="25" font-family="{SANS}" font-size="13.5" font-weight="700" fill="{tcol}">{escape(label)}</text>'
        f'<text x="20" y="42" font-family="{MONO}" font-size="10.5" fill="{scol}">{escape(sub)}</text>'
    )
    h = 44 if not sub else 56
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" viewBox="0 0 {width} {h}" role="img" aria-label="{escape(label)}">
  <rect x="0.75" y="0.75" width="{width - 1.5}" height="{h - 1.5}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.3"/>
  {content}
</svg>
"""
    write_svg(filename, svg)


def _donut(cx: float, cy: float, r: float, items: list[tuple[str, int]], center: str, label: str) -> str:
    total = sum(v for _, v in items) or 1
    circ = 2 * math.pi * r
    off = 0.0
    out = [f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{CARD2}" stroke-width="14"/>']
    for i, (_, val) in enumerate(items):
        dash = circ * (val / total)
        out.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{LANG_COLORS[i % len(LANG_COLORS)]}" '
            f'stroke-width="14" stroke-dasharray="{dash:.2f} {circ - dash:.2f}" '
            f'stroke-dashoffset="{-off:.2f}" transform="rotate(-90 {cx} {cy})"/>'
        )
        off += dash
    out.append(f'<text class="sans" x="{cx}" y="{cy + 4}" text-anchor="middle" fill="{TEXT}" font-size="18" font-weight="800">{escape(center)}</text>')
    out.append(f'<text class="mono" x="{cx}" y="{cy + 19}" text-anchor="middle" fill="{MUTED}" font-size="9.5">{escape(label)}</text>')
    return "\n  ".join(out)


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
        bars.append(
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="4" fill="{fill}"/>'
            f'<text class="mono" x="{bx + bw/2:.1f}" y="324" text-anchor="middle" fill="{MUTED}" font-size="9.5">{m_lbl}</text>'
        )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="346" viewBox="0 0 900 346" role="img" aria-label="On GitHub Stats">
  <style>
    .mono {{ font-family: {MONO}; }}
    .sans {{ font-family: {SANS}; }}
  </style>

  <text class="sans" x="2" y="22" fill="{TEXT}" font-size="18" font-weight="800">On GitHub</text>
  <text class="mono" x="898" y="20" text-anchor="end" fill="{MUTED}" font-size="11">updated daily · {updated}</text>

  <!-- Row 1: 3 clean bento cards (iberezh style) -->
  <rect x="0" y="34" width="290" height="122" rx="14" fill="{AMBER}"/>
  <text class="sans" x="24" y="88" fill="#111111" font-size="46" font-weight="900">{total}</text>
  <text class="mono" x="24" y="116" fill="#291a03" font-size="11.5" font-weight="700">contributions in the</text>
  <text class="mono" x="24" y="132" fill="#291a03" font-size="11.5" font-weight="700">last 12 months</text>

  <rect x="305" y="34" width="290" height="122" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.3"/>
  <text class="sans" x="329" y="88" fill="{TEXT}" font-size="42" font-weight="800">{best_val}</text>
  <text class="mono" x="329" y="116" fill="{SUB}" font-size="11.5">most active month</text>
  <text class="mono" x="329" y="132" fill="{AMBER_LT}" font-size="11.5">{escape(best_lbl)}</text>

  <rect x="610" y="34" width="290" height="122" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.3"/>
  <text class="sans" x="634" y="88" fill="{TEXT}" font-size="42" font-weight="800">{len(repos):02d}</text>
  <text class="mono" x="634" y="116" fill="{SUB}" font-size="11.5">public projects</text>
  <text class="mono" x="634" y="132" fill="{MUTED}" font-size="11">peak day: {max_day[1]} ({escape(max_day[0])})</text>

  <!-- Row 2: Languages Donut + 12-Month Bars side by side -->
  <rect x="0" y="174" width="374" height="168" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.3"/>
  <text class="sans" x="22" y="202" fill="{TEXT}" font-size="13.5" font-weight="700">Top Languages</text>
  {_donut(88, 272, 42, top_bytes, f"{tot_kb}K", "bytes")}
  {''.join(legend)}

  <rect x="390" y="174" width="510" height="168" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.3"/>
  <text class="sans" x="414" y="202" fill="{TEXT}" font-size="13.5" font-weight="700">Monthly Activity · Peak <tspan fill="{AMBER_LT}">{best_val}</tspan> ({escape(best_lbl)})</text>
  {''.join(bars)}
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
    cells = []
    months: dict[str, int] = {}

    for i, (d_str, cnt) in enumerate(recent):
        col, row = divmod(i, 7)
        x = sx + col * (size + gap)
        y = sy + row * (size + gap)
        lv = lvl(cnt)
        txt_fill = "#111111" if lv >= 3 else AMBER_LT
        num = f'<text class="mono" x="{x + size/2:.1f}" y="{y + 18:.1f}" text-anchor="middle" fill="{txt_fill}" font-size="10.5" font-weight="700">{cnt}</text>' if cnt > 0 else ""
        cells.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="5" fill="{HEAT[lv]}"><title>{escape(d_str)}: {cnt}</title></rect>{num}')
        if row == 0:
            m = datetime.strptime(d_str, "%Y-%m-%d").strftime("%b")
            if m not in months:
                months[m] = int(x)

    m_labels = "\n  ".join(f'<text class="mono" x="{x}" y="46" fill="{MUTED}" font-size="10.5">{m}</text>' for m, x in months.items())

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="314" viewBox="0 0 900 314" role="img" aria-label="6-Month Contribution Heatmap">
  <style>
    .mono {{ font-family: {MONO}; }}
    .sans {{ font-family: {SANS}; }}
  </style>
  <rect x="0.75" y="0.75" width="898.5" height="312.5" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.3"/>
  <text class="sans" x="26" y="29" fill="{TEXT}" font-size="15.5" font-weight="800"><tspan fill="{AMBER_LT}">{total_6m}</tspan> contributions in the last 6 months</text>
  {m_labels}
  {''.join(cells)}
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


def build_project_card(filename: str, name: str, desc: str, lang: str, tag: str) -> None:
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="440" height="126" viewBox="0 0 440 126" role="img" aria-label="{escape(name)}">
  <rect x="0.75" y="0.75" width="438.5" height="124.5" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.3"/>
  <circle cx="28" cy="34" r="5" fill="{AMBER}"/>
  <text x="42" y="39" font-family="{MONO}" font-size="15.5" font-weight="700" fill="{TEXT}">{escape(name)}</text>
  <text x="22" y="68" font-family="{SANS}" font-size="13" fill="{SUB}">{escape(desc)}</text>
  <rect x="22" y="86" width="{max(64, len(lang)*7.5+18):.0f}" height="22" rx="11" fill="{CARD2}" stroke="{BORDER}"/>
  <text x="{22 + max(64, len(lang)*7.5+18)/2:.1f}" y="101" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{AMBER_LT}">{escape(lang)}</text>
  <text x="418" y="101" text-anchor="end" font-family="{MONO}" font-size="11" fill="{MUTED}">{escape(tag)} →</text>
</svg>
"""
    write_svg(filename, svg)


def build_cta() -> None:
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="110" viewBox="0 0 900 110" role="img" aria-label="Have a project in mind?">
  <rect x="0.75" y="0.75" width="898.5" height="108.5" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.3"/>
  <text x="450" y="47" text-anchor="middle" font-family="{SANS}" font-size="21" font-weight="800" fill="{TEXT}">Have a project in mind? <tspan fill="{AMBER}">Let's build it together.</tspan></text>
  <text x="450" y="76" text-anchor="middle" font-family="{MONO}" font-size="12.5" fill="{SUB}">Open to freelance web apps, AI automation &amp; Meta marketing setups.</text>
</svg>
"""
    write_svg("cta.svg", svg)


def main() -> None:
    print(f"Building V3 minimal Graphite Amber SVGs for {USERNAME}...")
    data = fetch_github_data()
    build_hero()
    build_button("btn-linkedin.svg", "LinkedIn", "in/jakaria-tanim", primary=True)
    build_button("btn-whatsapp.svg", "WhatsApp", "+880 1640-026177")
    build_button("btn-facebook.svg", "Facebook", "JakariaAhmodTanim")
    build_button("btn-email.svg", "Email", "jakaria.learn@gmail")
    build_stats(data)
    build_heatmap(data)
    build_project_card("proj-bengal.svg", "bengal-brews", "Modern TypeScript web application.", "TypeScript", "View")
    build_project_card("proj-nexora.svg", "Nexora", "Scalable full-stack TypeScript platform.", "TypeScript", "View")
    build_project_card("proj-hasaan.svg", "Hasaan-Bazaar", "E-commerce storefront built for speed.", "JavaScript", "View")
    build_project_card("proj-profile.svg", "jakariatanim", "Auto-updating GitHub profile & SVG suite.", "Python", "View")
    build_cta()
    print(f"Done. V3 SVGs written to {IMG_DIR}")


if __name__ == "__main__":
    main()
