#!/usr/bin/env python3
"""Generate the data-driven SVGs for the profile from real GitHub data.

Outputs (default: assets/generated/):
  baymax-dashboard.svg   Baymax + stat panels, language mix, 30-day activity graph
  mission-<id>.svg       one animated card per project in data/projects.json (live star counts)
  stats.json             the raw numbers used, for transparency

Usage:
  GITHUB_TOKEN=... python scripts/generate-stats.py --user yashpatil322
  python scripts/generate-stats.py --offline                 # "scan pending" placeholders, no network
  python scripts/generate-stats.py --layout-test --out /tmp/x  # fake numbers, ONLY for previewing layout

Stdlib only. Needs Python 3.12+. If an online fetch fails the script exits non-zero and leaves the
existing assets untouched, so a transient API error never publishes broken or invented numbers.
"""
import argparse
import datetime as dt
import json
import os
import sys
import textwrap
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import *  # noqa: F401,F403

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = "#E6EDF3"
MUTED = "#9fb3bf"
PANEL = "#0f1b26"


# ------------------------------------------------------------------ GitHub data

def gql(token, query, variables=None):
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=body,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "baymax-lab-profile-stats"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            out = json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"GitHub API HTTP {e.code}: {e.read().decode()[:300]}")
    if out.get("errors"):
        raise SystemExit(f"GitHub GraphQL error: {json.dumps(out['errors'])[:400]}")
    return out["data"]


