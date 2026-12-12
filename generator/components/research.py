"""Research interests as an interconnect mesh. Nine concept nodes sit in
three layers (hardware, kernels and systems, applications) on a closed ring
interconnect: the upper lane runs left to right between the first two layers,
the lower lane returns right to left above the application layer. Packets
circulate the ring and each node's port lights as a packet passes its stub, so
the concepts read as one connected system. A side panel lists current focus,
with each line written in by a moving cursor bar."""
import tokens as T
from content import FOCUS, RESEARCH
from kit import EASE, Timeline, clip_def, f, panel, surface_defs, svg
from svgtext import MONO_M, SANS, SORA_S, text

W, H = 1000, 378
U = "r"


def _wrap(font, s, size, width):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if font.width((cur + " " + w).strip(), size) > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + [cur]


def build():
    defs = [surface_defs(U, glow=(0.35, 0.5), glow_col=T.VIOLET), clip_def(U, W, H)]
    body = [panel(U, W, H)]
    mo = []
    body.append(text(MONO_M, "INTERCONNECT · RESEARCH INTERESTS", 28, 34, 10, T.MUTED, track=1.6))
    body.append(text(MONO_M, "HW · KERNELS + SYSTEMS · APPLICATIONS", 704, 34, 9.5, T.DIM, anchor="end", track=1.2))

    nw, nh = 196, 74
    cols = [36, 264, 492]
    rows = [54, 166, 278]
    LANE = [rows[0] + nh + (rows[1] - rows[0] - nh) / 2, rows[1] + nh + (rows[2] - rows[1] - nh) / 2]
    bx0, bx1 = 24, 704
    ring = f"M{bx0} {f(LANE[0])}H{bx1}V{f(LANE[1])}H{bx0}Z"
    L = 2 * (bx1 - bx0) + 2 * (LANE[1] - LANE[0])
    # stubs: layer 0 drops and layer 1 rises into the upper lane; layer 2 rises into the lower lane
    stubs = []
    for i in range(9):
        c, r = i % 3, i // 3
        x, y = cols[c], rows[r]
        sx = x + nw / 2 + (-30 if r == 0 else 30 if r == 1 else 0)
        if r == 2:
            ye, lane, d = y, LANE[1], (bx1 - bx0) + (LANE[1] - LANE[0]) + (bx1 - sx)
        else:
            ye, lane, d = (y + nh if r == 0 else y), LANE[0], sx - bx0
        stubs.append((sx, ye, lane, d))
    body.append(f'<path d="{ring}" stroke="{T.LINE2}" stroke-width="2"/>')
    body.append(f'<path d="{"".join(f"M{f(sx)} {ye}V{f(ln)}" for sx, ye, ln, _ in stubs)}" stroke="{T.LINE2}" stroke-width="1.5"/>')
    body.append("".join(f'<circle cx="{f(sx)}" cy="{f(ln)}" r="3" fill="{T.PANEL}" stroke="{T.BLUE}"/>' for sx, _, ln, _ in stubs))
    for cx in (bx0, bx1):
        for cy in LANE:
            body.append(f'<rect x="{cx-5}" y="{f(cy-5)}" width="10" height="10" rx="2" fill="{T.PANEL}" stroke="{T.VIOLET}"/>')
    css = (".rf{stroke-dasharray:2 10;animation:rf 1.4s linear infinite}@keyframes rf{to{stroke-dashoffset:-24}}")
    mo.append(f'<path class="rf" d="{ring}" stroke="{T.BLUE}" stroke-opacity=".55" stroke-width="2"/>')
    NP = 4
    P = round(L / 90 / NP, 2) * NP          # about 90 px/s, a whole number of packet gaps
    under = []
    for k in range(NP):
        col = T.VIOLET_HI if k % 2 else T.BLUE_HI
        under.append(f'<g><circle r="9" fill="{col}" fill-opacity=".2"/><circle r="3.4" fill="{col}"/>'
                     f'<animateMotion dur="{f(P)}s" begin="{-k*P/NP:.2f}s" repeatCount="indefinite" path="{ring}"/></g>')
    nodes = []
    p3 = P / NP
    tl3 = Timeline(p3)
    for i, (title, q) in enumerate(RESEARCH):
        x, y = cols[i % 3], rows[i // 3]
        nodes.append(f'<rect x="{x}.5" y="{y}.5" width="{nw}" height="{nh}" rx="7" fill="{T.PANEL2}" stroke="{T.LINE2}"/>')
        ts = 12
        while SORA_S.width(title, ts, 0.6) > nw - 28:
            ts -= 0.5
        nodes.append(text(SORA_S, title, x + 14, y + 24, ts, T.ICE, track=0.6))
        for j, ln in enumerate(_wrap(SANS, q, 11.5, nw - 28)[:2]):
            nodes.append(text(SANS, ln, x + 14, y + 44 + j * 16, 11.5, T.MUTED))
        sx, ye, ln_y, d = stubs[i]
        ph = (d / L * P) % p3
        a, b = ph, ph + 1.1
        if b <= p3:
            pts = [(0, 0), (a, 0), (a + .05, 1), (b, 0)]
        else:
            r_ = (b - p3) / 1.1
            pts = [(0, f(r_)), (b - p3, 0), (a, 0), (a + .05, 1), (p3, f(r_))]
        glow = (f'<rect x="{x}" y="{y}" width="{nw+1}" height="{nh+1}" rx="7" fill="{T.BLUE}" fill-opacity=".09" stroke="{T.BLUE_HI}" stroke-opacity=".8"/>'
                f'<path d="M{f(sx)} {ye}V{f(ln_y)}" stroke="{T.BLUE_HI}" stroke-width="1.5"/>')
        mo.append(f'<g opacity="0">{tl3.linear("opacity", pts)}{glow}</g>')
    # right panel: current focus + reading
    px0 = 728
    body.append(f'<rect x="{px0}.5" y="50.5" width="248" height="{H-68}" rx="8" fill="{T.BG}" fill-opacity=".55" stroke="{T.LINE2}"/>')
    body.append(text(MONO_M, "CURRENT FOCUS", px0 + 16, 74, 9.5, T.BLUE_HI, track=1.4))
    FT = 14.0
    ftl = Timeline(FT)
    y = 102
    for i, item in enumerate(FOCUS):
        words, lines, cur = item.split(), [], ""
        for w in words:
            if SANS.width((cur + " " + w).strip(), 13) > 200:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        body.append(f'<rect x="{px0+16}" y="{y-9}" width="6" height="6" fill="{T.BLUE}"/>')
        for j, ln in enumerate(lines):
            body.append(text(SANS, ln, px0 + 30, y + j * 17, 13, T.SOFT))
        # write-in cursor bar sweeping each item in turn
        t0 = 0.6 + i * 1.2
        h = 17 * len(lines)
        mo.append(f'<rect x="{px0+12}" y="{y-14}" width="226" height="{h+4}" rx="3" fill="{T.BLUE}" fill-opacity=".10" opacity="0">'
                  f'{ftl.linear("opacity", [(t0 - .01, 0), (t0, 1), (t0 + 1.0, 1), (t0 + 1.4, 0)])}</rect>')
        y += h + 16
    body.append(f'<path d="M{px0+16} {y-4}.5H{px0+232}" stroke="{T.LINE}"/>')
    body.append(text(MONO_M, "READING", px0 + 16, y + 16, 9.5, T.VIOLET_HI, track=1.4))
    body.append(text(SANS, "Programming Massively", px0 + 16, y + 36, 13, T.ICE))
    body.append(text(SANS, "Parallel Processors", px0 + 16, y + 53, 13, T.ICE))

    content = (("".join(body)) + f'<g class="mo">{"".join(under)}</g>' + "".join(nodes)
               + f'<g class="mo">{"".join(mo)}</g>')
    desc = ("Research interests: " + "; ".join(f"{a.lower()} ({b})" for a, b in RESEARCH) + ". Current focus: "
            + "; ".join(FOCUS) + ". Reading Programming Massively Parallel Processors.")
    return svg(W, H, "Research interests", desc, content, "".join(defs), css)
