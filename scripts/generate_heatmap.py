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
from theme import THEMES, FONT_SANS, wrap  # noqa: E402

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


def year_window_start(end):
    """Start of the last-year window ending at `end` (inclusive).

    365 days normally; 366 when a leap day (Feb 29) falls inside the window,
    so the window always spans the same calendar date last year.
    """
    start = end - dt.timedelta(days=364)
    year = start.year
    while year <= end.year:
        try:
            leap = dt.date(year, 2, 29)
        except ValueError:
            leap = None
        if leap is not None and start < leap <= end:
            start -= dt.timedelta(days=1)
            break
        year += 1
    return start


def empty_days():
    end = dt.date.today()
    start = year_window_start(end)
    return {(start + dt.timedelta(days=i)).isoformat(): (0, 0)
            for i in range((end - start).days + 1)}


# ------------------------------------------------------------------ render
def render(days, mode, has_data):
    t = THEMES[mode]
    cell, pitch, left, top = 14, 17, 44, 40
    dates = sorted(dt.date.fromisoformat(d) for d in days)
    # last-year window only: 365 days, or 366 when a leap day falls inside it
    # (GitHub's calendar returns 367 incl. padding weeks either side)
    win_start = year_window_start(dates[-1])
    dates = [d for d in dates if d >= win_start]
    first = dates[0]
    first_sun = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    cols = ((dates[-1] - first_sun).days // 7) + 1
    W = left + cols * pitch + 14
    grid_h = 7 * pitch

    # longest streak of consecutive contributing days
    best_streak, cur = [], []
    for d in dates:
        if days[d.isoformat()][0] > 0 and (not cur or (d - cur[-1]).days == 1):
            cur.append(d)
        elif days[d.isoformat()][0] > 0:
            cur = [d]
        else:
            cur = []
        if len(cur) > len(best_streak):
            best_streak = list(cur)
    has_streak = has_data and len(best_streak) >= 14

    H = top + grid_h + (78 if has_streak else 62)

    cells, months, last_month_col = "", "", -10
    total = 0
    coords = {}
    for d in dates:
        count, level = days[d.isoformat()]
        total += count
        col = (d - first_sun).days // 7
        row = (d.weekday() + 1) % 7
        x, y = left + col * pitch, top + row * pitch
        coords[d] = (x + cell / 2, y + cell / 2)
        # looping replay: the ray rebuilds each column at its proper colour as
        # it passes (delay = column), holds, then smoothly resets to blank
        cls = f"c r{level}"
        style = f"animation-delay:{col * 0.07:.2f}s"
        label = f"{count} contribution{'s' if count != 1 else ''} on {d.isoformat()}"
        cells += f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{t["ramp"][level]}" class="{cls}" style="{style}"><title>{label}</title></rect>'
        if d.day <= 7 and row == 0 and col - last_month_col >= 3:
            months += f'<text x="{x}" y="{top - 14}" font-family=\'{FONT_SANS}\' font-size="14" fill="{t["muted"]}">{d.strftime("%b")}</text>'
            last_month_col = col

    streak_path = ""
    if has_streak:
        # a solid bar under the grid spanning the streak's weeks, drawn in sync
        # with the replay (a centre-to-centre path through 200 consecutive days
        # zigzags into an unreadable scribble), labelled underneath
        bx1 = coords[best_streak[0]][0] - cell / 2
        bx2 = coords[best_streak[-1]][0] + cell / 2
        by = top + grid_h + 7
        s0, s1 = best_streak[0], best_streak[-1]
        streak_path = (
            f'<rect x="{bx1:g}" y="{by:g}" width="{bx2 - bx1:g}" height="5" rx="2.5" '
            f'fill="{t["e2"]}" class="streakbar"/>'
            f'<text x="{(bx1 + bx2) / 2:g}" y="{by + 18}" text-anchor="middle" '
            f'font-family=\'{FONT_SANS}\' font-size="12" fill="{t["muted"]}" class="streaklabel">'
            f'{len(best_streak)}-day streak · {s0.strftime("%b")} {s0.day} → {s1.strftime("%b")} {s1.day}</text>'
        )


    day_labels = "".join(
        f'<text x="{left - 10}" y="{top + r * pitch + 12}" text-anchor="end" font-family=\'{FONT_SANS}\' font-size="13" fill="{t["muted"]}">{n}</text>'
        for r, n in ((1, "Mon"), (3, "Wed"), (5, "Fri"))
    )

    ly = top + grid_h + (54 if has_streak else 38)
    legend = f'<text x="{W - 214}" y="{ly}" font-family=\'{FONT_SANS}\' font-size="14" fill="{t["muted"]}">Less</text>'
    for i in range(5):
        legend += f'<rect x="{W - 176 + i * 20}" y="{ly - 12}" width="14" height="14" rx="3" fill="{t["ramp"][i]}"/>'
    legend += f'<text x="{W - 70}" y="{ly}" font-family=\'{FONT_SANS}\' font-size="14" fill="{t["muted"]}">More</text>'

    summary = (f"{total:,} contributions in the last year" if has_data
               else "Activity appears after the first workflow run")
    stat = f'<text x="{left}" y="{ly}" font-family=\'{FONT_SANS}\' font-size="18" fill="{t["text"]}">{summary}</text>'

    # 13s replay cycle per cell (phase-shifted by column delay):
    #   0-5%    ray rebuilds the cell to its proper level colour (peak overshoot by level)
    #   5-46%   proper colour holds
    #   46-58%  smooth reset back to blank, as the next wave follows
    #   58-100% blank hold until the ray returns
    dim = t["ramp"][0]
    peaks = {0: 1.0, 1: 1.04, 2: 1.10, 3: 1.18, 4: 1.28}
    css_lines = [".c{transform-box:fill-box;transform-origin:center}"]
    for lvl, peak in peaks.items():
        proper = t["ramp"][lvl]
        if lvl == 0:
            kf = (f"@keyframes replay0{{0%{{fill:{dim};opacity:.45;transform:scale(.7)}}"
                  f"5%{{fill:{dim};opacity:1;transform:scale(1)}}"
                  f"46%{{fill:{dim};opacity:1;transform:scale(1)}}"
                  f"58%{{fill:{dim};opacity:.45;transform:scale(.85)}}"
                  f"100%{{fill:{dim};opacity:.45;transform:scale(.85)}}}}")
        else:
            kf = (f"@keyframes replay{lvl}{{0%{{fill:{dim};opacity:.55;transform:scale(.6)}}"
                  f"3%{{fill:{proper};opacity:1;transform:scale({peak})}}"
                  f"5%{{fill:{proper};opacity:1;transform:scale(1)}}"
                  f"46%{{fill:{proper};opacity:1;transform:scale(1)}}"
                  f"58%{{fill:{dim};opacity:.5;transform:scale(.9)}}"
                  f"100%{{fill:{dim};opacity:.5;transform:scale(.9)}}}}")
        css_lines.append(f".r{lvl}{{animation:replay{lvl} 13s cubic-bezier(.2,.7,.2,1) infinite backwards}}")
        css_lines.append(kf)
    ray_dist = cols * pitch + 24
    css = "\n".join(css_lines) + f"""
    .ray{{opacity:0;animation:raymove 13s linear infinite}}
    @keyframes raymove{{0%{{transform:translateX(0);opacity:0}}2%{{opacity:1}}28%{{transform:translateX({ray_dist}px);opacity:1}}33%{{opacity:0;transform:translateX({ray_dist}px)}}100%{{opacity:0;transform:translateX(0)}}}}
    .streakbar{{transform-box:fill-box;transform-origin:left center;animation:streakbar 13s linear infinite}}
    @keyframes streakbar{{0%{{transform:scaleX(0);opacity:0}}12%{{opacity:.85}}16%{{transform:scaleX(0)}}45%{{transform:scaleX(1)}}56%{{opacity:.85}}68%{{opacity:0}}100%{{opacity:0;transform:scaleX(1)}}}}
    .streaklabel{{animation:streaklabel 13s linear infinite}}
    @keyframes streaklabel{{0%{{opacity:0}}12%{{opacity:1}}56%{{opacity:1}}68%{{opacity:0}}100%{{opacity:0}}}}
    @media (prefers-reduced-motion: reduce){{.ray{{opacity:0}}}}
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
    {months}{day_labels}{cells}{streak_path}
    <g clip-path="url(#clip)"><rect x="{left - 44}" y="{top - 2}" width="64" height="{grid_h + 2}" fill="url(#g)" class="ray"/></g>
    {stat}{legend}
    """
    desc = ("Animated contribution heatmap for the last year: a ray of light rebuilds the "
            "commit history week by week at its proper colours, holds, then smoothly resets "
            "and replays. Drawn from public GitHub activity."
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
