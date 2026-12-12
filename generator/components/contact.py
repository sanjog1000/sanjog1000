"""Contact panels styled as I/O pads.

contact-portfolio.svg  site map crawled page by page by a link packet
contact-writing.svg    the two published articles, scanned in turn with
                       reading-time bars proportional to their length
contact-<x>.svg        bond-pad tiles: a pulse rides the bond wire from the
                       pad to the label, each tile on its own period
"""
import tokens as T
from content import CONTACT, WRITING
from kit import EASE, Timeline, clip_def, f, panel, surface_defs, svg
from svgtext import MONO_M, SANS, SORA_B, SORA_S, text


def portfolio():
    W, H, U = 490, 176, "p"
    defs = [surface_defs(U, glow=(1.0, 0.0)), clip_def(U, W, H)]
    body = [panel(U, W, H, marks=False)]
    mo = []
    body.append(text(MONO_M, "PORTFOLIO", 24, 34, 10, T.BLUE_HI, track=1.6))
    body.append(text(SORA_B, "sanjogsantra.netlify.app", 24, 66, 19, T.ICE))
    body.append(text(SANS, "Projects, case studies, research notes and writing", 24, 88, 13, T.MUTED))
    pages = ["projects", "writing", "research", "about", "contact"]
    bx, by, bw, bh, gap = 24, 118, 80, 30, 9
    bus_y = by - 8
    body.append(f'<path d="M{bx} {bus_y}H{bx + 5*bw + 4*gap}" stroke="{T.LINE2}" stroke-width="1.5"/>')
    P = 7.0
    tl = Timeline(P)
    xs, pts_c = [], []
    for i, pg in enumerate(pages):
        x = bx + i * (bw + gap)
        cx = x + bw / 2
        body.append(f'<path d="M{f(cx)} {bus_y}V{by}" stroke="{T.LINE2}"/>')
        body.append(f'<rect x="{x}.5" y="{by}.5" width="{bw}" height="{bh}" rx="5" fill="{T.PANEL2}" stroke="{T.LINE2}"/>')
        body.append(text(MONO_M, f"/{pg}", cx, by + 19, 10, T.SOFT, anchor="middle"))
        ta = 0.4 + i * 1.15
        mo.append(f'<rect x="{x}" y="{by}" width="{bw+1}" height="{bh+1}" rx="5" fill="{T.BLUE}" fill-opacity=".2" stroke="{T.BLUE_HI}" opacity="0">'
                  f'{tl.linear("opacity", [(ta - .01, 0), (ta + .05, 1), (ta + .9, 0)])}</rect>')
    # packet along the bus with dwell at each drop
    cxs = [bx + i * (bw + gap) + bw / 2 for i in range(5)]
    pts = [(0, cxs[0])]
    for i, cx in enumerate(cxs):
        ta = 0.4 + i * 1.15
        if i:
            pts.append((ta, cx))
        pts.append((ta + 0.6, cx))
    mo.append(f'<circle r="3.5" cy="{bus_y}" fill="{T.ICE}">{tl.linear("cx", [(t, f(v)) for t, v in pts], spline=None)}'
              f'{tl.linear("opacity", [(6.3, 1), (6.4, 0), (6.9, 0), (7.0, 1)])}</circle>')
    body.append(f'<rect x="{W-64}" y="22" width="40" height="40" rx="8" fill="#0E1830" stroke="{T.BLUE}"/>')
    body.append(f'<path d="M{W-52} 50l16-16m-11 0h11v11" stroke="{T.BLUE_HI}" stroke-width="2" stroke-linecap="round"/>')
    content = "".join(body) + f'<g class="mo">{"".join(mo)}</g>'
    return svg(W, H, "Portfolio: sanjogsantra.netlify.app", "Portfolio website with projects, writing, research and about pages.",
               content, "".join(defs))


