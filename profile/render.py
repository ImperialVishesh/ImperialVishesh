#!/usr/bin/env python3
"""
Vishesh Anand (ImperialVishesh) — BGMI / PUBG Animated SVG Profile Cards.

Tactical battle-royale dark olive/charcoal + gold/amber, airdrop flare red,
safe-zone blue, and squad green theme — featuring a Level 3 helmet header
banner and 4 horizontal map banners (Erangel, Miramar, Sanhok, Vikendi).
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
import urllib.request
from pathlib import Path

USER = "ImperialVishesh"
NAME = "Vishesh Anand"
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "cards"
MAPS = ROOT / "maps"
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

# ─── UNIFORM BGMI / PUBG TACTICAL PALETTE ────────────────────────────────────
BG, BG2, LINE = "#0B0F10", "#141B1D", "#263336"
TEXT, MUTE, DIM, INK = "#F5F2EA", "#9BA8A5", "#5C6D6B", "#0B0F10"
GOLD, BLUE, RED, GREEN = "#F5B700", "#38BDF8", "#EF4444", "#22C55E"
OLIVE = "#5B6E4E"
HEAT = ["#151D1F", "#1E3A2F", "#15803D", "#22C55E", "#F5B700", "#EF4444"]

SANS = "'Chakra Petch', 'Rajdhani', 'Plus Jakarta Sans', 'Inter', system-ui, -apple-system, sans-serif"
MONO = "'JetBrains Mono', 'Fragment Mono', 'SFMono-Regular', ui-monospace, monospace"

BASE_CSS = f"""
.b{{font-family:{SANS}}}.m{{font-family:{MONO}}}
.rise{{animation:rise .85s cubic-bezier(.16,1,.3,1) both}}@keyframes rise{{from{{opacity:0;transform:translateY(14px)}}}}
.fade{{animation:fade .95s ease both}}@keyframes fade{{from{{opacity:0}}}}
.pop{{transform-box:fill-box;transform-origin:center;animation:pop .7s cubic-bezier(.34,1.56,.64,1) both}}@keyframes pop{{from{{opacity:0;transform:scale(.3)}}}}
.blink{{animation:blink 1.1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
.breathe{{animation:breathe 2.2s ease-in-out infinite}}@keyframes breathe{{50%{{opacity:.35}}}}
.grow{{transform-box:fill-box;transform-origin:left;animation:grow 1.2s cubic-bezier(.16,1,.3,1) both}}@keyframes grow{{from{{transform:scaleX(0)}}}}
.shine{{animation:shine 6.5s ease-in-out infinite}}@keyframes shine{{0%,55%{{transform:translateX(-120%)}}85%,100%{{transform:translateX(220%)}}}}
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


def corner_brackets(w, h, col=GOLD, sz=14, pad=10, op=0.65):
    """Tactical military HUD corner reticles."""
    return (
        f'<g stroke="{col}" stroke-width="1.8" stroke-opacity="{op}" fill="none">'
        f'<path d="M{pad} {pad + sz}V{pad}H{pad + sz}"/>'
        f'<path d="M{w - pad - sz} {pad}H{w - pad}V{pad + sz}"/>'
        f'<path d="M{pad} {h - pad - sz}V{h - pad}H{pad + sz}"/>'
        f'<path d="M{w - pad - sz} {h - pad}H{w - pad}V{h - pad - sz}"/>'
        f'</g>'
    )


def doc(name, w, h, body, css=""):
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">'
        f'<style>{BASE_CSS}{css}{REDUCED}</style>{body}</svg>\n'
    )
    (OUT / name).write_text(svg, encoding="utf-8")
    print(f"  {name:<28} {len(svg) / 1024:7.1f} KB")


def card(w, h, title=None, sub=None, rx=14, fill=BG):
    s = (
        f'<defs>'
        f'<linearGradient id="bgmi-bar" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{GOLD}" stop-opacity=".95"/>'
        f'<stop offset=".55" stop-color="{GOLD}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="{BLUE}" stop-opacity=".85"/>'
        f'</linearGradient>'
        f'<linearGradient id="bgmi-top" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{GOLD}" stop-opacity=".06"/>'
        f'<stop offset="1" stop-color="{BG}" stop-opacity="0"/>'
        f'</linearGradient>'
        f'<clipPath id="t-clip-{w}-{h}"><rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx}"/></clipPath>'
        f'</defs>'
        f'<g clip-path="url(#t-clip-{w}-{h})">'
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx}" fill="{fill}"/>'
        f'<rect x="0" y="0" width="{w}" height="80" fill="url(#bgmi-top)"/>'
        f'<rect x="0" y="0" width="{w}" height="2.5" fill="url(#bgmi-bar)"/>'
        f'</g>'
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx}" stroke="{LINE}"/>'
        f'{corner_brackets(w, h, GOLD, sz=10, pad=8, op=0.35)}'
    )
    if title:
        s += f'<text x="32" y="48" class="b fade" font-weight="700" font-size="21" letter-spacing="0.4" fill="{TEXT}">{esc(title)}</text>'
    if sub:
        s += f'<text x="{w - 32}" y="47" text-anchor="end" class="m fade" font-size="11" letter-spacing="1.4" fill="{GOLD}">{esc(sub)}</text>'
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


def load_b64_image(path, mime="image/jpeg"):
    if path.exists():
        b64 = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{b64}"
    return ""


def load_avatar():
    av_path = ROOT / "avatar.png"
    if av_path.exists():
        return load_b64_image(av_path, "image/png")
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
            return f"data:image/png;base64,{base64.b64encode(raw).decode('ascii')}"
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


def fetch_via_gh_cli():
    """Fetch live GitHub GraphQL stats automatically via local `gh` CLI."""
    import subprocess
    q = """
    query {
      user(login: "%s") {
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
    """ % USER
    res = subprocess.run(
        ["gh", "api", "graphql", "-f", f"query={q}"],
        capture_output=True,
        text=True,
        timeout=20,
        check=True,
    )
    return json.loads(res.stdout)


def load_stats(data_path=None):
    raw = None
    if data_path:
        raw = json.loads(Path(data_path).read_text(encoding="utf-8"))
    elif os.environ.get("GITHUB_TOKEN"):
        try:
            raw = fetch_gql(os.environ["GITHUB_TOKEN"])
        except Exception as exc:
            print(f"Warning: GITHUB_TOKEN live fetch failed ({exc})")
    if raw is None:
        try:
            raw = fetch_via_gh_cli()
            print("Fetched live stats via gh CLI.")
        except Exception as exc:
            print(f"Warning: gh CLI live fetch unavailable ({exc})")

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
                c = e["node"]["color"] or BLUE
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

    raise RuntimeError(
        "Could not fetch live GitHub stats. Set GITHUB_TOKEN, authenticate `gh` CLI, or pass --data <json>."
    )


