"""Generate Graphite Amber GitHub Profile SVGs for jakariatanim.

Fetches real public data from the GitHub REST API (and GraphQL API when
GITHUB_TOKEN is set) so stats, top languages, featured repos, contribution
heatmap, and the Bangladesh Standard Time clock stay automatically updated.
"""

from __future__ import annotations

import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.sax.saxutils import escape

USERNAME = os.environ.get("GH_USERNAME", "jakariatanim")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ROOT = Path(__file__).parent
IMG_DIR = ROOT / "img"
IMG_DIR.mkdir(parents=True, exist_ok=True)

# Graphite Amber palette
T = {
    "bg1": "#111111",
    "bg2": "#1f1a12",
    "bg3": "#171717",
    "card": "#141414",
    "card_alt": "#1c1c1e",
    "border": "#2e2a24",
    "accent": "#f59e0b",
    "accent2": "#fbbf24",
    "accent_dim": "#3b2809",
    "accent_text": "#fef3c7",
    "sub": "#a8a29e",
    "text": "#fafaf9",
    "muted": "#78716c",
    "heat": ["#1c1917", "#452908", "#92400e", "#d97706", "#fbbf24"],
}

LANG_COLORS = [
    "#f59e0b",
    "#fbbf24",
    "#d97706",
    "#a8a29e",
    "#78716c",
]


def _request(url: str, data: dict | None = None) -> dict | list:
    headers = {
        "User-Agent": f"{USERNAME}-profile-builder",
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
    lang_totals: dict[str, int] = {}
    contributions: list[tuple[str, int]] = []
    total_contribs = 0

    try:
        user = _request(f"https://api.github.com/users/{USERNAME}")  # type: ignore[assignment]
    except Exception as exc:
        print(f"[warn] Could not fetch user info: {exc}")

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
        print(f"[warn] Could not fetch repos: {exc}")

    for repo in repos[:20]:
        lang_url = repo.get("languages_url")
        if not lang_url:
            continue
        try:
            langs = _request(lang_url)
            if isinstance(langs, dict):
                for name, byte_count in langs.items():
                    lang_totals[name] = lang_totals.get(name, 0) + int(byte_count)
        except Exception as exc:
            print(f"[warn] Could not fetch languages for {repo.get('name')}: {exc}")

    # GraphQL contribution calendar (requires GITHUB_TOKEN)
    if TOKEN:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    date
                    contributionCount
                  }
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
            print(f"[warn] Could not fetch GraphQL contributions: {exc}")

    return {
        "user": user,
        "repos": repos,
        "lang_totals": lang_totals,
        "contributions": contributions,
        "total_contribs": total_contribs,
    }


def write_svg(filename: str, content: str) -> None:
    (IMG_DIR / filename).write_text(content.strip() + "\n", encoding="utf-8")


def build_hero() -> None:
    bd_tz = timezone(timedelta(hours=6))
    now = datetime.now(bd_tz)
    time_str = now.strftime("%I:%M %p")
    date_str = now.strftime("%A, %B %d, %Y")

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="238" viewBox="0 0 900 238" role="img" aria-label="Jakaria Tanim — Full-Stack Web Developer">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{T['bg1']}"/>
      <stop offset="55%" stop-color="{T['bg2']}"/>
      <stop offset="100%" stop-color="{T['bg3']}"/>
    </linearGradient>
    <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{T['accent']}" stroke-opacity="0.06" stroke-width="1"/>
    </pattern>
    <style>
      .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, sans-serif; }}
      @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
      .dot {{ animation: pulse 2.2s ease-in-out infinite; }}
    </style>
  </defs>

  <rect width="900" height="238" rx="16" fill="url(#bg)"/>
  <rect width="900" height="238" rx="16" fill="url(#grid)"/>
  <rect x="0.75" y="0.75" width="898.5" height="236.5" rx="15.25" fill="none" stroke="{T['accent']}" stroke-opacity="0.32" stroke-width="1.5"/>

  <g transform="translate(42, 54)">
    <rect x="0" y="-20" width="182" height="24" rx="12" fill="{T['accent_dim']}" stroke="{T['accent']}" stroke-opacity="0.45"/>
    <circle class="dot" cx="14" cy="-8" r="4" fill="{T['accent']}"/>
    <text class="mono" x="26" y="-4" fill="{T['accent_text']}" font-size="11" letter-spacing="0.8">OPEN FOR PROJECTS</text>

    <text class="sans" x="0" y="42" fill="{T['text']}" font-size="40" font-weight="700" letter-spacing="-0.8">Jakaria Tanim</text>
    <text class="sans" x="0" y="72" fill="{T['accent2']}" font-size="17" font-weight="500">Full-Stack Web Developer · AI &amp; Automation</text>
    <text class="sans" x="0" y="102" fill="{T['sub']}" font-size="13.5">Building scalable web apps, AI-powered workflows,</text>
    <text class="sans" x="0" y="122" fill="{T['sub']}" font-size="13.5">business automation &amp; Meta marketing integrations.</text>
  </g>

  <line x1="560" y1="42" x2="560" y2="196" stroke="{T['accent']}" stroke-opacity="0.22" stroke-width="1"/>

  <g transform="translate(856, 72)" text-anchor="end">
    <text class="mono" x="0" y="0" fill="{T['accent_text']}" fill-opacity="0.82" font-size="11" letter-spacing="2">BANGLADESH STANDARD TIME</text>
    <text class="mono" x="0" y="54" fill="{T['text']}" font-size="44" font-weight="700" letter-spacing="1.5">{time_str}</text>
    <text class="sans" x="0" y="88" fill="{T['sub']}" font-size="15">{date_str}</text>
    <text class="mono" x="0" y="112" fill="{T['muted']}" font-size="12">Asia/Dhaka · UTC+06:00</text>
  </g>
