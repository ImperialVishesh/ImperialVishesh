#!/usr/bin/env python3
"""
Vishesh Anand (ImperialVishesh) — Animated SVG GitHub profile cards.

Matches the dark charcoal + tangerine/butter/sage/blush animated bento layout
with 100% Vishesh Anand's own content and live GitHub stats.
Zero external Python dependencies (pure stdlib).

  python3 profile/render.py
  python3 profile/render.py --data gh.json
"""
import argparse
import base64
import datetime as dt
import json
import math
import os
import random
import urllib.request
from pathlib import Path

USER = "ImperialVishesh"
NAME = "Vishesh Anand"
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "cards"
OUT.mkdir(parents=True, exist_ok=True)
ICONS = json.loads((ROOT / "icons.json").read_text(encoding="utf-8"))

# Extra brand icon paths not in base icons.json (24x24 viewBox)
EXTRA_ICONS = {
    "kotlin": {"hex": "7F52FF", "d": "M24 24H0V0h24L12 12Z"},
    "flutter": {"hex": "02569B", "d": "M14.314 0L2.3 12 6 15.7 21.684.013h-7.357zm.014 11.072L7.857 17.53l6.47 6.47H21.7l-6.46-6.468 6.46-6.46h-7.37z"},
    "dart": {"hex": "0175C2", "d": "M4.105 4.105S9.158 1.58 11.684.316a3.079 3.079 0 0 1 1.481-.315c.766.047 1.677.788 1.677.788L24 9.948v9.789h-4.263V24H9.789l-9-9C.303 14.5 0 13.795 0 13.105c0-.319.18-.818.316-1.105l3.789-7.895zm.679.679v11.787c.002.543.021 1.024.498 1.508L10.204 23h8.533v-4.263L4.784 4.784zm12.055-.678c-.899-.896-1.809-1.78-2.74-2.643-.302-.267-.567-.468-1.07-.462-.37.014-.87.195-.87.195L6.341 4.105l10.498.001z"},
    "android": {"hex": "3DDC84", "d": "M18.4395 5.5586c-.675 1.1664-1.352 2.3318-2.0274 3.498-.0366-.0155-.0742-.0286-.1113-.043-1.8249-.6957-3.484-.8-4.42-.787-1.8551.0185-3.3544.4643-4.2597.8203-.084-.1494-1.7526-3.021-2.0215-3.4864a1.1451 1.1451 0 0 0-.1406-.1914c-.3312-.364-.9054-.4859-1.379-.203-.475.282-.7136.9361-.3886 1.5019 1.9466 3.3696-.0966-.2158 1.9473 3.3593.0172.031-.4946.2642-1.3926 1.0177C2.8987 12.176.452 14.772 0 18.9902h24c-.119-1.1108-.3686-2.099-.7461-3.0683-.7438-1.9118-1.8435-3.2928-2.7402-4.1836a12.1048 12.1048 0 0 0-2.1309-1.6875c.6594-1.122 1.312-2.2559 1.9649-3.3848.2077-.3615.1886-.7956-.0079-1.1191a1.1001 1.1001 0 0 0-.8515-.5332c-.5225-.0536-.9392.3128-1.0488.5449zm-.0391 8.461c.3944.5926.324 1.3306-.1563 1.6503-.4799.3197-1.188.0985-1.582-.4941-.3944-.5927-.324-1.3307.1563-1.6504.4727-.315 1.1812-.1086 1.582.4941zM7.207 13.5273c.4803.3197.5506 1.0577.1563 1.6504-.394.5926-1.1038.8138-1.584.4941-.48-.3197-.5503-1.0577-.1563-1.6504.4008-.6021 1.1087-.8106 1.584-.4941z"},
    "supabase": {"hex": "3ECF8E", "d": "M11.9 1.036c-.015-.986-1.26-1.41-1.874-.637L.764 12.05C-.33 13.427.65 15.455 2.409 15.455h9.579l.113 7.51c.014.985 1.259 1.408 1.873.636l9.262-11.653c1.093-1.375.113-3.403-1.645-3.403h-9.642z"},
    "firebase": {"hex": "FFCA28", "d": "M3.89 15.672L6.255.461A.542.542 0 0 1 7.27.288l2.543 4.771zm16.794 3.692l-2.25-14a.54.54 0 0 0-.919-.295L3.316 19.365l7.856 4.427a1.621 1.621 0 0 0 1.588 0zM14.3 7.147l-1.82-3.482a.542.542 0 0 0-.96 0L3.53 17.984z"},
    "vercel": {"hex": "FFFFFF", "d": "M24 22.525H0l12-21.05 12 21.05z"},
    "figma": {"hex": "F24E1E", "d": "M15.852 8.981h-4.588V0h4.588c2.476 0 4.49 2.014 4.49 4.49s-2.014 4.491-4.49 4.491zM12.735 7.51h3.117c1.665 0 3.019-1.355 3.019-3.019s-1.355-3.019-3.019-3.019h-3.117V7.51zm0 1.471H8.148c-2.476 0-4.49-2.014-4.49-4.49S5.672 0 8.148 0h4.588v8.981zm-4.587-7.51c-1.665 0-3.019 1.355-3.019 3.019s1.354 3.02 3.019 3.02h3.117V1.471H8.148zm4.587 15.019H8.148c-2.476 0-4.49-2.014-4.49-4.49s2.014-4.49 4.49-4.49h4.588v8.98zM8.148 8.981c-1.665 0-3.019 1.355-3.019 3.019s1.355 3.019 3.019 3.019h3.117V8.981H8.148zM8.172 24c-2.489 0-4.515-2.014-4.515-4.49s2.014-4.49 4.49-4.49h4.588v4.441c0 2.503-2.047 4.539-4.563 4.539zm-.024-7.51a3.023 3.023 0 0 0-3.019 3.019c0 1.665 1.365 3.019 3.044 3.019 1.705 0 3.093-1.376 3.093-3.068v-2.97H8.148zm7.704 0h-.098c-2.476 0-4.49-2.014-4.49-4.49s2.014-4.49 4.49-4.49h.098c2.476 0 4.49 2.014 4.49 4.49s-2.014 4.49-4.49 4.49zm-.097-7.509c-1.665 0-3.019 1.355-3.019 3.019s1.355 3.019 3.019 3.019h.098c1.665 0 3.019-1.355 3.019-3.019s-1.355-3.019-3.019-3.019h-.098z"},
    "postman": {"hex": "FF6C37", "d": "M13.527.099C6.955-.744.942 3.9.099 10.473c-.843 6.572 3.8 12.584 10.373 13.428 6.573.843 12.587-3.801 13.428-10.374C24.744 6.955 20.101.943 13.527.099z"},
    "linkedin": {"hex": "0A66C2", "d": "M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 0 1-2.063-2.065 2.064 2.064 0 1 1 2.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"},
    "googlecloud": {"hex": "4285F4", "d": "M12.19 2.38a9.344 9.344 0 0 0-9.234 6.893c.053-.02-.055.013 0 0-3.875 2.551-3.922 8.11-.247 10.941l.006-.007-.007.03a6.717 6.717 0 0 0 4.077 1.356h5.173l.03.03h5.192c6.687.053 9.376-8.605 3.835-12.35a9.365 9.365 0 0 0-8.825-6.893z"},
    "androidstudio": {"hex": "3DDC84", "d": "M12 0C5.373 0 0 5.373 0 12s5.373 12 12 12 12-5.373 12-12S18.627 0 12 0zm0 3.2c1.1 0 2 .9 2 2 0 .7-.4 1.4-1 1.7l3.2 8.5 1.8-.5v1.6l-1.2.4.8 2.1h-1.6l-.7-1.8H8.7l-.7 1.8H6.4l.8-2.1-1.2-.4v-1.6l1.8.5L11 6.9c-.6-.3-1-1-1-1.7 0-1.1.9-2 2-2zm0 5.4-2.1 5.8h4.2L12 8.6z"},
}
ICONS.update(EXTRA_ICONS)

# ─── Palette: charcoal + tangerine / butter / sage / blush (matches ref) ────
BG, BG2, LINE = "#0F1012", "#17191C", "#26292E"
TEXT, MUTE, DIM, INK = "#F3EEE6", "#A29C94", "#5E5A55", "#16130F"
TANG, BUTTER, SAGE, BLUSH = "#FF8A3D", "#FFD45C", "#8FD694", "#FF9EB1"
HEAT = ["#1C1E22", "#2E4429", "#4C7A38", "#8FD694", "#FFD45C", "#FF8A3D"]

SANS = "'Bricolage Grotesque', 'Plus Jakarta Sans', 'Inter', system-ui, -apple-system, sans-serif"
MONO = "'Fragment Mono', 'JetBrains Mono', 'SFMono-Regular', ui-monospace, monospace"

