"""Generates animated contribution-heatmap SVGs from real GitHub data.

Usage:
    python scripts/generate_heatmap.py                 # uses GITHUB_TOKEN if set, else public page
    python scripts/generate_heatmap.py --user NAME
    python scripts/generate_heatmap.py --empty         # blank grid, no data

Writes assets/heatmap-dark.svg and assets/heatmap-light.svg.
Standard library only.
"""
import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from theme import THEMES, FONT_SANS, FONT_MONO, wrap  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


# ------------------------------------------------------------------ data
def fetch_graphql(user, token):
    query = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
      totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "heatmap-gen"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = {}
    for w in cal["weeks"]:
        for d in w["contributionDays"]:
            days[d["date"]] = (d["contributionCount"], LEVELS[d["contributionLevel"]])
    return days


def fetch_public_page(user):
    req = urllib.request.Request(
        f"https://github.com/users/{user}/contributions",
        headers={"User-Agent": "Mozilla/5.0 (heatmap-gen)"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        page = r.read().decode("utf-8", "replace")
    counts = {}
    for m in re.finditer(r'<tool-tip[^>]*?\bfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
        txt = html.unescape(m.group(2))
        n = re.match(r"(\d[\d,]*)\s+contribution", txt)
        counts[m.group(1)] = int(n.group(1).replace(",", "")) if n else 0
    days = {}
    for m in re.finditer(r"<td\b([^>]*)>", page):
        attrs = m.group(1)
        date = re.search(r'data-date="([\d-]+)"', attrs)
        level = re.search(r'data-level="(\d)"', attrs)
        ident = re.search(r'\bid="([^"]+)"', attrs)
        if date and level:
            days[date.group(1)] = (counts.get(ident.group(1), 0) if ident else 0, int(level.group(1)))
    if not days:
        raise RuntimeError("no contribution cells found on the public page")
    return days


def empty_days():
    end = dt.date.today()
    start = end - dt.timedelta(days=364)
    return {(start + dt.timedelta(days=i)).isoformat(): (0, 0) for i in range(365)}


# ------------------------------------------------------------------ render
def render(days, mode, has_data):
    t = THEMES[mode]
    cell, pitch, left, top = 14, 17, 44, 40
    dates = sorted(dt.date.fromisoformat(d) for d in days)
    first = dates[0]
    first_sun = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    cols = ((dates[-1] - first_sun).days // 7) + 1
    W = left + cols * pitch + 14
    grid_h = 7 * pitch
    H = top + grid_h + 62

    cells, months, last_month_col = "", "", -10
    total = 0
    for d in dates:
        count, level = days[d.isoformat()]
        total += count
        col = (d - first_sun).days // 7
        row = (d.weekday() + 1) % 7
        x, y = left + col * pitch, top + row * pitch
        cls = "c hot" if level >= 3 else "c"
        style = f"animation-delay:{col * 0.02:.2f}s"
        if level >= 3:
            style = f"animation-delay:{col * 0.02:.2f}s,{2.2 + col * 0.09:.2f}s"
        label = f"{count} contribution{'s' if count != 1 else ''} on {d.isoformat()}"
        cells += f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{t["ramp"][level]}" class="{cls}" style="{style}"><title>{label}</title></rect>'
        if d.day <= 7 and row == 0 and col - last_month_col >= 3:
            months += f'<text x="{x}" y="{top - 14}" font-family=\'{FONT_SANS}\' font-size="14" fill="{t["muted"]}">{d.strftime("%b")}</text>'
            last_month_col = col

    day_labels = "".join(
        f'<text x="{left - 10}" y="{top + r * pitch + 12}" text-anchor="end" font-family=\'{FONT_SANS}\' font-size="13" fill="{t["muted"]}">{n}</text>'
        for r, n in ((1, "Mon"), (3, "Wed"), (5, "Fri"))
    )

    ly = top + grid_h + 38
    legend = f'<text x="{W - 214}" y="{ly}" font-family=\'{FONT_SANS}\' font-size="14" fill="{t["muted"]}">Less</text>'
    for i in range(5):
        legend += f'<rect x="{W - 176 + i * 20}" y="{ly - 12}" width="14" height="14" rx="3" fill="{t["ramp"][i]}"/>'
    legend += f'<text x="{W - 70}" y="{ly}" font-family=\'{FONT_SANS}\' font-size="14" fill="{t["muted"]}">More</text>'

    summary = (f"{total:,} contributions in the last year" if has_data
               else "Activity appears after the first workflow run")
    stat = f'<text x="{left}" y="{ly}" font-family=\'{FONT_SANS}\' font-size="18" fill="{t["text"]}">{summary}</text>'

    css = f"""
    .c{{transform-box:fill-box;transform-origin:center;animation:pop .55s cubic-bezier(.2,.8,.2,1.2) backwards}}
    @keyframes pop{{from{{opacity:0;transform:scale(.2)}}to{{opacity:1;transform:scale(1)}}}}
    .hot{{animation:pop .55s cubic-bezier(.2,.8,.2,1.2) backwards,glow 3.6s ease-in-out infinite}}
    @keyframes glow{{0%,100%{{opacity:1;transform:scale(1)}}50%{{opacity:.72;transform:scale(.86)}}}}
    .sweep{{animation:sweep 7s ease-in-out 1.8s infinite backwards}}
    @keyframes sweep{{0%{{transform:translateX(-170px)}}100%{{transform:translateX({W + 40}px)}}}}
    """
    body = f"""
    <defs>
      <linearGradient id="g" x1="0" x2="1" y1="0" y2="0">
        <stop offset="0" stop-color="{t["e2"]}" stop-opacity="0"/>
        <stop offset=".5" stop-color="{t["e2"]}" stop-opacity=".38"/>
        <stop offset="1" stop-color="{t["e2"]}" stop-opacity="0"/>
      </linearGradient>
      <clipPath id="clip"><rect x="{left - 2}" y="{top - 2}" width="{cols * pitch + 2}" height="{grid_h + 2}" rx="4"/></clipPath>
    </defs>
    {months}{day_labels}{cells}
    <g clip-path="url(#clip)"><rect x="0" y="{top - 2}" width="150" height="{grid_h + 2}" fill="url(#g)" class="sweep" style="transform:translateX(-170px)"/></g>
    {stat}{legend}
    """
    desc = ("Animated contribution heatmap for the last year, drawn from public GitHub activity."
            if has_data else "Animated empty contribution heatmap, waiting for the first workflow run.")
    return wrap(W, H, body, css, "GitHub contribution heatmap", desc)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default=os.environ.get("GH_USER", "MdHussain121"))
    ap.add_argument("--empty", action="store_true")
    args = ap.parse_args()

    has_data = True
    if args.empty:
        days, has_data = empty_days(), False
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        try:
            days = fetch_graphql(args.user, token) if token else fetch_public_page(args.user)
        except Exception as exc:  # fall back to the public page before giving up
            print(f"primary fetch failed ({exc}); trying public page", file=sys.stderr)
            days = fetch_public_page(args.user)

    os.makedirs(OUT, exist_ok=True)
    for mode in THEMES:
        with open(os.path.join(OUT, f"heatmap-{mode}.svg"), "w", encoding="utf-8", newline="\n") as f:
            f.write(render(days, mode, has_data))
    print(f"heatmap written ({len(days)} days, data={has_data})")


if __name__ == "__main__":
    main()
