"""AetherTrace: the genuine render, then a BVH traversal animated in sync
with the node tree. A camera ray is slab-tested against the root AABB,
descends into the hit child, culls the missed subtree, tests the leaf's
primitives, finds the closest hit, then casts a next-event-estimation
shadow ray to an emitter. The tree on the right lights the same nodes in
the same order."""
import tokens as T
from content import PROJECTS, project_number
from kit import Timeline, clip_def, embed_jpeg, f, panel, pill, surface_defs, svg
from svgtext import MONO_M, SANS, SORA_B, SORA_S, text

W, H = 490, 500
U = "a"
P = PROJECTS["aethertrace"]


def build():
    defs = [surface_defs(U, glow=(0.15, 0.0)), clip_def(U, W, H)]
    body = [panel(U, W, H)]
    mo, st = [], []

    p_, pw = pill(MONO_M, P["status"], 24, 24, col=T.BLUE_HI)
    body.append(p_)
    body.append(text(MONO_M, "PROJECT " + project_number("aethertrace"), 24 + pw + 12, 39, 10, T.DIM, track=1.6))
    body.append(text(SORA_B, P["name"], 22, 86, 31, T.ICE))
    body.append(text(SANS, "Monte Carlo light transport with BVH/AABB acceleration,", 24, 110, 13.5, T.MUTED))
    body.append(text(SANS, "NEE + MIS and GGX visible-normal sampling, in C++17/CUDA", 24, 128, 13.5, T.MUTED))

    # genuine render
    iy = 144
    defs.append(f'<clipPath id="ri"><rect x="24" y="{iy}" width="442" height="146" rx="6"/></clipPath>')
    body.append(f'<image x="24" y="{iy}" width="442" height="146" preserveAspectRatio="xMidYMid slice" '
                f'clip-path="url(#ri)" href="{embed_jpeg("aethertrace-final.png", 442, 146, scale=1.45, quality=70)}"/>')
    body.append(f'<rect x="24.5" y="{iy}.5" width="441" height="145" rx="6" stroke="{T.LINE2}"/>')
    body.append(f'<rect x="32" y="{iy+120}" width="166" height="18" rx="3" fill="{T.BG}" fill-opacity=".78"/>')
    body.append(text(MONO_M, "actual render · Tesla T4", 40, iy + 133, 9.5, T.SOFT, track=0.4))
    # render-kernel block sweep: 8x8 thread blocks launch across the frame
    cols = 26
    bw = 442 / cols
    sweep = []
    for c in range(cols):
        tc = 0.3 + c * 0.08
        sweep.append(f'<rect x="{f(24 + c*bw)}" y="{iy}" width="{f(bw)}" height="146" fill="{T.BLUE}" opacity="0">'
                     f'<animate attributeName="opacity" dur="9.7s" repeatCount="indefinite" '
                     f'keyTimes="0;{tc/9.7:.4f};{(tc+0.05)/9.7:.4f};{(tc+0.6)/9.7:.4f};1" values="0;0;.22;0;0"/></rect>')
    body.insert(-2, f'<g class="mo" clip-path="url(#ri)">{"".join(sweep)}</g>')

    # ------------------------------------------------------------ BVH diagram
    dy = 306
    body.append(text(MONO_M, "BVH TRAVERSAL", 24, dy + 10, 9.5, T.DIM, track=1.4))
    body.append(text(MONO_M, "slab test · cull · closest hit · NEE", 466, dy + 10, 9.5, T.DIM, anchor="end"))
    # scene boxes (x, y, w, h); root contains L and R; L contains LL, LR; R contains RL, RR
    B = {
        "root": (30, dy + 22, 286, 112),
        "L": (40, dy + 30, 128, 96),
        "R": (178, dy + 30, 130, 96),
        "LL": (48, dy + 38, 54, 38),
        "LR": (100, dy + 72, 60, 46),
        "RL": (186, dy + 38, 58, 44),
        "RR": (238, dy + 78, 62, 40),
    }
    for k, (x, y, w, h) in B.items():
        dash = '' if k == "root" else ' stroke-dasharray="3 2"'
        body.append(f'<rect x="{x}.5" y="{y}.5" width="{w}" height="{h}" rx="2" stroke="{T.LINE2}"{dash}/>')
    # primitives (triangles) in leaves
    prims = {"LL": [(60, dy + 66), (86, dy + 52)], "LR": [(116, dy + 104), (140, dy + 86)],
             "RL": [(200, dy + 70), (226, dy + 54)], "RR": [(252, dy + 108), (282, dy + 92)]}
    for k, ps in prims.items():
        for x, y in ps:
            body.append(f'<path d="M{x} {y-7}l7 12h-14z" fill="{T.CELL}" stroke="{T.MUTED}" stroke-opacity=".6"/>')
    # light (emitter) and camera
    lx, ly = 326, dy + 44
    body.append(f'<circle cx="{lx}" cy="{ly}" r="5" fill="{T.ICE}"/><circle cx="{lx}" cy="{ly}" r="9" stroke="{T.ICE}" stroke-opacity=".3"/>')
    body.append(f'<path d="M14 {dy+92}m10 0l-10-6v12z" fill="{T.BLUE}"/>')
    # ray path: enters at y, hits a primitive in LR at (140, dy+86)
    hx, hy = 133, dy + 88
    ray = f"M24 {dy+92}L{hx} {hy}"

    DUR = 9.7
    tl = Timeline(DUR)
    seq = [("root", 0.8), ("L", 1.6), ("R", 2.4), ("LL", 3.0), ("LR", 3.6)]
    visited = {"root": T.BLUE_HI, "L": T.BLUE_HI, "R": T.VIOLET, "LL": T.VIOLET, "LR": T.BLUE_HI}
    T_HIT, T_SH, END = 4.4, 5.1, 8.6
    import math
    L = math.hypot(hx - 24, hy - dy - 92)
    mo.append(f'<path d="{ray}" stroke="{T.BLUE_HI}" stroke-width="1.6" stroke-dasharray="{f(L)}" stroke-dashoffset="{f(L)}">'
              f'{tl.linear("stroke-dashoffset", [(0.3, f(L)), (0.8, f(L*0.15)), (3.6, f(L*0.15)), (T_HIT, 0), (END, 0), (END+.3, f(L))])}</path>')
    # extend the ray faintly beyond (what it would travel without acceleration)
    body.append(f'<path d="M{hx} {hy}L316 {dy+82}" stroke="{T.LINE2}" stroke-dasharray="2 3"/>')
    for k, t0 in seq:
        x, y, w, h = B[k]
        col = visited[k]
        culled = col == T.VIOLET
        pts = [(t0 - .01, 0), (t0, 1), (t0 + .5, .55 if not culled else .35), (END, .55 if not culled else .35), (END + .3, 0)]
        fill = f'fill="{T.BLUE}" fill-opacity=".10"' if not culled else 'fill="none"'
        el = (f'<rect x="{x}" y="{y}" width="{w+1}" height="{h+1}" rx="2" stroke="{col}" stroke-width="1.5" {fill}/>')
        if culled:
            el += f'<path d="M{x+w-14} {y+6}l8 8m0-8l-8 8" stroke="{T.VIOLET_HI}" stroke-width="1.5"/>'
        mo.append(f'<g opacity="0">{tl.linear("opacity", pts)}{el}</g>')
        st.append(f'<g opacity="{.55 if not culled else .35}">{el}</g>')
    # hit point + shadow ray
    hit = (f'<circle cx="{hx}" cy="{hy}" r="4" fill="{T.ICE}"/><circle cx="{hx}" cy="{hy}" r="8" stroke="{T.ICE}" stroke-opacity=".5"/>')
    mo.append(f'<g opacity="0">{tl.linear("opacity", [(T_HIT-.01, 0), (T_HIT, 1), (END, 1), (END+.3, 0)])}{hit}</g>')
    st.append(hit)
    sl = math.hypot(lx - hx, ly - hy)
    shadow = f"M{hx} {hy}L{lx} {ly}"
    mo.append(f'<path d="{shadow}" stroke="{T.ICE}" stroke-width="1.2" stroke-dasharray="{f(sl)}" stroke-dashoffset="{f(sl)}">'
              f'{tl.linear("stroke-dashoffset", [(T_SH, f(sl)), (T_SH + .6, 0), (END, 0), (END + .3, f(sl))])}</path>')
    st.append(f'<path d="{shadow}" stroke="{T.ICE}" stroke-width="1.2"/>')
    lab_nee = text(MONO_M, "→ shadow ray to emitter (NEE)", 40, dy + 150, 9, T.ICE)


    # tree mirror
    tx0 = 340
    nodes = {"root": (403, dy + 34), "L": (368, dy + 72), "R": (438, dy + 72),
             "LL": (352, dy + 112), "LR": (384, dy + 112), "RL": (422, dy + 112), "RR": (454, dy + 112)}
    for a, b in (("root", "L"), ("root", "R"), ("L", "LL"), ("L", "LR"), ("R", "RL"), ("R", "RR")):
        (x1, y1), (x2, y2) = nodes[a], nodes[b]
        body.append(f'<path d="M{x1} {y1+7}L{x2} {y2-7}" stroke="{T.LINE2}"/>')
    for k, (x, y) in nodes.items():
        body.append(f'<rect x="{x-14}.5" y="{y-8}.5" width="28" height="16" rx="3" fill="{T.PANEL2}" stroke="{T.LINE2}"/>')
        body.append(text(MONO_M, k.replace("root", "R0"), x, y + 3.5, 8.5, T.MUTED, anchor="middle"))
    for k, t0 in seq:
        x, y = nodes[k]
        col = visited[k]
        el = f'<rect x="{x-14}" y="{y-8}" width="29" height="17" rx="3" fill="{col}" fill-opacity=".3" stroke="{col}"/>'
        mo.append(f'<g opacity="0">{tl.linear("opacity", [(t0-.01, 0), (t0, 1), (END, 1), (END+.3, 0)])}{el}</g>')
        st.append(el)
    body.append(text(MONO_M, "visited", 352, dy + 138, 8.5, T.BLUE_HI))
    body.append(text(MONO_M, "culled", 410, dy + 138, 8.5, T.VIOLET_HI))

    # ------------------------------------------------------------ metrics
    for i, (num, lab) in enumerate(P["metrics"]):
        x = 24 + i * 160
        body.append(text(SORA_S, num, x, 466 - 6, 20, T.ICE))
        body.append(text(MONO_M, lab, x, 478, 9, T.MUTED))
    body.append(text(MONO_M, "89 solids", 466, 460, 11, T.SOFT, anchor="end"))
    body.append(text(MONO_M, "T4 · CUDA 13.0", 466, 478, 9, T.DIM, anchor="end"))

    content = "".join(body) + f'<g class="mo">{"".join(mo)}</g><g class="st">{"".join(st)}</g>'
    desc = ("AetherTrace, a CUDA path tracer. Genuine render of an industrial sci-fi atrium. "
            "Measured on a Tesla T4: 1.467 times faster from Round 7 to Round 8 at 8 samples per pixel, and 54.4 percent lower "
            "MSE at 32 samples per pixel with VNDF sampling. Animation: BVH traversal with slab tests, culling, closest hit "
            "and a next-event-estimation shadow ray.")
    return svg(W, H, "AetherTrace: CUDA path tracer and BVH traversal", desc, content, "".join(defs))