BASE_CSS = f"""
.b{{font-family:{SANS}}}.m{{font-family:{MONO}}}
.rise{{animation:rise .9s cubic-bezier(.16,1,.3,1) both}}@keyframes rise{{from{{opacity:0;transform:translateY(16px)}}}}
.fade{{animation:fade 1s ease both}}@keyframes fade{{from{{opacity:0}}}}
.pop{{transform-box:fill-box;transform-origin:center;animation:pop .7s cubic-bezier(.34,1.56,.64,1) both}}@keyframes pop{{from{{opacity:0;transform:scale(.3)}}}}
.blink{{animation:blink 1.1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
.breathe{{animation:breathe 2.4s ease-in-out infinite}}@keyframes breathe{{50%{{opacity:.35}}}}
.grow{{transform-box:fill-box;transform-origin:left;animation:grow 1.3s cubic-bezier(.16,1,.3,1) both}}@keyframes grow{{from{{transform:scaleX(0)}}}}
.shine{{animation:shine 6s ease-in-out infinite}}@keyframes shimmer{{0%{{opacity:0}}}}@keyframes shine{{0%,55%{{transform:translateX(-120%)}}85%,100%{{transform:translateX(220%)}}}}
"""
REDUCED = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def tw(key, s, size, ls=0.0):
    ratio = 0.62 if key == "mo" else (0.58 if key == "b8" else 0.54)
    return len(s) * (size * ratio) + ls * max(0, len(s) - 1)


def _lum(hx):
    hx = hx.lstrip("#")
    r, g, b = (int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def shade(hx, f):
    hx = hx.lstrip("#")
    c = [int(hx[i:i + 2], 16) for i in (0, 2, 4)]
    c = [int(v * f) if f < 1 else int(v + (255 - v) * (f - 1)) for v in c]
    return "#" + "".join(f"{max(0, min(255, v)):02x}" for v in c)


def poly(pts):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"


def icon(slug, x, y, size, color=None):
    ic = ICONS[slug]
    col = color or ("#" + ic["hex"])
    if color is None and _lum(col) < 0.08:
        col = TEXT
    return f'<g transform="translate({x} {y}) scale({size / 24:.4f})"><path d="{ic["d"]}" fill="{col}"/></g>'


def star(cx, cy, r, fill, n=5, inner=0.45):
    pts = []
    for k in range(n * 2):
        a = -math.pi / 2 + k * math.pi / n
        rr = r if k % 2 == 0 else r * inner
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return f'<path d="{poly(pts)}" fill="{fill}"/>'


def doc(name, w, h, body, css=""):
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">'
        f'<style>{BASE_CSS}{css}{REDUCED}</style>{body}</svg>\n'
    )
    (OUT / name).write_text(svg, encoding="utf-8")
    print(f"  {name:<28} {len(svg) / 1024:7.1f} KB")


def card(w, h, title=None, sub=None, rx=18, fill=BG):
    s = (
        f'<defs><linearGradient id="topglow" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#fff" stop-opacity=".045"/>'
        f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{fill}" stroke="{LINE}"/>'
        f'<rect x="1" y="1" width="{w - 2}" height="80" rx="{rx}" fill="url(#topglow)" opacity=".5"/>'
    )
    if title:
        s += f'<text x="32" y="48" class="b fade" font-weight="700" font-size="21" fill="{TEXT}">{esc(title)}</text>'
    if sub:
        s += f'<text x="{w - 32}" y="47" text-anchor="end" class="m fade" font-size="11.5" letter-spacing="1" fill="{DIM}">{esc(sub)}</text>'
    return s


def fmt(d):
    return dt.date.fromisoformat(d).strftime("%b %d, %Y") if d else "—"


def streaks(days):
    longest = run = 0
    ls = le = ""
    rs = ""
    for ds, c in days:
        if c > 0:
            if run == 0:
                rs = ds
            run += 1
            if run > longest:
                longest, ls, le = run, rs, ds
        else:
            run = 0
    cur = 0
    cs = ce = ""
    idx = len(days) - 1
    if idx >= 0 and days[idx][1] == 0:
        idx -= 1
    if idx >= 0:
        ce = days[idx][0]
    while idx >= 0 and days[idx][1] > 0:
        cs = days[idx][0]
        cur += 1
        idx -= 1
    return cur, cs, ce, longest, ls, le


def load_avatar():
    av_path = ROOT / "avatar.png"
    if av_path.exists():
        b64 = base64.b64encode(av_path.read_bytes()).decode("ascii")
        return f"data:image/png;base64,{b64}"
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        try:
            req = urllib.request.Request(
                f"https://api.github.com/users/{USER}",
                headers={"Authorization": f"bearer {token}", "User-Agent": "profile-cards"},
            )
            with urllib.request.urlopen(req, timeout=15) as r:
                url = json.loads(r.read().decode("utf-8"))["avatar_url"] + "&s=360"
            with urllib.request.urlopen(url, timeout=15) as r:
                raw = r.read()
            b64 = base64.b64encode(raw).decode("ascii")
            return f"data:image/png;base64,{b64}"
        except Exception:
            pass
    return ""


def fetch_gql(token):
    q = """
    query($login: String!) {
      user(login: $login) {
        followers { totalCount }
        createdAt
        repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, PULL_REQUEST, ISSUE]) { totalCount }
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          restrictedContributionsCount
          contributionCalendar {
            totalContributions
            weeks { contributionDays { date contributionCount } }
          }
        }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
          nodes {
            name
            stargazerCount
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges { size node { name color } }
            }
          }
        }
      }
    }
    """
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q, "variables": {"login": USER}}).encode("utf-8"),
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "profile-cards-renderer",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def load_stats(data_path=None):
    raw = None
    if data_path:
        raw = json.loads(Path(data_path).read_text(encoding="utf-8"))
    elif os.environ.get("GITHUB_TOKEN"):
        try:
            raw = fetch_gql(os.environ["GITHUB_TOKEN"])
        except Exception as exc:
            print(f"Warning: live fetch failed ({exc}); using fallback stats")

    if raw and "data" in raw and raw["data"].get("user"):
        u = raw["data"]["user"]
        cc = u["contributionsCollection"]
        cal = cc["contributionCalendar"]
        days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
        repos = u["repositories"]["nodes"]
        stars = sum(r.get("stargazerCount", 0) for r in repos)
        lmap = {}
        for r in repos:
            for e in r["languages"]["edges"]:
                n = e["node"]["name"]
                c = e["node"]["color"] or SAGE
                lmap[n] = (lmap.get(n, (0, c))[0] + e["size"], c)
        langs = sorted(((n, sz, c) for n, (sz, c) in lmap.items()), key=lambda x: -x[1])
        created = u.get("createdAt", "2022-06-16T00:00:00Z")
        years = max(1, dt.date.today().year - int(created[:4]))
        return {
            "total": cal["totalContributions"],
            "commits": cc["totalCommitContributions"],
            "prs": cc["totalPullRequestContributions"],
            "issues": cc["totalIssueContributions"],
            "private": cc["restrictedContributionsCount"],
            "contributed": u.get("repositoriesContributedTo", {}).get("totalCount", 0),
            "followers": u.get("followers", {}).get("totalCount", 0),
            "stars": stars,
            "repos": len(repos),
            "years": years,
            "days": days,
            "langs": langs,
            "sample": False,
        }

    today = dt.date.today()
    days = [((today - dt.timedelta(days=370 - i)).isoformat(), 0) for i in range(371)]
    return {
        "total": 96,
        "commits": 66,
        "prs": 14,
        "issues": 1,
        "private": 12,
        "contributed": 3,
        "followers": 0,
        "stars": 0,
        "repos": 4,
        "years": 4,
        "days": days,
        "langs": [
            ("TypeScript", 350539, "#3178c6"),
            ("JavaScript", 42404, "#f1e05a"),
            ("CSS", 8252, "#663399"),
            ("Java", 6705, "#b07219"),
        ],
        "sample": True,
    }


