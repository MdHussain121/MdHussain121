"""Generates the animated stats strip SVG from real GitHub data.

Four tiles, four different motion mechanics (all CSS, GitHub-SVG safe):
  1. Contributions  - odometer reels roll to the total; weekday bars grow beneath
  2. Longest streak - the count sits inside a flickering flame (scale/rotate sway)
  3. Active days    - a progress donut arc draws to the year's active %
  4. Best month     - monthly bars grow from the baseline, best month highlighted

Usage:
    python scripts/generate_stats.py                 # GITHUB_TOKEN if set, else public page
    python scripts/generate_stats.py --user NAME
    python scripts/generate_stats.py --empty         # blank stats, no data

Writes assets/stats-dark.svg and assets/stats-light.svg.
Every animation settles on the true final state, so with
prefers-reduced-motion (animation: none) the numbers still read correctly.
"""
import argparse
import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from generate_heatmap import empty_days, fetch_graphql, fetch_public_page, year_window_start  # noqa: E402
from theme import FONT_MONO, FONT_SANS, THEMES, wrap  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
W, H = 960, 252
TILE_W, GAP = 222, 24
TILE_X = [i * (TILE_W + GAP) for i in range(4)]


# ------------------------------------------------------------------ data
def compute(days):
    items = sorted((dt.date.fromisoformat(d), c) for d, (c, _lvl) in days.items())
    if items:  # same last-year window as the heatmap (365d, 366d across a leap day)
        win_start = year_window_start(items[-1][0])
        items = [kv for kv in items if kv[0] >= win_start]
    total = sum(c for _, c in items)
    active = sum(1 for _, c in items if c > 0)
    weekday_totals = [0] * 7  # Mon..Sun
    for d, c in items:
        weekday_totals[d.weekday()] += c

    best_streak, cur = [], []
    for d, c in items:
        if c > 0 and (not cur or (d - cur[-1]).days == 1):
            cur.append(d)
        elif c > 0:
            cur = [d]
        else:
            cur = []
        if len(cur) > len(best_streak):
            best_streak = list(cur)

    monthly = {}  # "Nov 2026" -> contributions, chronological
    for d, c in items:
        key = d.strftime("%b %Y")
        monthly[key] = monthly.get(key, 0) + c
    best_month, best_month_count = max(monthly.items(), key=lambda kv: kv[1]) if monthly else ("—", 0)

    return dict(
        n_days=len(items), total=total, active=active,
        weekday_totals=weekday_totals,
        pct=(active / len(items)) if items else 0.0,
        streak=best_streak, monthly=list(monthly.items()),
        best_month=best_month, best_month_count=best_month_count,
    )


# ------------------------------------------------------------------ tiles
def tile_frame(t, tx, label):
    return (
        f'<rect x="{tx + 0.5}" y="1" width="{TILE_W - 1}" height="{H - 2}" rx="16" '
        f'fill="{t["card"]}" stroke="{t["border"]}"/>'
        f'<text x="{tx + 20}" y="40" font-family=\'{FONT_MONO}\' font-size="13" '
        f'letter-spacing="2" fill="{t["muted"]}">{label}</text>'
    )