def fetch(token, login, projects):
    now = dt.datetime.now(dt.timezone.utc)
    u = gql(token, """query($l:String!){user(login:$l){createdAt followers{totalCount}
        pullRequests{totalCount} repositories(privacy:PUBLIC, ownerAffiliations:OWNER){totalCount}}}""", {"l": login})["user"]
    if not u:
        raise SystemExit(f"GitHub user '{login}' not found")

    # repositories: stars + language bytes (own, non-fork, public)
    stars, langs, after = 0, {}, None
    while True:
        d = gql(token, """query($l:String!,$a:String){user(login:$l){repositories(first:100, after:$a,
            ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false){pageInfo{hasNextPage endCursor}
            nodes{stargazerCount languages(first:10, orderBy:{field:SIZE, direction:DESC}){edges{size node{name color}}}}}}}""",
                {"l": login, "a": after})["user"]["repositories"]
        for n in d["nodes"]:
            stars += n["stargazerCount"]
            for e in n["languages"]["edges"]:
                name = e["node"]["name"]
                cur = langs.setdefault(name, {"bytes": 0, "color": e["node"]["color"] or "#8b949e"})
                cur["bytes"] += e["size"]
        if not d["pageInfo"]["hasNextPage"]:
            break
        after = d["pageInfo"]["endCursor"]

    # contributions: one query per calendar year since the account was created
    created = dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
    days, commits, total = {}, 0, 0
    for year in range(created.year, now.year + 1):
        frm = f"{year}-01-01T00:00:00Z"
        to = min(now, dt.datetime(year, 12, 31, 23, 59, 59, tzinfo=dt.timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
        cc = gql(token, """query($l:String!,$f:DateTime!,$t:DateTime!){user(login:$l){contributionsCollection(from:$f,to:$t){
            totalCommitContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}""",
                 {"l": login, "f": frm, "t": to})["user"]["contributionsCollection"]
        commits += cc["totalCommitContributions"]
        total += cc["contributionCalendar"]["totalContributions"]
        for w in cc["contributionCalendar"]["weeks"]:
            for day in w["contributionDays"]:
                days[day["date"]] = day["contributionCount"]

    cur, longest = streaks(days, now.date())

    # per-project stars
    repo_info = {}
    for p in projects:
        if not p.get("repo"):
            continue
        owner, name = p["repo"].split("/")
        r = gql(token, """query($o:String!,$n:String!){repository(owner:$o,name:$n){stargazerCount primaryLanguage{name}}}""",
                {"o": owner, "n": name})["repository"]
        repo_info[p["id"]] = {"stars": r["stargazerCount"], "language": (r["primaryLanguage"] or {}).get("name")} if r else None

    last30 = [days.get((now.date() - dt.timedelta(days=i)).isoformat(), 0) for i in range(29, -1, -1)]
    tot_bytes = sum(v["bytes"] for v in langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1]["bytes"])
    return {
        "login": login, "scanned": now.strftime("%Y-%m-%d %H:%M UTC"),
        "contributions": total, "commits": commits, "pull_requests": u["pullRequests"]["totalCount"],
        "stars": stars, "followers": u["followers"]["totalCount"], "public_repos": u["repositories"]["totalCount"],
        "streak_current": cur, "streak_longest": longest, "last30": last30,
        "languages": [{"name": k, "color": v["color"], "pct": round(100 * v["bytes"] / tot_bytes, 1)} for k, v in top[:6]],
        "projects": repo_info,
    }


def streaks(days, today):
    """Return (current, longest) streaks of consecutive days with >=1 contribution."""
    ordered = sorted(days)
    longest = run = 0
    prev = None
    for d in ordered:
        c = days[d]
        day = dt.date.fromisoformat(d)
        if c > 0:
            run = run + 1 if prev and (day - prev).days == 1 else 1
            longest = max(longest, run)
            prev = day
        else:
            run, prev = 0, None
    cur, d = 0, today
    if days.get(d.isoformat(), 0) == 0:      # today may simply not have happened yet
        d -= dt.timedelta(days=1)
    while days.get(d.isoformat(), 0) > 0:
        cur += 1
        d -= dt.timedelta(days=1)
    return cur, longest


def sample_data(projects):
    """Obviously fake numbers, used only by --layout-test to preview the layout."""
    return {"login": "sample", "scanned": "LAYOUT TEST", "contributions": 1234, "commits": 987, "pull_requests": 56,
            "stars": 42, "followers": 21, "public_repos": 11, "streak_current": 7, "streak_longest": 19,
            "last30": [0, 2, 3, 1, 0, 0, 5, 6, 2, 3, 4, 0, 1, 7, 8, 3, 2, 0, 0, 4, 5, 6, 9, 3, 2, 1, 0, 4, 6, 7],
            "languages": [{"name": "Python", "color": "#3572A5", "pct": 38.2}, {"name": "TypeScript", "color": "#3178c6", "pct": 27.5},
                          {"name": "JavaScript", "color": "#f1e05a", "pct": 14.1}, {"name": "HTML", "color": "#e34c26", "pct": 9.8},
                          {"name": "Jupyter Notebook", "color": "#DA5B0B", "pct": 6.2}, {"name": "PHP", "color": "#4F5D95", "pct": 4.2}],
            "projects": {p["id"]: {"stars": 3, "language": None} for p in projects if p.get("repo")}}


# ------------------------------------------------------------------ dashboard

def fmt(n):
    return "—" if n is None else f"{n:,}"


def tile(x, y, w, h, title, value, sub, color, i):
    return (f'<g transform="translate({x},{y})"><g>{anim_t("translate", "0 0;0 -4;0 0", 4 + (i % 3) * .6, f"begin=\"-{i*.7:.1f}s\" " + spline(2))}'
            f'<rect width="{w}" height="{h}" rx="14" fill="{PANEL}" stroke="{color}" stroke-opacity=".55" stroke-width="1.8">'
            f'{animate("stroke-opacity", ".3;.9;.3", 4, f"begin=\"-{i*.5:.1f}s\"")}</rect>'
            f'<rect x="0" y="0" width="5" height="{h}" rx="2.5" fill="{color}"/>'
            f'{label(22, 28, title, 11, color, ls=2)}'
            f'<text x="22" y="{h-36}" font-family="{FONT}" font-size="40" font-weight="800" fill="{WHITE}">{esc(value)}'
            f'{animate("opacity", "0;1", 1.2, f"begin=\"{i*.15:.2f}s\" fill=\"freeze\"")}</text>'
            f'<text x="22" y="{h-14}" font-family="{FONT}" font-size="12.5" fill="{MUTED}">{esc(sub)}</text></g></g>')


def lang_panel(x, y, w, h, langs):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{PANEL}" stroke="{CYAN}" stroke-opacity=".4" stroke-width="1.8"/>',
           label(x + 22, y + 30, "MOST-USED LANGUAGES", 11, CYAN, ls=2)]
    if not langs:
        out.append(f'<text x="{x+22}" y="{y+90}" font-family="{FONT}" font-size="14" fill="{MUTED}">Language scan pending — run the “Update Baymax stats” workflow.</text>')
        return "".join(out)
    bar_w = w - 44
    cx = x + 22
    out.append(f'<clipPath id="lb"><rect x="{cx}" y="{y+46}" width="{bar_w}" height="14" rx="7"/></clipPath><g clip-path="url(#lb)">')
    for l in langs:
        sw = bar_w * l["pct"] / 100
        out.append(f'<rect x="{cx:.1f}" y="{y+46}" width="{sw:.1f}" height="14" fill="{l["color"]}"/>')
        cx += sw
    out.append(f'<rect x="{x+22}" y="{y+46}" width="{bar_w}" height="14" fill="url(#beam)" opacity=".5">{animate("x", f"{x-bar_w};{x+bar_w}", 4)}</rect></g>')
    for i, l in enumerate(langs):
        ry = y + 92 + i * 22
        out.append(f'<circle cx="{x+30}" cy="{ry-4}" r="5.5" fill="{l["color"]}"/>'
                   f'<text x="{x+46}" y="{ry}" font-family="{FONT}" font-size="14" font-weight="600" fill="{TEXT}">{esc(l["name"])}</text>'
                   f'<text x="{x+w-22}" y="{ry}" text-anchor="end" font-family="{MONO}" font-size="13" fill="{MUTED}">{l["pct"]:.1f}%</text>')
    return "".join(out)