# ─────────── 01 · HEADER: Level 3 Helmet + Airdrop Crate + BGMI HUD ───────────
def header(st):
    W, H = 1280, 560
    src = load_avatar()
    banner = load_b64_image(MAPS / "header.jpg", "image/jpeg")

    bg_art = (
        f'<image href="{banner}" xlink:href="{banner}" x="0" y="-40" width="{W}" height="720" preserveAspectRatio="xMidYMid slice" opacity=".52"/>'
        if banner else
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="{BG}"/>'
    )
    backdrop = (
        f'<defs>'
        f'<clipPath id="hdr-clip"><rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14"/></clipPath>'
        f'<linearGradient id="bgmi-scrim" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="#070A0B" stop-opacity=".97"/>'
        f'<stop offset=".52" stop-color="#0B0F10" stop-opacity=".86"/>'
        f'<stop offset=".78" stop-color="#0B0F10" stop-opacity=".56"/>'
        f'<stop offset="1" stop-color="#0B0F10" stop-opacity=".42"/>'
        f'</linearGradient>'
        f'<linearGradient id="bgmi-vig" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#070A0B" stop-opacity=".55"/>'
        f'<stop offset=".5" stop-color="#070A0B" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="#070A0B" stop-opacity=".68"/>'
        f'</linearGradient>'
        f'<linearGradient id="hdr-top-bar" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{GOLD}"/><stop offset=".5" stop-color="{RED}"/><stop offset="1" stop-color="{BLUE}"/>'
        f'</linearGradient>'
        f'<linearGradient id="ring" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{GOLD}"/><stop offset=".5" stop-color="{RED}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>'
        f'<clipPath id="av-hdr"><circle cx="96" cy="116" r="40"/></clipPath>'
        f'</defs>'
        f'<g clip-path="url(#hdr-clip)">'
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="{BG}"/>'
        f'{bg_art}'
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#bgmi-scrim)"/>'
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#bgmi-vig)"/>'
        f'<rect x="0" y="0" width="{W}" height="3" fill="url(#hdr-top-bar)"/>'
        f'</g>'
    )

    # Subtle top-right tactical HUD (muted so details stay primary)
    hud = (
        f'<g class="fade" opacity=".78" style="animation-delay:.3s">'
        f'<rect x="1034" y="22" width="84" height="28" rx="4" fill="#0B0F10" fill-opacity=".75" stroke="{LINE}"/>'
        f'<text x="1076" y="40" text-anchor="middle" class="m" font-size="10.5" fill="{MUTE}">ALIVE <tspan fill="{TEXT}" font-weight="700">1</tspan></text>'
        f'<rect x="1126" y="22" width="96" height="28" rx="4" fill="#0B0F10" fill-opacity=".75" stroke="{LINE}"/>'
        f'<text x="1174" y="40" text-anchor="middle" class="m" font-size="10.5" fill="{MUTE}">COMMITS <tspan fill="{GOLD}" font-weight="700">{st["total"]}</tspan></text>'
        f'<rect x="1230" y="22" width="28" height="28" rx="4" fill="#0B0F10" fill-opacity=".75" stroke="{BLUE}" stroke-opacity=".5"/>'
        f'<circle cx="1244" cy="36" r="4.5" fill="{BLUE}" class="breathe"/>'
        f'</g>'
    )

    # Bottom-right subtle server tag
    zone_tag = (
        f'<g class="fade" opacity=".72" style="animation-delay:.55s">'
        f'<circle cx="1056" cy="528" r="3.5" fill="{GREEN}" class="breathe"/>'
        f'<text x="1067" y="532" class="m" font-size="10" letter-spacing="1.2" fill="{MUTE}">ERANGEL · ASIA · <tspan fill="{GOLD}">CONQUEROR</tspan></text>'
        f'</g>'
    )

    # Larger Vishesh Anand avatar badge with tactical spinning ring
    av_badge = (
        f'<g class="fade">'
        f'<circle cx="96" cy="116" r="40" fill="{BG2}"/>'
        + (
            f'<image href="{src}" xlink:href="{src}" x="56" y="76" width="80" height="80" clip-path="url(#av-hdr)" preserveAspectRatio="xMidYMid slice"/>'
            if src else
            f'<text x="96" y="126" text-anchor="middle" class="b" font-weight="800" font-size="26" fill="{GOLD}">VA</text>'
        )
        + f'<circle cx="96" cy="116" r="45" stroke="url(#ring)" stroke-width="3" class="ringspin" stroke-dasharray="220 62" stroke-linecap="round"/>'
        f'<circle cx="126" cy="146" r="7.5" fill="{GREEN}" stroke="{BG}" stroke-width="2.5" class="breathe"/>'
        f'</g>'
    )

    x0 = 56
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
        wpx = tw("mo", r, 22) + 8
        a0, a1 = k * per, (k + 1) * per
        t_in, t_out = a0 + per * 0.38, a0 + per * 0.97
        typing += (
            f'<g class="ty{k}"><clipPath id="tc{k}"><rect class="tw{k}" x="{x0}" y="256" width="{wpx:.0f}" height="38"/></clipPath>'
            f'<text x="{x0}" y="282" class="m" font-size="22" font-weight="600" fill="{GOLD}" clip-path="url(#tc{k})">{esc(r)}</text>'
            f'<rect class="cu{k}" x="{x0}" y="260" width="10" height="27" fill="{BLUE}"/></g>'
        )
        steps_w = "".join(f"{a0 + (t_in - a0) * j / len(r):.2f}%{{width:{tw('mo', r[:j], 22):.0f}px}}" for j in range(len(r) + 1))
        steps_x = "".join(f"{a0 + (t_in - a0) * j / len(r):.2f}%{{transform:translateX({tw('mo', r[:j], 22) + 2:.0f}px)}}" for j in range(len(r) + 1))
        css_type += (
            f".ty{k}{{opacity:0;animation:ty{k} {TD}s linear infinite}}"
            f"@keyframes ty{k}{{0%{{opacity:0}}{max(0, a0 - .01):.2f}%{{opacity:0}}{a0:.2f}%,{a1 - .01:.2f}%{{opacity:1}}{a1:.2f}%,100%{{opacity:0}}}}"
            f".tw{k}{{animation:tw{k} {TD}s steps(1) infinite}}@keyframes tw{k}{{0%{{width:0}}{steps_w}{t_out:.2f}%{{width:0}}}}"
            f".cu{k}{{animation:cu{k} {TD}s steps(1) infinite}}@keyframes cu{k}{{0%{{transform:translateX(0)}}{steps_x}{t_out:.2f}%{{transform:translateX(0)}}}}"
        )

    left = (
        av_badge
        + f'<g class="rise" style="animation-delay:.06s">'
          f'<text x="160" y="108" class="m" font-size="13.5" fill="{MUTE}">squad://erangel <tspan fill="{GREEN}">$</tspan> whoami</text>'
          f'<text x="160" y="132" class="b" font-size="14" font-weight="600" fill="{TEXT}" opacity=".85">Mobile (Kotlin, Compose, Flutter) &amp; Full-Stack Engineer</text>'
          f'</g>'
        + f'<text x="{x0 - 1}" y="236" class="b rise" font-weight="800" font-size="72" letter-spacing="-2.2" fill="{TEXT}" style="animation-delay:.14s">{NAME}</text>'
        + typing
        + hud
        + zone_tag
    )

    chips = [
        ("pin", "Hyderabad, India  ·  Asia Server"),
        ("cap", "Rungta College of Engineering & Technology (B.Tech '25)"),
        ("bolt", "Honors: Rising Star Award · SIH 2022 Winner (EPFO)"),
    ]
    y = 336
    for k, (ic, t) in enumerate(chips):
        if ic == "pin":
            g = f'<path d="M{x0 + 9} {y - 15}a6 6 0 0 1 6 6c0 5-6 11-6 11s-6-6-6-11a6 6 0 0 1 6-6z" stroke="{GOLD}" stroke-width="1.8"/><circle cx="{x0 + 9}" cy="{y - 9}" r="2" fill="{GOLD}"/>'
        elif ic == "cap":
            g = f'<path d="M{x0} {y - 9}l9 -5l9 5l-9 5z" stroke="{BLUE}" stroke-width="1.8" stroke-linejoin="round"/><path d="M{x0 + 4} {y - 6}v5c3 2 7 2 10 0v-5" stroke="{BLUE}" stroke-width="1.8"/>'
        else:
            # 3D shaded golden crown for Honors
            g = (
                f'<g transform="translate({x0 - 1} {y - 17})">'
                f'<path d="M2 14L4 5L8.5 9.5L12 2.5L15.5 9.5L20 5L22 14Z" fill="#B45309"/>'
                f'<path d="M2 14L4 5L8.5 9.5L12 2.5V14Z" fill="{GOLD}"/>'
                f'<path d="M12 2.5L15.5 9.5L20 5L22 14H12Z" fill="#D97706"/>'
                f'<rect x="2" y="13.5" width="20" height="3.2" rx="1.2" fill="#FDE68A"/>'
                f'<rect x="12" y="13.5" width="10" height="3.2" rx="1.2" fill="#B45309" opacity=".6"/>'
                f'<circle cx="4" cy="4.6" r="1.4" fill="#FEF08A"/>'
                f'<circle cx="12" cy="2.2" r="1.7" fill="#FEF08A"/>'
                f'<circle cx="20" cy="4.6" r="1.4" fill="#F59E0B"/>'
                f'</g>'
            )
        left += f'<g class="rise" style="animation-delay:{.35 + k * .08:.2f}s">{g}<text x="{x0 + 30}" y="{y}" class="b" font-weight="600" font-size="16.5" fill="{TEXT}" opacity=".95">{esc(t)}</text></g>'
        y += 33

    left += f'<rect x="{x0}" y="428" width="560" height="1" fill="{LINE}"/>'
    x = x0
    for k, (v, lab) in enumerate([(st["followers"], "followers"), (st["stars"], "stars"), (st["repos"], "repositories"), (st["total"], "contributions / yr")]):
        val_col = [TEXT, GOLD, BLUE, GREEN][k]
        left += (
            f'<g class="rise" style="animation-delay:{.6 + k * .08:.2f}s">'
            f'<text x="{x}" y="478" class="b" font-weight="800" font-size="36" letter-spacing="-1" fill="{val_col}">{v:,}</text>'
            f'<text x="{x}" y="502" class="m" font-size="11.5" fill="{MUTE}">{lab}</text></g>'
        )
        x += max(tw("b8", f"{v:,}", 36, -1), tw("mo", lab, 11.5)) + 52

    css = (
        css_type
        + ".ringspin{transform-box:view-box;transform-origin:96px 116px;animation:rs 9s linear infinite}@keyframes rs{to{transform:rotate(360deg)}}"
    )
    frame = f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" stroke="{LINE}"/>{corner_brackets(W, H, GOLD, sz=14, pad=10, op=0.55)}'
    doc("01-header.svg", W, H, backdrop + left + frame, css)
    return src


