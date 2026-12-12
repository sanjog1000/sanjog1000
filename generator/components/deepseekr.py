"""DeepSeekr: an HNSW search animated from a real run of the algorithm.

A toy 2-D point set is built into a three-layer navigable small-world graph
at build time; the query is then searched with greedy descent through the
upper layers and a best-first beam (ef) on layer 0. Every hop, candidate
and top-k result in the animation is the output of that search, so the
motion is the algorithm, only at toy scale. In DeepSeekr itself HNSW runs
on the CPU; the CUDA paths are Flat FP16 and IVF-PQ (README).
"""
import heapq
import math
import random

import tokens as T
from content import PROJECTS, project_number
from kit import EASE, Timeline, clip_def, f, panel, pill, show_between, surface_defs, svg
from svgtext import MONO_M, SANS, SORA_B, SORA_S, text

W, H = 1000, 500
U = "d"
P = PROJECTS["deepseekr"]
BASES = [168, 238, 308]            # layer 2, 1, 0 plane tops
PLANE_W, PLANE_H, SKEW = 372, 54, 96
X0 = 52


def proj(u, v, layer):
    return X0 + u * PLANE_W + v * SKEW, BASES[2 - layer] + v * PLANE_H


# ------------------------------------------------------------------ toy index
rnd = random.Random(17)
PTS = []
while len(PTS) < 30:
    u, v = rnd.uniform(0.04, 0.96), rnd.uniform(0.08, 0.92)
    if all((u - a) ** 2 + ((v - b) * 0.6) ** 2 > 0.012 for a, b in PTS):
        PTS.append((u, v))
LEVEL = {0: 2, 7: 2, 15: 2, 24: 2, 3: 1, 11: 1, 14: 1, 19: 1, 22: 1, 26: 1, 9: 1, 17: 1, 5: 1}
LAYER_NODES = {l: [i for i in range(len(PTS)) if LEVEL.get(i, 0) >= l] for l in range(3)}
Q = (0.74, 0.62)
EF, K = 7, 4
ENTRY = 7


def dist(a, b):
    return math.hypot(PTS[a][0] - b[0], (PTS[a][1] - b[1]) * 0.6) if isinstance(b, tuple) else \
        math.hypot(PTS[a][0] - PTS[b][0], (PTS[a][1] - PTS[b][1]) * 0.6)


def neighbours(layer, m=3):
    nodes = LAYER_NODES[layer]
    nb = {i: set() for i in nodes}
    for i in nodes:
        for j in sorted((j for j in nodes if j != i), key=lambda j: dist(i, j))[:m]:
            nb[i].add(j)
            nb[j].add(i)
    return nb


NB = {l: neighbours(l, 2 if l == 2 else 3) for l in range(3)}


def search():
    """returns ordered events: ('hop', layer, a, b), ('drop', layer, node), ('cand', node, d), ('topk', [...])"""
    ev = []
    cur = ENTRY
    for layer in (2, 1):
        improved = True
        while improved:
            improved = False
            best = min(NB[layer][cur], key=lambda j: dist(j, Q))
            if dist(best, Q) < dist(cur, Q):
                ev.append(("hop", layer, cur, best))
                cur = best
                improved = True
        ev.append(("drop", layer, cur))
    # layer 0 beam search (best-first with ef)
    visited = {cur}
    cand = [(dist(cur, Q), cur)]
    res = [(-dist(cur, Q), cur)]
    ev.append(("cand", cur, dist(cur, Q), None))
    while cand:
        d, c = heapq.heappop(cand)
        if d > -res[0][0] and len(res) >= EF:
            break
        for n in sorted(NB[0][c], key=lambda j: dist(j, Q)):
            if n in visited:
                continue
            visited.add(n)
            dn = dist(n, Q)
            if len(res) < EF or dn < -res[0][0]:
                heapq.heappush(cand, (dn, n))
                heapq.heappush(res, (-dn, n))
                ev.append(("cand", n, dn, c))
                if len(res) > EF:
                    heapq.heappop(res)
    top = [n for _, n in sorted((-d, n) for d, n in res)][:K]
    ev.append(("topk", top))
    return ev


EVENTS = search()