def odometer_tile(t, tx, st):
    """Digit reels: each column is a vertical 0-9 strip clipped to one digit."""
    total = st["total"]
    s = str(total)
    step, colw, clip_y, base = 44, 30, 60, 103
    cursor = tx + 20
    digit_xs = []
    for i in range(len(s)):
        digit_xs.append(cursor)
        cursor += colw

    defs, reels, css = "", "", ""
    cycles_from_right = [2, 1, 1, 0, 0]
    for i, ch in enumerate(s):
        digit = int(ch)
        ri = len(s) - 1 - i
        cycles = cycles_from_right[ri] if ri < len(cycles_from_right) else 0
        steps = digit + 10 * cycles
        if steps < 10:
            steps += 10
        x = digit_xs[i]
        defs += f'<clipPath id="od{i}"><rect x="{x - 2}" y="{clip_y}" width="{colw + 2}" height="56"/></clipPath>'
        texts = "".join(
            f'<text x="{x}" y="{base + k * step}" font-family=\'{FONT_MONO}\' font-size="42" '
            f'font-weight="700" fill="{t["text"]}">{(digit - k) % 10}</text>'
            for k in range(steps + 1)
        )
        reels += f'<g clip-path="url(#od{i})"><g class="od{i}">{texts}</g></g>'
        css += (
            f".od{i}{{animation:roll{i} 1.6s cubic-bezier(.23,1,.32,1) backwards;"
            f"animation-delay:{0.15 + i * 0.07:.2f}s}}\n"
            f"@keyframes roll{i}{{from{{transform:translateY(-{steps * step}px)}}to{{transform:translateY(0)}}}}\n"
        )
    # fill the space under the odometer with a weekday profile (new dimension:
    # when in the week the work happens), busiest weekday highlighted
    wt = st["weekday_totals"]
    wmax = max(wt) if wt else 0
    baseline, maxh, bw, bgap = 192, 34, 15, 12
    x0 = tx + 22
    bars = ""
    for i, count in enumerate(wt):
        h = 3 if count == 0 else max(4, round(count / wmax * maxh)) if wmax else 3
        is_max = wmax > 0 and count == wmax
        x = x0 + i * (bw + bgap)
        bars += (
            f'<rect x="{x}" y="{baseline - h}" width="{bw}" height="{h}" rx="2" '
            f'fill="{t["e2"] if is_max else t["e1"]}" opacity="{1 if is_max else .85}" '
            f'class="wbar" style="animation-delay:{1.2 + i * 0.08:.2f}s"/>'
            f'<text x="{x + bw / 2:g}" y="206" text-anchor="middle" font-family=\'{FONT_MONO}\' '
            f'font-size="9" fill="{t["muted"]}">' + "MTWTFSS"[i] + "</text>"
        )
    rows = (
        f'<rect x="{tx + 20}" y="136" width="{TILE_W - 40}" height="1" fill="{t["border"]}"/>'
        f'<text x="{tx + 20}" y="154" font-family=\'{FONT_MONO}\' font-size="11" letter-spacing="1.5" fill="{t["muted"]}">BY WEEKDAY</text>'
        + bars
        + f'<rect x="{x0}" y="{baseline}" width="{7 * bw + 6 * bgap}" height="1" fill="{t["border"]}"/>'
    )
    css += (".wbar{transform-box:fill-box;transform-origin:bottom center;animation:wgrow .55s cubic-bezier(.2,.7,.2,1) backwards}\n"
            "@keyframes wgrow{from{transform:scaleY(0)}to{transform:scaleY(1)}}\n")
    body = tile_frame(t, tx, "CONTRIBUTIONS") + f"<defs>{defs}</defs>" + reels + rows
    return body, css


FLAME_PATH = ("M0 -46 C6 -30 14 -20 22 -10 C34 2 38 14 34 26 C30 40 16 50 0 50 "
              "C-16 50 -30 40 -34 26 C-38 14 -34 2 -28 -6 C-24 -12 -18 -16 -14 -24 "
              "C-12 -14 -8 -8 -4 -6 C-4 -16 -2 -32 0 -46 Z")
FLAME_CY, FLAME_SCALE, NUM_DY = 116, 1.18, 28


def _flame(t, cx, outer, inner, animated):
    cls = ' class="flame"' if animated else ""
    return (
        f'<g transform="translate({cx},{FLAME_CY}) scale({FLAME_SCALE})"><g{cls}>'
        f'<path d="{FLAME_PATH}" fill="{outer}"/>'
        f'<path d="{FLAME_PATH}" fill="{inner}" transform="translate(0 18) scale(.52)"/>'
        f'</g></g>'
    )


