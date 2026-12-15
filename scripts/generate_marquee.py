"""Generates the installed impact marquee (counterflow hybrid, dark + light).

GitHub profile READMEs are static <img> SVGs, so the marquee is a seamless
CSS translateX loop on duplicated tracks (GitHub-SVG safe, no JS). With
prefers-reduced-motion the tracks rest at their first frames (see the
reduced-motion rule in counterflow()) and the full list is always in <desc>.

Design: square card tape on top (one card per project, project name as the
heading) over a counter-scrolling live-stats ticker, in Stats-tile colours.

Numbers: the top-row project figures are from each repo's README at snapshot
time (CooLM 41.5M params / 22 min on an RTX 4060 laptop; wordle-ai 3.4212
avg steps; ZeroPawn 124 CLI commands; alpaca MCP; gm terminal chess;
OpenBabelFish NLLB-200). With --live, the bottom-row reach numbers (current
streak, active %, this month, stars, forks, repo count, best month, and the
last-push spotlight) are fetched from GitHub; any failure falls back to the
SNAPSHOT below so CI never breaks.

Usage:
    python scripts/generate_marquee.py --variant d-counterflow --target assets --live
    python scripts/generate_marquee.py            # snapshot -> marquee-preview/
"""
import argparse
import datetime as dt
import json
import os
import sys
import urllib.request
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(__file__))
from theme import FONT_MONO, FONT_SANS, THEMES, wrap  # noqa: E402

W = 960

# Verified 2026-12-15 snapshot; --live replaces the reach fields from GitHub.
SNAPSHOT = dict(
    active_pct=58, best_count=208, best_short="NOV 26", stars=32, forks=6,
    repos=19, current_streak=200, this_count=177, this_label="DEC 26",
    last_repo="GM", last_date="DEC 15",
)


def top_items(d):
    """Card-tape row (value, label, project name) — one card per project."""
    return [
        ("41.5M", "RTX 4060 LAPTOP · 22 MIN", "CooLM"),
        ("3.4212", "WORDLE · OPTIMAL", "wordle-ai"),
        ("124", "CLI CMDS · MCTS+RESNET", "ZeroPawn"),
        ("MCP", "AGENT TOOL SERVERS", "alpaca"),
        ("./GM PLAY", "TERMINAL CHESS", "gm"),
        ("NLLB-200", "PRIVATE TRANSLATION", "OpenBabelFish"),
        (d["last_repo"], f"LAST PUSH · {d['last_date']}", "LIVE PUSH"),
    ]


def bottom_items(d):
    return [
        (f"{d['current_streak']}-DAY", "CURRENT STREAK"),
        (f"{d['active_pct']}%", "ACTIVE DAYS"),
        (f"{d['this_count']}", f"THIS MONTH · {d['this_label']}"),
        (f"{d['stars']}", f"STARS · {d['forks']} FORKS"),
        (f"{d['repos']}", "PUBLIC REPOS"),
        (f"{d['best_count']}", f"BEST MONTH · {d['best_short']}"),
    ]


def _get_json(url, token):
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "MdHussain121-profile",
        **({"Authorization": f"Bearer {token}"} if token else {}),
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def live_data(user, token):
    """Reach numbers from GitHub (same fetches as generate_stats.py) + REST."""
    from generate_heatmap import fetch_graphql, fetch_public_page  # noqa: PLC0415
    from generate_stats import compute  # noqa: PLC0415

    try:
        days = fetch_graphql(user, token) if token else fetch_public_page(user)
    except Exception:  # fall back to the public page before giving up
        days = fetch_public_page(user)
    st = compute(days)
    # current streak: walk backwards from today/yesterday over active days
    by_date = {dt.date.fromisoformat(d): c for d, (c, _l) in days.items()}
    ordered = sorted(by_date.items())
    cur, i = 0, len(ordered) - 1
    if i >= 0 and ordered[i][1] == 0:
        i -= 1  # today is still blank; a streak through yesterday is alive
    if i >= 0 and (dt.date.today() - ordered[i][0]).days <= 1:
        expected = ordered[i][0]
        while i >= 0 and ordered[i][1] > 0 and ordered[i][0] == expected:
            cur += 1
            expected -= dt.timedelta(days=1)
            i -= 1
    this_label_raw, this_count = st["monthly"][-1] if st["monthly"] else ("—", 0)
    best_dt = dt.datetime.strptime(st["best_month"], "%b %Y")
    d = dict(
        active_pct=round(st["pct"] * 100),
        best_count=st["best_month_count"], best_short=best_dt.strftime("%b %y").upper(),
        stars=SNAPSHOT["stars"], forks=SNAPSHOT["forks"], repos=SNAPSHOT["repos"],
        current_streak=cur, this_count=this_count,
        this_label=(dt.datetime.strptime(this_label_raw, "%b %Y").strftime("%b %y").upper()
                    if this_label_raw != "—" else "—"),
        last_repo=SNAPSHOT["last_repo"], last_date=SNAPSHOT["last_date"],
    )
    try:  # stars/forks/repos; snapshot values remain if REST is unreachable
        repos = [r for r in _get_json(f"https://api.github.com/users/{user}/repos?per_page=100", token)
                 if not r.get("fork")]
        d["stars"] = sum(r.get("stargazers_count", 0) for r in repos)
        d["forks"] = sum(r.get("forks_count", 0) for r in repos)
        d["repos"] = _get_json(f"https://api.github.com/users/{user}", token).get(
            "public_repos", d["repos"])
        # last-push spotlight — exclude forks and this profile repo itself
        # (the daily workflow pushes here, so it would otherwise always win)
        fresh = [r for r in repos if r.get("pushed_at")
                 and r["name"].lower() != user.lower()]
        if fresh:
            top = max(fresh, key=lambda r: r["pushed_at"])
            pushed = dt.datetime.fromisoformat(
                top["pushed_at"].replace("Z", "+00:00")).date()
            d["last_repo"] = top["name"].upper()
            d["last_date"] = f"{pushed:%b} {pushed.day}".upper()
    except Exception as exc:
        print(f"REST fetch failed ({exc}); keeping snapshot stars/forks/repos", file=sys.stderr)
    return d


