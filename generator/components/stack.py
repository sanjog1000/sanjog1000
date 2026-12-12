"""Technical stack as a toolchain floorplan: four functional blocks hold the
tools as placed cells. Cells are placed by measured text width (an assert
guards overflow). On load the cells power up in reading order; afterwards a
probe sweeps the die and each cell responds as the probe crosses it, with
primary tools lighting harder than supporting ones."""
import tokens as T
from content import STACK, STACK_HOT
from kit import clip_def, f, panel, surface_defs, svg
from svgtext import MONO_M, SANS_M, SORA_S, text

W, H = 1000, 318
U = "t"
SWEEP = 9.0


def build():
    defs = [surface_defs(U, glow=(0.5, 1.2)), clip_def(U, W, H)]
    body = [panel(U, W, H)]
    body.append(text(MONO_M, "TOOLCHAIN FLOORPLAN", 28, 34, 10, T.MUTED, track=1.6))
    body.append(f'<rect x="760" y="26" width="10" height="10" rx="2" fill="#11204A" stroke="{T.BLUE}"/>')
    body.append(text(MONO_M, "primary", 776, 35, 10, T.SOFT))
    body.append(f'<rect x="850" y="26" width="10" height="10" rx="2" fill="{T.PANEL2}" stroke="{T.LINE2}"/>')
    body.append(text(MONO_M, "working use", 866, 35, 10, T.SOFT))

    blocks = [(24, 50), (508, 50), (24, 182), (508, 182)]
    bw, bh = 468, 116
    css = [
        ".c{animation:pw .5s cubic-bezier(.2,.7,.3,1) both}"
        "@keyframes pw{from{opacity:0;transform:translateY(5px)}}",
        f".g{{opacity:0;animation:gl {SWEEP}s linear infinite}}"
        "@keyframes gl{0%{opacity:0}1.5%{opacity:1}9%{opacity:0}100%{opacity:0}}",
        f".hg{{opacity:0;animation:hg {SWEEP}s linear infinite}}"
        "@keyframes hg{0%{opacity:0}1.5%{opacity:1}22%{opacity:.35}30%{opacity:0}100%{opacity:0}}",
    ]
    cells, glows = [], []
    k = 0
    for (bx, by), (name, items) in zip(blocks, STACK):
        body.append(f'<rect x="{bx}.5" y="{by}.5" width="{bw}" height="{bh}" rx="8" fill="{T.PANEL2}" fill-opacity=".55" stroke="{T.LINE2}"/>')
        body.append(f'<path d="M{bx+14} {by+38}.5H{bx+bw-14}" stroke="{T.LINE}" stroke-dasharray="2 3"/>')
        body.append(f'<rect x="{bx+14}" y="{by+14}" width="6" height="14" fill="{T.BLUE}"/>')
        body.append(text(SORA_S, name.upper(), bx + 28, by + 26, 12.5, T.ICE, track=1.2))
        body.append(text(MONO_M, f"{len(items):02d} cells", bx + bw - 14, by + 26, 9.5, T.DIM, anchor="end"))
        x, y = bx + 14, by + 50
        for it in items:
            w = SANS_M.width(it, 13) + 26
            if x + w > bx + bw - 14:
                x, y = bx + 14, y + 34
            assert y + 26 <= by + bh, f"stack block overflow: {name}"
            hot = it in STACK_HOT
            fill, stroke = ("#11204A", T.BLUE) if hot else (T.PANEL2, T.LINE2)
            delay = 0.15 + k * 0.045
            cell = (f'<g class="c" style="animation-delay:{delay:.2f}s">'
                    f'<rect x="{f(x+.5)}" y="{y}.5" width="{f(w)}" height="26" rx="5" fill="{fill}" stroke="{stroke}"/>'
                    + text(SANS_M, it, x + 13, y + 17.5, 13, T.ICE if hot else T.SOFT) + "</g>")
            cells.append(cell)
            # probe response: delay = when the sweep reaches this cell's centre
            cx = x + w / 2
            pd = (cx - 10) / (W - 20) * SWEEP * 0.62 + 2.4
            cls = "hg" if hot else "g"
            glows.append(f'<rect class="{cls}" style="animation-delay:{pd:.2f}s" x="{f(x)}" y="{y}" width="{f(w+1)}" height="27" rx="5" '
                         f'fill="{T.BLUE}" fill-opacity="{.35 if hot else .14}" stroke="{T.BLUE_HI if hot else T.BLUE}"/>')
            x += w + 8
            k += 1
    # probe line: crosses the die in 62% of the sweep, then rests
    css.append(f".pr{{animation:pr {SWEEP}s cubic-bezier(.45,0,.55,1) 2.4s infinite both;opacity:0}}"
               f"@keyframes pr{{0%{{transform:translateX(0);opacity:0}}3%{{opacity:1}}59%{{opacity:1}}62%,100%{{transform:translateX({W-20}px);opacity:0}}}}")
    defs.append(f'<linearGradient id="pg" x1="0" x2="1"><stop offset="0" stop-color="{T.BLUE}" stop-opacity="0"/>'
                f'<stop offset="1" stop-color="{T.BLUE_HI}" stop-opacity=".35"/></linearGradient>')
    probe = (f'<g class="pr"><rect x="-50" y="46" width="60" height="258" fill="url(#pg)"/>'
             f'<rect x="9" y="46" width="1.5" height="258" fill="{T.ICE}" opacity=".8"/></g>')
    content = ("".join(body) + "".join(cells) + f'<g class="mo">{"".join(glows)}</g>'
               + f'<g clip-path="url(#{U}clip)" class="mo">{probe}</g>')
    desc = "Technical stack. " + ". ".join(f"{n}: {', '.join(i)}" for n, i in STACK) + "."
    return svg(W, H, "Technical stack", desc, content, "".join(defs), "".join(css))