</svg>
"""
    write_svg("hero.svg", svg)


def build_button(filename: str, label: str, width: int = 156) -> None:
    safe_label = escape(label.upper())
    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="38" viewBox="0 0 {width} 38" role="img" aria-label="{escape(label)}">
  <rect x="0.75" y="0.75" width="{width - 1.5}" height="36.5" rx="7" fill="{T['accent_dim']}" stroke="{T['accent']}" stroke-opacity="0.45" stroke-width="1.2"/>
  <text x="{width / 2}" y="23" text-anchor="middle" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11.5" font-weight="700" letter-spacing="1" fill="{T['accent_text']}">{safe_label}</text>
</svg>
"""
    write_svg(filename, svg)


def build_stats(data: dict) -> None:
    user = data["user"]
    repos = data["repos"]
    public_repos = user.get("public_repos", len(repos))
    # Count real project repos excluding the special profile README repo
    project_count = len(repos) if repos else max(0, int(public_repos) - 1)
    lang_totals: dict[str, int] = data["lang_totals"]

    if not lang_totals:
        # Fallback from primary language on each repo
        for repo in repos:
            lang = repo.get("language")
            if lang:
                lang_totals[lang] = lang_totals.get(lang, 0) + 1

    sorted_langs = sorted(lang_totals.items(), key=lambda kv: kv[1], reverse=True)
    top_langs = sorted_langs[:3]
    total_bytes = sum(v for _, v in top_langs) or 1
    primary_lang = top_langs[0][0] if top_langs else "TypeScript"

    # Build stacked bar segments
    bar_width = 400.0
    cur_x = 24.0
    segments = []
    legend = []
    for idx, (lang, val) in enumerate(top_langs):
        pct = (val / total_bytes) * 100.0
        seg_w = bar_width * (val / total_bytes)
        color = LANG_COLORS[idx % len(LANG_COLORS)]
        segments.append(f'<rect x="{cur_x:.1f}" y="56" width="{seg_w:.1f}" height="13" fill="{color}"/>')
        cur_x += seg_w
        lx = 24 + idx * 138
        legend.append(
            f'<circle cx="{lx + 5}" cy="96" r="4.5" fill="{color}"/>'
            f'<text x="{lx + 15}" y="100" fill="{T["text"]}">{escape(lang)} <tspan fill="{T["sub"]}">{round(pct)}%</tspan></text>'
        )

    bd_tz = timezone(timedelta(hours=6))
    updated = datetime.now(bd_tz).strftime("%b %d, %Y")

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="148" viewBox="0 0 900 148" role="img" aria-label="GitHub Stats and Top Languages">
  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, sans-serif; }}
  </style>
  <g>
    <rect x="0.75" y="0.75" width="208.5" height="146.5" rx="14" fill="{T['card']}" stroke="{T['border']}" stroke-width="1.5"/>
    <text class="mono" x="24" y="34" fill="{T['sub']}" font-size="11" letter-spacing="1">PUBLIC PROJECTS</text>
    <text class="sans" x="24" y="92" fill="{T['accent']}" font-size="46" font-weight="700">{project_count:02d}</text>
    <text class="sans" x="24" y="122" fill="{T['muted']}" font-size="12">Auto-synced via API</text>
  </g>
  <g transform="translate(226, 0)">
    <rect x="0.75" y="0.75" width="208.5" height="146.5" rx="14" fill="{T['card']}" stroke="{T['border']}" stroke-width="1.5"/>
    <text class="mono" x="24" y="34" fill="{T['sub']}" font-size="11" letter-spacing="1">PRIMARY LANGUAGE</text>
    <text class="sans" x="24" y="86" fill="{T['text']}" font-size="28" font-weight="700">{escape(primary_lang)}</text>
    <text class="sans" x="24" y="122" fill="{T['muted']}" font-size="12">Full-Stack Web Apps</text>
  </g>
  <g transform="translate(452, 0)">
    <rect x="0.75" y="0.75" width="446.5" height="146.5" rx="14" fill="{T['card']}" stroke="{T['border']}" stroke-width="1.5"/>
    <text class="mono" x="24" y="34" fill="{T['sub']}" font-size="11" letter-spacing="1">TOP LANGUAGES · PUBLIC REPOS</text>
    <clipPath id="bar"><rect x="24" y="56" width="400" height="13" rx="6.5"/></clipPath>
    <g clip-path="url(#bar)">
      {''.join(segments)}
    </g>
    <g class="mono" font-size="11.5">
      {''.join(legend)}
    </g>
    <text class="sans" x="24" y="128" fill="{T['muted']}" font-size="11.5">Updated automatically by GitHub Actions · {updated}</text>
  </g>