def build():
    defs = [surface_defs(U, glow=(0.3, 0.6), glow2=(1.0, 0.0)), clip_def(U, W, H)]
    body = [panel(U, W, H, glow2=True)]
    mo, st = [], []

    # ---------------------------------------------------------------- header
    p_, pw = pill(MONO_M, P["status"], 40, 28, col=T.BLUE_HI)
    body.append(p_)
    body.append(text(MONO_M, "PROJECT " + project_number("deepseekr"), 40 + pw + 14, 43, 10, T.DIM, track=1.6))
    body.append(text(SORA_B, P["name"], 38, 98, 42, T.ICE))
    body.append(text(SANS, P["sub"], 40, 126, 15.5, T.MUTED))
    body.append(text(MONO_M, "github.com/sanjog1000/DeepSeekr", 960, 43, 10, T.DIM, anchor="end", track=0.6))
    body.append(text(MONO_M, "HNSW · IVF-Flat · IVF-PQ · FlatPQ · Flat", 960, 98, 11, T.BLUE_HI, anchor="end"))

    fy0, fy1 = 146, 378
    body.append(f'<rect x="24.5" y="{fy0}.5" width="951" height="{fy1-fy0}" rx="8" fill="{T.BG}" fill-opacity=".45" stroke="{T.LINE2}"/>')
    tab = "HNSW SEARCH · REAL ALGORITHM, TOY 2-D DATA"
    tw = MONO_M.width(tab, 9.5, 1.3) + 20
    body.append(f'<rect x="40" y="{fy0-9}" width="{f(tw)}" height="18" rx="3" fill="{T.PANEL}" stroke="{T.BLUE}" stroke-opacity=".5"/>')
    body.append(text(MONO_M, tab, 50, fy0 + 3.5, 9.5, T.BLUE_HI, track=1.3))

    # ---------------------------------------------------------------- layers
    for layer in (2, 1, 0):
        b = BASES[2 - layer]
        poly = f"M{X0} {b}H{X0+PLANE_W}L{X0+PLANE_W+SKEW} {b+PLANE_H}H{X0+SKEW}Z"
        body.append(f'<path d="{poly}" fill="{T.PANEL2}" fill-opacity=".7" stroke="{T.LINE2}"/>')
        body.append(text(MONO_M, f"L{layer}", X0 + PLANE_W + SKEW + 10, b + PLANE_H - 4, 10, T.MUTED, track=1))
        body.append(text(MONO_M, ["dense", "", "sparse"][layer] if layer != 1 else "", X0 + PLANE_W + SKEW + 10, b + PLANE_H + 9, 8.5, T.DIM))
        # edges
        drawn = set()
        for a, nbs in NB[layer].items():
            for c in nbs:
                if (c, a) in drawn:
                    continue
                drawn.add((a, c))
                x1, y1 = proj(*PTS[a], layer)
                x2, y2 = proj(*PTS[c], layer)
                body.append(f'<path d="M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}" stroke="{T.LINE2}"/>')
        for i in LAYER_NODES[layer]:
            x, y = proj(*PTS[i], layer)
            body.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{3.2 if layer else 2.6}" fill="{T.CELL}" stroke="{T.MUTED}" stroke-opacity=".7"/>')
    # inter-layer links for nodes present in multiple layers
    for i, lv in LEVEL.items():
        for layer in range(lv, 0, -1):
            x1, y1 = proj(*PTS[i], layer)
            x2, y2 = proj(*PTS[i], layer - 1)
            body.append(f'<path d="M{f(x1)} {f(y1+4)}V{f(y2-4)}" stroke="{T.LINE}" stroke-dasharray="1 3"/>')
    # query crosshair on each layer
    for layer in range(3):
        x, y = proj(*Q, layer)
        body.append(f'<g stroke="{T.VIOLET_HI}" stroke-width="1.2"><circle cx="{f(x)}" cy="{f(y)}" r="5"/>'
                    f'<path d="M{f(x-9)} {f(y)}h5M{f(x+4)} {f(y)}h5M{f(x)} {f(y-9)}v5M{f(x)} {f(y+4)}v5"/></g>')
    qx, qy = proj(*Q, 2)
    body.append(text(MONO_M, "query", qx + 10, qy - 6, 9.5, T.VIOLET_HI, track=0.5))

    # ---------------------------------------------------------------- schedule from events
    t = 0.8
    HOP, DROP, CAND = 0.5, 0.45, 0.32
    cur_pts = []                      # cursor (x, y) over time
    x, y = proj(*PTS[ENTRY], 2)
    cur_pts.append((t, (x, y)))
    lit = []                          # (node, layer, t, colour)
    hops = []                         # (layer, a, b, t)
    cands = []                        # (node, dist, parent, t)
    top, t_top = [], 0
    lit.append((ENTRY, 2, t, T.BLUE_HI))
    for e in EVENTS:
        if e[0] == "hop":
            _, layer, a, b = e
            hops.append((layer, a, b, t))
            t += HOP
            cur_pts.append((t, proj(*PTS[b], layer)))
            lit.append((b, layer, t, T.BLUE_HI))
        elif e[0] == "drop":
            _, layer, n = e
            t += 0.15
            cur_pts.append((t, proj(*PTS[n], layer)))
            t += DROP
            cur_pts.append((t, proj(*PTS[n], layer - 1)))
            lit.append((n, layer - 1, t, T.BLUE_HI))
        elif e[0] == "cand":
            _, n, d, parent = e
            if parent is not None:
                hops.append((0, parent, n, t))
            t += CAND
            cands.append((n, d, t))
            lit.append((n, 0, t, T.VIOLET_HI))
        elif e[0] == "topk":
            t += 0.35
            top, t_top = e[1], t
    t_rerank = t_top + 0.2
    t_res = t_rerank + 0.9
    END = t_res + 3.2
    DUR = round(END + 0.4, 2)
    TL = Timeline(DUR)

    # hop edges light (draw-on)
    for layer, a, b, th in hops:
        x1, y1 = proj(*PTS[a], layer)
        x2, y2 = proj(*PTS[b], layer)
        L = math.hypot(x2 - x1, y2 - y1)
        col = T.BLUE_HI if layer else T.VIOLET_HI
        mo.append(f'<path d="M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}" stroke="{col}" stroke-width="1.6" stroke-dasharray="{f(L)}" '
                  f'stroke-dashoffset="{f(L)}">{TL.linear("stroke-dashoffset", [(th, f(L)), (th + (HOP if layer else CAND) * .9, 0), (END, 0), (END + .2, f(L))])}</path>')
        st.append(f'<path d="M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}" stroke="{col}" stroke-width="1.6"/>')
    for n, layer, tl_, col in lit:
        x, y = proj(*PTS[n], layer)
        r = 3.6 if layer else 3.2
        mo.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{col}" opacity="0">'
                  f'{TL.linear("opacity", [(tl_ - .01, 0), (tl_, 1), (END, 1), (END + .2, 0)])}</circle>')
        st.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="{col}"/>')
    # cursor
    xs = [(tt, f(p[0])) for tt, p in cur_pts]
    ys = [(tt, f(p[1])) for tt, p in cur_pts]
    t_cur_end = cur_pts[-1][0]
    mo.append(f'<g opacity="0">{TL.linear("opacity", [(0.6, 0), (0.8, 1), (t_cur_end + 0.3, 1), (t_cur_end + 0.6, 0)])}'
              f'<circle r="9" fill="{T.BLUE}" fill-opacity=".25" stroke="{T.BLUE_HI}">{TL.linear("cx", xs)}{TL.linear("cy", ys)}</circle></g>')
    # top-k rings with rank labels
    for rank, n in enumerate(top):
        x, y = proj(*PTS[n], 0)
        g = (f'<circle cx="{f(x)}" cy="{f(y)}" r="7.5" stroke="{T.ICE}" stroke-width="1.5"/>'
             f'<circle cx="{f(x)}" cy="{f(y)}" r="3.4" fill="{T.ICE}"/>'
             + text(MONO_M, str(rank + 1), x + 9, y - 6, 9, T.ICE))
        mo.append(f'<g opacity="0">{TL.linear("opacity", [(t_top + rank * .12, 0), (t_top + rank * .12 + .15, 1), (END, 1), (END + .2, 0)])}{g}</g>')
        st.append(g)
    # stage label above layers
    stages = [("GREEDY DESCENT  L2 → L1", 0.8, hops[0][3] if False else None)]
    t_l0 = next(tt for n, layer, tt, c in lit if layer == 0)
    for lab, a, b in (("GREEDY DESCENT · UPPER LAYERS", 0.8, t_l0), (f"BEAM SEARCH · ef = {EF}", t_l0, t_top),
                      (f"TOP-{K} SELECTED", t_top, END)):
        g = text(MONO_M, lab, 52 + 0, 160 + 0, 9.5, T.BLUE_HI, track=1.2) if False else \
            text(MONO_M, lab, X0 + PLANE_W + SKEW, 160, 9.5, T.BLUE_HI, anchor="end", track=1.2)
        mo.append(show_between(TL, a, b, g))
    st.append(text(MONO_M, f"TOP-{K} SELECTED", X0 + PLANE_W + SKEW, 160, 9.5, T.BLUE_HI, anchor="end", track=1.2))

    # ---------------------------------------------------------------- right: candidate pipeline
    rx0, rx1 = 600, 958
    body.append(text(MONO_M, "CANDIDATES", rx0, 170, 9.5, T.DIM, track=1.4))
    body.append(text(MONO_M, "distance to query", rx1, 170, 9.5, T.DIM, anchor="end"))
    maxd = max(d for _, d, _ in cands) or 1
    for i, (n, d, tc) in enumerate(cands[:11]):
        y = 179 + i * 14
        intop = n in top
        bw = 150 * (1 - d / maxd * 0.85)
        col = T.BLUE if intop else T.VIOLET
        row = (f'<rect x="{rx0}.5" y="{y}.5" width="{rx1-rx0}" height="12" rx="3" fill="{T.PANEL2}" stroke="{T.LINE}"/>'
               + text(MONO_M, f"node {n:02d}", rx0 + 8, y + 9.5, 9, T.SOFT)
               + text(MONO_M, f"{d:.3f}", rx0 + 110, y + 9.5, 9, T.MUTED)
               + f'<rect x="{rx0+170}" y="{y+3}" width="{f(bw)}" height="6" rx="2" fill="{col}" fill-opacity=".75"/>')
        mo.append(f'<g opacity="0">{TL.linear("opacity", [(tc - .01, 0), (tc + .12, 1), (END, 1), (END + .2, 0)])}{row}</g>')
        st.append(row)
        if intop:
            mark = f'<rect x="{rx0}" y="{y}" width="{rx1-rx0+1}" height="13" rx="3" stroke="{T.BLUE_HI}"/>'
            mo.append(f'<g opacity="0">{TL.linear("opacity", [(t_top, 0), (t_top + .2, 1), (END, 1), (END + .2, 0)])}{mark}</g>')
            st.append(mark)
    # pipeline stages
    stg = [("EXACT RERANK", "FP16 cosine"), ("HYBRID FUSION", "BM25 + RRF"), ("RESULTS", f"top-{K} ids")]
    sy = 340
    sw = (rx1 - rx0 - 16) / 3
    for i, (a, b) in enumerate(stg):
        x = rx0 + i * (sw + 8)
        body.append(f'<rect x="{f(x)}" y="{sy}.5" width="{f(sw)}" height="32" rx="5" fill="{T.PANEL2}" stroke="{T.LINE2}"/>')
        body.append(text(MONO_M, a, x + 9, sy + 14, 9, T.SOFT, track=1))
        body.append(text(MONO_M, b, x + 9, sy + 27, 9, T.DIM))
        if i:
            body.append(f'<path d="M{f(x-8)} {sy+16}H{f(x)}" stroke="{T.LINE2}"/>')
        ta = t_rerank + i * 0.35
        hl = f'<rect x="{f(x)}" y="{sy}" width="{f(sw+1)}" height="33" rx="5" fill="{T.BLUE}" fill-opacity=".16" stroke="{T.BLUE_HI}"/>'
        mo.append(f'<g opacity="0">{TL.linear("opacity", [(ta - .01, 0), (ta + .1, 1), (END, 1), (END + .2, 0)])}{hl}</g>')
        st.append(hl)
    body.append(text(MONO_M, "HNSW runs on CPU · CUDA paths: Flat FP16, IVF-PQ", rx0, 330 - 4, 9, T.DIM)) if False else None

    # ---------------------------------------------------------------- metrics
    for i, (num, lab, cond) in enumerate(P["metrics"]):
        x = 40 + i * 312
        body.append(text(SORA_S, num, x, 414, 24, T.ICE))
        body.append(text(MONO_M, lab, x, 434, 10, T.SOFT, track=0.3))
        body.append(text(MONO_M, cond, x, 449, 9.5, T.DIM))
    body.append(f'<path d="M40 462.5H960" stroke="{T.LINE}"/>')
    body.append(text(MONO_M, P["stack"], 40, 484, 11, T.DIM))
    body.append(text(MONO_M, P["caveat"], 960, 484, 11, T.DIM, anchor="end"))

    content = "".join(x for x in body if x) + f'<g class="mo">{"".join(mo)}</g><g class="st">{"".join(st)}</g>'
    desc = ("DeepSeekr. " + P["sub"] + ". Measured against FAISS 1.16.1: " + "; ".join(f"{a} {b} ({c})" for a, b, c in P["metrics"]) + ". " + P["caveat"]
            + ". Animation: an HNSW search descends sparse layers greedily, runs a beam search on the dense layer, "
            "selects the top results and passes them through reranking and hybrid fusion.")
    return svg(W, H, "DeepSeekr: ANN search and retrieval", desc, content, "".join(defs))