def activity_panel(x, y, w, h, data):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{PANEL}" stroke="{PURPLE}" stroke-opacity=".5" stroke-width="1.8"/>',
           label(x + 22, y + 30, "ACTIVITY // LAST 30 DAYS", 11, PURPLE, ls=2)]
    gx, gy, gw, gh = x + 26, y + 56, w - 52, h - 100
    for k in range(4):
        out.append(f'<path d="M{gx} {gy+gh*k/3:.0f}H{gx+gw}" stroke="{GRID}" stroke-width="1"/>')
    if not data:
        out.append(f'<path d="M{gx} {gy+gh}H{gx+gw}" stroke="{PURPLE}" stroke-opacity=".5" stroke-dasharray="4 6"/>'
                   f'<text x="{gx}" y="{gy+gh/2}" font-family="{FONT}" font-size="14" fill="{MUTED}">Awaiting first scan.</text>')
        return "".join(out)
    mx = max(max(data), 1)
    pts = [(gx + gw * i / (len(data) - 1), gy + gh - gh * v / mx) for i, v in enumerate(data)]
    line = "M" + "L".join(f"{px:.1f} {py:.1f}" for px, py in pts)
    area = line + f"L{gx+gw:.1f} {gy+gh}L{gx} {gy+gh}Z"
    out.append(f'<linearGradient id="actfill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PURPLE}" stop-opacity=".55"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></linearGradient>'
               f'<path d="{area}" fill="url(#actfill)">{animate("opacity", "0;1", 2, "fill=\"freeze\" begin=\"1s\"")}</path>'
               f'<path d="{line}" fill="none" stroke="{CYAN}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round" pathLength="1" stroke-dasharray="1" filter="url(#glow)">'
               f'{animate("stroke-dashoffset", "1;0", 2.2, "fill=\"freeze\"")}</path>')
    px, py = pts[-1]
    out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="{WHITE}"><animate attributeName="r" values="4;7;4" dur="2s" repeatCount="indefinite"/></circle>')
    out.append(label(gx, y + h - 16, "30 days ago", 11, MUTED, ls=.5) + label(gx + gw, y + h - 16, f"today · peak {mx}/day", 11, MUTED, "end", ls=.5))
    return "".join(out)


