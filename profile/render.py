#!/usr/bin/env python3
"""
Vishesh Anand (ImperialVishesh) — Animated SVG GitHub profile cards.

Every card is a standalone animated SVG (pure CSS keyframes, zero external
dependencies) so it renders cleanly inside GitHub's <img> sandbox.

  python3 profile/render.py                 # render with live API if GITHUB_TOKEN set, else fallback/data file
  python3 profile/render.py --data gh.json  # render using a pre-fetched GraphQL JSON dump
"""
import argparse
import datetime as dt
import json
import os
import urllib.request
from pathlib import Path

USER = "ImperialVishesh"
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "cards"
OUT.mkdir(parents=True, exist_ok=True)

# ─── Palette: dark zinc + emerald accent (matches vishesh-portfolio) ────────
BG = "#09090b"
SURFACE = "#111115"
ELEVATED = "#18181d"
LINE = "#27272a"
LINE_SOFT = "#1f1f23"
TEXT = "#f4f4f5"
MUTED = "#a1a1aa"
DIM = "#71717a"
ACCENT = "#34d399"
ACCENT_SOFT = "#6ee7b7"
ACCENT_DARK = "#064e3b"
TEAL = "#2dd4bf"
SKY = "#38bdf8"
AMBER = "#fbbf24"
VIOLET = "#a78bfa"
ROSE = "#fb7185"
HEAT = ["#18181d", "#064e3b", "#047857", "#10b981", "#34d399", "#6ee7b7"]

SANS = "'Plus Jakarta Sans', 'Inter', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"
MONO = "'JetBrains Mono', 'SFMono-Regular', ui-monospace, SFMono-Regular, Menlo, monospace"

BASE_CSS = f"""
.s {{ font-family: {SANS}; }}
.m {{ font-family: {MONO}; }}
.rise {{ animation: rise .8s cubic-bezier(.16,1,.3,1) both; }}
@keyframes rise {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: translateY(0); }} }}
.fade {{ animation: fade .9s ease both; }}
@keyframes fade {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
.grow {{ transform-box: fill-box; transform-origin: left; animation: grow 1.1s cubic-bezier(.16,1,.3,1) both; }}
@keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
.blink {{ animation: blink 1.1s steps(1) infinite; }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
.pulse {{ transform-box: fill-box; transform-origin: center; animation: pulse 2.2s ease-out infinite; }}
@keyframes pulse {{ 0% {{ opacity: .8; transform: scale(1); }} 80%, 100% {{ opacity: 0; transform: scale(2.4); }} }}
.glow {{ animation: glow 7s ease-in-out infinite; }}
@keyframes glow {{ 0%, 100% {{ opacity: .28; }} 50% {{ opacity: .48; }} }}
.shimmer {{ animation: shimmer 6.5s ease-in-out infinite; }}
@keyframes shimmer {{ 0%, 55% {{ transform: translateX(-120%); }} 90%, 100% {{ transform: translateX(240%); }} }}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
"""


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def save_svg(name, w, h, body, extra_css=""):
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" fill="none">'
        f'<style>{BASE_CSS}{extra_css}</style>'
        f'{body}</svg>\n'
    )
    (OUT / name).write_text(svg, encoding="utf-8")
    print(f"  {name:<26} {len(svg)/1024:6.1f} KB")


def card_frame(w, h, title=None, sub=None, rx=18, uid="c"):
    parts = [
        f'<defs>'
        f'<linearGradient id="{uid}-top" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#ffffff" stop-opacity="0.045"/>'
        f'<stop offset="1" stop-color="#ffffff" stop-opacity="0"/>'
        f'</linearGradient>'
        f'<clipPath id="{uid}-clip"><rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="{rx}"/></clipPath>'
        f'</defs>',
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="{rx}" fill="{SURFACE}" stroke="{LINE}"/>',
        f'<rect x="1" y="1" width="{w-2}" height="74" rx="{rx}" fill="url(#{uid}-top)"/>',
    ]
    if title:
        parts.append(
            f'<text x="30" y="44" class="s fade" font-size="18" font-weight="700" fill="{TEXT}">{esc(title)}</text>'
        )
    if sub:
        parts.append(
            f'<text x="{w-30}" y="43" text-anchor="end" class="m fade" font-size="11" letter-spacing="1" fill="{DIM}">{esc(sub)}</text>'
        )
    return "".join(parts)


def pill_width(label, font_size=11.5, pad_x=14):
    return round(len(label) * (font_size * 0.62) + pad_x * 2)