def streak_tile(t, tx, streak):
    """Count inside a flickering flame; 'days' below it; centred date line at
    the end. The flame design never changes — as the count grows, only the
    number's font size adapts (fewer digits = larger type) so it always fits
    the flame with the same margins, and the date line is centred with a
    font size tiered to its length so it never overflows the tile."""
    n = len(streak)
    cx = tx + TILE_W // 2
    head = tile_frame(t, tx, "LONGEST STREAK")
    digits = len(str(n))
    num_font = 34 if digits <= 2 else 29 if digits == 3 else 23 if digits == 4 else 18
    num_y = FLAME_CY + round(NUM_DY * FLAME_SCALE)
    num_css = (".numpop{transform-box:fill-box;transform-origin:center;animation:numpop .45s "
               "cubic-bezier(.2,.7,.2,1) .5s backwards}\n"
               "@keyframes numpop{from{opacity:0;transform:scale(.6)}to{opacity:1;transform:scale(1)}}\n")
    days = (f'<text x="{cx}" y="198" text-anchor="middle" font-family=\'{FONT_SANS}\' '
            f'font-size="16" fill="{t["muted"]}">days</text>')

    if n == 0:
        num = (f'<text x="{cx}" y="{num_y}" text-anchor="middle" font-family=\'{FONT_SANS}\' '
               f'font-size="{num_font}" font-weight="700" fill="{t["muted"]}" class="numpop">0</text>')
        end_line = (f'<text x="{cx}" y="224" text-anchor="middle" font-family=\'{FONT_SANS}\' '
                    f'font-size="13" fill="{t["muted"]}">no streak yet</text>')
        return head + _flame(t, cx, t["border"], t["border"], False) + num + days + end_line, num_css

    start, end = streak[0], streak[-1]
    end_text = f"{start.strftime('%b')} {start.day} → {end.strftime('%b')} {end.day} straight"
    end_font = 13 if len(end_text) <= 26 else 11 if len(end_text) <= 34 else 9
    num = (f'<text x="{cx}" y="{num_y}" text-anchor="middle" font-family=\'{FONT_SANS}\' '
           f'font-size="{num_font}" font-weight="700" fill="{t["card"]}" class="numpop">{n}</text>')
    end_line = (f'<text x="{cx}" y="224" text-anchor="middle" font-family=\'{FONT_SANS}\' '
                f'font-size="{end_font}" fill="{t["muted"]}">{end_text}</text>')
    # outer group positions/scales the flame, inner group flickers (a CSS
    # transform on the positioned group would override its translate/scale);
    # the number is a sibling drawn after the flame, so it stays steady
    flame = _flame(t, cx, t["e1"], t["e2"], True)
    css = num_css + """
    .flame{transform-box:fill-box;transform-origin:50% 88%;animation:flamein .5s cubic-bezier(.2,.7,.2,1) .35s backwards,flicker 1.8s ease-in-out 1s infinite}
    @keyframes flamein{from{opacity:0;transform:scale(.5)}to{opacity:1;transform:scale(1)}}
    @keyframes flicker{0%,100%{transform:scale(1,1) rotate(0deg)}30%{transform:scale(1.05,1.09) rotate(-1.6deg)}60%{transform:scale(.98,1.03) rotate(1.1deg)}}
    """
    return head + flame + num + days + end_line, css