</svg>
"""
    write_svg("stats.svg", svg)


def build_heatmap(data: dict) -> None:
    contribs: list[tuple[str, int]] = data["contributions"]
    total_contribs = data["total_contribs"]

    # Show last 36 weeks (approx 8 months / 252 days)
    max_days = 36 * 7
    recent = contribs[-max_days:] if contribs else []

    if not recent:
        # Empty grid placeholder until GitHub Actions supplies GITHUB_TOKEN
        bd_tz = timezone(timedelta(hours=6))
        today = datetime.now(bd_tz).date()
        recent = [((today - timedelta(days=i)).isoformat(), 0) for i in reversed(range(max_days))]
        subtitle = "CONTRIBUTION ACTIVITY · SYNCING ON NEXT GITHUB ACTION RUN"
    else:
        subtitle = f"CONTRIBUTION ACTIVITY · {total_contribs} CONTRIBUTIONS (LAST 12 MONTHS)"

    def level(count: int) -> int:
        if count <= 0:
            return 0
        if count == 1:
            return 1
        if count <= 3:
            return 2
        if count <= 6:
            return 3
        return 4

    size, gap = 15, 5
    start_x, start_y = 26, 54
    cells = []
    month_positions: dict[str, int] = {}

    for idx, (date_str, count) in enumerate(recent):
        col = idx // 7
        row = idx % 7
        x = start_x + col * (size + gap)
        y = start_y + row * (size + gap)
        lvl = level(count)
        cells.append(
            f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="3.5" fill="{T["heat"][lvl]}">'
            f'<title>{escape(date_str)}: {count} contributions</title></rect>'
        )
        if row == 0:
            try:
                m = datetime.strptime(date_str, "%Y-%m-%d").strftime("%b")
                if m not in month_positions:
                    month_positions[m] = x
            except ValueError:
                pass

    m_labels = "\n  ".join(
        f'<text class="mono" x="{x}" y="42" fill="{T["muted"]}" font-size="10.5">{m}</text>'
        for m, x in month_positions.items()
    )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="210" viewBox="0 0 900 210" role="img" aria-label="Contribution Activity Heatmap">
  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
  </style>
  <rect x="0.75" y="0.75" width="898.5" height="208.5" rx="14" fill="{T['card']}" stroke="{T['border']}" stroke-width="1.5"/>
  <text class="mono" x="26" y="25" fill="{T['sub']}" font-size="11" letter-spacing="0.9">{escape(subtitle)}</text>
  {m_labels}
  {''.join(cells)}
  <g transform="translate(768, 180)">
    <text class="mono" x="-34" y="10" fill="{T['muted']}" font-size="10">Less</text>
    <rect x="0" y="0" width="12" height="12" rx="2.5" fill="{T['heat'][0]}"/>
    <rect x="16" y="0" width="12" height="12" rx="2.5" fill="{T['heat'][1]}"/>
    <rect x="32" y="0" width="12" height="12" rx="2.5" fill="{T['heat'][2]}"/>
    <rect x="48" y="0" width="12" height="12" rx="2.5" fill="{T['heat'][3]}"/>
    <rect x="64" y="0" width="12" height="12" rx="2.5" fill="{T['heat'][4]}"/>
    <text class="mono" x="84" y="10" fill="{T['muted']}" font-size="10">More</text>
  </g>
</svg>
"""
    write_svg("heatmap.svg", svg)