def fetch_live_data(token):
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          restrictedContributionsCount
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
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
          nodes {
            name
            stargazerCount
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name color }
              }
            }
          }
        }
      }
    }
    """
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": USER}}).encode("utf-8"),
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "profile-cards-renderer",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def compute_stats(raw):
    if not raw or "data" not in raw or not raw["data"].get("user"):
        return {
            "total": 96,
            "commits": 66,
            "prs": 14,
            "issues": 1,
            "private": 12,
            "stars": 0,
            "repos": 4,
            "weeks": [],
            "languages": [
                ("TypeScript", 350539, "#3178c6"),
                ("JavaScript", 42404, "#f1e05a"),
                ("CSS", 8252, "#663399"),
                ("Java", 6705, "#b07219"),
            ],
            "current_streak": 0,
            "longest_streak": 0,
            "active_days": 0,
        }

    u = raw["data"]["user"]
    cc = u["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]

    active_days = sum(1 for d in days if d["contributionCount"] > 0)
    longest = 0
    run = 0
    for d in days:
        if d["contributionCount"] > 0:
            run += 1
            if run > longest:
                longest = run
        else:
            run = 0

    current = 0
    # Allow today to be 0 if not yet committed today
    idx = len(days) - 1
    if idx >= 0 and days[idx]["contributionCount"] == 0:
        idx -= 1
    while idx >= 0 and days[idx]["contributionCount"] > 0:
        current += 1
        idx -= 1

    repos = u["repositories"]["nodes"]
    stars = sum(r.get("stargazerCount", 0) for r in repos)
    lang_map = {}
    for r in repos:
        for edge in r["languages"]["edges"]:
            name = edge["node"]["name"]
            color = edge["node"]["color"] or ACCENT
            prev = lang_map.get(name, (0, color))[0]
            lang_map[name] = (prev + edge["size"], color)
    languages = sorted(((n, sz, c) for n, (sz, c) in lang_map.items()), key=lambda x: -x[1])[:6]

    return {
        "total": cal["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": cc["totalPullRequestContributions"],
        "issues": cc["totalIssueContributions"],
        "private": cc["restrictedContributionsCount"],
        "stars": stars,
        "repos": len(repos),
        "weeks": weeks,
        "languages": languages,
        "current_streak": current,
        "longest_streak": longest,
        "active_days": active_days,
    }


def render_header():
    w, h = 960, 226
    body = f"""
    <defs>
      <radialGradient id="hdr-glow" cx="18%" cy="10%" r="75%">
        <stop offset="0%" stop-color="{ACCENT}" stop-opacity="0.28"/>
        <stop offset="55%" stop-color="{TEAL}" stop-opacity="0.08"/>
        <stop offset="100%" stop-color="{BG}" stop-opacity="0"/>
      </radialGradient>
      <linearGradient id="hdr-bar" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="{ACCENT}" stop-opacity="0"/>
        <stop offset="50%" stop-color="{ACCENT}" stop-opacity="0.9"/>
        <stop offset="100%" stop-color="{TEAL}" stop-opacity="0"/>
      </linearGradient>
      <pattern id="hdr-grid" width="32" height="32" patternUnits="userSpaceOnUse">
        <path d="M 32 0 L 0 0 0 32" fill="none" stroke="{LINE}" stroke-width="0.6" stroke-opacity="0.45"/>
      </pattern>
      <clipPath id="hdr-clip"><rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="20"/></clipPath>
    </defs>
    <g clip-path="url(#hdr-clip)">
      <rect x="0" y="0" width="{w}" height="{h}" fill="{BG}"/>
      <rect x="0" y="0" width="{w}" height="{h}" fill="url(#hdr-grid)"/>
      <rect class="glow" x="0" y="0" width="{w}" height="{h}" fill="url(#hdr-glow)"/>
      <rect x="0" y="0" width="{w}" height="2.5" fill="url(#hdr-bar)"/>

      <!-- Terminal status pill -->
      <g class="rise" style="animation-delay:.05s">
        <rect x="44" y="34" width="256" height="28" rx="14" fill="{ELEVATED}" stroke="{LINE}"/>
        <circle class="pulse" cx="62" cy="48" r="4" fill="{ACCENT}"/>
        <circle cx="62" cy="48" r="4" fill="{ACCENT}"/>
        <text x="76" y="52" class="m" font-size="11" fill="{MUTED}">Junior Software Engineer @ <tspan fill="{ACCENT}">Vigocare</tspan></text>
      </g>

      <!-- Name -->
      <text x="44" y="122" class="s rise" style="animation-delay:.14s" font-size="52" font-weight="800" letter-spacing="-1.5" fill="{TEXT}">
        Hi, I&apos;m <tspan fill="{ACCENT}">Vishesh Anand</tspan>
      </text>

      <!-- Tagline -->
      <text x="44" y="158" class="s rise" style="animation-delay:.24s" font-size="16" fill="{MUTED}">
        Kotlin, Jetpack Compose &amp; Flutter  ·  Full-Stack Web &amp; BLE Systems
      </text>

      <!-- Terminal meta line -->
      <text x="44" y="190" class="m rise" style="animation-delay:.34s" font-size="11.5" fill="{DIM}">
        <tspan fill="{ACCENT}">$</tspan> whoami  —  Hyderabad, India  ·  Rising Star Award  ·  SIH &apos;22 Winner<tspan class="blink" fill="{ACCENT}"> ▋</tspan>
      </text>

      <!-- Subtle decorative code badge on right -->
      <g class="rise" style="animation-delay:.30s">
        <rect x="740" y="52" width="176" height="122" rx="14" fill="{SURFACE}" stroke="{LINE}"/>
        <circle cx="760" cy="70" r="3.5" fill="{ROSE}" opacity="0.8"/>
        <circle cx="772" cy="70" r="3.5" fill="{AMBER}" opacity="0.8"/>
        <circle cx="784" cy="70" r="3.5" fill="{ACCENT}" opacity="0.8"/>
        <line x1="740" y1="84" x2="916" y2="84" stroke="{LINE_SOFT}"/>
        <text x="756" y="106" class="m" font-size="10.5" fill="{DIM}">role: <tspan fill="{TEXT}">&quot;Jr. SWE&quot;</tspan></text>
        <text x="756" y="124" class="m" font-size="10.5" fill="{DIM}">org:  <tspan fill="{ACCENT}">&quot;Vigocare&quot;</tspan></text>
        <text x="756" y="142" class="m" font-size="10.5" fill="{DIM}">app:  <tspan fill="{SKY}">&quot;Mobile+Web&quot;</tspan></text>
        <text x="756" y="160" class="m" font-size="10.5" fill="{DIM}">loc:  <tspan fill="{TEXT}">&quot;IN / HYD&quot;</tspan></text>
      </g>
    </g>
    <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="20" stroke="{LINE}"/>
    """
    save_svg("01-header.svg", w, h, body)


def render_about():
    w, h = 960, 276
    lines = [
        (f'<tspan fill="{VIOLET}">const</tspan> <tspan fill="{TEXT}">vishesh</tspan> <tspan fill="{DIM}">=</tspan> <tspan fill="{MUTED}">{{</tspan>', 0),
        (f'  <tspan fill="{SKY}">role</tspan><tspan fill="{DIM}">:</tspan>       <tspan fill="{ACCENT_SOFT}">&quot;Junior Software Engineer @ Vigocare&quot;</tspan><tspan fill="{DIM}">,</tspan>', 1),
        (f'  <tspan fill="{SKY}">mobile</tspan><tspan fill="{DIM}">:</tspan>     <tspan fill="{MUTED}">[</tspan><tspan fill="{ACCENT_SOFT}">&quot;Kotlin&quot;</tspan>, <tspan fill="{ACCENT_SOFT}">&quot;Jetpack Compose&quot;</tspan>, <tspan fill="{ACCENT_SOFT}">&quot;Flutter&quot;</tspan>, <tspan fill="{ACCENT_SOFT}">&quot;BLE&quot;</tspan><tspan fill="{MUTED}">]</tspan><tspan fill="{DIM}">,</tspan>', 2),
        (f'  <tspan fill="{SKY}">fullstack</tspan><tspan fill="{DIM}">:</tspan>  <tspan fill="{MUTED}">[</tspan><tspan fill="{ACCENT_SOFT}">&quot;Next.js&quot;</tspan>, <tspan fill="{ACCENT_SOFT}">&quot;JavaScript&quot;</tspan>, <tspan fill="{ACCENT_SOFT}">&quot;TypeScript&quot;</tspan>, <tspan fill="{ACCENT_SOFT}">&quot;Supabase&quot;</tspan>, <tspan fill="{ACCENT_SOFT}">&quot;MongoDB&quot;</tspan><tspan fill="{MUTED}">]</tspan><tspan fill="{DIM}">,</tspan>', 3),
        (f'  <tspan fill="{SKY}">building</tspan><tspan fill="{DIM}">:</tspan>   <tspan fill="{MUTED}">[</tspan><tspan fill="{AMBER}">&quot;Nibha Raj Art&quot;</tspan>, <tspan fill="{AMBER}">&quot;Love Me&quot;</tspan>, <tspan fill="{AMBER}">&quot;Mellow Tools&quot;</tspan><tspan fill="{MUTED}">]</tspan><tspan fill="{DIM}">,</tspan>', 4),
        (f'  <tspan fill="{SKY}">honors</tspan><tspan fill="{DIM}">:</tspan>     <tspan fill="{MUTED}">[</tspan><tspan fill="{ROSE}">&quot;Rising Star Award — Vigocare&quot;</tspan>, <tspan fill="{ROSE}">&quot;SIH 2022 Winner (IIT Dhanbad)&quot;</tspan><tspan fill="{MUTED}">]</tspan><tspan fill="{DIM}">,</tspan>', 5),
        (f'  <tspan fill="{SKY}">askMeAbout</tspan><tspan fill="{DIM}">:</tspan> <tspan fill="{ACCENT_SOFT}">&quot;Android, Compose, Flutter, BLE, gRPC, Next.js Full-Stack&quot;</tspan><tspan fill="{DIM}">,</tspan>', 6),
        (f'<tspan fill="{MUTED}">}};</tspan><tspan class="blink" fill="{ACCENT}"> ▋</tspan>', 7),
    ]
    rows = []
    for idx, (content, _) in enumerate(lines):
        y = 92 + idx * 22
        delay = f"{0.08 + idx * 0.06:.2f}s"
        rows.append(
            f'<text x="34" y="{y}" class="m fade" style="animation-delay:{delay}" font-size="11.5" fill="{DIM}">{idx+1:02d}</text>'
            f'<text x="64" y="{y}" class="m rise" style="animation-delay:{delay}" font-size="12.5" fill="{TEXT}">{content}</text>'
        )
    body = (
        card_frame(w, h, "About Me", "about.js", uid="abt")
        + f'<line x1="30" y1="62" x2="{w-30}" y2="62" stroke="{LINE_SOFT}"/>'
        + "".join(rows)
    )
    save_svg("02-about.svg", w, h, body)


def render_stack():
    w, h = 960, 294
    groups = [
        ("MOBILE & ANDROID", ACCENT, ["Kotlin", "Jetpack Compose", "Android", "Flutter", "Dart", "Java"]),
        ("FRONTEND & FULL STACK", SKY, ["Next.js", "React", "JavaScript", "TypeScript", "Tailwind CSS"]),
        ("BACKEND, DATABASES & CLOUD", VIOLET, ["Supabase", "MongoDB", "MySQL", "Firebase", "gRPC", "Google Cloud"]),
        ("TOOLS & PLATFORMS", AMBER, ["Git", "GitHub Actions", "Docker", "Android Studio", "VS Code", "Postman", "Figma", "Vercel"]),
    ]
    parts = [
        card_frame(w, h, "Tech Stack", "core toolkit", uid="stk"),
        f'<line x1="30" y1="62" x2="{w-30}" y2="62" stroke="{LINE_SOFT}"/>',
    ]
    y = 90
    for gi, (label, dot, items) in enumerate(groups):
        parts.append(
            f'<text x="30" y="{y}" class="m fade" style="animation-delay:{gi*0.08:.2f}s" font-size="10.5" letter-spacing="1.2" fill="{DIM}">{esc(label)}</text>'
        )
        x = 30
        py = y + 10
        for ii, item in enumerate(items):
            pw = pill_width(item, 11.5, 13) + 12
            delay = f"{0.06 + gi * 0.08 + ii * 0.03:.2f}s"
            parts.append(
                f'<g class="rise" style="animation-delay:{delay}">'
                f'<rect x="{x}" y="{py}" width="{pw}" height="28" rx="8" fill="{ELEVATED}" stroke="{LINE}"/>'
                f'<circle cx="{x+12}" cy="{py+14}" r="3.2" fill="{dot}"/>'
                f'<text x="{x+22}" y="{py+18}" class="s" font-size="11.5" font-weight="600" fill="{TEXT}">{esc(item)}</text>'
                f'</g>'
            )
            x += pw + 8
        y += 56
    save_svg("03-stack.svg", w, h, "".join(parts))


def render_stats(stats):
    w, h = 470, 206
    metrics = [
        ("TOTAL CONTRIBUTIONS", str(stats["total"]), ACCENT),
        ("COMMITS (1Y)", str(stats["commits"]), TEXT),
        ("PULL REQUESTS", str(stats["prs"]), SKY),
        ("ISSUES / REPOS", f'{stats["issues"]} / {stats["repos"]}', AMBER),
    ]
    parts = [
        card_frame(w, h, "GitHub Stats", f"@{USER}", uid="sts"),
        f'<line x1="30" y1="62" x2="{w-30}" y2="62" stroke="{LINE_SOFT}"/>',
    ]
    for idx, (label, val, color) in enumerate(metrics):
        col = idx % 2
        row = idx // 2
        x = 30 + col * 212
        y = 84 + row * 56
        parts.append(
            f'<g class="rise" style="animation-delay:{0.08 + idx * 0.08:.2f}s">'
            f'<rect x="{x}" y="{y}" width="198" height="46" rx="10" fill="{ELEVATED}" stroke="{LINE_SOFT}"/>'
            f'<text x="{x+14}" y="{y+18}" class="m" font-size="9.5" letter-spacing="0.8" fill="{DIM}">{label}</text>'
            f'<text x="{x+14}" y="{y+37}" class="s" font-size="19" font-weight="800" fill="{color}">{esc(val)}</text>'
            f'</g>'
        )
    save_svg("04-stats.svg", w, h, "".join(parts))


def render_languages(stats):
    w, h = 470, 206
    langs = stats["languages"]
    total = sum(sz for _, sz, _ in langs) or 1
    parts = [
        card_frame(w, h, "Top Languages", "by repo bytes", uid="lng"),
        f'<line x1="30" y1="62" x2="{w-30}" y2="62" stroke="{LINE_SOFT}"/>',
    ]
    bar_x, bar_y, bar_w, bar_h = 30, 82, w - 60, 14
    parts.append(f'<defs><clipPath id="lng-bar"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="7"/></clipPath></defs>')
    parts.append(f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="7" fill="{ELEVATED}"/>')
    cx = bar_x
    bar_segs = []
    for name, sz, color in langs:
        sw = max(3, (sz / total) * bar_w)
        bar_segs.append(f'<rect x="{cx:.1f}" y="{bar_y}" width="{sw:.1f}" height="{bar_h}" fill="{color}"/>')
        cx += sw
    parts.append(f'<g class="grow" clip-path="url(#lng-bar)">{"".join(bar_segs)}</g>')

    for idx, (name, sz, color) in enumerate(langs[:6]):
        col = idx % 2
        row = idx // 2
        lx = 30 + col * 212
        ly = 122 + row * 24
        pct = (sz / total) * 100
        parts.append(
            f'<g class="fade" style="animation-delay:{0.18 + idx * 0.06:.2f}s">'
            f'<circle cx="{lx+6}" cy="{ly-4}" r="4.5" fill="{color}"/>'
            f'<text x="{lx+18}" y="{ly}" class="s" font-size="12.5" font-weight="600" fill="{TEXT}">{esc(name)}</text>'
            f'<text x="{lx+192}" y="{ly}" text-anchor="end" class="m" font-size="11.5" fill="{MUTED}">{pct:.1f}%</text>'
            f'</g>'
        )
    save_svg("04-languages.svg", w, h, "".join(parts))


def render_streak(stats):
    w, h = 960, 146
    items = [
        ("TOTAL CONTRIBUTIONS", f'{stats["total"]}', "past 12 months", ACCENT),
        ("CURRENT STREAK", f'{stats["current_streak"]}d', "consecutive days", TEXT),
        ("LONGEST STREAK", f'{stats["longest_streak"]}d', "best run this year", SKY),
        ("ACTIVE DAYS", f'{stats["active_days"]}', "days with commits", AMBER),
    ]
    parts = [
        card_frame(w, h, "Contribution Streak", "live activity", uid="str"),
    ]
    for idx, (label, val, note, color) in enumerate(items):
        x = 30 + idx * 230
        if idx > 0:
            parts.append(f'<line x1="{x-14}" y1="68" x2="{x-14}" y2="126" stroke="{LINE_SOFT}"/>')
        parts.append(
            f'<g class="rise" style="animation-delay:{0.06 + idx * 0.08:.2f}s">'
            f'<text x="{x}" y="82" class="m" font-size="9.5" letter-spacing="0.9" fill="{DIM}">{label}</text>'
            f'<text x="{x}" y="112" class="s" font-size="28" font-weight="800" fill="{color}">{esc(val)}</text>'
            f'<text x="{x}" y="128" class="s" font-size="11" fill="{MUTED}">{note}</text>'
            f'</g>'
        )
    save_svg("05-streak.svg", w, h, "".join(parts))


def render_contributions(stats):
    """Contribution Tetris — a gantry crane drops every day into place, then clears the line."""
    W, H = 1280, 470
    weeks = stats["weeks"]
    days = [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]]
    if not days:
        today = dt.date.today()
        days = [((today - dt.timedelta(days=370 - i)).isoformat(), 0) for i in range(371)]
    days = days[-371:]

    first = dt.date.fromisoformat(days[0][0])
    pad = (first.weekday() + 1) % 7
    nz = sorted(c for _, c in days if c > 0)
    q = [nz[min(len(nz) - 1, int(len(nz) * p))] for p in (0.25, 0.5, 0.75, 0.93)] if nz else [1, 2, 3, 4]
    lvl = lambda c: 0 if c == 0 else 1 + sum(c > t for t in q)

    cs, gap = 17, 4
    ncols = (pad + len(days) + 6) // 7
    gx = round((W - ncols * (cs + gap) + gap) / 2)
    gy, D, step = 184, 16, 0.045
    MN = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

    cells, mask, labels, last_m = "", "", "", None
    busiest = max(range(len(days)), key=lambda i: days[i][1])
    bxy = None

    for i, (ds, c) in enumerate(days):
        idx = i + pad
        col, row = idx // 7, idx % 7
        x, y = gx + col * (cs + gap), gy + row * (cs + gap)
        d = dt.date.fromisoformat(ds)
        if d.day <= 7 and d.month != last_m:
            labels += f'<text x="{x}" y="{gy - 12}" class="m" font-size="12" fill="{MUTED}">{MN[d.month - 1]}</text>'
            last_m = d.month
        cells += (
            f'<rect class="c" x="{x}" y="{y}" width="{cs}" height="{cs}" rx="4" '
            f'fill="{HEAT[lvl(c)]}" style="animation-delay:{col * step + (6 - row) * 0.05:.2f}s"/>'
        )
        mask += f'<rect x="{x}" y="{y}" width="{cs}" height="{cs}" rx="4"/>'
        if i == busiest:
            bxy = (x + cs / 2, y + cs)
        if i == len(days) - 1:
            cells += (
                f'<rect x="{x - 2}" y="{y - 2}" width="{cs + 4}" height="{cs + 4}" '
                f'rx="5" stroke="{TEXT}" stroke-width="1.5" class="breathe"/>'
            )

    for k, lab in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        labels += (
            f'<text x="{gx - 12}" y="{gy + k * (cs + gap) + 13}" text-anchor="end" '
            f'class="m" font-size="11" fill="{DIM}">{lab}</text>'
        )

    gh, gw = 7 * (cs + gap), ncols * (cs + gap)
    ry = 92

    # Gantry crane: rail, supports, trolley, cable, claw, and held block
    crane = (
        f'<rect x="{gx - 30}" y="{ry - 3}" width="{gw + 60}" height="6" rx="3" fill="{ELEVATED}" stroke="{LINE}"/>'
        + "".join(
            f'<rect x="{gx - 30 + k * 40}" y="{ry - 1}" width="18" height="2" fill="{LINE}"/>'
            for k in range(int((gw + 60) / 40))
        )
        + f'<rect x="{gx - 38}" y="{ry - 10}" width="12" height="{gy + gh - ry + 10}" rx="3" fill="{ELEVATED}" stroke="{LINE}"/>'
          f'<rect x="{gx + gw + 26}" y="{ry - 10}" width="12" height="{gy + gh - ry + 10}" rx="3" fill="{ELEVATED}" stroke="{LINE}"/>'
          f'<g class="trolley">'
          f'<rect x="{gx - 14}" y="{ry - 12}" width="46" height="18" rx="5" fill="{AMBER}"/>'
          f'<circle cx="{gx - 4}" cy="{ry + 6}" r="4" fill="{BG}"/>'
          f'<circle cx="{gx + 22}" cy="{ry + 6}" r="4" fill="{BG}"/>'
          f'<rect x="{gx - 6}" y="{ry - 8}" width="30" height="5" rx="2" fill="{BG}" opacity="0.25"/>'
          f'<g class="cable">'
          f'<path d="M{gx + 9} {ry + 6}V{ry + 34}" stroke="{MUTED}" stroke-width="2"/>'
          f'<path d="M{gx + 9} {ry + 34}l-10 8v8M{gx + 9} {ry + 34}l10 8v8" stroke="{ACCENT}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none" class="claw"/>'
          f'<rect x="{gx + 1}" y="{ry + 40}" width="16" height="16" rx="4" fill="{ACCENT_SOFT}" class="held"/>'
          f'</g>'
          f'<circle cx="{gx + 9}" cy="{ry - 3}" r="3" fill="{ROSE}" class="blink"/>'
          f'</g>'
    )

    sweep = (
        f'<defs>'
        f'<mask id="cm"><g fill="#fff">{mask}</g></mask>'
        f'<linearGradient id="sw" x1="0" x2="1">'
        f'<stop offset="0" stop-color="#d1fae5" stop-opacity="0"/>'
        f'<stop offset="0.5" stop-color="#d1fae5" stop-opacity="0.8"/>'
        f'<stop offset="1" stop-color="#d1fae5" stop-opacity="0"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<g mask="url(#cm)"><rect class="sweep" x="{gx - 160}" y="{gy}" width="160" height="{gh}" fill="url(#sw)"/></g>'
    )

    call = ""
    if bxy and days[busiest][1] > 0:
        bx, by = bxy
        bdate = dt.date.fromisoformat(days[busiest][0]).strftime("%b %d, %Y")
        lab = f'{days[busiest][1]} contributions on {bdate}'
        lw = round(len(lab) * 7.6 + 24)
        lx = min(max(bx - lw / 2, 30), W - 30 - lw)
        ty = gy + gh + 16
        call = (
            f'<g class="tip">'
            f'<path d="M{bx:.0f} {by + 2:.0f}V{ty}" stroke="{TEXT}" stroke-width="1.2" stroke-dasharray="2 3"/>'
            f'<rect x="{lx:.0f}" y="{ty}" width="{lw:.0f}" height="28" rx="8" fill="{TEXT}"/>'
            f'<text x="{lx + 12:.0f}" y="{ty + 18}" class="m" font-size="12" fill="{BG}">{esc(lab)}</text>'
            f'</g>'
        )

    body = card_frame(W, H, f'{stats["total"]:,} contributions in the last year', "CONTRIBUTION TETRIS", uid="cgr")
    body += crane + labels + cells + sweep + call

    lx = W - 32 - 6 * 21 - 82
    body += f'<text x="{lx}" y="{H - 26}" class="m" font-size="12" fill="{DIM}">Less</text>'
    for k in range(6):
        body += f'<rect x="{lx + 40 + k * 21}" y="{H - 39}" width="16" height="16" rx="4" fill="{HEAT[k]}"/>'
    body += f'<text x="{lx + 46 + 6 * 21}" y="{H - 26}" class="m" font-size="12" fill="{DIM}">More</text>'
    body += f'<text x="32" y="{H - 26}" class="m" font-size="12" fill="{DIM}">the crane drops every day into place, then the year clears like a finished line</text>'

    t_end = ncols * step / D * 100
    extra_css = (
        f'.c{{transform-box:fill-box;transform-origin:center;animation:drop {D}s cubic-bezier(.3,.6,.4,1) infinite}}'
        f'@keyframes drop{{0%{{transform:translateY(-110px);opacity:0}}2%{{opacity:1}}6%{{transform:translateY(0)}}7.5%{{transform:translateY(-5px)}}9%{{transform:translateY(0)}}'
        f'85%{{transform:none;opacity:1}}87%{{transform:scale(1.3);opacity:1}}91%,100%{{transform:scale(0);opacity:0}}}}'
        f'.trolley{{animation:trolley {D}s linear infinite}}'
        f'@keyframes trolley{{0%{{transform:translateX(0)}}{t_end:.2f}%,84%{{transform:translateX({gw - cs}px)}}96%,100%{{transform:translateX(0)}}}}'
        f'.held{{animation:held .72s steps(1) infinite}}@keyframes held{{50%{{opacity:0}}}}'
        f'.claw{{transform-box:fill-box;transform-origin:top;animation:claw .72s ease-in-out infinite}}@keyframes claw{{50%{{transform:scaleX(1.35)}}}}'
        f'.sweep{{animation:sweep 5s 3s linear infinite}}@keyframes sweep{{from{{transform:translateX(0)}}to{{transform:translateX({gw + 320}px)}}}}'
        f'.tip{{animation:tip {D}s infinite}}@keyframes tip{{0%,22%{{opacity:0}}27%,82%{{opacity:1}}86%,100%{{opacity:0}}}}'
        f'.breathe{{animation:breathe 2.4s ease-in-out infinite}}@keyframes breathe{{50%{{opacity:.35}}}}'
    )
    save_svg("06-contributions.svg", W, H, body, extra_css=extra_css)


def render_project_card(filename, title, subtitle, desc1, desc2, stack, tag, accent, uid):
    w, h = 470, 174
    parts = [
        card_frame(w, h, None, None, rx=16, uid=uid),
        f'<circle cx="30" cy="36" r="5" fill="{accent}"/>',
        f'<text x="44" y="40" class="s rise" font-size="17" font-weight="700" fill="{TEXT}">{esc(title)}</text>',
        f'<rect x="{w-116}" y="22" width="88" height="22" rx="11" fill="{ELEVATED}" stroke="{LINE}"/>',
        f'<text x="{w-72}" y="37" text-anchor="middle" class="m" font-size="9.5" fill="{accent}">{esc(tag)}</text>',
        f'<text x="30" y="64" class="m fade" font-size="10.5" fill="{accent}">{esc(subtitle)}</text>',
        f'<text x="30" y="92" class="s fade" font-size="12" fill="{MUTED}">{esc(desc1)}</text>',
        f'<text x="30" y="110" class="s fade" font-size="12" fill="{MUTED}">{esc(desc2)}</text>',
        f'<line x1="30" y1="128" x2="{w-30}" y2="128" stroke="{LINE_SOFT}"/>',
    ]
    x = 30
    for tech in stack:
        pw = pill_width(tech, 10, 9)
        parts.append(
            f'<rect x="{x}" y="138" width="{pw}" height="22" rx="6" fill="{ELEVATED}" stroke="{LINE}"/>'
            f'<text x="{x + pw/2}" y="153" text-anchor="middle" class="m" font-size="10" fill="{MUTED}">{esc(tech)}</text>'
        )
        x += pw + 6
    save_svg(filename, w, h, "".join(parts))


def render_achievements():
    w, h = 960, 174
    items = [
        ("AWARD", "Rising Star Award", "Vigocare — engineering impact", ACCENT),
        ("HACKATHON", "SIH 2022 Winner", "IIT Dhanbad · EPFO", AMBER),
        ("COMMUNITY", "Core Member", "Coding Club of RCET", SKY),
        ("CLOUD", "30 Days of GCP", "Google Cloud hands-on labs", VIOLET),
    ]
    parts = [
        card_frame(w, h, "Achievements & Recognition", "highlights", uid="ach"),
        f'<line x1="30" y1="62" x2="{w-30}" y2="62" stroke="{LINE_SOFT}"/>',
    ]
    for idx, (badge, title, detail, color) in enumerate(items):
        x = 30 + idx * 230
        parts.append(
            f'<g class="rise" style="animation-delay:{0.06 + idx * 0.08:.2f}s">'
            f'<rect x="{x}" y="78" width="214" height="72" rx="12" fill="{ELEVATED}" stroke="{LINE_SOFT}"/>'
            f'<text x="{x+14}" y="99" class="m" font-size="9.5" letter-spacing="0.9" fill="{color}">{badge}</text>'
            f'<text x="{x+14}" y="121" class="s" font-size="14.5" font-weight="700" fill="{TEXT}">{esc(title)}</text>'
            f'<text x="{x+14}" y="139" class="s" font-size="11" fill="{MUTED}">{esc(detail)}</text>'
            f'</g>'
        )
    save_svg("09-achievements.svg", w, h, "".join(parts))


def render_link_card(filename, label, sub, color):
    w, h = 180, 62
    body = (
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="12" fill="{SURFACE}" stroke="{LINE}"/>'
        f'<rect x="0.5" y="0.5" width="4" height="{h-1}" rx="2" fill="{color}" opacity="0.85"/>'
        f'<text x="20" y="29" class="s fade" font-size="13.5" font-weight="700" fill="{TEXT}">{esc(label)}</text>'
        f'<text x="20" y="47" class="m fade" font-size="10" fill="{DIM}">{esc(sub)}</text>'
    )
    save_svg(filename, w, h, body)


def render_footer():
    w, h = 960, 82
    today = dt.date.today().strftime("%b %d, %Y")
    body = (
        card_frame(w, h, None, None, rx=16, uid="ftr")
        + f'<text x="{w/2}" y="38" text-anchor="middle" class="s fade" font-size="13.5" font-weight="600" fill="{TEXT}">'
        + f'Thanks for stopping by  ·  <tspan fill="{ACCENT}">Let&apos;s build something impactful.</tspan></text>'
        + f'<text x="{w/2}" y="58" text-anchor="middle" class="m fade" font-size="10" fill="{DIM}">'
        + f'Animated SVG cards refreshed daily via GitHub Actions  ·  Last updated {today}</text>'
    )
    save_svg("11-footer.svg", w, h, body)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", help="Path to pre-fetched GraphQL JSON")
    args = parser.parse_args()

    raw = None
    if args.data:
        raw = json.loads(Path(args.data).read_text(encoding="utf-8"))
    elif os.environ.get("GITHUB_TOKEN"):
        try:
            raw = fetch_live_data(os.environ["GITHUB_TOKEN"])
        except Exception as exc:
            print(f"Warning: live fetch failed ({exc}); using fallback stats")

    stats = compute_stats(raw)
    print(f"Rendering profile cards for {USER} into {OUT}")
    render_header()
    render_about()
    render_stack()
    render_stats(stats)
    render_languages(stats)
    render_streak(stats)
    render_contributions(stats)
    render_project_card(
        "08-project-1.svg",
        "Nibha Raj Art",
        "Fine-Art Portfolio & Studio CMS",
        "Interactive exhibition wall, DSLR viewer, Recharts",
        "analytics, likes, and WebP image proxy.",
        ["Next.js", "TypeScript", "Supabase", "MongoDB"],
        "LIVE",
        ACCENT,
        "pr1",
    )
    render_project_card(
        "08-project-2.svg",
        "Love Me",
        "Interactive Android App",
        "4-tier reactive state engine, scratch-card game,",
        "physics spinner wheel, TTS & haptic cues.",
        ["Kotlin", "Compose", "Android", "TTS"],
        "MOBILE",
        SKY,
        "pr2",
    )
    render_project_card(
        "08-project-3.svg",
        "Mellow Tools",
        "Developer & Productivity Toolkit",
        "Encrypted notes, templates, bookmarks, job",
        "tracking, and admin analytics dashboard.",
        ["React", "TypeScript", "Node.js", "MongoDB"],
        "FULL-STACK",
        VIOLET,
        "pr3",
    )
    render_project_card(
        "08-project-4.svg",
        "Vishesh Portfolio",
        "Personal Developer Website",
        "Dark bento portfolio built in pure JavaScript",
        "with scroll reveals, spotlight cards & motion.",
        ["Next.js 16", "React 19", "JavaScript", "Tailwind"],
        "WEB",
        AMBER,
        "pr4",
    )
    render_achievements()
    render_link_card("10-link-1-email.svg", "Email", "say hello", ROSE)
    render_link_card("10-link-2-linkedin.svg", "LinkedIn", "connect", SKY)
    render_link_card("10-link-3-github.svg", "GitHub", "@ImperialVishesh", ACCENT)
    render_link_card("10-link-4-leetcode.svg", "LeetCode", "Vishesh_Anand", AMBER)
    render_link_card("10-link-5-nibharaj.svg", "Nibha Raj Art", "live gallery", VIOLET)
    render_footer()
    print("Done.")


if __name__ == "__main__":
    main()