def active_tile(t, tx, st):
    cx, cy, r = tx + TILE_W // 2, 140, 45
    frac = st["pct"]
    # at exactly 100% the round linecap would overlap itself at the seam,
    # rendering as a blob; clamp the drawn arc to 99.5% (label still shows 100%)
    drawn = frac if frac < 0.999 else 0.995
    final_offset = 1.0 - drawn
    head = tile_frame(t, tx, "ACTIVE DAYS")
    donut = (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["border"]}" stroke-width="12"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["e1"]}" stroke-width="12" '
        f'stroke-linecap="round" pathLength="1" stroke-dasharray="1" '
        f'stroke-dashoffset="{final_offset:.4f}" class="donut"/>'
        f'<text x="{cx}" y="{cy + 12}" text-anchor="middle" font-family=\'{FONT_SANS}\' '
        f'font-size="34" font-weight="700" fill="{t["text"]}">{round(frac * 100)}%</text>'
    )
    sub = (f'<text x="{cx}" y="222" text-anchor="middle" font-family=\'{FONT_SANS}\' font-size="14" '
           f'fill="{t["muted"]}">{st["active"]} of {st["n_days"]} days</text>')
    css = f"""
    .donut{{transform-box:fill-box;transform-origin:center;transform:rotate(-90deg);animation:donut 1.5s ease .5s backwards}}
    @keyframes donut{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:{final_offset:.4f}}}}}
    """
    return head + donut + sub, css


def best_month_tile(t, tx, st):
    head = tile_frame(t, tx, "BEST MONTH")
    big = (
        f'<text x="{tx + 20}" y="104" font-family=\'{FONT_SANS}\' font-size="46" font-weight="700" '
        f'fill="{t["text"]}">{st["best_month_count"]:,}</text>'
    )
    baseline, maxh = 196, 64
    x0, area_w, gap = tx + 20, TILE_W - 40, 4
    months = st["monthly"]
    n = max(1, len(months))
    bw = max(4, (area_w - (n - 1) * gap) // n)
    best = st["best_month_count"]
    bars = ""
    for i, (_label, count) in enumerate(months):
        h = 3 if count == 0 else max(4, round(count / best * maxh)) if best else 3
        fill = t["e2"] if count == best and best > 0 else t["e1"]
        op = "1" if count == best and best > 0 else ".78"
        x = x0 + i * (bw + gap)
        bars += (f'<rect x="{x}" y="{baseline - h}" width="{bw}" height="{h}" rx="2" fill="{fill}" '
                 f'opacity="{op}" class="bar" style="animation-delay:{i * 0.06:.2f}s"/>')
    axis = f'<rect x="{x0}" y="{baseline}" width="{area_w}" height="1" fill="{t["border"]}"/>'
    if best > 0:
        sub_text = f"in {st['best_month']}"
    else:
        sub_text = "no data yet"
    sub = (f'<text x="{tx + 20}" y="222" font-family=\'{FONT_SANS}\' font-size="14" '
           f'fill="{t["muted"]}">{sub_text}</text>')
    css = """
    .bar{transform-box:fill-box;transform-origin:bottom center;animation:bargrow .7s cubic-bezier(.2,.7,.2,1) backwards}
    @keyframes bargrow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
    """
    return head + big + bars + axis + sub, css


# ------------------------------------------------------------------ render
def render(st, mode):
    t = THEMES[mode]
    parts = [
        odometer_tile(t, TILE_X[0], st),
        streak_tile(t, TILE_X[1], st["streak"]),
        active_tile(t, TILE_X[2], st),
        best_month_tile(t, TILE_X[3], st),
    ]
    body = "".join(p[0] for p in parts)
    css = "\n".join(p[1] for p in parts)
    desc = (f"Stats for the last {st['n_days']} days: {st['total']:,} contributions, "
            f"{st['active']} active days, longest streak {len(st['streak'])} days, "
            f"best month {st['best_month']} with {st['best_month_count']:,} contributions.")
    return wrap(W, H, body, css, "GitHub stats", desc)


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
    _ = has_data  # empty stats still render the true (zero) final state

    os.makedirs(OUT, exist_ok=True)
    st = compute(days)
    for mode in THEMES:
        with open(os.path.join(OUT, f"stats-{mode}.svg"), "w", encoding="utf-8", newline="\n") as f:
            f.write(render(st, mode))
    print(f"stats written (total={st['total']:,}, active={st['active']}/{st['n_days']}, "
          f"streak={len(st['streak'])}d, best={st['best_month']} {st['best_month_count']})")


if __name__ == "__main__":
    main()