# ─────────── 02 · ABOUT as live Squad Lobby Chat ───────────
def about(avatar_src):
    W, H = 1280, 600
    msgs = [
        ("in", "Yo, drop your intro!"),
        ("out", "Hi, I’m Vishesh — Junior Software Engineer @ Vigocare."),
        ("in", "What do you build?"),
        ("out", "Mobile apps in Kotlin, Jetpack Compose & Flutter + full-stack web."),
        ("in", "Preferred loadout?"),
        ("out", "Kotlin · Compose · Flutter · Next.js · JS · TS · Supabase · MongoDB"),
        ("in", "Best chicken dinners?"),
        ("out", "Nibha Raj Art & Love Me — plus SIH '22 Winner & Rising Star!"),
    ]
    D = 22
    av = (
        f'<image href="{avatar_src}" xlink:href="{avatar_src}" x="36" y="17" width="44" height="44" clip-path="url(#av)"/>'
        if avatar_src else
        f'<circle cx="58" cy="39" r="22" fill="{GOLD}"/><text x="58" y="45" text-anchor="middle" class="b" font-weight="800" font-size="16" fill="{INK}">VA</text>'
    )
    body = card(W, H) + (
        f'<path d="M1 77V15A14 14 0 0 1 15 1H{W - 15}A14 14 0 0 1 {W - 1} 15V77Z" fill="{BG2}"/>'
        f'<rect x="0" y="77" width="{W}" height="1" fill="{LINE}"/>'
        f'<clipPath id="av"><circle cx="58" cy="39" r="22"/></clipPath>{av}'
        f'<circle cx="76" cy="56" r="6" fill="{GREEN}" stroke="{BG2}" stroke-width="3"/>'
        f'<text x="96" y="36" class="b" font-weight="700" font-size="18" fill="{TEXT}">{NAME}</text>'
        f'<text x="96" y="57" class="m" font-size="12" fill="{GREEN}">in squad lobby · safe zone · mic on</text>'
        f'<text x="{W - 32}" y="45" text-anchor="end" class="m" font-size="11.5" letter-spacing="1.4" fill="{GOLD}">SQUAD COMMS · ABOUT</text>'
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
        fill, col = (GOLD, INK) if out else (BG2, TEXT)
        tail = (
            f'<path d="M{bx + bw - 14:.0f} {y + bh - 2}l16 6l-6 -14z" fill="{fill}"/>'
            if out else
            f'<path d="M{bx + 14} {y + bh - 2}l-16 6l6 -14z" fill="{fill}"/>'
        )
        txts = "".join(
            f'<text x="{bx + 20:.0f}" y="{y + 27 + i * 22}" class="b" font-weight="600" font-size="16.5" fill="{col}">{esc(l)}</text>'
            for i, l in enumerate(lines)
        )
        p_dots, p_show = max(0, (t - 0.9) / D * 100), t / D * 100
        dots = "".join(
            f'<circle cx="{(W - 96 if out else 72) + i * 14}" cy="{y + 20}" r="4" fill="{INK if out else GOLD}" class="dj" style="animation-delay:{i * .15:.2f}s"/>'
            for i in range(3)
        )
        body += (
            f'<g class="d{k}"><rect x="{(W - 120) if out else 48}" y="{y}" width="72" height="40" rx="18" fill="{fill}"/>{dots}</g>'
            f'<g class="m{k}"><rect x="{bx:.0f}" y="{y}" width="{bw:.0f}" height="{bh}" rx="18" fill="{fill}"/>{tail}{txts}</g>'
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


# ─────────── 03 · TECH STACK as BGMI Tactical Loadout / Inventory UI ───────────
LOADOUT_SLOTS = [
    ("PRIMARY · MOBILE & ANDROID", GOLD, [
        ("kotlin", "Kotlin"), ("android", "Android"), ("flutter", "Flutter"),
        ("dart", "Dart"), ("openjdk", "Java"), ("androidstudio", "Android Studio"),
    ]),
    ("SECONDARY · WEB & BACKEND", BLUE, [
        ("nextdotjs", "Next.js"), ("react", "React"), ("javascript", "JavaScript"),
        ("typescript", "TypeScript"), ("tailwindcss", "Tailwind CSS"), ("supabase", "Supabase"),
        ("mongodb", "MongoDB"), ("mysql", "MySQL"), ("firebase", "Firebase"), ("nodedotjs", "Node.js"),
    ]),
    ("UTILITY · TOOLS & CLOUD", GREEN, [
        ("git", "Git"), ("githubactions", "GH Actions"), ("docker", "Docker"),
        ("googlecloud", "GCP"), ("postman", "Postman"), ("figma", "Figma"), ("vercel", "Vercel"),
    ]),
]


def stack():
    W, H = 1280, 560
    total = sum(len(items) for _, _, items in LOADOUT_SLOTS)
    body = card(W, H, "Loadout & Inventory", f"{total} ITEMS · LEVEL 3 BACKPACK")
    body += f'<line x1="32" y1="68" x2="{W - 32}" y2="68" stroke="{LINE}"/>'
    # Subtle tactical crosshair watermark behind grid
    body += (
        f'<g opacity=".06" stroke="{GOLD}" stroke-width="1.5">'
        f'<circle cx="{W - 140}" cy="{H - 120}" r="88"/><circle cx="{W - 140}" cy="{H - 120}" r="52"/>'
        f'<line x1="{W - 245}" y1="{H - 120}" x2="{W - 35}" y2="{H - 120}"/>'
        f'<line x1="{W - 140}" y1="{H - 225}" x2="{W - 140}" y2="{H - 15}"/></g>'
    )

    y = 104
    for gi, (label, accent, items) in enumerate(LOADOUT_SLOTS):
        body += (
            f'<rect x="32" y="{y - 11}" width="4" height="14" rx="1" fill="{accent}"/>'
            f'<text x="44" y="{y}" class="m fade" style="animation-delay:{gi * 0.08:.2f}s" font-size="11.5" font-weight="700" letter-spacing="1.6" fill="{accent}">{esc(label)}</text>'
            f'<text x="{W - 32}" y="{y}" text-anchor="end" class="m fade" font-size="10.5" fill="{DIM}">{len(items):02d} SLOTS</text>'
        )
        cols = 6 if gi == 0 else (5 if gi == 1 else 7)
        gap = 12
        slot_w = (W - 64 - gap * (cols - 1)) / cols
        slot_h = 54 if gi == 1 else 62
        rows = (len(items) + cols - 1) // cols
        for idx, (slug, name) in enumerate(items):
            r, c = idx // cols, idx % cols
            sx = 32 + c * (slot_w + gap)
            sy = y + 14 + r * (slot_h + 10)
            delay = f"{0.06 + gi * 0.1 + idx * 0.03:.2f}s"
            body += (
                f'<g class="rise" style="animation-delay:{delay}">'
                f'<rect x="{sx:.1f}" y="{sy:.1f}" width="{slot_w:.1f}" height="{slot_h}" rx="8" fill="{BG2}" stroke="{LINE}"/>'
                f'<rect x="{sx:.1f}" y="{sy + slot_h - 3:.1f}" width="{slot_w:.1f}" height="3" rx="1.5" fill="{accent}" opacity=".75"/>'
                f'<rect x="{sx + 10:.1f}" y="{sy + (slot_h - 34) / 2:.1f}" width="32" height="32" rx="6" fill="#0B0F10" stroke="{LINE}"/>'
                f'{icon(slug, round(sx + 17), round(sy + (slot_h - 34) / 2 + 7), 18)}'
                f'<text x="{sx + 52:.1f}" y="{sy + slot_h / 2 + 4:.1f}" class="b" font-size="13.5" font-weight="700" fill="{TEXT}">{esc(name)}</text>'
                f'</g>'
            )
        y += rows * (slot_h + 10) + 46
    doc("03-stack.svg", W, H, body)


# ─────────── 04 · CAREER STATS in 3D + Conqueror Rank Coin ───────────
def iso_bar(x, y, w, d, h, col):
    a = [(x, y), (x + w, y + w * 0.5), (x + w, y + w * 0.5 - h), (x, y - h)]
    b = [(x + w, y + w * 0.5), (x + w + d, y + w * 0.5 - d * 0.5), (x + w + d, y + w * 0.5 - d * 0.5 - h), (x + w, y + w * 0.5 - h)]
    t = [(x, y - h), (x + w, y + w * 0.5 - h), (x + w + d, y + w * 0.5 - d * 0.5 - h), (x + d, y - d * 0.5 - h)]
    return f'<path d="{poly(a)}" fill="{shade(col, 0.62)}"/><path d="{poly(b)}" fill="{shade(col, 0.42)}"/><path d="{poly(t)}" fill="{shade(col, 1.15)}"/>'


def stats_card(st):
    W, H = 630, 380
    score = min(100, st["commits"] / 10 + st["stars"] * 1.5 + st["prs"] * 2 + st["followers"] * 0.4 + st["contributed"] * 2)
    grade = "S" if score >= 95 else "A+" if score >= 80 else "A" if score >= 65 else "A-" if score >= 50 else "B+" if score >= 35 else "B"
    rows = [("Stars", st["stars"], GOLD), ("Commits", st["commits"], RED), ("PRs", st["prs"], BLUE), ("Issues", st["issues"], GREEN), ("Assists", st["contributed"], "#94A3B8")]
    body = card(W, H, "Career Stats", "SEASON · CONQUEROR TIER")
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
        f'<g class="coin"><circle cx="{gx}" cy="{gy}" r="{r}" fill="url(#cg)"/><circle cx="{gx}" cy="{gy}" r="{r - 9}" stroke="{INK}" stroke-opacity=".35" stroke-width="2"/>'
        f'<circle cx="{gx}" cy="{gy}" r="{r - 9}" fill="url(#cg2)"/>'
        f'<text x="{gx}" y="{gy + 17}" text-anchor="middle" class="b" font-weight="800" font-size="48" fill="{INK}">{grade}</text></g>'
        f'<text x="{gx}" y="{gy + 124}" text-anchor="middle" class="m" font-size="11" letter-spacing="1.5" fill="{GOLD}">TIER RATING</text>'
    )
    body += (
        f'<defs><linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFE066"/><stop offset=".5" stop-color="{GOLD}"/><stop offset="1" stop-color="#B45309"/></linearGradient>'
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
    body = card(W, H, "Most Used Languages", "WEAPON PICK RATE")
    cx, cy, rx, ry, th = 180, 220, 140, 70, 26
    k_in = 0.52
    tac_cols = [GOLD, BLUE, GREEN, RED, OLIVE, "#94A3B8"]
    segs_side, segs_top = "", ""
    a = -math.pi / 2
    for k, (n, v, _) in enumerate(langs):
        col = tac_cols[k % len(tac_cols)]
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
                wall += f'<path d="{poly(edge + [(x, y + th) for x, y in edge[::-1]])}" fill="{shade(col, 0.52)}"/>'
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
    for k, (n, v, _) in enumerate(langs):
        col = tac_cols[k % len(tac_cols)]
        ly = 118 + k * 38
        body += (
            f'<g class="rise" style="animation-delay:{.5 + k * .07:.2f}s"><rect x="372" y="{ly - 13}" width="14" height="14" rx="3" fill="{col}"/>'
            f'<text x="396" y="{ly}" class="b" font-weight="500" font-size="16" fill="{TEXT}">{esc(n)}</text>'
            f'<text x="{W - 34}" y="{ly}" text-anchor="end" class="m" font-size="13" fill="{MUTE}">{100 * v / tot:.1f}%</text></g>'
        )
    css = (
        ".seg{animation:seg 1s cubic-bezier(.34,1.56,.64,1) both}@keyframes seg{from{opacity:0;transform:translateY(-40px)}}"
        ".lift{animation:seg 1s .2s cubic-bezier(.34,1.56,.64,1) both,lift 4s 1.5s ease-in-out infinite}@keyframes lift{0%,100%{transform:none}50%{transform:translateY(-12px)}}"
    )
    doc("04-languages.svg", W, H, body, css)


# ─────────── 05 · SURVIVAL STREAK (flare-red flame) ───────────
def streak_card(st):
    W, H = 1280, 250
    days = st["days"][-365:]
    cur, cs, ce, longest, ls, le = streaks(days)
    body = card(W, H)
    cols = [
        (f"{st['total']:,}", "Total Contributions", f"{fmt(days[0][0])} – Present"),
        (f"{cur}", "Current Survival", f"{fmt(cs)} – {fmt(ce)}" if cur else "drop into Erangel today"),
        (f"{longest}", "Longest Streak", f"{fmt(ls)} – {fmt(le)}"),
    ]
    for k, (v, lab, sub) in enumerate(cols):
        cx = 213 + k * 427
        if k == 1:
            C = 2 * math.pi * 60
            body += (
                f'<circle cx="{cx}" cy="114" r="60" stroke="{BG2}" stroke-width="7"/>'
                f'<circle cx="{cx}" cy="114" r="60" stroke="{GOLD}" stroke-width="7" stroke-linecap="round" '
                f'stroke-dasharray="{C * max(0.03, min(1, cur / max(longest, 1))):.1f} {C:.1f}" '
                f'transform="rotate(-90 {cx} 114)" class="arc" style="--c:{C:.1f}px"/>'
                f'<g class="flame"><path d="M{cx} 30c10 12 18 20 18 32a18 18 0 0 1 -36 0c0 -8 5 -12 8 -18c2 6 5 8 8 8c0 -8 0 -14 2 -22z" fill="{RED}" stroke="{BG}" stroke-width="5"/>'
                f'<path d="M{cx} 50c4 6 8 9 8 14a8 8 0 0 1 -16 0c0 -5 4 -8 8 -14z" fill="{GOLD}"/></g>'
                f'<text x="{cx}" y="132" text-anchor="middle" class="b pop" font-weight="800" font-size="46" fill="{TEXT}" style="animation-delay:.8s">{v}</text>'
                f'<text x="{cx}" y="208" text-anchor="middle" class="b" font-weight="700" font-size="18" fill="{GOLD}">{lab}</text>'
                f'<text x="{cx}" y="230" text-anchor="middle" class="m" font-size="12" fill="{DIM}">{sub}</text>'
            )
        else:
            body += (
                f'<g class="rise" style="animation-delay:{.2 + k * .1:.2f}s">'
                f'<text x="{cx}" y="118" text-anchor="middle" class="b" font-weight="800" font-size="50" letter-spacing="-1.5" fill="{GREEN if k == 0 else BLUE}">{v}</text>'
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


# ─────────── 06 · CONTRIBUTION MAP as Tactical Zone / Radar Grid ───────────
def contrib(st):
    W, H = 1280, 340
    days = st["days"][-371:]
    first = dt.date.fromisoformat(days[0][0])
    pad = (first.weekday() + 1) % 7
    nz = sorted(c for _, c in days if c)
    q = [nz[min(len(nz) - 1, int(len(nz) * p))] for p in (0.25, 0.5, 0.75, 0.93)] if nz else [1, 2, 3, 4]
    lvl = lambda c: 0 if c == 0 else 1 + sum(c > t for t in q)
    cs, gap = 17, 4
    ncols = (pad + len(days) + 6) // 7
    gx = round((W - ncols * (cs + gap) + gap) / 2)
    gy = 112
    gh, gw = 7 * (cs + gap) - gap, ncols * (cs + gap) - gap
    MN = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    cells, labels, last_m = "", "", None
    busiest = max(range(len(days)), key=lambda i: days[i][1])
    bxy = None

    # Tactical subtle map backing grid
    backing = (
        f'<rect x="{gx - 14}" y="{gy - 12}" width="{gw + 28}" height="{gh + 24}" rx="10" fill="#0F1517" stroke="{LINE}"/>'
    )
    for wi in range(0, ncols, 6):
        lx_ = gx + wi * (cs + gap) - 2
        backing += f'<line x1="{lx_}" y1="{gy - 12}" x2="{lx_}" y2="{gy + gh + 12}" stroke="{BLUE}" stroke-opacity=".08" stroke-dasharray="3 4"/>'

    for i, (ds, c) in enumerate(days):
        idx = i + pad
        col, row = idx // 7, idx % 7
        x, y = gx + col * (cs + gap), gy + row * (cs + gap)
        d = dt.date.fromisoformat(ds)
        if d.day <= 7 and d.month != last_m:
            labels += f'<text x="{x}" y="{gy - 22}" class="m" font-size="11" fill="{MUTE}">{MN[d.month - 1]}</text>'
            last_m = d.month
        delay = f"{col * 0.015 + row * 0.02:.2f}s"
        cells += f'<rect class="fade" style="animation-delay:{delay}" x="{x}" y="{y}" width="{cs}" height="{cs}" rx="3" fill="{HEAT[lvl(c)]}"/>'
        if i == busiest:
            bxy = (x + cs / 2, y + cs / 2)
        if i == len(days) - 1:
            cells += f'<rect x="{x - 2}" y="{y - 2}" width="{cs + 4}" height="{cs + 4}" rx="4" stroke="{BLUE}" stroke-width="1.8" class="breathe"/>'

    for k, lab in [(1, "MON"), (3, "WED"), (5, "FRI")]:
        labels += f'<text x="{gx - 22}" y="{gy + k * (cs + gap) + 12}" text-anchor="end" class="m" font-size="10" fill="{DIM}">{lab}</text>'

    # Animated safe-zone scan line sweeping left to right across the grid
    scan = (
        f'<defs>'
        f'<clipPath id="map-clip"><rect x="{gx - 14}" y="{gy - 12}" width="{gw + 28}" height="{gh + 24}" rx="10"/></clipPath>'
        f'<linearGradient id="zone-scan" x1="0" x2="1">'
        f'<stop offset="0" stop-color="{BLUE}" stop-opacity="0"/>'
        f'<stop offset="0.82" stop-color="{BLUE}" stop-opacity="0.18"/>'
        f'<stop offset="1" stop-color="{BLUE}" stop-opacity="0.75"/>'
        f'</linearGradient>'
        f'</defs>'
        f'<g clip-path="url(#map-clip)">'
        f'<rect class="scanline" x="{gx - 140}" y="{gy - 12}" width="140" height="{gh + 24}" fill="url(#zone-scan)"/>'
        f'</g>'
    )

    # Animated red flare beacon on busiest day
    beacon = ""
    if bxy and days[busiest][1]:
        bx, by = bxy
        lab = f"HOT DROP · {days[busiest][1]} commits on {fmt(days[busiest][0])}"
        lw = tw("mo", lab, 11.5) + 28
        lx = min(max(bx - lw / 2, 32), W - 32 - lw)
        ty = gy + gh + 22
        beacon = (
            f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="11" stroke="{RED}" stroke-width="2" class="ping"/>'
            f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="4.5" fill="{RED}"/>'
            f'<path d="M{bx:.0f} {by + 8:.0f}V{ty}" stroke="{GOLD}" stroke-width="1.2" stroke-dasharray="2 3"/>'
            f'<rect x="{lx:.0f}" y="{ty}" width="{lw:.0f}" height="26" rx="5" fill="{GOLD}"/>'
            f'<text x="{lx + 14:.0f}" y="{ty + 17}" class="m" font-size="11.5" font-weight="700" fill="{INK}">{esc(lab)}</text>'
        )

    body = card(W, H, f"{st['total']:,} contributions · Combat Log", "TACTICAL MAP · SAFE ZONE SCAN")
    body += backing + scan + labels + cells + beacon

    lx = W - 32 - 6 * 21 - 86
    body += f'<text x="{lx}" y="{H - 22}" class="m" font-size="11" fill="{DIM}">COLD</text>'
    for k in range(6):
        body += f'<rect x="{lx + 42 + k * 21}" y="{H - 34}" width="15" height="15" rx="3" fill="{HEAT[k]}"/>'
    body += f'<text x="{lx + 48 + 6 * 21}" y="{H - 22}" class="m" font-size="11" fill="{DIM}">HOT</text>'
    body += f'<text x="32" y="{H - 22}" class="m" font-size="11" fill="{DIM}">blue-zone radar sweeps the year · red flare marks your busiest drop</text>'

    css = (
        f".scanline{{animation:zscan 5.5s linear infinite}}@keyframes zscan{{from{{transform:translateX(0)}}to{{transform:translateX({gw + 220}px)}}}}"
        ".ping{transform-box:fill-box;transform-origin:center;animation:ping 1.9s ease-out infinite}@keyframes ping{0%{transform:scale(.5);opacity:.95}100%{transform:scale(2.1);opacity:0}}"
    )
    doc("06-contributions.svg", W, H, body, css)


# ─────────── 07 · BLUE ZONE ACTIVITY 3D RIBBON ───────────
def activity(st):
    W, H = 1280, 400
    days = st["days"][-60:]
    vals = [c for _, c in days]
    mx = max(vals) or 1
    x0, x1, y1, ht = 90, W - 110, H - 70, 210
    dx, dy = 42, -30
    pts = [(x0 + (x1 - x0) * i / (len(vals) - 1), y1 - ht * v / mx) for i, v in enumerate(vals)]
    body = card(W, H, "Contribution Activity", "LAST 60 DAYS · SAFE ZONE 3D")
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
        col = (shade(GREEN, 0.4 + 0.6 * hgt) if hgt < 0.5 else shade(GOLD, 0.55 + 0.45 * hgt)) if hgt > 0 else "#182224"
        roofs += f'<path d="{poly([(xa, ya), (xb, yb), (xb + dx, yb + dy), (xa + dx, ya + dy)])}" fill="{col}" stroke="{BG}" stroke-width=".6"/>'
    front = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + f"L{x1} {y1}L{x0} {y1}Z"
    side = poly([pts[-1], (pts[-1][0] + dx, pts[-1][1] + dy), (x1 + dx, y1 + dy), (x1, y1)])
    ridge = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    body += (
        f'<defs><linearGradient id="fr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity=".48"/>'
        f'<stop offset="1" stop-color="{GREEN}" stop-opacity=".06"/></linearGradient></defs>'
        f'<g class="up3">{roofs}<path d="{side}" fill="{shade(GREEN, 0.35)}"/><path d="{front}" fill="url(#fr)"/>'
        f'<path d="{ridge}" stroke="{BLUE}" stroke-width="2.4" stroke-linejoin="round"/></g>'
        f'<circle r="7" fill="{GOLD}" stroke="{RED}" stroke-width="3"><animateMotion path="{ridge}" dur="8s" begin="1.6s" repeatCount="indefinite"/></circle>'
    )
    for i in range(0, len(days), 7):
        body += f'<text x="{pts[i][0]:.0f}" y="{y1 + 26}" text-anchor="middle" class="m" font-size="11" fill="{DIM}">{dt.date.fromisoformat(days[i][0]):%d %b}</text>'
    pk = max(range(len(vals)), key=lambda i: vals[i])
    px_, py_ = pts[pk]
    body += (
        f'<g class="pop" style="animation-delay:1.6s"><path d="M{px_:.0f} {py_ - 8:.0f}V{py_ - 34:.0f}" stroke="{GOLD}" stroke-width="1.2"/>'
        f'<rect x="{px_ - 46:.0f}" y="{py_ - 62:.0f}" width="92" height="28" rx="6" fill="{GOLD}"/>'
        f'<text x="{px_:.0f}" y="{py_ - 43:.0f}" text-anchor="middle" class="m" font-size="12" font-weight="700" fill="{INK}">peak · {vals[pk]}</text></g>'
    )
    css = ".up3{transform-box:fill-box;transform-origin:bottom;animation:up3 1.6s .2s cubic-bezier(.34,1.3,.64,1) both}@keyframes up3{from{transform:scaleY(0)}}"
    doc("07-activity.svg", W, H, body, css)


# ─────────── 08 · 3D CONQUEROR TROPHY CABINET ───────────
def trophies(st):
    W, H = 1280, 360
    T = [
        ("Commits", st["commits"], [1000, 500, 200, 100, 50, 10]),
        ("Stars", st["stars"], [200, 100, 50, 20, 10, 1]),
        ("Pull Requests", st["prs"], [200, 100, 50, 20, 10, 1]),
        ("Repositories", st["repos"], [80, 50, 30, 20, 10, 1]),
        ("Squad", st["followers"], [500, 200, 100, 50, 20, 1]),
        ("Issues", st["issues"], [100, 50, 30, 20, 10, 1]),
        ("Seasons", st["years"], [6, 5, 4, 3, 2, 1]),
    ]
    ranks = ["SSS", "SS", "S", "AAA", "AA", "A"]
    metal = {"S": ("#FFE58A", "#F5B700", "#78350F"), "A": ("#FFFFFF", "#CBD5E1", "#475569"), "B": ("#FCD34D", "#B45309", "#451A03")}
    header_svg = card(W, H, "Trophy Cabinet", "SEASON TIER · 3D")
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
            f'<text x="{cx:.0f}" y="152" text-anchor="middle" class="b" font-weight="800" font-size="{15 if len(r) > 2 else 19}" fill="{lo}" opacity=".95">{r}</text></g>'
            f'<path d="M{cx - 52:.0f} 232h104v50h-104z" fill="{BG2}"/><path d="M{cx - 52:.0f} 232l14 -12h104l-14 12z" fill="#1F2A2D"/>'
            f'<path d="M{cx + 52:.0f} 232l14 -12v50l-14 12z" fill="#0A0E0F"/>'
            f'<text x="{cx:.0f}" y="252" text-anchor="middle" class="b" font-weight="700" font-size="14" fill="{TEXT}">{name}</text>'
            f'<text x="{cx:.0f}" y="272" text-anchor="middle" class="m" font-size="12" fill="{mid}">{v:,}{" yrs" if name == "Seasons" else ""}</text>'
            f'<rect x="{cx - 40:.0f}" y="306" width="80" height="4" rx="2" fill="{LINE}"/>'
            f'<rect x="{cx - 40:.0f}" y="306" width="{max(4, 80 * min(1, v / th[0])):.0f}" height="4" rx="2" fill="{mid}" class="grow" style="animation-delay:{.6 + k * .08:.2f}s"/>'
        )
        body += f'<g class="rise" style="animation-delay:{.15 + k * .08:.2f}s">{cup}</g>'
    body = body.replace(header_svg, header_svg + defs + "</defs>", 1)
    css = ".float{animation:float 4s ease-in-out infinite}@keyframes float{50%{transform:translateY(-6px)}}"
    doc("08-trophies.svg", W, H, body, css)


# ─────────── 09 · MEDALS & ACHIEVEMENTS ───────────
def achievements():
    W, H = 1280, 300
    items = [
        ("Rising Star", "Vigocare MVP Medal", "star", GOLD),
        ("SIH '22 Winner", "IIT Dhanbad · EPFO", "trophy", RED),
        ("Core Member", "Coding Club RCET", "code", BLUE),
        ("Google Cloud", "30 Days of GCP", "cloud", GREEN),
    ]
    body = card(W, H, "Achievements & Medals", "CHICKEN DINNER HONORS")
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
            f'<path d="{hx(62)}" fill="{BG2}" stroke="{col}" stroke-width="2.2" stroke-linejoin="round"/>'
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


# ─────────── 11 · HORIZONTAL BGMI MAP BANNERS FOR PROJECTS ───────────
REPOS = [
    (
        "NibhaRajArt",
        "ERANGEL",
        "8×8 KM · LIVE DROP",
        "Full-stack fine-art portfolio & studio CMS with exhibition wall, DSLR viewer, Recharts analytics & WebP proxy.",
        "TypeScript",
        "#3178c6",
        ["nextdotjs", "react", "supabase", "mongodb"],
        "erangel.jpg",
        GREEN,
    ),
    (
        "Love Me",
        "MIRAMAR",
        "8×8 KM · MOBILE APP",
        "Native Android app in Kotlin & Jetpack Compose with 4-tier reactive state engine, scratch-cards, spinner & TTS.",
        "Kotlin",
        "#7F52FF",
        ["kotlin", "android", "androidstudio"],
        "miramar.jpg",
        GOLD,
    ),
    (
        "Mellow-Tools",
        "SANHOK",
        "4×4 KM · FULL-STACK",
        "Modular web workspace with E2E encrypted notes, templates, bookmarks, job tracking & admin analytics panel.",
        "TypeScript",
        "#3178c6",
        ["react", "nodedotjs", "mongodb"],
        "sanhok.jpg",
        "#10B981",
    ),
    (
        "vishesh-portfolio",
        "VIKENDI",
        "6×6 KM · WEB SITE",
        "Personal developer portfolio built in pure JavaScript with scroll reveals, spotlight cards & smooth animations.",
        "JavaScript",
        "#f1e05a",
        ["nextdotjs", "react", "javascript", "tailwindcss"],
        "vikendi.jpg",
        BLUE,
    ),
]


def repos():
    W, H = 1280, 236
    for i, (name, map_name, map_meta, desc, lang, lc, ics, img_file, accent) in enumerate(REPOS):
        b64 = load_b64_image(MAPS / img_file, "image/jpeg")
        bg = (
            f'<image href="{b64}" xlink:href="{b64}" x="0" y="-140" width="{W}" height="720" preserveAspectRatio="xMidYMid slice"/>'
            if b64 else
            f'<rect width="{W}" height="{H}" fill="{BG2}"/>'
        )
        uid = f"rp{i}"
        body = (
            f'<defs>'
            f'<clipPath id="{uid}-clip"><rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14"/></clipPath>'
            f'<linearGradient id="{uid}-scrim" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="#070A0B" stop-opacity=".95"/>'
            f'<stop offset=".48" stop-color="#0B0F10" stop-opacity=".86"/>'
            f'<stop offset=".75" stop-color="#0B0F10" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="#0B0F10" stop-opacity=".12"/>'
            f'</linearGradient>'
            f'<linearGradient id="{uid}-sh" x1="0" x2="1">'
            f'<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="#fff" stop-opacity=".14"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity="0"/>'
            f'</linearGradient>'
            f'</defs>'
            f'<g clip-path="url(#{uid}-clip)">'
            f'{bg}'
            f'<rect width="{W}" height="{H}" fill="url(#{uid}-scrim)"/>'
            f'<rect width="380" height="{H}" fill="url(#{uid}-sh)" class="shine" style="animation-delay:{i * 1.1:.1f}s"/>'
            f'<rect x="0" y="0" width="5" height="{H}" fill="{accent}"/>'
            f'</g>'
            # Project Title (clean banner — no top header badge or side map name)
            f'<text x="36" y="76" class="b rise" font-weight="800" font-size="40" letter-spacing="-0.8" fill="{TEXT}">{esc(name)}</text>'
            # Description
            f'<text x="36" y="114" class="b fade" font-weight="500" font-size="16.5" fill="{TEXT}" opacity=".88">{esc(desc)}</text>'
            # Language pill
            f'<rect x="36" y="{H - 68}" width="{tw("mo", lang, 12.5) + 42:.0f}" height="32" rx="6" fill="#0B0F10" fill-opacity=".85" stroke="{LINE}"/>'
            f'<circle cx="54" cy="{H - 52}" r="5.5" fill="{lc}"/>'
            f'<text x="68" y="{H - 47.5}" class="m" font-size="12.5" fill="{TEXT}">{lang}</text>'
            # Launch arrow button bottom-right
            f'<circle cx="{W - 52}" cy="{H - 52}" r="18" fill="{accent}"/>'
            f'<path d="M{W - 58} {H - 46}l12 -12M{W - 55} {H - 58}h9v9" stroke="{INK}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" class="nudge"/>'
        )
        ix = 36 + tw("mo", lang, 12.5) + 56
        for k, s in enumerate(ics):
            body += (
                f'<g class="pop" style="animation-delay:{.25 + k * .08:.2f}s">'
                f'<rect x="{ix:.0f}" y="{H - 68}" width="32" height="32" rx="7" fill="#0B0F10" fill-opacity=".88" stroke="{LINE}"/>'
                f'{icon(s, round(ix) + 7, H - 61, 18)}</g>'
            )
            ix += 40
        body += f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" stroke="{accent}" stroke-opacity=".45"/>'
        body += corner_brackets(W, H, accent, sz=14, pad=10, op=0.75)
        css = ".nudge{animation:ng 2.4s ease-in-out infinite}@keyframes ng{0%,60%,100%{transform:none}30%{transform:translate(3px,-3px)}}"
        doc(f"11-repo-{i + 1}.svg", W, H, body, css)


# ─────────── 12 · TACTICAL LINK BUTTONS + CHICKEN DINNER FOOTER ───────────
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
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="10" fill="{BG}" stroke="{LINE}"/>{ic}'
            f'<text x="58" y="34" class="b" font-weight="700" font-size="16" fill="{TEXT}">{lab}</text>'
            f'<rect x="14" y="{h - 4}" width="{w - 28}" height="3" rx="1.5" fill="{[GOLD, BLUE, GREEN, RED, OLIVE][i % 5]}" class="glow" style="animation-delay:{i * .3:.1f}s"/>'
        )
        css = ".glow{animation:glow 2.1s ease-in-out infinite}@keyframes glow{0%,100%{opacity:.25}50%{opacity:1}}"
        doc(f"12-link-{i + 1}-{lab.lower()}.svg", w, h, body, css)
    W, H = 1280, 108
    msg = "WINNER WINNER CHICKEN DINNER  ·  See you in the final circle."
    wpx = tw("mo", msg, 18)
    x = (W - wpx) / 2
    body = (
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="{BG}" stroke="{LINE}"/>'
        f'{corner_brackets(W, H, GOLD, sz=10, pad=10, op=0.4)}'
        f'<clipPath id="ft"><rect x="{x - 2:.0f}" y="36" width="{wpx + 4:.0f}" height="40" class="type"/></clipPath>'
        f'<text x="{x:.0f}" y="62" class="m" font-size="18" font-weight="700" fill="{GOLD}" clip-path="url(#ft)">{esc(msg)}</text>'
    )
    css = f".type{{transform-box:fill-box;transform-origin:left;animation:type 4s steps({len(msg)}) infinite alternate}}@keyframes type{{from{{transform:scaleX(0)}}55%,to{{transform:scaleX(1)}}}}"
    doc("12-footer.svg", W, H, body, css)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", help="Path to pre-fetched GraphQL JSON")
    args = parser.parse_args()
    print("rendering BGMI / PUBG theme →", OUT)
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