def build_terminal(data: dict) -> None:
    repos = data["repos"][:3]
    repo_rows = []
    for i, repo in enumerate(repos):
        y = 64 + i * 28
        name = escape(repo.get("name", ""))
        lang = escape(repo.get("language") or "Code")
        repo_rows.append(
            f'<text class="mono" x="18" y="{y}" fill="{T["text"]}">● {name}</text>'
            f'<text class="mono" x="268" y="{y}" text-anchor="end" fill="{T["accent2"]}" font-size="11">{lang}</text>'
        )

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="232" viewBox="0 0 900 232" role="img" aria-label="Developer Terminal Overview">
  <style>
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 13px; }}
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    .cursor {{ animation: blink 1s step-end infinite; }}
  </style>
  <rect x="0.75" y="0.75" width="898.5" height="230.5" rx="14" fill="{T['card']}" stroke="{T['border']}" stroke-width="1.5"/>
  <rect x="0.75" y="0.75" width="898.5" height="33.25" rx="14" fill="{T['card_alt']}"/>
  <rect x="0.75" y="20" width="898.5" height="14" fill="{T['card_alt']}"/>
  <line x1="0" y1="34" x2="900" y2="34" stroke="{T['border']}" stroke-width="1"/>
  <circle cx="20" cy="17" r="5.5" fill="#ff5f56"/>
  <circle cx="38" cy="17" r="5.5" fill="#ffbd2e"/>
  <circle cx="56" cy="17" r="5.5" fill="#27c93f"/>
  <text class="mono" x="450" y="21" text-anchor="middle" fill="{T['muted']}" font-size="11.5">{USERNAME}@github — whoami</text>

  <g transform="translate(28, 66)">
    <text class="mono" x="0" y="0"><tspan fill="{T['accent']}">➜</tspan> <tspan fill="{T['accent2']}">~</tspan> <tspan fill="{T['text']}">neofetch --developer</tspan></text>
    <text class="mono" x="0" y="30" fill="{T['muted']}">name       : <tspan fill="{T['text']}">Jakaria Tanim</tspan></text>
    <text class="mono" x="0" y="54" fill="{T['muted']}">role       : <tspan fill="{T['accent']}">Full-Stack Web Developer</tspan></text>
    <text class="mono" x="0" y="78" fill="{T['muted']}">focus      : <tspan fill="{T['accent2']}">AI Workflows · Automation · Meta Ads</tspan></text>
    <text class="mono" x="0" y="102" fill="{T['muted']}">location   : <tspan fill="{T['text']}">Bangladesh (UTC+06:00)</tspan></text>
    <text class="mono" x="0" y="126" fill="{T['muted']}">contact    : <tspan fill="{T['text']}">jakaria.learn@gmail.com</tspan></text>
    <text class="mono" x="0" y="150"><tspan fill="{T['accent']}">➜</tspan> <tspan fill="{T['accent2']}">~</tspan> <tspan fill="{T['text']}">git status</tspan> <tspan class="cursor" fill="{T['accent']}">▌</tspan></text>
  </g>

  <g transform="translate(586, 56)">
    <rect width="286" height="150" rx="10" fill="{T['card_alt']}" stroke="{T['accent']}" stroke-opacity="0.28"/>
    <text class="mono" x="18" y="28" fill="{T['accent']}" font-size="11" letter-spacing="0.8">RECENT PUBLIC REPOS</text>
    <line x1="18" y1="38" x2="268" y2="38" stroke="{T['border']}"/>
    {''.join(repo_rows)}
  </g>
</svg>
"""
    write_svg("terminal.svg", svg)


def main() -> None:
    print(f"Fetching public GitHub data for {USERNAME}...")
    data = fetch_github_data()
    build_hero()
    build_button("btn-linkedin.svg", "LinkedIn", 148)
    build_button("btn-facebook.svg", "Facebook", 148)
    build_button("btn-whatsapp.svg", "WhatsApp", 148)
    build_button("btn-email.svg", "Email", 132)
    build_stats(data)
    build_heatmap(data)
    build_terminal(data)
    print(f"Done. SVGs written to {IMG_DIR}")


if __name__ == "__main__":
    main()