def writing():
    W, H, U = 490, 176, "w"
    defs = [surface_defs(U, glow=(1.0, 0.0), glow_col=T.VIOLET), clip_def(U, W, H)]
    body = [panel(U, W, H, marks=False)]
    mo = []
    body.append(text(MONO_M, "TECHNICAL WRITING", 24, 34, 10, T.VIOLET_HI, track=1.6))
    body.append(text(MONO_M, "2 articles · Dec 2026", W - 24, 34, 10, T.DIM, anchor="end"))
    P = 9.0
    tl = Timeline(P)
    mins = [27, 36]
    for i, a in enumerate(WRITING):
        y = 50 + i * 60
        body.append(f'<rect x="24.5" y="{y}.5" width="{W-49}" height="52" rx="6" fill="{T.PANEL2}" stroke="{T.LINE2}"/>')
        body.append(text(SORA_S, a["title"], 38, y + 22, 14, T.ICE))
        body.append(text(MONO_M, a["meta"], 38, y + 40, 9.5, T.MUTED))
        # reading-time bar (length proportional to minutes)
        bw = 120 * mins[i] / 36
        bx = W - 38 - 120
        body.append(f'<rect x="{bx}" y="{y+34}" width="120" height="4" rx="2" fill="{T.LINE}"/>')
        t0 = 0.5 + i * 4.2
        mo.append(f'<rect x="{bx}" y="{y+34}" height="4" rx="2" fill="{T.VIOLET_HI}" width="0">'
                  f'{tl.linear("width", [(t0, 0), (t0 + 2.4, f(bw)), (t0 + 3.6, f(bw)), (t0 + 3.9, 0)], spline=None)}</rect>')
        mo.append(f'<rect x="24" y="{y}" width="{W-48}" height="53" rx="6" fill="{T.VIOLET}" fill-opacity=".1" stroke="{T.VIOLET_HI}" opacity="0">'
                  f'{tl.linear("opacity", [(t0 - .01, 0), (t0 + .2, 1), (t0 + 3.6, 1), (t0 + 3.9, 0)])}</rect>')
        body.append(text(MONO_M, f"{mins[i]} min", bx - 8, y + 39, 9, T.DIM, anchor="end"))
    content = "".join(body) + f'<g class="mo">{"".join(mo)}</g>'
    return svg(W, H, "Technical writing", "Articles: " + "; ".join(f'{a["title"]}: {a["sub"]}' for a in WRITING) + ".",
               content, "".join(defs))


def glyph(key, cx, cy):
    c = T.ICE
    if key == "github":
        return (f'<path d="M{cx-9} {cy-3}l4-6 4 3h2l4-3 4 6M{cx-9} {cy-3}v5c0 4 4 7 9 7s9-3 9-7v-5" stroke="{c}" stroke-width="1.6" stroke-linejoin="round"/>'
                f'<path d="M{cx-4} {cy+2}v.5M{cx+4} {cy+2}v.5" stroke="{c}" stroke-width="2.2" stroke-linecap="round"/>')
    if key == "linkedin":
        return text(SORA_B, "in", cx, cy + 6, 17, c, anchor="middle")
    if key == "x":
        return f'<path d="M{cx-7} {cy-8}l14 16M{cx+7} {cy-8}l-14 16" stroke="{c}" stroke-width="2" stroke-linecap="round"/>'
    return (f'<rect x="{cx-9}" y="{cy-7}" width="18" height="14" rx="2" stroke="{c}" stroke-width="1.6"/>'
            f'<path d="M{cx-9} {cy-6}l9 7 9-7" stroke="{c}" stroke-width="1.6" stroke-linejoin="round"/>')


def tile(i, key, label, handle):
    W, H, U = 240, 92, "c"
    defs = [surface_defs(U, glow=(0.0, 0.0)), clip_def(U, W, H, 10)]
    body = [panel(U, W, H, r=10, seal=False, marks=False)]
    # bond pad with glyph
    body.append(f'<rect x="16.5" y="22.5" width="48" height="48" rx="7" fill="#0E1830" stroke="{T.BLUE}" stroke-opacity=".8"/>')
    body.append(f'<rect x="21.5" y="27.5" width="38" height="38" rx="4" stroke="{T.LINE2}" stroke-dasharray="2 2"/>')
    body.append(glyph(key, 40.5, 46.5))
    body.append(text(SORA_S, label, 80, 44, 16, T.ICE))
    hs = 10.5 if len(handle) < 18 else 9.2
    body.append(text(MONO_M, handle, 80, 62, hs, T.MUTED))
    wire = "M64 34C72 34 72 22 80 22H210"
    body.append(f'<path d="{wire}" stroke="{T.LINE2}" stroke-width="1.2"/>')
    body.append(f'<circle cx="214" cy="22" r="3.5" stroke="{T.VIOLET}"/>')
    per = 3.6 + i * 0.55
    css = (f".bw{{stroke-dasharray:22 400;stroke-dashoffset:22;animation:bw {per:.2f}s cubic-bezier(.45,0,.3,1) infinite}}"
           f"@keyframes bw{{0%{{stroke-dashoffset:22}}45%,100%{{stroke-dashoffset:-176}}}}"
           f".ld{{animation:ld {per:.2f}s ease-out infinite}}@keyframes ld{{0%,40%{{opacity:0}}46%{{opacity:1}}75%,100%{{opacity:0}}}}")
    mo = (f'<path class="bw" d="{wire}" stroke="{T.BLUE_HI}" stroke-width="2" stroke-linecap="round"/>'
          f'<circle class="ld" cx="214" cy="22" r="3.5" fill="{T.VIOLET_HI}"/>')
    body.append(f'<path d="M204 76l8-8m-5 0h5v5" stroke="{T.DIM}" stroke-width="1.4" stroke-linecap="round"/>')
    content = "".join(body) + f'<g class="mo">{mo}</g>'
    return svg(W, H, f"{label}: {handle}", f"{label} link tile ({handle}).", content, "".join(defs), css)


def build():
    out = {"contact-portfolio.svg": portfolio(), "contact-writing.svg": writing()}
    for i, (key, label, handle, _) in enumerate(CONTACT):
        out[f"contact-{key}.svg"] = tile(i, key, label, handle)
    return out