def mono_w(s, fs, ls=0.0):
    return len(s) * (fs * 0.6 + ls)


def sans_w(s, fs, bold=False):
    return len(s) * fs * (0.62 if bold else 0.56)


def fade_defs():
    return (
        '<linearGradient id="fade" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset="0.055" stop-color="#fff"/>'
        '<stop offset="0.945" stop-color="#fff"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/>'
        "</linearGradient>"
        f'<mask id="fm"><rect x="0" y="-4" width="{W}" height="420" fill="url(#fade)"/></mask>'
    )


def ticker_row(t, items, y, fs_v=17, fs_l=11, ls=1.2, alt=False):
    """One copy of a value+label ticker at baseline y; returns (svg, width)."""
    out, x = "", 0.0
    for i, (value, label) in enumerate(items):
        vw = sans_w(value, fs_v, bold=True)
        lw = mono_w(label, fs_l, ls)
        # separator: vector chevron (drawn path, no font/glyph dependency)
        scol = t["e1"] if i % 2 else t["e2"]
        out += (f'<path d="M{x:g} {y - 12} L{x + 9:g} {y - 6} L{x:g} {y}" fill="none" '
                f'stroke="{scol}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>')
        vfill = t["e1"] if alt and i % 2 else t["e2"]
        out += (f'<text x="{x + 22:g}" y="{y}" font-family=\'{FONT_SANS}\' font-size="{fs_v}" '
                f'font-weight="700" fill="{vfill}">{escape(value)}</text>')
        out += (f'<text x="{x + 22 + vw + 10:g}" y="{y}" font-family=\'{FONT_MONO}\' font-size="{fs_l}" '
                f'letter-spacing="{ls}" fill="{t["muted"]}">{escape(label)}</text>')
        x += 22 + vw + 10 + lw + 36
    return out, x


def marquee_css(cls, track_w, speed, reverse=False):
    dur = track_w / speed
    start, end = (f"translateX(-{track_w:g}px)", "translateX(0)") if reverse else ("translateX(0)", f"translateX(-{track_w:g}px)")
    return (f".{cls}{{animation:{cls}mv {dur:.1f}s linear infinite}}\n"
            f"@keyframes {cls}mv{{from{{transform:{start}}}to{{transform:{end}}}}}\n")


def desc_of(items):
    return " · ".join(f"{v} {lab.lower()}" for v, lab in items)


def cards_row(t, items, y0=14, cw=192, ch=192, gap=14):
    """One copy of the square card tape: project name heading on top, then
    the big metric and its label below it. Type sizes auto-fit the card so
    long project names / repo names never overflow."""
    pad, inner = 20, cw - 40
    out = ""
    for i, (value, label, project) in enumerate(items):
        x = i * (cw + gap)
        accent = t["e1"] if i % 2 == 0 else t["e2"]
        name_fs = max(11, min(22, int(inner / (len(project) * 0.62)) if project else 22))
        val_fs = max(12, min(38, int(inner / (len(value) * 0.62)) if value else 38))
        lab_ls = 0.8
        lab_fs = max(8.5, min(11.0, (inner / len(label) - lab_ls) / 0.6 if label else 11.0))
        out += (
            # flat Stats-tile surface: card fill + border stroke, rx16, no sheen
            f'<rect x="{x + 0.5}" y="{y0 + 0.5}" width="{cw - 1}" height="{ch - 1}" rx="16" fill="{t["card"]}" stroke="{t["border"]}"/>'
            f'<rect x="{x + pad}" y="{y0 + 22}" width="34" height="5" rx="2.5" fill="{accent}"/>'
            f'<text x="{x + pad}" y="{y0 + 56}" font-family=\'{FONT_SANS}\' font-size="{name_fs}" '
            f'font-weight="700" fill="{t["text"]}">{escape(project)}</text>'
            f'<rect x="{x + pad}" y="{y0 + 70}" width="{inner}" height="1" fill="{t["border"]}"/>'
            f'<text x="{x + pad}" y="{y0 + 124}" font-family=\'{FONT_SANS}\' font-size="{val_fs}" '
            f'font-weight="700" fill="{accent}">{escape(value)}</text>'
            f'<text x="{x + pad}" y="{y0 + 152}" font-family=\'{FONT_MONO}\' font-size="{lab_fs:.1f}" '
            f'letter-spacing="{lab_ls}" fill="{t["muted"]}">{escape(label)}</text>'
            f'<text x="{x + cw - pad}" y="{y0 + 176}" text-anchor="end" font-family=\'{FONT_MONO}\' '
            f'font-size="11" letter-spacing="2" fill="{t["muted"]}" opacity=".55">{i + 1:02d} / {len(items):02d}</text>'
        )
    return out, len(items) * (cw + gap)


