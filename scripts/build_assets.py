"""Builds the static-layout animated SVGs (hero, project cards, stack, footer).

Run:  python scripts/build_assets.py
Output: assets/<name>-dark.svg and assets/<name>-light.svg
"""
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

    petals = ""
    for i, (x, d, dur) in enumerate([(718, 0, 11), (738, 2.2, 13), (752, 4.5, 10),
                                     (724, 6.3, 12), (744, 8.1, 14), (760, 1.1, 12), (730, 9.4, 11)]):
        petals += (
            f'<ellipse cx="{x}" cy="-8" rx="3" ry="6" fill="{t["e1"]}" class="petal" '
            f'style="animation-duration:{dur}s;animation-delay:{d}s"/>'
        )

    css = f"""
    .rise{{animation:rise .9s cubic-bezier(.2,.7,.2,1) both}}
    @keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
    .line{{stroke-dasharray:1;stroke-dashoffset:0;animation:draw 1.4s .9s ease forwards}}
    @keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
    .petal{{transform-box:fill-box;transform-origin:center;opacity:0;animation-name:drift;animation-iteration-count:infinite;animation-timing-function:linear;animation-fill-mode:backwards}}
    @keyframes drift{{0%{{opacity:0;transform:translate(0,0) rotate(0)}}15%{{opacity:.45}}85%{{opacity:.3}}100%{{opacity:0;transform:translate(46px,310px) rotate(260deg)}}}}
    .pawn{{animation:walk 12s infinite}}
    @keyframes walk{{
      0%{{transform:translateY(0);opacity:0}}3%{{transform:translateY(0);opacity:1}}10%{{transform:translateY(0)}}
      16%{{transform:translateY(-34px)}}24%{{transform:translateY(-34px)}}30%{{transform:translateY(-68px)}}
      38%{{transform:translateY(-68px)}}44%{{transform:translateY(-102px)}}52%{{transform:translateY(-102px)}}
      58%{{transform:translateY(-136px)}}66%{{transform:translateY(-136px)}}72%{{transform:translateY(-170px)}}
      80%{{transform:translateY(-170px)}}86%{{transform:translateY(-204px);opacity:1}}
      88%{{transform:translateY(-204px);opacity:0}}100%{{transform:translateY(-204px);opacity:0}}}}
    .queen{{transform-box:fill-box;transform-origin:center;opacity:1;animation:crown 12s infinite}}
    @keyframes crown{{0%,87%{{opacity:0;transform:scale(.6)}}89%{{opacity:1;transform:scale(1.3)}}92%{{opacity:1;transform:scale(1)}}
      97%{{opacity:1;transform:scale(1)}}100%{{opacity:0;transform:scale(1)}}}}
    .ring{{transform-box:fill-box;transform-origin:center;opacity:.85;animation:ring 12s infinite}}
    @keyframes ring{{0%,87%{{opacity:0;transform:scale(1)}}88%{{opacity:.9;transform:scale(1)}}97%{{opacity:0;transform:scale(3.6)}}100%{{opacity:0}}}}
    """

    body = f"""
    <g>{squares}</g>
    <g>{petals}</g>
    <text x="48" y="104" font-family='{FONT_MONO}' font-size="20" fill="{t["e1"]}" class="rise" style="animation-delay:.05s">e2 → e8</text>
    <text x="46" y="170" font-family='{FONT_SANS}' font-size="68" font-weight="700" letter-spacing="-1.5" fill="{t["text"]}" class="rise" style="animation-delay:.2s">Mohammad Hussain</text>
    <text x="48" y="222" font-family='{FONT_SANS}' font-size="36" font-weight="500" fill="{t["e2"]}" class="rise" style="animation-delay:.5s">AI Engineer</text>
    <line x1="48" y1="250" x2="330" y2="250" pathLength="1" stroke="{t["e1"]}" stroke-width="3" stroke-linecap="round" class="line"/>
    <circle cx="{x_c}" cy="{y_queen}" r="12" fill="none" stroke="{t["e2"]}" stroke-width="2" class="ring"/>
    <g transform="translate({x_c},{y_pawn})"><g class="pawn" fill="{t["e1"]}">{PAWN}</g></g>
    <g transform="translate({x_c},{y_queen})"><g class="queen" fill="{t["e2"]}">{QUEEN}</g></g>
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
    return (
        f'<rect x="0.5" y="0.5" width="639" height="399" rx="16" fill="{t["card"]}" stroke="{t["border"]}"/>'
        f'<text x="36" y="76" font-family=\'{FONT_SANS}\' font-size="46" font-weight="700" letter-spacing="-1" fill="{t["text"]}">{title}</text>'
        f'<text x="36" y="112" font-family=\'{FONT_SANS}\' font-size="21" fill="{t["muted"]}">{sub1}</text>'
        f'<text x="36" y="138" font-family=\'{FONT_SANS}\' font-size="21" fill="{t["muted"]}">{sub2}</text>'
    )


def zeropawn(mode):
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
    )
    return wrap(640, 400, body, css, "ZeroPawn",
                "Animated Monte Carlo tree search: a tree grows from the root and the best line lights up. ZeroPawn is an AlphaZero-style chess reinforcement learning platform with MCTS, a dual-head ResNet, UCI support and a C++ native module.")


def coolm(mode):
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
    )
    return wrap(640, 400, body, css, "CooLM",
                "Animated token passing through eight transformer layers, lighting each in turn. CooLM is a roughly 41.5 million parameter language model with 8 layers, ONNX export and browser inference.")


# ---------------------------------------------------------------- alpaca
def alpaca(mode):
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
    )
    return wrap(640, 400, body, css, "alpaca",
                "Animated VRAM bar filling segment by segment until a model-fits marker and check appear. alpaca is a zero-config portable AI coding agent and local GGUF launcher for Windows with hardware-aware VRAM fitting and MCP support.")


# ---------------------------------------------------------------- wordle
def wordle(mode):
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
    )
    return wrap(640, 400, body, css, "wordle-ai",
                "Animated Wordle guesses narrowing from AUDIO to CRANE to EMBER, tile by tile. wordle-ai is a mathematically optimal Wordle solver with a research benchmark harness, neural distillation engine and interactive Web Studio.")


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
def footer(mode):
    t = THEMES[mode]
    css = f"""
    .rise{{animation:rise 1s cubic-bezier(.2,.7,.2,1) both}}
    @keyframes rise{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
    .ln{{stroke-dasharray:1;stroke-dashoffset:0;animation:draw 1.6s .3s ease forwards}}
    @keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
    .dl{{animation:dl 6s ease-in-out infinite}}
    @keyframes dl{{0%{{transform:translateX(0);opacity:0}}10%{{opacity:1}}50%{{transform:translateX(-270px);opacity:1}}60%{{opacity:0}}100%{{transform:translateX(-270px);opacity:0}}}}
    .dr{{animation:dr 6s ease-in-out infinite}}
    @keyframes dr{{0%{{transform:translateX(0);opacity:0}}10%{{opacity:1}}50%{{transform:translateX(270px);opacity:1}}60%{{opacity:0}}100%{{transform:translateX(270px);opacity:0}}}}
    """
    body = f"""
    <line x1="340" y1="60" x2="70" y2="60" pathLength="1" stroke="{t["e1"]}" stroke-width="2.5" stroke-linecap="round" class="ln"/>
    <line x1="620" y1="60" x2="890" y2="60" pathLength="1" stroke="{t["e1"]}" stroke-width="2.5" stroke-linecap="round" class="ln"/>
    <circle cx="340" cy="60" r="5" fill="{t["e2"]}" class="dl"/>
    <circle cx="620" cy="60" r="5" fill="{t["e2"]}" class="dr"/>
    <text x="480" y="76" text-anchor="middle" font-family='{FONT_JP}' font-size="46" font-weight="700" fill="{t["text"]}" class="rise" style="animation-delay:.2s">一手ずつ。</text>
    <text x="480" y="118" text-anchor="middle" font-family='{FONT_SANS}' font-size="24" fill="{t["muted"]}" class="rise" style="animation-delay:.6s">One move at a time.</text>
    """
    return wrap(960, 140, body, css, "One move at a time",
                "Closing line in Japanese, ichite zutsu, meaning one move at a time, between two ember lines with a dot sliding outward.")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for mode in THEMES:
        save("hero", mode, hero(mode))
        save("zeropawn", mode, zeropawn(mode))
        save("coolm", mode, coolm(mode))
        save("alpaca", mode, alpaca(mode))
        save("wordleai", mode, wordle(mode))
        save("stack", mode, stack(mode))
        save("linkedin", mode, contact_tile(mode, "LinkedIn"))
        save("instagram", mode, contact_tile(mode, "Instagram"))
        save("footer", mode, footer(mode))
    print("assets built")