def dashboard(d, sample=False):
    w, h = 1200, 590
    ok = d is not None
    g = lambda k: d[k] if ok else None
    tiles = [("TOTAL CONTRIBUTIONS", fmt(g("contributions")), "all time", CYAN),
             ("TOTAL COMMITS", fmt(g("commits")), "all time", GREEN),
             ("PULL REQUESTS", fmt(g("pull_requests")), "opened", PURPLE),
             ("REPOSITORY STARS", fmt(g("stars")), "across public repos you own", "#FFC400"),
             ("FOLLOWERS", fmt(g("followers")), "people following", "#FF5FA2"),
             ("STREAK", "—" if not ok else f'{d["streak_current"]}d', "—" if not ok else f'longest: {d["streak_longest"]} days', RED)]
    tl = "".join(tile(310 + (i % 3) * 284, 76 + (i // 3) * 120, 270, 106, *t, i) for i, t in enumerate(tiles))
    stamp = "SCAN PENDING" if not ok else f'SCANNED {d["scanned"]}'
    body = (stage(w, h) + particles(w, h, 30, CYAN, 61)
            + f'<polygon points="236,360 300,62 300,566" fill="url(#beam)" opacity=".16">{animate("opacity", ".08;.24;.08", 3)}</polygon>'
            + lab_floor(w, 556) + baymax(150, 554, 1.55, point=(1, -.12))
            + label(310, 44, "BAYMAX HEALTHCARE SCANNER  //  GITHUB VITALS", 13, CYAN, ls=3)
            + label(1150, 44, stamp, 11, MUTED, "end", ls=2)
            + tl
            + lang_panel(310, 316, 414, 236, g("languages") if ok else None)
            + activity_panel(738, 316, 412, 236, g("last30") if ok else None)
            + f'<rect x="300" y="60" width="3" height="506" fill="{CYAN}" opacity=".6" filter="url(#glow)">{animate("x", "300;1160;300", 10, spline(2))}</rect>'
            + (label(600, 578, "LAYOUT TEST — SAMPLE DATA, NOT REAL", 12, RED, "middle", ls=3) if sample else "")
            + corner_brackets(w, h))
    desc = ("Baymax scans GitHub vitals. " + (f'Total contributions {fmt(d["contributions"])}, commits {fmt(d["commits"])}, pull requests {fmt(d["pull_requests"])}, '
            f'stars {fmt(d["stars"])}, followers {fmt(d["followers"])}, current streak {d["streak_current"]} days, longest streak {d["streak_longest"]} days. '
            + "Top languages: " + ", ".join(f'{l["name"]} {l["pct"]}%' for l in d["languages"]) + "." if ok else "Scan pending: run the Update Baymax stats workflow to fill in real numbers."))
    return svg(w, h, body, "Baymax GitHub statistics dashboard", desc)


# ------------------------------------------------------------------ mission cards

def mission_card(p, idx, info):
    w, h = 580, 268
    c = p["accent"]
    out = [stage(w, h, c, grid=True), particles(w, h, 8, c, 70 + idx, 1, 2.2),
           f'<rect x="0" y="40" width="{w}" height="5" fill="url(#beam)" opacity=".35">{animate("y", "40;250;40", 5 + idx % 3, spline(2))}</rect>',
           label(24, 36, f"MISSION {idx+1:02d}", 12, c, ls=3)]
    if p.get("demo"):
        out.append(f'<circle cx="{w-146}" cy="31" r="4" fill="{GREEN}">{animate("opacity", "1;.2;1", 1.6)}</circle>' + label(w - 136, 36, "LIVE DEMO", 11, GREEN, ls=2))
    out.append(ring(w - 34, 32, 14, c, "3 6", 8))
    out.append(f'<text x="24" y="80" font-family="{FONT}" font-size="28" font-weight="800" fill="{WHITE}">{esc(p["name"])}</text>')
    lines = textwrap.wrap(p["description"], 62)
    assert len(lines) <= 3, f"{p['id']}: description too long ({len(lines)} lines)"
    for i, ln in enumerate(lines):
        out.append(f'<text x="24" y="{108+i*20}" font-family="{FONT}" font-size="13.5" fill="#b6c6d0">{esc(ln)}</text>')
    cx, cy = 24, 178
    for s in p["stack"]:
        wd = len(s) * 6.5 + 18
        if cx + wd > w - 24:
            cx, cy = 24, cy + 32
        out.append(f'<rect x="{cx}" y="{cy}" width="{wd}" height="24" rx="12" fill="{c}" fill-opacity=".1" stroke="{c}" stroke-opacity=".6"/>'
                   f'<text x="{cx+wd/2}" y="{cy+16}" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="600" fill="{TEXT}">{esc(s)}</text>')
        cx += wd + 8
    foot = []
    if info and info.get("stars") is not None:
        foot.append(f"★ {info['stars']}")
    if foot:
        out.append(label(24, h - 20, "   ".join(foot), 13, "#FFC400", ls=1))
    out.append(label(w - 24, h - 20, "REPOSITORY LINKED" if p.get("repo") else "SHOWCASE ENTRY", 11, MUTED, "end", ls=2))
    out.append(corner_brackets(w, h, c, 10, 16))
    return svg(w, h, "".join(out), f'{p["name"]} mission card',
               f'{p["name"]}: {p["description"]} Stack: {", ".join(p["stack"])}.' + (f' {info["stars"]} GitHub stars.' if info and info.get("stars") is not None else ""))


# ------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default=os.environ.get("GH_USER") or os.environ.get("GITHUB_REPOSITORY_OWNER") or "yashpatil322")
    ap.add_argument("--out", default=os.path.join(ROOT, "assets", "generated"))
    ap.add_argument("--offline", action="store_true", help="render 'scan pending' placeholders without any network access")
    ap.add_argument("--layout-test", action="store_true", help="render fake numbers to preview layout (never commit this output)")
    a = ap.parse_args()
    projects = json.load(open(os.path.join(ROOT, "data", "projects.json"), encoding="utf8"))
    os.makedirs(a.out, exist_ok=True)

    sample = False
    if a.layout_test:
        data, sample = sample_data(projects), True
    elif a.offline:
        data = None
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            raise SystemExit("GITHUB_TOKEN is not set (use --offline for placeholders)")
        data = fetch(token, a.user, projects)

    def put(name, content):
        with open(os.path.join(a.out, name), "w", encoding="utf8") as f:
            f.write(content)
        print("wrote", name)

    put("baymax-dashboard.svg", dashboard(data, sample))
    for i, p in enumerate(projects):
        put(f'mission-{p["id"]}.svg', mission_card(p, i, (data or {}).get("projects", {}).get(p["id"])))
    if data and not sample:
        put("stats.json", json.dumps({k: v for k, v in data.items() if k != "projects"}, indent=2) + "\n")


if __name__ == "__main__":
    main()