# ------------------------------------------------------------------ variant d
def counterflow(mode, data):
    """Hybrid: scrolling card tape on top, counter-scrolling ticker below."""
    t = THEMES[mode]
    top_items_list, reach = top_items(data), bottom_items(data)
    H = 272
    top, tw1 = cards_row(t, top_items_list, y0=2)
    band_y, band_h = 218, 52
    bot, tw2 = ticker_row(t, reach, band_y + 32, alt=True)
    # no outer frame: tiles float on the page background exactly like the
    # Stats tiles; divider is a plain border-colour line like theirs
    defs = (f'<defs>{fade_defs()}</defs>'
            f'<clipPath id="mclip"><rect x="0" y="0" width="{W}" height="{H}"/></clipPath>')
    body = (
        defs
        + f'<rect x="24" y="206" width="{W - 48}" height="1.5" fill="{t["border"]}"/>'
        + f'<rect x="1" y="{band_y}" width="{W - 2}" height="{band_h}" rx="16" fill="{t["card"]}" stroke="{t["border"]}"/>'
        + f'<g clip-path="url(#mclip)"><g mask="url(#fm)">'
        + f'<g class="r1">{top}<g transform="translate({tw1:g},0)" aria-hidden="true">{top}</g></g>'
        + f'<g class="r2"><g transform="translate(14,0)">{bot}'
        + f'<g transform="translate({tw2:g},0)" aria-hidden="true">{bot}</g></g></g>'
        + "</g></g>"
    )
    # reduced motion: tracks rest at their natural 0 offset (first copies
    # fully in place) and the edge fade mask lifts so nothing reads dimmed
    reduced = "@media (prefers-reduced-motion: reduce){.r1,.r2{transform:none!important}[mask]{mask:none!important}}"
    css = marquee_css("r1", tw1, 56) + marquee_css("r2", tw2, 65, reverse=True) + reduced
    # reverse sweep: CSS `from` pre-offsets by -tw2; copies span 0..2*tw2, so
    # the visible window is covered at any offset when tw2>=960.
    return wrap(W, H, body, css,
                "Impact marquee: project cards tape over a live-stats ticker",
                f"Top square-card tape, project name heading each card: "
                f"{desc_of([(v, l) for v, l, _g in top_items_list])}. "
                f"Bottom live ticker: {desc_of(reach)}.")


VARIANTS = {"d-counterflow": counterflow}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", default="all", choices=["all", *VARIANTS])
    ap.add_argument("--target", default="preview", choices=["preview", "assets"])
    ap.add_argument("--live", action="store_true", help="fetch reach numbers from GitHub")
    ap.add_argument("--user", default=os.environ.get("GH_USER", "MdHussain121"))
    args = ap.parse_args()

    data = SNAPSHOT
    if args.live:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        try:
            data = live_data(args.user, token)
        except Exception as exc:  # never break CI over a fetch hiccup
            print(f"live fetch failed ({exc}); using snapshot", file=sys.stderr)
    print(f"marquee data: current={data['current_streak']}d active={data['active_pct']}% "
          f"stars={data['stars']} repos={data['repos']} this_month={data['this_count']} "
          f"last={data['last_repo']}@{data['last_date']}")

    root = os.path.join(os.path.dirname(__file__), "..")
    if args.target == "assets":
        if args.variant == "all":
            ap.error("--target assets needs a single --variant")
        out_dir = os.path.join(root, "assets")
        names = {args.variant: f"marquee"}
    else:
        out_dir = os.path.join(root, "marquee-preview")
        names = {k: k for k in VARIANTS}

    os.makedirs(out_dir, exist_ok=True)
    chosen = VARIANTS if args.variant == "all" else {args.variant: VARIANTS[args.variant]}
    for key, fn in chosen.items():
        for mode in THEMES:
            path = os.path.join(out_dir, f"{names[key]}-{mode}.svg")
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(fn(mode, data))
            print(f"{path}  ({os.path.getsize(path) // 1024} KB)")


if __name__ == "__main__":
    main()