# ─────────── 01 · HEADER: avatar + radial contribution halo + orbiting icons ───────────
def header(st):
    W, H = 1280, 560
    src = load_avatar()
    cx, cy, R = 300, 288, 150
    days = st["days"][-364:]
    weeks = [sum(c for _, c in days[k * 7:(k + 1) * 7]) for k in range(min(52, len(days) // 7))]
    mx = max(weeks) or 1
    halo = ""
    for k, v in enumerate(weeks):
        a = -90 + k * 360 / max(len(weeks), 1)
        lvl = 0 if v == 0 else min(5, 1 + int(v / mx * 4.999))
        halo += (
            f'<g transform="rotate({a:.2f} {cx} {cy})">'
            f'<rect class="bar" x="{cx + R + 20}" y="{cy - 4}" width="{8 + 30 * v / mx:.1f}" height="8" rx="3" '
            f'fill="{HEAT[lvl] if lvl else "#2A2D32"}" style="animation-delay:{.6 + k * .02:.2f}s"/></g>'
        )
    orbit_icons = ["kotlin", "flutter", "react", "nextdotjs", "javascript", "typescript", "supabase", "mongodb"]
    RO = R + 82
    orb = ""
    for k, slug in enumerate(orbit_icons):
        a = math.radians(-90 + k * 360 / len(orbit_icons) + 22)
        x, y = cx + RO * math.cos(a), cy + RO * math.sin(a)
        orb += (
            f'<g transform="translate({x:.1f} {y:.1f})"><g>'
            f'<animateTransform attributeName="transform" type="rotate" from="0" to="-360" dur="60s" repeatCount="indefinite"/>'
            f'<circle r="23" fill="{BG2}" stroke="{LINE}"/>{icon(slug, -11, -11, 22)}</g></g>'
        )
    sx, sy = cx + R * 0.72, cy + R * 0.72
    avatar_el = (
        f'<image href="{src}" xlink:href="{src}" x="{cx - R}" y="{cy - R}" width="{2 * R}" height="{2 * R}" '
        f'clip-path="url(#pc)" preserveAspectRatio="xMidYMid slice"/>'
        if src else
        f'<text x="{cx}" y="{cy + 28}" text-anchor="middle" class="b" font-weight="800" font-size="78" fill="{TANG}">VA</text>'
    )
    portrait = (
        f'<defs><clipPath id="pc"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>'
        f'<linearGradient id="ring" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{TANG}"/><stop offset=".5" stop-color="{BUTTER}"/><stop offset="1" stop-color="{SAGE}"/></linearGradient>'
        f'<radialGradient id="glow"><stop offset="0" stop-color="{TANG}" stop-opacity=".28"/><stop offset="1" stop-color="{TANG}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".9" stop-color="{BUTTER}" stop-opacity=".25"/>'
        f'<stop offset="1" stop-color="#fff" stop-opacity=".8"/></linearGradient></defs>'
        f'<circle cx="{cx}" cy="{cy}" r="{R + 120}" fill="url(#glow)"/>'
        f'<g><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="60s" repeatCount="indefinite"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{RO}" stroke="{LINE}" stroke-dasharray="2 7"/>{orb}</g>'
        f'{halo}'
        f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{BG2}"/>'
        f'<g class="fade">{avatar_el}'
        f'<g clip-path="url(#pc)"><rect class="scan" x="{cx - R}" y="{cy - R - 60}" width="{2 * R}" height="60" fill="url(#scan)"/></g></g>'
        f'<circle cx="{cx}" cy="{cy}" r="{R + 7}" stroke="url(#ring)" stroke-width="4" class="ringspin" '
        f'stroke-dasharray="{2 * math.pi * (R + 7) * .78:.0f} {2 * math.pi * (R + 7) * .22:.0f}" stroke-linecap="round"/>'
        f'<g class="pop" style="animation-delay:1.1s">'
        f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="26" fill="{BG2}" stroke="{BG}" stroke-width="4"/>'
        f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="12" stroke="{TANG}" stroke-width="3"/>'
        f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="4" fill="{TANG}" class="breathe"/></g>'
    )
    x0 = 610
    roles = [
        "Junior Software Engineer @ Vigocare",
        "Kotlin, Jetpack Compose & Flutter",
        "Full-Stack Web & BLE Systems",
        "Smart India Hackathon '22 Winner",
    ]
    TD, n = 14, len(roles)
    per = 100 / n
    typing, css_type = "", ""
    for k, r in enumerate(roles):
        wpx = tw("mo", r, 21) + 8
        a0, a1 = k * per, (k + 1) * per
        t_in, t_out = a0 + per * 0.38, a0 + per * 0.97
        typing += (
            f'<g class="ty{k}"><clipPath id="tc{k}"><rect class="tw{k}" x="{x0}" y="236" width="{wpx:.0f}" height="36"/></clipPath>'
            f'<text x="{x0}" y="262" class="m" font-size="21" fill="{BUTTER}" clip-path="url(#tc{k})">{esc(r)}</text>'
            f'<rect class="cu{k}" x="{x0}" y="240" width="10" height="26" fill="{TANG}"/></g>'
        )
        steps_w = "".join(f"{a0 + (t_in - a0) * j / len(r):.2f}%{{width:{tw('mo', r[:j], 21):.0f}px}}" for j in range(len(r) + 1))
        steps_x = "".join(f"{a0 + (t_in - a0) * j / len(r):.2f}%{{transform:translateX({tw('mo', r[:j], 21) + 2:.0f}px)}}" for j in range(len(r) + 1))
        css_type += (
            f".ty{k}{{opacity:0;animation:ty{k} {TD}s linear infinite}}"
            f"@keyframes ty{k}{{0%{{opacity:0}}{max(0, a0 - .01):.2f}%{{opacity:0}}{a0:.2f}%,{a1 - .01:.2f}%{{opacity:1}}{a1:.2f}%,100%{{opacity:0}}}}"
            f".tw{k}{{animation:tw{k} {TD}s steps(1) infinite}}@keyframes tw{k}{{0%{{width:0}}{steps_w}{t_out:.2f}%{{width:0}}}}"
            f".cu{k}{{animation:cu{k} {TD}s steps(1) infinite}}@keyframes cu{k}{{0%{{transform:translateX(0)}}{steps_x}{t_out:.2f}%{{transform:translateX(0)}}}}"
        )
    right = (
        f'<text x="{x0}" y="132" class="m rise" font-size="15" fill="{MUTE}">~/github <tspan fill="{SAGE}">$</tspan> whoami</text>'
        f'<text x="{x0 - 3}" y="212" class="b rise" font-weight="800" font-size="68" letter-spacing="-2.5" fill="{TEXT}" style="animation-delay:.15s">{NAME}</text>'
        + typing
    )
    chips = [
        ("pin", "Hyderabad, Telangana, India"),
        ("cap", "Rungta College of Engineering & Technology (B.Tech '25)"),
        ("bolt", "Honors: Rising Star Award · SIH 2022 Winner (EPFO)"),
    ]
    y = 322
    for k, (ic, t) in enumerate(chips):
        if ic == "pin":
            g = f'<path d="M{x0 + 9} {y - 15}a6 6 0 0 1 6 6c0 5-6 11-6 11s-6-6-6-11a6 6 0 0 1 6-6z" stroke="{TANG}" stroke-width="1.8"/><circle cx="{x0 + 9}" cy="{y - 9}" r="2" fill="{TANG}"/>'
        elif ic == "cap":
            g = f'<path d="M{x0} {y - 9}l9 -5l9 5l-9 5z" stroke="{BUTTER}" stroke-width="1.8" stroke-linejoin="round"/><path d="M{x0 + 4} {y - 6}v5c3 2 7 2 10 0v-5" stroke="{BUTTER}" stroke-width="1.8"/>'
        else:
            g = f'<path d="M{x0 + 11} {y - 16}l-7 9h5l-2 8l7 -10h-5z" fill="{SAGE}"/>'
        right += f'<g class="rise" style="animation-delay:{.4 + k * .08:.2f}s">{g}<text x="{x0 + 30}" y="{y}" class="b" font-weight="500" font-size="16.5" fill="{MUTE}">{esc(t)}</text></g>'
        y += 34
    right += f'<rect x="{x0}" y="420" width="{W - 60 - x0}" height="1" fill="{LINE}"/>'
    x = x0
    for k, (v, lab) in enumerate([(st["followers"], "followers"), (st["stars"], "stars"), (st["repos"], "repositories"), (st["total"], "contributions / yr")]):
        right += (
            f'<g class="rise" style="animation-delay:{.7 + k * .08:.2f}s">'
            f'<text x="{x}" y="472" class="b" font-weight="800" font-size="34" letter-spacing="-1" fill="{TEXT}">{v:,}</text>'
            f'<text x="{x}" y="496" class="m" font-size="12" fill="{DIM}">{lab}</text></g>'
        )
        x += max(tw("b8", f"{v:,}", 34, -1), tw("mo", lab, 12)) + 52
    css = (
        css_type
        + ".bar{transform-box:fill-box;transform-origin:left center;animation:bar 1s cubic-bezier(.34,1.56,.64,1) both}@keyframes bar{from{transform:scaleX(0)}}"
        + f".scan{{animation:scan 9s linear infinite}}@keyframes scan{{0%,30%{{transform:translateY(0);opacity:0}}32%{{opacity:1}}50%{{transform:translateY({2 * R + 60}px);opacity:1}}52%,100%{{opacity:0}}}}"
        + f".ringspin{{transform-box:view-box;transform-origin:{cx}px {cy}px;animation:rs 9s linear infinite}}@keyframes rs{{to{{transform:rotate(360deg)}}}}"
    )
    doc("01-header.svg", W, H, card(W, H) + portrait + right, css)
    return src


# ─────────── 02 · ABOUT as a live chat ───────────
def about(avatar_src):
    W, H = 1280, 600
    msgs = [
        ("in", "Hey! Quick intro?"),
        ("out", "Hi, I’m Vishesh — Junior Software Engineer @ Vigocare."),
        ("in", "What do you build?"),
        ("out", "Mobile apps in Kotlin, Jetpack Compose & Flutter + full-stack web."),
        ("in", "Tech you reach for?"),
        ("out", "Kotlin · Compose · Flutter · Next.js · JS · TS · Supabase · MongoDB"),
        ("in", "Any proud projects?"),
        ("out", "Nibha Raj Art, Love Me & Mellow Tools — plus SIH '22 Winner & Rising Star!"),
    ]
    D = 22
    av = (
        f'<image href="{avatar_src}" xlink:href="{avatar_src}" x="36" y="17" width="44" height="44" clip-path="url(#av)"/>'
        if avatar_src else
        f'<circle cx="58" cy="39" r="22" fill="{TANG}"/><text x="58" y="45" text-anchor="middle" class="b" font-weight="800" font-size="16" fill="{INK}">VA</text>'
    )
    body = card(W, H) + (
        f'<path d="M1 77V19A18 18 0 0 1 19 1H{W - 19}A18 18 0 0 1 {W - 1} 19V77Z" fill="{BG2}"/>'
        f'<rect x="0" y="77" width="{W}" height="1" fill="{LINE}"/>'
        f'<clipPath id="av"><circle cx="58" cy="39" r="22"/></clipPath>{av}'
        f'<circle cx="76" cy="56" r="6" fill="{SAGE}" stroke="{BG2}" stroke-width="3"/>'
        f'<text x="96" y="36" class="b" font-weight="700" font-size="18" fill="{TEXT}">{NAME}</text>'
        f'<text x="96" y="57" class="m" font-size="12" fill="{SAGE}">online · usually replies in a commit</text>'
        f'<text x="{W - 32}" y="45" text-anchor="end" class="m" font-size="12" fill="{DIM}">ABOUT ME</text>'
    )
    css = ""
    y = 112
    t = 0.6
    for k, (side, txt) in enumerate(msgs):
        maxw = 680
        lines, cur = [], ""
        for wd in txt.split():
            if tw("b5", (cur + " " + wd).strip(), 17) > maxw:
                lines.append(cur.strip())
                cur = wd
            else:
                cur += " " + wd
        lines.append(cur.strip())
        bw = max(tw("b5", l, 17) for l in lines) + 40
        bh = 22 * len(lines) + 22
        out = side == "out"
        bx = W - 40 - bw if out else 40
        fill, col = (TANG, INK) if out else (BG2, TEXT)
        tail = (
            f'<path d="M{bx + bw - 14:.0f} {y + bh - 2}l16 6l-6 -14z" fill="{fill}"/>'
            if out else
            f'<path d="M{bx + 14} {y + bh - 2}l-16 6l6 -14z" fill="{fill}"/>'
        )
        txts = "".join(
            f'<text x="{bx + 20:.0f}" y="{y + 27 + i * 22}" class="b" font-weight="500" font-size="16.5" fill="{col}">{esc(l)}</text>'
            for i, l in enumerate(lines)
        )
        p_dots, p_show = max(0, (t - 0.9) / D * 100), t / D * 100
        dots = "".join(
            f'<circle cx="{(W - 96 if out else 72) + i * 14}" cy="{y + 20}" r="4" fill="{INK if out else MUTE}" class="dj" style="animation-delay:{i * .15:.2f}s"/>'
            for i in range(3)
        )
        body += (
            f'<g class="d{k}"><rect x="{(W - 120) if out else 48}" y="{y}" width="72" height="40" rx="20" fill="{fill}"/>{dots}</g>'
            f'<g class="m{k}"><rect x="{bx:.0f}" y="{y}" width="{bw:.0f}" height="{bh}" rx="20" fill="{fill}"/>{tail}{txts}</g>'
        )
        css += (
            f".d{k}{{opacity:0;animation:d{k} {D}s infinite}}"
            f"@keyframes d{k}{{0%,{p_dots:.2f}%{{opacity:0}}{p_dots + .5:.2f}%,{p_show - .3:.2f}%{{opacity:1}}{p_show:.2f}%,100%{{opacity:0}}}}"
            f".m{k}{{opacity:0;transform-box:fill-box;transform-origin:{'right' if out else 'left'} bottom;animation:m{k} {D}s cubic-bezier(.34,1.56,.64,1) infinite}}"
            f"@keyframes m{k}{{0%,{p_show:.2f}%{{opacity:0;transform:scale(.6) translateY(10px)}}{p_show + 2.5:.2f}%,93%{{opacity:1;transform:none}}97%,100%{{opacity:0;transform:none}}}}"
        )
        y += bh + 14
        t += 1.1 + len(txt) * 0.025
    css += ".dj{animation:dj .9s ease-in-out infinite}@keyframes dj{50%{transform:translateY(-5px);opacity:.4}}"
    doc("02-about.svg", W, H, body, css)


# ─────────── 03 · TECH STACK on spinning 3D rings ───────────
RINGS = [
    ("MOBILE & ANDROID", ["kotlin", "android", "flutter", "dart", "openjdk", "androidstudio"], 1),
    ("FRONTEND & BACKEND", ["nextdotjs", "react", "javascript", "typescript", "tailwindcss", "supabase", "mongodb", "mysql", "firebase", "nodedotjs"], -1),
    ("TOOLS & CLOUD", ["git", "githubactions", "docker", "googlecloud", "postman", "figma", "vercel"], 1),
]


def stack():
    W, H = 1280, 720
    total = sum(len(r[1]) for r in RINGS)
    body = card(W, H, "Tech Stack", f"{total} TOOLS · ALWAYS SPINNING")
    defs = "<defs>"
    for slug in {s for _, items, _ in RINGS for s in items}:
        ic = ICONS[slug]
        col = "#" + ic["hex"]
        if _lum(col) > 0.62:
            col = shade(col, 0.62)
        defs += (
            f'<g id="i-{slug}"><ellipse cy="36" rx="24" ry="5" fill="#000" opacity=".45"/>'
            f'<circle r="32" fill="url(#ball)"/>'
            f'<g transform="translate(-16 -16) scale({32 / 24:.4f})"><path d="{ic["d"]}" fill="{col}"/></g>'
            f'<circle r="32" fill="url(#rim)"/>'
            f'<ellipse cx="-11" cy="-16" rx="13" ry="7" fill="#fff" opacity=".75" transform="rotate(-30 -11 -16)"/>'
            f'<circle cx="12" cy="-20" r="2.2" fill="#fff" opacity=".8"/></g>'
        )
    defs += (
        '<radialGradient id="ball" cx=".38" cy=".32" r=".75"><stop offset="0" stop-color="#FFFFFF"/>'
        '<stop offset=".55" stop-color="#F4EFE6"/><stop offset=".85" stop-color="#D9D1C4"/><stop offset="1" stop-color="#B7AD9E"/></radialGradient>'
        '<radialGradient id="rim" cx=".5" cy=".5" r=".5"><stop offset=".78" stop-color="#000" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#5A5145" stop-opacity=".35"/></radialGradient></defs>'
    )
    cx, RX, RY = 640, 520, 38
    S = 36
    back, front, mid = "", "", ""
    for ri, (label, items, dirn) in enumerate(RINGS):
        cy = 200 + ri * 185
        dur = 30 + ri * 6
        col = [TANG, BUTTER, SAGE][ri]
        mid += (
            f'<ellipse cx="{cx}" cy="{cy}" rx="{RX}" ry="{RY}" stroke="{col}" stroke-opacity=".35" stroke-dasharray="3 6"/>'
            f'<ellipse cx="{cx}" cy="{cy + 2}" rx="90" ry="10" fill="{col}" opacity=".18"/>'
            f'<text x="{cx}" y="{cy - 74}" text-anchor="middle" class="m" font-size="12" letter-spacing="1.6" fill="{col}">{esc(label)}</text>'
        )
        n = len(items)
        for k, slug in enumerate(items):
            tv, sv, ov = [], [], []
            for j in range(S + 1):
                a = 2 * math.pi * (dirn * j / S + k / n)
                x, y = cx + RX * math.sin(a), cy + RY * math.cos(a)
                dpt = (math.cos(a) + 1) / 2
                tv.append(f"{x:.1f} {y:.1f}")
                sv.append(f"{0.62 + 0.5 * dpt:.3f}")
                ov.append(f"{0.6 + 0.4 * dpt:.2f}")
            node = (
                f'<g><animateTransform attributeName="transform" type="translate" values="{";".join(tv)}" dur="{dur}s" repeatCount="indefinite"/>'
                f'<g><animateTransform attributeName="transform" type="scale" values="{";".join(sv)}" dur="{dur}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="{";".join(ov)}" dur="{dur}s" repeatCount="indefinite"/>'
                f'<use href="#i-{slug}" xlink:href="#i-{slug}"/></g></g>'
            )
            back += f'<g clip-path="url(#cb{ri})">{node}</g>'
            front += f'<g clip-path="url(#cf{ri})">{node}</g>'
        defs = defs.replace(
            "</defs>",
            f'<clipPath id="cb{ri}"><rect x="0" y="{cy - 110}" width="{W}" height="110"/></clipPath>'
            f'<clipPath id="cf{ri}"><rect x="0" y="{cy}" width="{W}" height="110"/></clipPath></defs>',
        )
    body += defs + f'<g class="fade" style="animation-delay:.2s">{back}{mid}{front}</g>'
    doc("03-stack.svg", W, H, body)


# ─────────── 04 · STATS in 3D + 3D language donut ───────────
def iso_bar(x, y, w, d, h, col):
    a = [(x, y), (x + w, y + w * 0.5), (x + w, y + w * 0.5 - h), (x, y - h)]
    b = [(x + w, y + w * 0.5), (x + w + d, y + w * 0.5 - d * 0.5), (x + w + d, y + w * 0.5 - d * 0.5 - h), (x + w, y + w * 0.5 - h)]
    t = [(x, y - h), (x + w, y + w * 0.5 - h), (x + w + d, y + w * 0.5 - d * 0.5 - h), (x + d, y - d * 0.5 - h)]
    return f'<path d="{poly(a)}" fill="{shade(col, 0.62)}"/><path d="{poly(b)}" fill="{shade(col, 0.42)}"/><path d="{poly(t)}" fill="{shade(col, 1.15)}"/>'


def stats_card(st):
    W, H = 630, 380
    score = min(100, st["commits"] / 10 + st["stars"] * 1.5 + st["prs"] * 2 + st["followers"] * 0.4 + st["contributed"] * 2)
    grade = "S" if score >= 95 else "A+" if score >= 80 else "A" if score >= 65 else "A-" if score >= 50 else "B+" if score >= 35 else "B"
    rows = [("Stars", st["stars"], BUTTER), ("Commits", st["commits"], TANG), ("PRs", st["prs"], SAGE), ("Issues", st["issues"], BLUSH), ("Contrib.", st["contributed"], "#C9B8FF")]
    body = card(W, H, f"{NAME.split()[0]}’s GitHub Stats")
    mxl = max(math.log10(v + 1) for _, v, _ in rows) or 1
    base = 312
    floor = poly([(34, base + 4), (34 + 5 * 66, base + 4), (34 + 5 * 66 + 40, base - 16), (74, base - 16)])
    body += f'<path d="{floor}" fill="{BG2}"/>'
    for k, (lab, v, col) in enumerate(rows):
        x = 44 + k * 66
        h = 26 + 150 * math.log10(v + 1) / mxl
        body += (
            f'<g class="bar3" style="animation-delay:{.25 + k * .1:.2f}s">{iso_bar(x, base, 30, 22, h, col)}</g>'
            f'<text x="{x + 26}" y="{base - h - 20:.0f}" text-anchor="middle" class="b pop" font-weight="800" font-size="17" fill="{TEXT}" style="animation-delay:{.9 + k * .1:.2f}s">{v:,}</text>'
            f'<text x="{x + 26}" y="{base + 40}" text-anchor="middle" class="m" font-size="11" fill="{MUTE}">{lab}</text>'
        )
    gx, gy, r = 500, 196, 66
    coin = (
        f'<ellipse cx="{gx}" cy="{gy + 92}" rx="58" ry="10" fill="#000" opacity=".45" class="shadow"/>'
        f'<g class="coin"><circle cx="{gx}" cy="{gy}" r="{r}" fill="url(#cg)"/><circle cx="{gx}" cy="{gy}" r="{r - 9}" stroke="{shade(BUTTER, 0.6)}" stroke-width="2"/>'
        f'<circle cx="{gx}" cy="{gy}" r="{r - 9}" fill="url(#cg2)"/>'
        f'<text x="{gx}" y="{gy + 17}" text-anchor="middle" class="b" font-weight="800" font-size="48" fill="{INK}">{grade}</text></g>'
        f'<text x="{gx}" y="{gy + 124}" text-anchor="middle" class="m" font-size="11" letter-spacing="1.5" fill="{DIM}">GITHUB RANK</text>'
    )
    body += (
        f'<defs><linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{shade(BUTTER, 1.3)}"/><stop offset=".5" stop-color="{BUTTER}"/><stop offset="1" stop-color="{shade(TANG, 0.8)}"/></linearGradient>'
        f'<radialGradient id="cg2" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".6" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>'
        + coin
    )
    css = (
        ".bar3{transform-box:fill-box;transform-origin:bottom;animation:b3 1.2s cubic-bezier(.34,1.4,.64,1) both}@keyframes b3{from{transform:scaleY(0)}}"
        f".coin{{transform-box:view-box;transform-origin:{gx}px {gy}px;animation:coinin 1s .3s cubic-bezier(.34,1.56,.64,1) both,flip 6s 1.5s ease-in-out infinite}}"
        "@keyframes coinin{from{transform:scale(0)}}@keyframes flip{0%,70%,100%{transform:scaleX(1)}80%{transform:scaleX(.06)}90%{transform:scaleX(1)}}"
        ".shadow{transform-box:fill-box;transform-origin:center;animation:sh 6s 1.5s ease-in-out infinite}@keyframes sh{0%,70%,100%{transform:scaleX(1)}80%{transform:scaleX(.3)}90%{transform:scaleX(1)}}"
    )
    doc("04-stats.svg", W, H, body, css)


def langs_card(st):
    W, H = 630, 380
    langs = st["langs"][:7]
    tot = sum(l[1] for l in langs) or 1
    body = card(W, H, "Most Used Languages")
    cx, cy, rx, ry, th = 180, 220, 140, 70, 26
    k_in = 0.52
    segs_side, segs_top = "", ""
    a = -math.pi / 2
    for k, (n, v, col) in enumerate(langs):
        a1 = a + 2 * math.pi * v / tot
        steps = max(3, int((a1 - a) / 0.08))
        outer = [(cx + rx * math.cos(a + (a1 - a) * i / steps), cy + ry * math.sin(a + (a1 - a) * i / steps)) for i in range(steps + 1)]
        inner = [(cx + rx * k_in * math.cos(a + (a1 - a) * i / steps), cy + ry * k_in * math.sin(a + (a1 - a) * i / steps)) for i in range(steps + 1)]
        top = poly(outer + inner[::-1])
        wall = ""
        lo, hi = max(a, 0), min(a1, math.pi)
        for (l0, l1) in [(lo, hi), (max(a, 2 * math.pi), min(a1, 3 * math.pi))]:
            if l1 > l0:
                s2 = max(2, int((l1 - l0) / 0.08))
                edge = [(cx + rx * math.cos(l0 + (l1 - l0) * i / s2), cy + ry * math.sin(l0 + (l1 - l0) * i / s2)) for i in range(s2 + 1)]
                wall += f'<path d="{poly(edge + [(x, y + th) for x, y in edge[::-1]])}" fill="{shade(col, 0.55)}"/>'
        lift = "lift" if k == 0 else ""
        segs_side += f'<g class="seg {lift}" style="animation-delay:{.2 + k * .12:.2f}s">{wall}</g>'
        segs_top += f'<g class="seg {lift}" style="animation-delay:{.2 + k * .12:.2f}s"><path d="{top}" fill="{col}" stroke="{BG}" stroke-width="1.5"/></g>'
        a = a1
    body += (
        f'<ellipse cx="{cx}" cy="{cy + th + 16}" rx="{rx + 6}" ry="{ry * 0.5}" fill="#000" opacity=".4"/>'
        f'<g>{segs_side}{segs_top}</g>'
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx * k_in - 1:.0f}" ry="{ry * k_in - 1:.0f}" fill="{BG}"/>'
        f'<text x="{cx}" y="{cy + 7}" text-anchor="middle" class="b pop" font-weight="800" font-size="20" fill="{TEXT}" style="animation-delay:1s">{len(st["langs"])} langs</text>'
    )
    for k, (n, v, col) in enumerate(langs):
        ly = 118 + k * 38
        body += (
            f'<g class="rise" style="animation-delay:{.5 + k * .07:.2f}s"><rect x="372" y="{ly - 13}" width="14" height="14" rx="4" fill="{col}"/>'
            f'<text x="396" y="{ly}" class="b" font-weight="500" font-size="16" fill="{TEXT}">{esc(n)}</text>'
            f'<text x="{W - 34}" y="{ly}" text-anchor="end" class="m" font-size="13" fill="{MUTE}">{100 * v / tot:.1f}%</text></g>'
        )
    css = (
        ".seg{animation:seg 1s cubic-bezier(.34,1.56,.64,1) both}@keyframes seg{from{opacity:0;transform:translateY(-40px)}}"
        ".lift{animation:seg 1s .2s cubic-bezier(.34,1.56,.64,1) both,lift 4s 1.5s ease-in-out infinite}@keyframes lift{0%,100%{transform:none}50%{transform:translateY(-12px)}}"
    )
    doc("04-languages.svg", W, H, body, css)


# ─────────── 05 · STREAK ───────────
def streak_card(st):
    W, H = 1280, 250
    days = st["days"][-365:]
    cur, cs, ce, longest, ls, le = streaks(days)
    body = card(W, H)
    cols = [
        (f"{st['total']:,}", "Total Contributions", f"{fmt(days[0][0])} – Present"),
        (f"{cur}", "Current Streak", f"{fmt(cs)} – {fmt(ce)}" if cur else "start one today"),
        (f"{longest}", "Longest Streak", f"{fmt(ls)} – {fmt(le)}"),
    ]
    for k, (v, lab, sub) in enumerate(cols):
        cx = 213 + k * 427
        if k == 1:
            C = 2 * math.pi * 60
            body += (
                f'<circle cx="{cx}" cy="114" r="60" stroke="{BG2}" stroke-width="7"/>'
                f'<circle cx="{cx}" cy="114" r="60" stroke="{TANG}" stroke-width="7" stroke-linecap="round" '
                f'stroke-dasharray="{C * max(0.03, min(1, cur / max(longest, 1))):.1f} {C:.1f}" '
                f'transform="rotate(-90 {cx} 114)" class="arc" style="--c:{C:.1f}px"/>'
                f'<g class="flame"><path d="M{cx} 30c10 12 18 20 18 32a18 18 0 0 1 -36 0c0 -8 5 -12 8 -18c2 6 5 8 8 8c0 -8 0 -14 2 -22z" fill="{TANG}" stroke="{BG}" stroke-width="5"/>'
                f'<path d="M{cx} 50c4 6 8 9 8 14a8 8 0 0 1 -16 0c0 -5 4 -8 8 -14z" fill="{BUTTER}"/></g>'
                f'<text x="{cx}" y="132" text-anchor="middle" class="b pop" font-weight="800" font-size="46" fill="{TEXT}" style="animation-delay:.8s">{v}</text>'
                f'<text x="{cx}" y="208" text-anchor="middle" class="b" font-weight="700" font-size="18" fill="{TANG}">{lab}</text>'
                f'<text x="{cx}" y="230" text-anchor="middle" class="m" font-size="12" fill="{DIM}">{sub}</text>'
            )
        else:
            body += (
                f'<g class="rise" style="animation-delay:{.2 + k * .1:.2f}s">'
                f'<text x="{cx}" y="118" text-anchor="middle" class="b" font-weight="800" font-size="50" letter-spacing="-1.5" fill="{TEXT}">{v}</text>'
                f'<text x="{cx}" y="156" text-anchor="middle" class="b" font-weight="700" font-size="18" fill="{TEXT}">{lab}</text>'
                f'<text x="{cx}" y="180" text-anchor="middle" class="m" font-size="12" fill="{DIM}">{sub}</text></g>'
            )
        if k < 2:
            body += f'<rect x="{cx + 213}" y="50" width="1" height="150" fill="{LINE}"/>'
    css = (
        ".arc{animation:arc 1.6s .3s cubic-bezier(.16,1,.3,1) both}@keyframes arc{from{stroke-dashoffset:var(--c)}}"
        ".flame{transform-box:fill-box;transform-origin:bottom;animation:flame 1.2s ease-in-out infinite}@keyframes flame{50%{transform:scale(1.08,.94)}}"
    )
    doc("05-streak.svg", W, H, body, css)


# ─────────── 06 · CONTRIBUTION TETRIS (exact match with gantry crane) ───────────
def contrib(st):
    W, H = 1280, 470
    days = st["days"][-371:]
    first = dt.date.fromisoformat(days[0][0])
    pad = (first.weekday() + 1) % 7
    nz = sorted(c for _, c in days if c)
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
            labels += f'<text x="{x}" y="{gy - 12}" class="m" font-size="12" fill="{MUTE}">{MN[d.month - 1]}</text>'
            last_m = d.month
        cells += f'<rect class="c" x="{x}" y="{y}" width="{cs}" height="{cs}" rx="4" fill="{HEAT[lvl(c)]}" style="animation-delay:{col * step + (6 - row) * 0.05:.2f}s"/>'
        mask += f'<rect x="{x}" y="{y}" width="{cs}" height="{cs}" rx="4"/>'
        if i == busiest:
            bxy = (x + cs / 2, y + cs)
        if i == len(days) - 1:
            cells += f'<rect x="{x - 2}" y="{y - 2}" width="{cs + 4}" height="{cs + 4}" rx="5" stroke="{TEXT}" stroke-width="1.5" class="breathe"/>'
    for k, lab in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        labels += f'<text x="{gx - 12}" y="{gy + k * (cs + gap) + 13}" text-anchor="end" class="m" font-size="11" fill="{DIM}">{lab}</text>'
    gh, gw = 7 * (cs + gap), ncols * (cs + gap)
    ry = 92
    crane = (
        f'<rect x="{gx - 30}" y="{ry - 3}" width="{gw + 60}" height="6" rx="3" fill="{BG2}" stroke="{LINE}"/>'
        + "".join(f'<rect x="{gx - 30 + k * 40}" y="{ry - 1}" width="18" height="2" fill="{LINE}"/>' for k in range(int((gw + 60) / 40)))
        + f'<rect x="{gx - 38}" y="{ry - 10}" width="12" height="{gy + gh - ry + 10}" rx="3" fill="{BG2}" stroke="{LINE}"/>'
          f'<rect x="{gx + gw + 26}" y="{ry - 10}" width="12" height="{gy + gh - ry + 10}" rx="3" fill="{BG2}" stroke="{LINE}"/>'
          f'<g class="trolley"><rect x="{gx - 14}" y="{ry - 12}" width="46" height="18" rx="5" fill="{BUTTER}"/>'
          f'<circle cx="{gx - 4}" cy="{ry + 6}" r="4" fill="{INK}"/><circle cx="{gx + 22}" cy="{ry + 6}" r="4" fill="{INK}"/>'
          f'<rect x="{gx - 6}" y="{ry - 8}" width="30" height="5" rx="2" fill="{INK}" opacity=".25"/>'
          f'<g class="cable"><path d="M{gx + 9} {ry + 6}V{ry + 34}" stroke="{MUTE}" stroke-width="2"/>'
          f'<path d="M{gx + 9} {ry + 34}l-10 8v8M{gx + 9} {ry + 34}l10 8v8" stroke="{TANG}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" fill="none" class="claw"/>'
          f'<rect x="{gx + 1}" y="{ry + 40}" width="16" height="16" rx="4" fill="{SAGE}" class="held"/></g>'
          f'<circle cx="{gx + 9}" cy="{ry - 3}" r="3" fill="{TANG}" class="blink"/></g>'
    )
    sweep = (
        f'<defs><mask id="cm"><g fill="#fff">{mask}</g></mask><linearGradient id="sw" x1="0" x2="1">'
        f'<stop offset="0" stop-color="#FFF6D6" stop-opacity="0"/><stop offset=".5" stop-color="#FFF6D6" stop-opacity=".8"/>'
        f'<stop offset="1" stop-color="#FFF6D6" stop-opacity="0"/></linearGradient></defs>'
        f'<g mask="url(#cm)"><rect class="sweep" x="{gx - 160}" y="{gy}" width="160" height="{gh}" fill="url(#sw)"/></g>'
    )
    call = ""
    if bxy and days[busiest][1]:
        bx, by = bxy
        lab = f"{days[busiest][1]} contributions on {fmt(days[busiest][0])}"
        lw = tw("mo", lab, 12) + 24
        lx = min(max(bx - lw / 2, 30), W - 30 - lw)
        ty = gy + gh + 16
        call = (
            f'<g class="tip"><path d="M{bx:.0f} {by + 2:.0f}V{ty}" stroke="{TEXT}" stroke-width="1.2" stroke-dasharray="2 3"/>'
            f'<rect x="{lx:.0f}" y="{ty}" width="{lw:.0f}" height="28" rx="8" fill="{TEXT}"/>'
            f'<text x="{lx + 12:.0f}" y="{ty + 18}" class="m" font-size="12" fill="{BG}">{esc(lab)}</text></g>'
        )
    body = card(W, H, f"{st['total']:,} contributions in the last year", "CONTRIBUTION TETRIS")
    body += crane + labels + cells + sweep + call
    lx = W - 32 - 6 * 21 - 82
    body += f'<text x="{lx}" y="{H - 26}" class="m" font-size="12" fill="{DIM}">Less</text>'
    for k in range(6):
        body += f'<rect x="{lx + 40 + k * 21}" y="{H - 39}" width="16" height="16" rx="4" fill="{HEAT[k]}"/>'
    body += f'<text x="{lx + 46 + 6 * 21}" y="{H - 26}" class="m" font-size="12" fill="{DIM}">More</text>'
    body += f'<text x="32" y="{H - 26}" class="m" font-size="12" fill="{DIM}">the crane drops every day into place, then the year clears like a finished line</text>'
    t_end = ncols * step / D * 100
    css = (
        f".c{{transform-box:fill-box;transform-origin:center;animation:drop {D}s cubic-bezier(.3,.6,.4,1) infinite}}"
        "@keyframes drop{0%{transform:translateY(-110px);opacity:0}2%{opacity:1}6%{transform:translateY(0)}7.5%{transform:translateY(-5px)}9%{transform:translateY(0)}"
        "85%{transform:none;opacity:1}87%{transform:scale(1.3);opacity:1}91%,100%{transform:scale(0);opacity:0}}"
        f".trolley{{animation:trolley {D}s linear infinite}}@keyframes trolley{{0%{{transform:translateX(0)}}{t_end:.2f}%,84%{{transform:translateX({gw - cs}px)}}96%,100%{{transform:translateX(0)}}}}"
        ".held{animation:held .72s steps(1) infinite}@keyframes held{50%{opacity:0}}"
        ".claw{transform-box:fill-box;transform-origin:top;animation:claw .72s ease-in-out infinite}@keyframes claw{50%{transform:scaleX(1.35)}}"
        f".sweep{{animation:sweep 5s 3s linear infinite}}@keyframes sweep{{from{{transform:translateX(0)}}to{{transform:translateX({gw + 320}px)}}}}"
        f".tip{{animation:tip {D}s infinite}}@keyframes tip{{0%,22%{{opacity:0}}27%,82%{{opacity:1}}86%,100%{{opacity:0}}}}"
    )
    doc("06-contributions.svg", W, H, body, css)


# ─────────── 07 · ACTIVITY as a 3D extruded ribbon ───────────
def activity(st):
    W, H = 1280, 400
    days = st["days"][-60:]
    vals = [c for _, c in days]
    mx = max(vals) or 1
    x0, x1, y1, ht = 90, W - 110, H - 70, 210
    dx, dy = 42, -30
    pts = [(x0 + (x1 - x0) * i / (len(vals) - 1), y1 - ht * v / mx) for i, v in enumerate(vals)]
    body = card(W, H, "Contribution Activity", "LAST 60 DAYS · 3D")
    for k in range(0, 61, 5):
        x = x0 + (x1 - x0) * k / 60
        body += f'<path d="M{x:.0f} {y1}l{dx} {dy}" stroke="{LINE}"/>'
    for k in range(4):
        body += f'<path d="M{x0 + dx * k / 3:.0f} {y1 + dy * k / 3:.0f}H{x1 + dx * k / 3:.0f}" stroke="{LINE}"/>'
    for k in range(1, 5):
        y = y1 - ht * k / 4
        body += (
            f'<path d="M{x0 + dx} {y + dy:.0f}H{x1 + dx}" stroke="{LINE}" stroke-dasharray="3 6"/>'
            f'<text x="{x1 + dx + 10}" y="{y + dy + 4:.0f}" class="m" font-size="11" fill="{DIM}">{round(mx * k / 4)}</text>'
        )
    roofs = ""
    for i in range(len(pts) - 1):
        (xa, ya), (xb, yb) = pts[i], pts[i + 1]
        hgt = (vals[i] + vals[i + 1]) / 2 / mx
        col = (shade(BUTTER, 0.35 + 0.65 * hgt) if hgt < 0.5 else shade(TANG, 0.6 + 0.4 * hgt)) if hgt > 0 else "#24272B"
        roofs += f'<path d="{poly([(xa, ya), (xb, yb), (xb + dx, yb + dy), (xa + dx, ya + dy)])}" fill="{col}" stroke="{BG}" stroke-width=".6"/>'
    front = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + f"L{x1} {y1}L{x0} {y1}Z"
    side = poly([pts[-1], (pts[-1][0] + dx, pts[-1][1] + dy), (x1 + dx, y1 + dy), (x1, y1)])
    ridge = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    body += (
        f'<defs><linearGradient id="fr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{TANG}" stop-opacity=".55"/>'
        f'<stop offset="1" stop-color="{TANG}" stop-opacity=".05"/></linearGradient></defs>'
        f'<g class="up3">{roofs}<path d="{side}" fill="{shade(TANG, 0.35)}"/><path d="{front}" fill="url(#fr)"/>'
        f'<path d="{ridge}" stroke="{BUTTER}" stroke-width="2.2" stroke-linejoin="round"/></g>'
        f'<circle r="7" fill="{TEXT}" stroke="{TANG}" stroke-width="3"><animateMotion path="{ridge}" dur="8s" begin="1.6s" repeatCount="indefinite"/></circle>'
    )
    for i in range(0, len(days), 7):
        body += f'<text x="{pts[i][0]:.0f}" y="{y1 + 26}" text-anchor="middle" class="m" font-size="11" fill="{DIM}">{dt.date.fromisoformat(days[i][0]):%d %b}</text>'
    pk = max(range(len(vals)), key=lambda i: vals[i])
    px_, py_ = pts[pk]
    body += (
        f'<g class="pop" style="animation-delay:1.6s"><path d="M{px_:.0f} {py_ - 8:.0f}V{py_ - 34:.0f}" stroke="{TEXT}" stroke-width="1.2"/>'
        f'<rect x="{px_ - 46:.0f}" y="{py_ - 62:.0f}" width="92" height="28" rx="8" fill="{TEXT}"/>'
        f'<text x="{px_:.0f}" y="{py_ - 43:.0f}" text-anchor="middle" class="m" font-size="12" fill="{BG}">peak · {vals[pk]}</text></g>'
    )
    css = ".up3{transform-box:fill-box;transform-origin:bottom;animation:up3 1.6s .2s cubic-bezier(.34,1.3,.64,1) both}@keyframes up3{from{transform:scaleY(0)}}"
    doc("07-activity.svg", W, H, body, css)


# ─────────── 08 · 3D TROPHIES on pedestals ───────────
def trophies(st):
    W, H = 1280, 360
    T = [
        ("Commits", st["commits"], [1000, 500, 200, 100, 50, 10]),
        ("Stars", st["stars"], [200, 100, 50, 20, 10, 1]),
        ("Pull Requests", st["prs"], [200, 100, 50, 20, 10, 1]),
        ("Repositories", st["repos"], [80, 50, 30, 20, 10, 1]),
        ("Followers", st["followers"], [500, 200, 100, 50, 20, 1]),
        ("Issues", st["issues"], [100, 50, 30, 20, 10, 1]),
        ("Experience", st["years"], [6, 5, 4, 3, 2, 1]),
    ]
    ranks = ["SSS", "SS", "S", "AAA", "AA", "A"]
    metal = {"S": ("#FFE58A", "#D9A520", "#8A5A00"), "A": ("#FFFFFF", "#C9C4BC", "#6E6962"), "B": ("#FFC9A3", "#C9774A", "#6E3A1C")}
    header_svg = card(W, H, "Trophy Cabinet", "AUTO-RANKED DAILY · 3D")
    body = header_svg
    w = (W - 64) / len(T)
    defs = "<defs>"
    for k, (name, v, th) in enumerate(T):
        r = next((ranks[i] for i, t in enumerate(th) if v >= t), "B")
        hi, mid, lo = metal[r[0]]
        cx = 32 + w * k + w / 2
        defs += (
            f'<linearGradient id="m{k}" x1="0" x2="1"><stop offset="0" stop-color="{lo}"/><stop offset=".25" stop-color="{mid}"/>'
            f'<stop offset=".42" stop-color="{hi}"/><stop offset=".6" stop-color="{mid}"/><stop offset="1" stop-color="{lo}"/>'
            f'<animateTransform attributeName="gradientTransform" type="translate" values="-.25 0;.25 0;-.25 0" dur="5s" begin="{k * .3:.1f}s" repeatCount="indefinite"/></linearGradient>'
            f'<radialGradient id="sp{k}" cx=".5" cy="0" r="1"><stop offset="0" stop-color="{hi}" stop-opacity=".22"/><stop offset="1" stop-color="{hi}" stop-opacity="0"/></radialGradient>'
        )
        cup = (
            f'<path d="M{cx - 44:.0f} 70L{cx - 18:.0f} 70L{cx - 70:.0f} 300H{cx + 70:.0f}L{cx + 18:.0f} 70H{cx + 44:.0f}" fill="url(#sp{k})" opacity=".8"/>'
            f'<g class="float" style="animation-delay:{-k * .5:.1f}s">'
            f'<path d="M{cx - 40:.0f} 120c-22 0 -24 34 6 40M{cx + 40:.0f} 120c22 0 24 34 -6 40" stroke="url(#m{k})" stroke-width="6" fill="none" stroke-linecap="round"/>'
            f'<path d="M{cx - 40:.0f} 112h80c0 46 -16 70 -40 76c-24 -6 -40 -30 -40 -76z" fill="url(#m{k})"/>'
            f'<ellipse cx="{cx:.0f}" cy="112" rx="40" ry="9" fill="{hi}"/><ellipse cx="{cx:.0f}" cy="113" rx="33" ry="6" fill="{lo}"/>'
            f'<path d="M{cx - 6:.0f} 186h12l4 26h-20z" fill="url(#m{k})"/>'
            f'<ellipse cx="{cx:.0f}" cy="214" rx="24" ry="6" fill="url(#m{k})"/>'
            f'<text x="{cx:.0f}" y="152" text-anchor="middle" class="b" font-weight="800" font-size="{15 if len(r) > 2 else 19}" fill="{lo}" opacity=".9">{r}</text></g>'
            f'<path d="M{cx - 52:.0f} 232h104v50h-104z" fill="{BG2}"/><path d="M{cx - 52:.0f} 232l14 -12h104l-14 12z" fill="#22252A"/>'
            f'<path d="M{cx + 52:.0f} 232l14 -12v50l-14 12z" fill="#121315"/>'
            f'<text x="{cx:.0f}" y="252" text-anchor="middle" class="b" font-weight="700" font-size="14" fill="{TEXT}">{name}</text>'
            f'<text x="{cx:.0f}" y="272" text-anchor="middle" class="m" font-size="12" fill="{mid}">{v:,}{" yrs" if name == "Experience" else ""}</text>'
            f'<rect x="{cx - 40:.0f}" y="306" width="80" height="4" rx="2" fill="{LINE}"/>'
            f'<rect x="{cx - 40:.0f}" y="306" width="{max(4, 80 * min(1, v / th[0])):.0f}" height="4" rx="2" fill="{mid}" class="grow" style="animation-delay:{.6 + k * .08:.2f}s"/>'
        )
        body += f'<g class="rise" style="animation-delay:{.15 + k * .08:.2f}s">{cup}</g>'
    body = body.replace(header_svg, header_svg + defs + "</defs>", 1)
    css = ".float{animation:float 4s ease-in-out infinite}@keyframes float{50%{transform:translateY(-6px)}}"
    doc("08-trophies.svg", W, H, body, css)


# ─────────── 09 · ACHIEVEMENTS & HONORS (hexagonal spinning badges) ───────────
def achievements():
    W, H = 1280, 300
    items = [
        ("Rising Star", "Vigocare Award", "star", TANG),
        ("SIH '22 Winner", "IIT Dhanbad · EPFO", "trophy", BUTTER),
        ("Core Member", "Coding Club RCET", "code", SAGE),
        ("Google Cloud", "30 Days of GCP", "cloud", BLUSH),
    ]
    body = card(W, H, "Achievements & Recognition", f"{len(items)} HIGHLIGHTS")
    w = (W - 64) / len(items)
    for k, (title, sub, kind, col) in enumerate(items):
        cx, cy = 32 + w * k + w / 2, 152
        hx = lambda r: "M" + "L".join(f"{cx + r * math.cos(math.radians(a - 90)):.1f} {cy + r * math.sin(math.radians(a - 90)):.1f}" for a in range(0, 360, 60)) + "Z"
        if kind == "star":
            g = star(cx, cy, 24, col)
        elif kind == "trophy":
            g = (
                f'<path d="M{cx - 16} {cy - 14}h32c0 16 -7 24 -16 26c-9 -2 -16 -10 -16 -26z" fill="{col}"/>'
                f'<rect x="{cx - 4}" y="{cy + 12}" width="8" height="8" fill="{col}"/>'
                f'<rect x="{cx - 12}" y="{cy + 20}" width="24" height="4" rx="2" fill="{col}"/>'
            )
        elif kind == "code":
            g = f'<path d="M{cx - 8} {cy - 12}l-12 12l12 12M{cx + 8} {cy - 12}l12 12l-12 12" stroke="{col}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
        else:
            g = f'<path d="M{cx - 14} {cy + 10}h28a9 9 0 0 0 0 -18a12 12 0 0 0 -22 -4a8 8 0 0 0 -6 22z" fill="{col}"/>'
        body += (
            f'<g class="flip" style="animation-delay:{.3 + k * .12:.2f}s,{2.5 + k * 1.3:.1f}s;transform-origin:{cx:.0f}px {cy}px">'
            f'<path d="{hx(62)}" fill="{BG2}" stroke="{col}" stroke-width="2" stroke-linejoin="round"/>'
            f'<path d="{hx(50)}" stroke="{LINE}" stroke-dasharray="3 4"/>{g}</g>'
            f'<text x="{cx:.0f}" y="{cy + 92}" text-anchor="middle" class="b rise" font-weight="700" font-size="16" fill="{TEXT}" style="animation-delay:{.45 + k * .1:.2f}s">{esc(title)}</text>'
            f'<text x="{cx:.0f}" y="{cy + 112}" text-anchor="middle" class="m fade" font-size="11.5" fill="{DIM}" style="animation-delay:{.55 + k * .1:.2f}s">{esc(sub)}</text>'
        )
    css = (
        ".flip{animation:fin 1s cubic-bezier(.34,1.56,.64,1) both,spin 12s ease-in-out infinite}"
        "@keyframes fin{from{opacity:0;transform:scale(.3) rotate(-40deg)}}"
        "@keyframes spin{0%,90%,100%{transform:scaleX(1)}93%{transform:scaleX(-1)}96%{transform:scaleX(1)}}"
    )
    doc("09-achievements.svg", W, H, body, css)


# ─────────── 11 · PINNED-STYLE REPO CARDS (bright coloured gradient) ───────────
REPOS = [
    ("NibhaRajArt", "Public", "Full-stack fine-art portfolio & studio CMS with exhibition wall, DSLR viewer, analytics & WebP proxy.", "TypeScript", "#3178c6", ["nextdotjs", "react", "supabase", "mongodb"], TANG),
    ("Love Me", "Mobile", "Native Android app in Kotlin & Jetpack Compose with 4-tier reactive state engine, scratch-cards & TTS.", "Kotlin", "#7F52FF", ["kotlin", "android", "androidstudio"], BUTTER),
    ("Mellow-Tools", "Public", "Modular web workspace with E2E encrypted notes, templates, bookmarks, job tracking & admin analytics.", "TypeScript", "#3178c6", ["react", "nodedotjs", "mongodb"], SAGE),
    ("vishesh-portfolio", "Public", "Personal developer portfolio built in pure JavaScript with scroll reveals, spotlight cards & motion.", "JavaScript", "#f1e05a", ["nextdotjs", "react", "javascript", "tailwindcss"], BLUSH),
]


def repos():
    for i, (name, badge, desc, lang, lc, ics, col) in enumerate(REPOS):
        W, H = 630, 230
        lines, cur = [], ""
        for wd in desc.split():
            if tw("b5", (cur + " " + wd).strip(), 16) > W - 80:
                lines.append(cur.strip())
                cur = wd
            else:
                cur += " " + wd
        lines.append(cur.strip())
        nw = tw("b8", name, 22)
        body = (
            f'<defs><linearGradient id="rg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{shade(col, 1.18)}"/><stop offset="1" stop-color="{col}"/></linearGradient>'
            f'<clipPath id="rc"><rect width="{W}" height="{H}" rx="20"/></clipPath>'
            f'<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".4"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
            f'<rect width="{W}" height="{H}" rx="20" fill="url(#rg)"/>'
            f'<g clip-path="url(#rc)"><circle cx="{W - 40}" cy="-10" r="120" fill="#fff" opacity=".12"/><circle cx="{W - 120}" cy="{H + 40}" r="90" fill="{INK}" opacity=".06"/>'
            f'<rect width="{W * 0.4:.0f}" height="{H}" fill="url(#sh)" class="shine" style="animation-delay:{i * .9:.1f}s"/></g>'
            f'<path d="M34 34h14a3 3 0 0 1 3 3v19h-15a2 2 0 0 0 0 4h15M36 34v22" stroke="{INK}" stroke-width="2"/>'
            f'<text x="64" y="53" class="b" font-weight="800" font-size="22" fill="{INK}">{esc(name)}</text>'
            f'<rect x="{78 + nw:.0f}" y="35" width="60" height="24" rx="12" stroke="{INK}" stroke-opacity=".4"/>'
            f'<text x="{108 + nw:.0f}" y="52" text-anchor="middle" class="m" font-size="11" fill="{INK}">{badge}</text>'
            f'<circle cx="{W - 46}" cy="46" r="18" fill="{INK}"/><path d="M{W - 52} 52l12 -12M{W - 49} 40h9v9" stroke="{col}" stroke-width="2.2" class="nudge"/>'
        )
        for k, ln in enumerate(lines[:2]):
            body += f'<text x="34" y="{100 + k * 24}" class="b" font-weight="500" font-size="16" fill="{INK}" opacity=".82">{esc(ln)}</text>'
        body += (
            f'<rect x="28" y="{H - 58}" width="{tw("mo", lang, 13) + 44:.0f}" height="30" rx="15" fill="{INK}"/>'
            f'<circle cx="46" cy="{H - 43}" r="6" fill="{lc}"/><text x="60" y="{H - 38.5}" class="m" font-size="13" fill="{TEXT}">{lang}</text>'
        )
        x = W - 34 - len(ics) * 38 + 8
        for k, s in enumerate(ics):
            body += f'<g class="pop" style="animation-delay:{.3 + k * .08:.2f}s"><rect x="{x}" y="{H - 62}" width="32" height="32" rx="9" fill="{INK}"/>{icon(s, x + 7, H - 55, 18)}</g>'
            x += 38
        css = ".nudge{animation:ng 2.4s ease-in-out infinite}@keyframes ng{0%,60%,100%{transform:none}30%{transform:translate(3px,-3px)}}"
        doc(f"11-repo-{i + 1}.svg", W, H, body, css)


# ─────────── 12 · CONNECT buttons + typing footer ───────────
LINKS = [
    ("gmail", "Email"),
    ("linkedin", "LinkedIn"),
    ("github", "GitHub"),
    ("leetcode", "LeetCode"),
    ("vercel", "Portfolio"),
]


def connect():
    for i, (slug, lab) in enumerate(LINKS):
        w, h = 230, 56
        ic = icon(slug, 20, 16, 24)
        body = (
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="14" fill="{BG}" stroke="{LINE}"/>{ic}'
            f'<text x="58" y="34" class="b" font-weight="700" font-size="16" fill="{TEXT}">{lab}</text>'
            f'<rect x="14" y="{h - 4}" width="{w - 28}" height="3" rx="1.5" fill="{[TANG, BUTTER, SAGE, BLUSH][i % 4]}" class="glow" style="animation-delay:{i * .3:.1f}s"/>'
        )
        css = ".glow{animation:glow 2.1s ease-in-out infinite}@keyframes glow{0%,100%{opacity:.25}50%{opacity:1}}"
        doc(f"12-link-{i + 1}-{lab.lower()}.svg", w, h, body, css)
    W, H = 1280, 110
    msg = "Thanks for stopping by — let’s build something impactful."
    wpx = tw("mo", msg, 18)
    x = (W - wpx) / 2
    body = (
        f'<clipPath id="ft"><rect x="{x - 2:.0f}" y="36" width="{wpx + 4:.0f}" height="40" class="type"/></clipPath>'
        f'<text x="{x:.0f}" y="62" class="m" font-size="18" fill="{MUTE}" clip-path="url(#ft)">{esc(msg)}</text>'
    )
    css = f".type{{transform-box:fill-box;transform-origin:left;animation:type 4s steps({len(msg)}) infinite alternate}}@keyframes type{{from{{transform:scaleX(0)}}55%,to{{transform:scaleX(1)}}}}"
    doc("12-footer.svg", W, H, body, css)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", help="Path to pre-fetched GraphQL JSON")
    args = parser.parse_args()
    print("rendering →", OUT)
    st = load_stats(args.data)
    av = header(st)
    about(av)
    stack()
    stats_card(st)
    langs_card(st)
    streak_card(st)
    contrib(st)
    activity(st)
    trophies(st)
    achievements()
    repos()
    connect()
    print("Done.")


if __name__ == "__main__":
    main()
