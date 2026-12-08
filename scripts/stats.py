#!/usr/bin/env python3
"""Generates assets/stats-{dark,light}.svg and assets/langs-{dark,light}.svg from the GitHub API.

Runs in GitHub Actions (see .github/workflows/profile.yml), so the profile never depends on a
third-party stats service that can rate-limit or go down.
"""
import json, os, sys, urllib.request
from html import escape

USER = os.environ.get("GH_USER", "ozkurtomer")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = os.path.join(os.path.dirname(__file__), "..", "assets")


def api(path, data=None):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        data=json.dumps(data).encode() if data else None,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-stats",
                 **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def collect():
    repos, page = [], 1
    while True:
        batch = api(f"/users/{USER}/repos?per_page=100&page={page}&type=owner")
        repos += batch
        if len(batch) < 100:
            break
        page += 1
    own = [r for r in repos if not r["fork"] and not r["private"] and r["name"] != USER]
    stars = sum(r["stargazers_count"] for r in own)
    forks = sum(r["forks_count"] for r in own)
    langs = {}
    for r in own:
        for k, v in api(f"/repos/{USER}/{r['name']}/languages").items():
            langs[k] = langs.get(k, 0) + v
    for skip in ("HTML", "CSS", "SCSS", "Shell", "PowerShell", "Dockerfile", "Batchfile", "Procfile", "Makefile"):
        langs.pop(skip, None)
    user = api(f"/users/{USER}")
    contrib = None
    if TOKEN:
        try:
            q = {"query": "query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions}}}}",
                 "variables": {"l": USER}}
            contrib = api("/graphql", q)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
        except Exception as e:  # keep going without it
            print("contributions unavailable:", e, file=sys.stderr)
    return {"stars": stars, "forks": forks, "repos": len(own), "followers": user["followers"],
            "contrib": contrib, "langs": sorted(langs.items(), key=lambda x: -x[1])[:6]}


THEMES = {
    "dark": {"bg": "#0d1117", "border": "#30363d", "title": "#58a6ff", "text": "#c9d1d9", "muted": "#8b949e", "track": "#21262d"},
    "light": {"bg": "#ffffff", "border": "#d0d7de", "title": "#0969da", "text": "#1f2328", "muted": "#656d76", "track": "#eaeef2"},
}
LANG_COLORS = {"C#": "#178600", "TypeScript": "#3178c6", "Python": "#3572A5", "Go": "#00ADD8", "Swift": "#F05138",
               "JavaScript": "#f1e05a", "Java": "#b07219", "Kotlin": "#A97BFF", "Ruby": "#701516"}


def stats_svg(d, t):
    rows = [("⭐", "Total stars", d["stars"]), ("📦", "Public projects", d["repos"]),
            ("👥", "Followers", d["followers"])]
    if d["forks"]:
        rows.insert(2, ("🍴", "Forks", d["forks"]))
    if d["contrib"] is not None:
        rows.append(("🔥", "Contributions (last year)", d["contrib"]))
    h = 70 + 30 * len(rows)
    body = "".join(
        f'<g class="row" style="animation-delay:{0.15 * i:.2f}s" transform="translate(25,{68 + 30 * i})">'
        f'<text class="label">{ic}  {escape(lb)}</text><text class="value" x="370" text-anchor="end">{v:,}</text></g>'
        for i, (ic, lb, v) in enumerate(rows))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="{h}" viewBox="0 0 400 {h}" role="img" aria-label="GitHub stats">
<style>
.title{{font:600 18px 'Segoe UI',Ubuntu,sans-serif;fill:{t["title"]}}}
.label{{font:400 14px 'Segoe UI',Ubuntu,sans-serif;fill:{t["text"]}}}
.value{{font:700 14px 'Segoe UI',Ubuntu,sans-serif;fill:{t["text"]}}}
.row{{opacity:0;animation:fade .6s ease-in-out forwards}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
</style>
<rect x=".5" y=".5" rx="10" width="399" height="{h - 1}" fill="{t["bg"]}" stroke="{t["border"]}"/>
<text x="25" y="38" class="title">Ömer's open source in numbers</text>
{body}
</svg>'''


def langs_svg(d, t):
    total = sum(v for _, v in d["langs"]) or 1
    h = 70 + 30 * len(d["langs"])
    out, x = [], 0.0
    bar = []
    for name, v in d["langs"]:
        w = 350 * v / total
        bar.append(f'<rect x="{25 + x:.1f}" y="55" width="{w:.1f}" height="8" fill="{LANG_COLORS.get(name, "#8b949e")}"/>')
        x += w
    for i, (name, v) in enumerate(d["langs"]):
        out.append(
            f'<g class="row" style="animation-delay:{0.15 * i:.2f}s" transform="translate(25,{92 + 28 * i})">'
            f'<circle cx="5" cy="-5" r="5" fill="{LANG_COLORS.get(name, "#8b949e")}"/>'
            f'<text class="label" x="18">{escape(name)}</text><text class="value" x="350" text-anchor="end">{100 * v / total:.1f}%</text></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="400" height="{h}" viewBox="0 0 400 {h}" role="img" aria-label="Most used languages">
<style>
.title{{font:600 18px 'Segoe UI',Ubuntu,sans-serif;fill:{t["title"]}}}
.label{{font:400 14px 'Segoe UI',Ubuntu,sans-serif;fill:{t["text"]}}}
.value{{font:400 13px 'Segoe UI',Ubuntu,sans-serif;fill:{t["muted"]}}}
.row{{opacity:0;animation:fade .6s ease-in-out forwards}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
</style>
<rect x=".5" y=".5" rx="10" width="399" height="{h - 1}" fill="{t["bg"]}" stroke="{t["border"]}"/>
<text x="25" y="38" class="title">Most used languages</text>
<clipPath id="c"><rect x="25" y="55" width="350" height="8" rx="4"/></clipPath>
<g clip-path="url(#c)"><rect x="25" y="55" width="350" height="8" fill="{t["track"]}"/>{"".join(bar)}</g>
{"".join(out)}
</svg>'''


if __name__ == "__main__":
    data = collect()
    print(json.dumps(data, indent=2))
    os.makedirs(OUT, exist_ok=True)
    for name, t in THEMES.items():
        open(os.path.join(OUT, f"stats-{name}.svg"), "w").write(stats_svg(data, t))
        open(os.path.join(OUT, f"langs-{name}.svg"), "w").write(langs_svg(data, t))
