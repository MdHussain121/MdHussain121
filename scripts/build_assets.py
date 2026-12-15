"""Builds the static-layout animated SVGs (hero, project cards, stack, footer).

Run:  python scripts/build_assets.py
Output: assets/<name>-dark.svg and assets/<name>-light.svg
"""
import datetime as dt
import math
import os
from theme import THEMES, FONT_SANS, FONT_MONO, FONT_JP, wrap
from logos import LOGOS

OUT = os.path.join(os.path.dirname(__file__), "..", "assets")


def save(name, mode, svg):
    with open(os.path.join(OUT, f"{name}-{mode}.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)


# ---------------------------------------------------------------- pieces
PAWN = (
    '<circle cx="0" cy="-10" r="5.5"/>'
    '<path d="M-5 -4 Q0 -7 5 -4 L3.5 3 Q8 5 9.5 12 L-9.5 12 Q-8 5 -3.5 3 Z"/>'
    '<rect x="-11" y="12" width="22" height="3.5" rx="1.5"/>'
)
QUEEN = (
    '<path d="M-11 12 L-14 -7 L-6.5 0 L-3.5 -11 L0 -1 L3.5 -11 L6.5 0 L14 -7 L11 12 Z"/>'
    '<circle cx="-14" cy="-9" r="2.2"/><circle cx="-3.5" cy="-13" r="2.2"/>'
    '<circle cx="3.5" cy="-13" r="2.2"/><circle cx="14" cy="-9" r="2.2"/>'
    '<rect x="-12.5" y="12" width="25" height="3.5" rx="1.5"/>'
)


# ---------------------------------------------------------------- hero
def hero(mode):
    t = THEMES[mode]
    W, H, sq = 960, 300, 34
    bx, by = 790, 14
    x_c = bx + sq / 2
    y_pawn = by + 6 * sq + sq / 2   # rank 2
    y_queen = by + sq / 2           # rank 8

    squares = ""
    for r in range(8):
        op = t["sq_a"] if r % 2 == 0 else t["sq_b"]
        squares += f'<rect x="{bx}" y="{by + r * sq}" width="{sq}" height="{sq}" fill="{t["e1"]}" opacity="{op}"/>'
        squares += (
            f'<text x="{bx - 12}" y="{by + r * sq + sq / 2 + 4}" text-anchor="end" '
            f'font-family=\'{FONT_MONO}\' font-size="12" fill="{t["muted"]}">{8 - r}</text>'
        )
    squares += (
        f'<rect x="{bx}" y="{by}" width="{sq}" height="{8 * sq}" fill="none" '
        f'stroke="{t["border"]}" stroke-width="1"/>'
    )

    # Petals everywhere (not just by the board): a teardrop with a vein, in
    # three depth/speed lanes behind the text, plus a faint front layer over
    # it. Negative delays mean they are already mid-fall, evenly spread, on
    # load. Deterministic placement (no RNG) keeps builds reproducible.
    petal_path = "M0 -8 C4.5 -3 6 2 0 8 C-6 2 -4.5 -3 0 -8 Z"

    def _petal(cls, x, scale, dur, delay, fill):
        return (
            f'<g transform="translate({x},-12) scale({scale})">'
            f'<g class="{cls}" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">'
            f'<path d="{petal_path}" fill="{fill}"/>'
            f'<path d="M0 -6 L0 6" stroke="{t["card"]}" stroke-width="1" opacity=".35"/>'
            f"</g></g>"
        )

    petals = ""
    for i in range(30):
        lane = i % 3
        dur = (17.0, 13.5, 10.5)[lane] + (i % 4) * 0.9
        petals += _petal(
            ("petalA", "petalB", "petalC")[lane],
            16 + ((i * 131 + (i % 5) * 23) % 928),
            (0.55, 0.8, 1.05)[lane],
            dur,
            -((i * 2.37) % dur),
            t["e2"] if i % 4 == 3 else t["e1"],
        )
    petals_front = ""
    for i in range(10):
        dur = 8.5 + (i % 4) * 1.1
        petals_front += _petal(
            "petalF",
            30 + ((i * 173 + 40) % 900),
            0.9 + (i % 3) * 0.18,
            dur,
            -((i * 3.11) % dur),
            t["e2"] if i % 3 == 2 else t["e1"],
        )

    # promotion dressing: landing ripples (one per square, synced to the
    # walk's landing frames), a radiating burst and crown sparkles
    land_css, ripples = "", ""
    for s in range(1, 7):
        lp = 16 + 14 * (s - 1)  # landing % of the 12s cycle
        land_css += (
            f".land{s}{{animation-name:land{s}}}\n"
            f"@keyframes land{s}{{0%,{lp - 2}%{{opacity:0;transform:scale(.5)}}"
            f"{lp}%{{opacity:.85;transform:scale(1)}}"
            f"{min(lp + 7, 97)}%{{opacity:0;transform:scale(1.7)}}100%{{opacity:0}}}}\n"
        )
        ripples += (
            f'<ellipse cx="{x_c}" cy="{y_pawn - 34 * s + 14}" rx="15" ry="5" fill="none" '
            f'stroke="{t["e2"]}" stroke-width="2" class="land land{s}"/>'
        )
    burst_lines = ""
    for k in range(8):
        a = math.radians(k * 45)
        burst_lines += (
            f'<line x1="{x_c + 17 * math.cos(a):.1f}" y1="{y_queen + 17 * math.sin(a):.1f}" '
            f'x2="{x_c + 27 * math.cos(a):.1f}" y2="{y_queen + 27 * math.sin(a):.1f}" '
            f'stroke="{t["e2"]}" stroke-width="2.5" stroke-linecap="round"/>'
        )
    sparks = ""
    for dx, dy, cls in [(-30, -16, "sparkA"), (30, -20, "sparkB"), (-24, 10, "sparkB"), (26, 12, "sparkA")]:
        cx, cy = x_c + dx, y_queen + dy
        sparks += (f'<polygon points="{cx},{cy - 5} {cx + 5},{cy} {cx},{cy + 5} {cx - 5},{cy}" '
                   f'fill="{t["e2"]}" class="{cls}"/>')

    css = f"""
    .rise{{animation:rise .9s cubic-bezier(.2,.7,.2,1) both}}
    @keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
    .line{{stroke-dasharray:1;stroke-dashoffset:0;animation:draw 1.4s .9s ease forwards}}
    @keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
    .petalA,.petalB,.petalC,.petalF{{transform-box:fill-box;transform-origin:center;opacity:0;animation-timing-function:linear;animation-iteration-count:infinite;animation-fill-mode:backwards}}
    .petalA{{animation-name:fallA}}.petalB{{animation-name:fallB}}.petalC{{animation-name:fallC}}.petalF{{animation-name:fallF}}
    @keyframes fallA{{0%{{opacity:0;transform:translate(0,-6px) rotate(0deg)}}10%{{opacity:.28}}45%{{transform:translate(14px,150px) rotate(150deg)}}55%{{transform:translate(-8px,186px) rotate(195deg)}}90%{{opacity:.2}}100%{{opacity:0;transform:translate(10px,320px) rotate(335deg)}}}}
    @keyframes fallB{{0%{{opacity:0;transform:translate(0,-6px) rotate(0deg)}}10%{{opacity:.45}}45%{{transform:translate(-16px,150px) rotate(-150deg)}}55%{{transform:translate(10px,186px) rotate(-200deg)}}90%{{opacity:.34}}100%{{opacity:0;transform:translate(-12px,320px) rotate(-330deg)}}}}
    @keyframes fallC{{0%{{opacity:0;transform:translate(0,-6px) rotate(0deg)}}10%{{opacity:.6}}45%{{transform:translate(20px,150px) rotate(170deg)}}55%{{transform:translate(-14px,186px) rotate(220deg)}}90%{{opacity:.45}}100%{{opacity:0;transform:translate(16px,320px) rotate(360deg)}}}}
    @keyframes fallF{{0%{{opacity:0;transform:translate(0,-6px) rotate(0deg)}}10%{{opacity:.38}}45%{{transform:translate(-12px,150px) rotate(-160deg)}}55%{{transform:translate(8px,186px) rotate(-210deg)}}90%{{opacity:.3}}100%{{opacity:0;transform:translate(-8px,320px) rotate(-340deg)}}}}
    .pawn{{transform-box:fill-box;transform-origin:center bottom;opacity:0;animation:walk 12s infinite}}
    @keyframes walk{{
      0%{{transform:translateY(0) rotate(0deg) scale(1,1);opacity:0}}
      3%{{transform:translateY(0) rotate(0deg) scale(1,1);opacity:1}}
      8%{{transform:translateY(2px) rotate(0deg) scale(1.07,.9)}}
      11%{{transform:translateY(-42px) rotate(-5deg) scale(.95,1.07)}}
      16%{{transform:translateY(-34px) rotate(2deg) scale(1.09,.89)}}
      19%{{transform:translateY(-34px) rotate(0deg) scale(1,1)}}
      22%{{transform:translateY(-32px) rotate(0deg) scale(1.07,.9)}}
      25%{{transform:translateY(-76px) rotate(-5deg) scale(.95,1.07)}}
      30%{{transform:translateY(-68px) rotate(2deg) scale(1.09,.89)}}
      33%{{transform:translateY(-68px) rotate(0deg) scale(1,1)}}
      36%{{transform:translateY(-66px) rotate(0deg) scale(1.07,.9)}}
      39%{{transform:translateY(-110px) rotate(-5deg) scale(.95,1.07)}}
      44%{{transform:translateY(-102px) rotate(2deg) scale(1.09,.89)}}
      47%{{transform:translateY(-102px) rotate(0deg) scale(1,1)}}
      50%{{transform:translateY(-100px) rotate(0deg) scale(1.07,.9)}}
      53%{{transform:translateY(-144px) rotate(-5deg) scale(.95,1.07)}}
      58%{{transform:translateY(-136px) rotate(2deg) scale(1.09,.89)}}
      61%{{transform:translateY(-136px) rotate(0deg) scale(1,1)}}
      64%{{transform:translateY(-134px) rotate(0deg) scale(1.07,.9)}}
      67%{{transform:translateY(-178px) rotate(-5deg) scale(.95,1.07)}}
      72%{{transform:translateY(-170px) rotate(2deg) scale(1.09,.89)}}
      75%{{transform:translateY(-170px) rotate(0deg) scale(1,1)}}
      78%{{transform:translateY(-168px) rotate(0deg) scale(1.07,.9)}}
      81%{{transform:translateY(-212px) rotate(-5deg) scale(.95,1.07)}}
      86%{{transform:translateY(-204px) rotate(2deg) scale(1.09,.89);opacity:1}}
      89%{{transform:translateY(-208px) rotate(16deg) scale(.45,.45);opacity:0}}
      100%{{transform:translateY(-204px) rotate(0deg) scale(1,1);opacity:0}}}}
    .queen{{transform-box:fill-box;transform-origin:center bottom;opacity:1;animation:crown 12s infinite}}
    @keyframes crown{{0%,86%{{opacity:0;transform:translateY(6px) scale(.4) rotate(-10deg)}}89%{{opacity:1;transform:translateY(-3px) scale(1.18) rotate(3deg)}}92%{{opacity:1;transform:translateY(0) scale(1) rotate(0deg)}}98%{{opacity:1;transform:scale(1)}}100%{{opacity:0;transform:scale(.96)}}}}
    .ring{{transform-box:fill-box;transform-origin:center;opacity:0;animation:ring 12s infinite}}
    @keyframes ring{{0%,87%{{opacity:0;transform:scale(1)}}88%{{opacity:.9;transform:scale(1)}}97%{{opacity:0;transform:scale(3.6)}}100%{{opacity:0}}}}
    .ring2{{transform-box:fill-box;transform-origin:center;opacity:0;animation:ring2 12s infinite}}
    @keyframes ring2{{0%,87%{{opacity:0;transform:scale(.5)}}89%{{opacity:.9;transform:scale(1)}}94%{{opacity:0;transform:scale(1.9)}}100%{{opacity:0}}}}
    .trail{{stroke-dasharray:1;opacity:0;animation:trail 12s infinite}}
    @keyframes trail{{0%{{stroke-dashoffset:1;opacity:0}}4%{{opacity:.55}}86%{{stroke-dashoffset:0;opacity:.55}}92%{{opacity:0}}100%{{stroke-dashoffset:0;opacity:0}}}}
    .land{{transform-box:fill-box;transform-origin:center;opacity:0;animation-duration:12s;animation-iteration-count:infinite}}
    {land_css}
    .burst{{transform-box:fill-box;transform-origin:center;opacity:0;animation:burst 12s infinite}}
    @keyframes burst{{0%,87%{{opacity:0;transform:scale(.5) rotate(0deg)}}89.5%{{opacity:1;transform:scale(1.15) rotate(10deg)}}96%{{opacity:0;transform:scale(1.5) rotate(22deg)}}100%{{opacity:0}}}}
    .sparkA,.sparkB{{transform-box:fill-box;transform-origin:center;opacity:0;animation-duration:12s;animation-iteration-count:infinite}}
    .sparkA{{animation-name:sparkA}}.sparkB{{animation-name:sparkB}}
    @keyframes sparkA{{0%,88%{{opacity:0;transform:scale(.4) rotate(0deg)}}91%{{opacity:1;transform:scale(1.15) rotate(40deg)}}95%{{opacity:.15;transform:scale(.7) rotate(80deg)}}98%{{opacity:.9;transform:scale(1) rotate(120deg)}}100%{{opacity:0}}}}
    @keyframes sparkB{{0%,90%{{opacity:0;transform:scale(.4) rotate(0deg)}}93%{{opacity:1;transform:scale(1.1) rotate(-40deg)}}97%{{opacity:.2;transform:scale(.7) rotate(-80deg)}}99%{{opacity:.85;transform:scale(1) rotate(-120deg)}}100%{{opacity:0}}}}
    @media (prefers-reduced-motion: reduce){{.pawn,.ring,.ring2{{opacity:0}}}}
    """

    body = f"""
    <g>{squares}</g>
    <g>{petals}</g>
    <text x="48" y="104" font-family='{FONT_MONO}' font-size="20" fill="{t["e1"]}" class="rise" style="animation-delay:.05s">e2 → e8</text>
    <text x="46" y="170" font-family='{FONT_SANS}' font-size="68" font-weight="700" letter-spacing="-1.5" fill="{t["text"]}" class="rise" style="animation-delay:.2s">Mohammad Hussain</text>
    <text x="48" y="222" font-family='{FONT_SANS}' font-size="36" font-weight="500" fill="{t["e2"]}" class="rise" style="animation-delay:.5s">AI Engineer</text>
    <line x1="48" y1="250" x2="330" y2="250" pathLength="1" stroke="{t["e1"]}" stroke-width="3" stroke-linecap="round" class="line"/>
    <circle cx="{x_c}" cy="{y_queen}" r="12" fill="none" stroke="{t["e2"]}" stroke-width="2" class="ring"/>
    <circle cx="{x_c}" cy="{y_queen}" r="9" fill="none" stroke="{t["e1"]}" stroke-width="2" class="ring2"/>
    <g>{petals_front}</g>
    <line x1="{x_c}" y1="{y_pawn + 16}" x2="{x_c}" y2="{y_queen + 14}" pathLength="1" stroke="{t["e2"]}" stroke-width="2" class="trail"/>
    <g>{ripples}</g>
    <g transform="translate({x_c},{y_pawn})"><g class="pawn" fill="{t["e1"]}">{PAWN}</g></g>
    <g transform="translate({x_c},{y_queen})"><g class="queen" fill="{t["e2"]}">{QUEEN}</g></g>
    <g class="burst">{burst_lines}</g>
    <g>{sparks}</g>
    """
    return wrap(W, H, body, css, "Mohammad Hussain, AI Engineer",
                "A pawn walks from e2 to e8 on a single chess file and promotes to a queen, beside the name Mohammad Hussain and the title AI Engineer.")


# ---------------------------------------------------------------- cards
def chips(items, t, x0=36, y0=162, maxx=604, h=34, gap=10, rise_delay=0.3):
    out, x, y = "", x0, y0
    for i, label in enumerate(items):
        w = int(len(label) * 9.7 + 30)
        if x + w > maxx:
            x, y = x0, y + h + gap
        out += (
            f'<g class="rise" style="animation-delay:{rise_delay + i * 0.08:.2f}s">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h // 2}" fill="{t["card2"]}" stroke="{t["border"]}"/>'
            f'<text x="{x + w / 2}" y="{y + h / 2 + 5}" text-anchor="middle" font-family=\'{FONT_MONO}\' '
            f'font-size="16" fill="{t["text"]}">{label}</text></g>'
        )
        x += w + gap
    return out


CARD_CSS = """
.rise{animation:rise .8s cubic-bezier(.2,.7,.2,1) both}
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
"""


def card_frame(t, title, sub1, sub2):
    # thick frame (12 units) in the page background colour, so it reads as
    # invisible padding: adjacent cards meet with a 24-unit page-coloured
    # seam in both directions while staying individually clickable.
    # Callers shift content by +12 via the group opened here (close it at
    # the end of each card body).
    return (
        f'<rect x="6" y="6" width="652" height="412" rx="18" fill="{t["card"]}" '
        f'stroke="{t["bg"]}" stroke-width="12"/>'
        f'<g transform="translate(12,12)">'
        f'<text x="36" y="76" font-family=\'{FONT_SANS}\' font-size="46" font-weight="700" letter-spacing="-1" fill="{t["text"]}">{title}</text>'
        f'<text x="36" y="112" font-family=\'{FONT_SANS}\' font-size="21" fill="{t["muted"]}">{sub1}</text>'
        f'<text x="36" y="138" font-family=\'{FONT_SANS}\' font-size="21" fill="{t["muted"]}">{sub2}</text>'
    )


def _zeropawn_inner(mode):
    t = THEMES[mode]
    root = (320, 262)
    l1 = [(140, 308), (260, 308), (380, 308), (500, 308)]
    l2 = [(100, 354), (180, 354), (220, 354), (300, 354), (340, 354), (420, 354), (460, 354), (540, 354)]
    best_l1, best_l2 = 2, 5
    edges, nodes, best_e, best_n = "", "", "", ""

    def edge(a, b, d, cls="edge", stroke=None, sw=2):
        return (f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" pathLength="1" class="{cls}" '
                f'stroke="{stroke or t["border"]}" stroke-width="{sw}" stroke-linecap="round" style="animation-delay:{d:.2f}s"/>')

    def node(p, d, cls="node", fill=None, stroke=None, r=9):
        return (f'<circle cx="{p[0]}" cy="{p[1]}" r="{r}" class="{cls}" fill="{fill or t["card"]}" '
                f'stroke="{stroke or t["muted"]}" stroke-width="2" style="animation-delay:{d:.2f}s"/>')

    nodes += node(root, 0.0)
    for i, p in enumerate(l1):
        d = 0.5 + i * 0.2
        edges += edge(root, p, d)
        nodes += node(p, d + 0.45)
        for j in (0, 1):
            c = l2[i * 2 + j]
            d2 = 1.7 + (i * 2 + j) * 0.17
            edges += edge(p, c, d2)
            nodes += node(c, d2 + 0.45)
    best_e += edge(root, l1[best_l1], 3.6, "best", t["e2"], 4)
    best_e += edge(l1[best_l1], l2[best_l2], 4.0, "best", t["e2"], 4)
    for p, d in ((root, 3.6), (l1[best_l1], 4.0), (l2[best_l2], 4.4)):
        best_n += node(p, d, "bestnode", t["e1"], t["e2"], 10)

    css = CARD_CSS + """
    .edge{stroke-dasharray:1;animation:grow 9s infinite backwards}
    @keyframes grow{0%{stroke-dashoffset:1;opacity:1}8%{stroke-dashoffset:0}78%{stroke-dashoffset:0;opacity:1}90%{stroke-dashoffset:0;opacity:0}100%{stroke-dashoffset:1;opacity:0}}
    .node{transform-box:fill-box;transform-origin:center;animation:pop 9s infinite backwards}
    @keyframes pop{0%{opacity:0;transform:scale(.3)}5%{opacity:1;transform:scale(1.2)}9%{transform:scale(1)}78%{opacity:1}90%{opacity:0}100%{opacity:0}}
    .best{stroke-dasharray:1;animation:bestgrow 9s infinite backwards}
    @keyframes bestgrow{0%{stroke-dashoffset:1;opacity:1}9%{stroke-dashoffset:0}68%{stroke-dashoffset:0;opacity:1}78%{opacity:0;stroke-dashoffset:0}100%{opacity:0;stroke-dashoffset:1}}
    .bestnode{transform-box:fill-box;transform-origin:center;animation:bestpop 9s infinite backwards}
    @keyframes bestpop{0%{opacity:0;transform:scale(.3)}6%{opacity:1;transform:scale(1.3)}10%{transform:scale(1)}68%{opacity:1}78%{opacity:0}100%{opacity:0}}
    """
    body = (
        card_frame(t, "ZeroPawn", "AlphaZero-style chess reinforcement", "learning platform")
        + chips(["MCTS", "Dual-head ResNet", "UCI", "C++ native module"], t)
        + f"<g>{edges}{best_e}{nodes}{best_n}</g>"
        + "</g>"
    )
    return body, css


def _coolm_inner(mode):
    t = THEMES[mode]
    n, bw, gap, x0, y0, bh = 8, 44, 8, 112, 270, 84
    dot_start, dot_end = 86, 548
    # dot moves dot_start -> dot_end between 3% and 44% of a 9s cycle
    t0, span = 0.03 * 9, 0.41 * 9
    speed = (dot_end - dot_start) / span

    blocks = ""
    for i in range(n):
        x = x0 + i * (bw + gap)
        arrive = t0 + (x - dot_start) / speed - 0.08
        blocks += (
            f'<rect x="{x}" y="{y0}" width="{bw}" height="{bh}" rx="8" fill="{t["card2"]}" stroke="{t["border"]}"/>'
            f'<rect x="{x}" y="{y0}" width="{bw}" height="{bh}" rx="8" fill="{t["e1"]}" class="lit" style="animation-delay:{arrive:.2f}s"/>'
            f'<text x="{x + bw / 2}" y="{y0 + bh - 12}" text-anchor="middle" font-family=\'{FONT_MONO}\' font-size="14" fill="{t["muted"]}">L{i + 1}</text>'
        )
    css = CARD_CSS + f"""
    .lit{{opacity:.3;animation:lit 9s infinite backwards}}
    @keyframes lit{{0%{{opacity:0}}3%{{opacity:.95}}14%{{opacity:.3}}26%{{opacity:0}}100%{{opacity:0}}}}
    .tok{{animation:tok 9s infinite}}
    @keyframes tok{{0%{{transform:translateX(0);opacity:0}}3%{{transform:translateX(0);opacity:1}}44%{{transform:translateX({dot_end - dot_start}px);opacity:1}}48%{{transform:translateX({dot_end - dot_start}px);opacity:0}}100%{{transform:translateX(0);opacity:0}}}}
    .out{{opacity:1;animation:out 9s infinite}}
    @keyframes out{{0%,43%{{opacity:0}}48%{{opacity:1}}72%{{opacity:1}}82%{{opacity:0}}100%{{opacity:0}}}}
    """
    cy = y0 + 30
    body = (
        card_frame(t, "CooLM", "A language model built end to end,", "from tokenizer to browser inference")
        + chips(["41.5M params", "8 layers", "ONNX export", "22 min on a laptop GPU"], t)
        + f'<line x1="{dot_start}" y1="{cy}" x2="{dot_end}" y2="{cy}" stroke="{t["border"]}" stroke-width="2" stroke-dasharray="3 6" stroke-linecap="round"/>'
        + blocks
        + f'<g transform="translate({dot_start},{cy})"><circle class="tok" r="8" fill="{t["e2"]}"/></g>'
        + f'<text x="{dot_start - 14}" y="{cy + 5}" text-anchor="end" font-family=\'{FONT_MONO}\' font-size="16" fill="{t["muted"]}">in</text>'
        + f'<text x="{dot_end + 12}" y="{cy + 6}" font-family=\'{FONT_MONO}\' font-size="20" font-weight="700" fill="{t["e2"]}" class="out">coo</text>'
        + "</g>"
    )
    return body, css


# ---------------------------------------------------------------- alpaca
def _alpaca_inner(mode):
    t = THEMES[mode]
    n, bw, bh, gap, x0, y0 = 10, 46, 54, 8, 36, 252
    fit = 8  # segments the model needs; the rest stays empty
    marker_x = x0 + fit * bw + (fit - 1) * gap + gap // 2
    blocks = ""
    for i in range(n):
        x = x0 + i * (bw + gap)
        blocks += f'<rect x="{x}" y="{y0}" width="{bw}" height="{bh}" rx="8" fill="{t["card2"]}" stroke="{t["border"]}"/>'
        if i < fit:
            blocks += (f'<rect x="{x}" y="{y0}" width="{bw}" height="{bh}" rx="8" fill="{t["e1"]}" class="seg" '
                       f'style="animation-delay:{i * 0.18:.2f}s"/>')
    css = CARD_CSS + """
    .seg{opacity:.92;animation:seglight 9s infinite backwards}
    @keyframes seglight{0%{opacity:0}5%{opacity:.92}75%{opacity:.92}88%{opacity:0}100%{opacity:0}}
    .fits{opacity:1;animation:fits 9s infinite backwards}
    @keyframes fits{0%,20%{opacity:0}30%{opacity:1}75%{opacity:1}88%{opacity:0}100%{opacity:0}}
    .popcheck{transform-box:fill-box;transform-origin:center;opacity:1;animation:popcheck 9s infinite backwards}
    @keyframes popcheck{0%,24%{opacity:0;transform:scale(.4)}29%{opacity:1;transform:scale(1.25)}33%{transform:scale(1)}75%{opacity:1}88%{opacity:0}100%{opacity:0}}
    """
    body = (
        card_frame(t, "alpaca", "Portable AI coding agent and local GGUF", "launcher for Windows — zero config")
        + chips(["GGUF", "VRAM fitting", "MCP", "Zero-config"], t)
        + f'<text x="{x0}" y="{y0 - 16}" font-family=\'{FONT_MONO}\' font-size="15" fill="{t["muted"]}" class="rise" style="animation-delay:.9s">VRAM</text>'
        + blocks
        + f'<line x1="{marker_x}" y1="{y0 - 34}" x2="{marker_x}" y2="{y0 + bh + 8}" stroke="{t["e2"]}" stroke-width="2" stroke-dasharray="4 5" class="fits" style="animation-delay:.2s"/>'
        + f'<text x="{marker_x + 10}" y="{y0 - 18}" font-family=\'{FONT_MONO}\' font-size="15" font-weight="700" fill="{t["e2"]}" class="fits">model fits</text>'
        + f'<g class="popcheck"><circle cx="{marker_x}" cy="{y0 + bh + 26}" r="11" fill="{t["e2"]}"/>'
          f'<path d="M{marker_x - 5} {y0 + bh + 26} l3.5 3.5 L{marker_x + 5.5} {y0 + bh + 22}" fill="none" stroke="{t["card"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></g>'
        + f'<text x="{x0}" y="{y0 + bh + 32}" font-family=\'{FONT_SANS}\' font-size="17" fill="{t["muted"]}" class="rise" style="animation-delay:2.1s">sized to the GPU it finds — hardware-aware, no setup</text>'
        + "</g>"
    )
    return body, css


# ---------------------------------------------------------------- wordle
def _wordle_inner(mode):
    t = THEMES[mode]
    rows = [
        [("A", "absent"), ("U", "absent"), ("D", "absent"), ("I", "absent"), ("O", "absent")],
        [("C", "absent"), ("R", "present"), ("A", "absent"), ("N", "absent"), ("E", "present")],
        [("E", "correct"), ("M", "correct"), ("B", "correct"), ("E", "correct"), ("R", "correct")],
    ]
    styles = {
        "absent": (t["card2"], t["border"], t["muted"]),
        "present": (t["e1"], t["e1"], "#FFFFFF"),
        "correct": (t["e2"], t["e2"], "#1F2328" if mode == "dark" else "#FFFFFF"),
    }
    tile, gap, x0, y0 = 48, 9, 182, 222
    cells = ""
    for r, row in enumerate(rows):
        for c, (letter, kind) in enumerate(row):
            fill, stroke, fg = styles[kind]
            x = x0 + c * (tile + gap)
            y = y0 + r * (tile + 10)
            d = r * 0.55 + c * 0.12
            cells += (f'<g class="tile" style="animation-delay:{d:.2f}s">'
                      f'<rect x="{x}" y="{y}" width="{tile}" height="{tile}" rx="9" fill="{fill}" stroke="{stroke}"/>'
                      f'<text x="{x + tile / 2}" y="{y + tile / 2 + 7}" text-anchor="middle" font-family=\'{FONT_MONO}\' font-size="20" font-weight="700" fill="{fg}">{letter}</text></g>')
    css = CARD_CSS + """
    .tile{transform-box:fill-box;transform-origin:center;animation:tilepop 9s infinite backwards}
    @keyframes tilepop{0%{opacity:0;transform:scale(.5)}4%{opacity:1;transform:scale(1.1)}7%{transform:scale(1)}82%{opacity:1}92%,100%{opacity:0;transform:scale(1)}}
    .solved{transform-box:fill-box;transform-origin:center;opacity:1;animation:solved 9s infinite backwards}
    @keyframes solved{0%,24%{opacity:0;transform:scale(.6)}29%{opacity:1;transform:scale(1.15)}33%{transform:scale(1)}82%{opacity:1}92%,100%{opacity:0}}
    """
    body = (
        card_frame(t, "wordle-ai", "A mathematically optimal Wordle solver,", "research benchmark harness and play assistant")
        + chips(["Optimal solver", "Benchmarks", "Web Studio"], t)
        + cells
        + f'<text x="{x0 + 5 * tile + 4 * gap + 18}" y="{y0 + 2 * (tile + 10) + tile / 2 + 6}" font-family=\'{FONT_MONO}\' font-size="18" font-weight="700" fill="{t["e2"]}" class="solved">solved</text>'
        + "</g>"
    )
    return body, css


CARD_INNERS = {
    "zeropawn": _zeropawn_inner,
    "coolm": _coolm_inner,
    "alpaca": _alpaca_inner,
    "wordleai": _wordle_inner,
}
CARD_META = {
    "zeropawn": ("ZeroPawn", "Animated Monte Carlo tree search: a tree grows from the root and the best line lights up. ZeroPawn is an AlphaZero-style chess reinforcement learning platform with MCTS, a dual-head ResNet, UCI support and a C++ native module."),
    "coolm": ("CooLM", "Animated token passing through eight transformer layers, lighting each in turn. CooLM is a roughly 41.5 million parameter language model with 8 layers, ONNX export and browser inference."),
    "alpaca": ("alpaca", "Animated VRAM bar filling segment by segment until a model-fits marker and check appear. alpaca is a zero-config portable AI coding agent and local GGUF launcher for Windows with hardware-aware VRAM fitting and MCP support."),
    "wordleai": ("wordle-ai", "Animated Wordle guesses narrowing from AUDIO to CRANE to EMBER, tile by tile. wordle-ai is a mathematically optimal Wordle solver with a research benchmark harness, neural distillation engine and interactive Web Studio."),
}


def card_svg(name, mode):
    body, css = CARD_INNERS[name](mode)
    title, desc = CARD_META[name]
    return wrap(664, 424, body, css, title, desc)


# ---------------------------------------------------------------- stack
STACK_GROUPS = [
    ["Python", "C", "C++", "Rust", "SQL"],
    ["PyTorch", "Hugging Face", "ONNX", "NumPy", "Pandas", "scikit-learn", "OpenCV"],
    ["Git", "Docker"],
]


def _brand_color(hexv, mode):
    # Soften brand colors that would vanish on the tile background.
    rgb = [int(hexv[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lum = 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]

    def mix(target, f):
        return "#" + "".join(f"{round((c * (1 - f) + tg * f) * 255):02X}" for c, tg in zip(rgb, target))

    if mode == "dark" and lum < 0.35:
        return mix((1, 1, 1), 0.45)
    if mode == "light" and lum > 0.55:
        return mix((0, 0, 0), 0.30)
    return "#" + hexv


def _logo_glyph(name, t, mode):
    # 24x24 logo group for one tile; SQL gets a hand-drawn database cylinder.
    if name == "SQL":
        color = t["e1"]
        return (
            f'<ellipse cx="12" cy="5.2" rx="7.6" ry="2.7" fill="{color}"/>'
            f'<path d="M4.4 5.2v12.6c0 1.5 3.4 2.7 7.6 2.7s7.6-1.2 7.6-2.7V5.2c0 1.5-3.4 2.7-7.6 2.7S4.4 6.7 4.4 5.2z" fill="{color}"/>'
            f'<path d="M4.5 11.9c2 1.25 4.5 1.9 7.5 1.9s5.5-.65 7.5-1.9" fill="none" stroke="{t["card2"]}" stroke-width="1.1"/>'
        )
    color = _brand_color(LOGOS[name][0], mode)
    return "".join(f'<path d="{d}" fill="{color}"/>' for d in LOGOS[name][1])


def stack(mode):
    t = THEMES[mode]
    W, tile, gap, pad = 720, 60, 12, 30
    body, idx = "", 0
    y = pad
    for group in STACK_GROUPS:
        row_w = len(group) * tile + (len(group) - 1) * gap
        x = (W - row_w) / 2
        for name in group:
            body += (
                f'<g class="rise" style="animation-delay:{idx * 0.07:.2f}s">'
                f'<rect x="{x}" y="{y}" width="{tile}" height="{tile}" rx="14" fill="{t["card2"]}" stroke="{t["border"]}" '
                f'class="scan" style="animation-delay:{1.5 + idx * 0.4:.2f}s"/>'
                f'<g transform="translate({x + 15},{y + 15}) scale(1.25)">{_logo_glyph(name, t, mode)}</g></g>'
            )
            x += tile + gap
            idx += 1
        y += tile + 28
    H = y - 28 + pad
    css = CARD_CSS + f"""
    .scan{{animation:scan 18s infinite}}
    @keyframes scan{{0%{{stroke:{t["border"]};stroke-width:1}}2%{{stroke:{t["e1"]};stroke-width:2.5}}6%{{stroke:{t["border"]};stroke-width:1}}100%{{stroke:{t["border"]};stroke-width:1}}}}
    """
    names = ", ".join(n for g in STACK_GROUPS for n in g)
    return wrap(720, H, body, css, "Tech stack", f"Tech stack logos, no visible text: {names}.")


# ---------------------------------------------------------------- contact
def contact_tile(mode, name):
    t = THEMES[mode]
    color = "#" + LOGOS[name][0]
    glyph = "".join(f'<path d="{d}" fill="{color}"/>' for d in LOGOS[name][1])
    css = CARD_CSS + f"""
    .scan{{animation:scan 12s infinite}}
    @keyframes scan{{0%{{stroke:{t["border"]};stroke-width:1}}3%{{stroke:{t["e1"]};stroke-width:2.5}}9%{{stroke:{t["border"]};stroke-width:1}}100%{{stroke:{t["border"]};stroke-width:1}}}}
    """
    body = (
        f'<g class="rise">'
        f'<rect x="44" y="4" width="72" height="72" rx="16" fill="{t["card2"]}" stroke="{t["border"]}" class="scan"/>'
        f'<g transform="translate(62,22) scale(1.5)">{glyph}</g>'
        f'<text x="80" y="102" text-anchor="middle" font-family=\'{FONT_SANS}\' font-size="16" font-weight="600" fill="{t["text"]}">{name}</text></g>'
    )
    return wrap(160, 120, body, css, name, f"{name} logo tile linking to the {name} profile.")


# ---------------------------------------------------------------- footer
# Daily motto: native/original-language phrase on top, English below it.
# Selection is by calendar day (ordinal), so consecutive days differ and no
# state/rotation bookkeeping is needed; the daily workflow rebuilds it.
FOOTER_PHRASES = [
    # (native, english, language, font stack, full-width glyphs?)
    ("一手ずつ。", "One move at a time.", "Japanese", FONT_JP, True),
    ("一步一步来。", "One step at a time.", "Chinese", "PingFang SC,Microsoft YaHei,Noto Sans SC," + FONT_SANS, True),
    ("한 수씩.", "One move at a time.", "Korean", "Apple SD Gothic Neo,Malgun Gothic,Noto Sans KR," + FONT_SANS, True),
    ("Un paso a la vez.", "One step at a time.", "Spanish", FONT_SANS, False),
    ("Un pas à la fois.", "One step at a time.", "French", FONT_SANS, False),
    ("Шаг за шагом.", "Step by step.", "Russian", FONT_SANS, False),
    ("Schritt für Schritt.", "Step by step.", "German", FONT_SANS, False),
    ("خطوة بخطوة.", "Step by step.", "Arabic", "Noto Sans Arabic,Segoe UI,Tahoma," + FONT_SANS, False),
    ("Un passo alla volta.", "One step at a time.", "Italian", FONT_SANS, False),
    ("Um passo de cada vez.", "One step at a time.", "Portuguese", FONT_SANS, False),
    ("Stap voor stap.", "Step by step.", "Dutch", FONT_SANS, False),
    ("Adım adım.", "Step by step.", "Turkish", FONT_SANS, False),
    ("Krok po kroku.", "Step by step.", "Polish", FONT_SANS, False),
    ("Βήμα προς βήμα.", "Step by step.", "Greek", FONT_SANS, False),
    ("צעד אחר צעד.", "Step by step.", "Hebrew", "Noto Sans Hebrew,Segoe UI,Arial," + FONT_SANS, False),
    ("Từng bước một.", "One step at a time.", "Vietnamese", FONT_SANS, False),
]


def motto_for(on=None):
    on = on or dt.date.today()
    return FOOTER_PHRASES[on.toordinal() % len(FOOTER_PHRASES)]


def _footer_top_font(text, wide):
    n = len(text)
    if wide:
        return 46 if n <= 6 else 38 if n <= 9 else 32
    return 46 if n <= 6 else 38 if n <= 10 else 32 if n <= 16 else 26 if n <= 24 else 20


def footer(mode, on=None):
    """Closing motto centred between two ember lines, rotating daily.

    The design never changes — same fonts hierarchy, colours, line weight
    and animations every day. Only the words, their font sizes (tiered by
    text length), and the derived line lengths/dot travel adapt, so any
    day's phrase fits with the same gap from the text edge and margins.
    """
    t = THEMES[mode]
    native, english, lang, stack, wide = motto_for(on)
    top_font = _footer_top_font(native, wide)
    en_font = 24 if len(english) <= 20 else 21 if len(english) <= 28 else 18
    W, cx, margin, gap = 960, 480, 70, 25
    top_w = len(native) * top_font * (1.0 if wide else 0.62)
    en_w = len(english) * en_font * 0.5  # approx. average sans advance
    half = max(top_w, en_w) / 2
    left_inner, right_inner = cx - half - gap, cx + half + gap
    travel = left_inner - margin
    css = f"""
    .rise{{animation:rise 1s cubic-bezier(.2,.7,.2,1) both}}
    @keyframes rise{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
    .ln{{stroke-dasharray:1;stroke-dashoffset:0;animation:draw 1.6s .3s ease forwards}}
    @keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
    .dl{{animation:dl 6s ease-in-out infinite}}
    @keyframes dl{{0%{{transform:translateX(0);opacity:0}}10%{{opacity:1}}50%{{transform:translateX(-{travel:g}px);opacity:1}}60%{{opacity:0}}100%{{transform:translateX(-{travel:g}px);opacity:0}}}}
    .dr{{animation:dr 6s ease-in-out infinite}}
    @keyframes dr{{0%{{transform:translateX(0);opacity:0}}10%{{opacity:1}}50%{{transform:translateX({travel:g}px);opacity:1}}60%{{opacity:0}}100%{{transform:translateX({travel:g}px);opacity:0}}}}
    """
    body = f"""
    <line x1="{left_inner:g}" y1="60" x2="{margin}" y2="60" pathLength="1" stroke="{t["e1"]}" stroke-width="2.5" stroke-linecap="round" class="ln"/>
    <line x1="{right_inner:g}" y1="60" x2="{W - margin}" y2="60" pathLength="1" stroke="{t["e1"]}" stroke-width="2.5" stroke-linecap="round" class="ln"/>
    <circle cx="{left_inner:g}" cy="60" r="5" fill="{t["e2"]}" class="dl"/>
    <circle cx="{right_inner:g}" cy="60" r="5" fill="{t["e2"]}" class="dr"/>
    <text x="480" y="76" text-anchor="middle" font-family='{stack}' font-size="{top_font}" font-weight="700" fill="{t["text"]}" class="rise" style="animation-delay:.2s">{native}</text>
    <text x="480" y="118" text-anchor="middle" font-family='{FONT_SANS}' font-size="{en_font}" fill="{t["muted"]}" class="rise" style="animation-delay:.6s">{english}</text>
    """
    return wrap(960, 140, body, css, english,
                f"Daily closing motto in {lang}: {native} - '{english}' - centred between two ember lines with a dot sliding outward.")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for mode in THEMES:
        save("hero", mode, hero(mode))
        for card_name in CARD_INNERS:
            save(card_name, mode, card_svg(card_name, mode))
        save("stack", mode, stack(mode))
        save("linkedin", mode, contact_tile(mode, "LinkedIn"))
        save("instagram", mode, contact_tile(mode, "Instagram"))
        save("footer", mode, footer(mode))
    print("assets built")
