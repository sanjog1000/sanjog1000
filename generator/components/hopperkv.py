"""HopperKV: conceptual decode-step dataflow for a paged KV cache.

Each decode step on one clock:
  1. the token counter advances and the QKV projection (a GEMM, planned to
     come from gemm-foundry) fires;
  2. k,v travel to the next free slot: through the block table into a
     non-contiguous physical page. When the last page is full a page is
     taken from the free list and a block-table row is added;
  3. q gathers keys page by page in block-table order; raw scores appear
     per page, then softmax renormalises them and the output lights.
Four steps grow the sequence from 6 to 10 tokens, then the cycle resets.
The dataflow is schematic (labelled as such): it explains the paged-KV decode
idea and is not a profiled trace. Status rows separate what is validated on
A100 from ongoing work and future Hopper-specific paths.
"""
import math
import random

import tokens as T
from content import PROJECTS, project_number
from kit import EASE, Timeline, clip_def, f, panel, pill, show_between, surface_defs, svg
from svgtext import MONO, MONO_M, SANS, SORA_B, SORA_S, text

W, H = 1000, 486
U = "k"
P = PROJECTS["hopperkv"]

# pages: 4 x 3 grid, P = row*4+col
PX0, PY0, PW, PH, PG = 392, 186, 50, 44, 7
SEQ_PAGES = [5, 2, 9]          # block table order
OTHER = {0: 4, 3: 3, 7: 4, 10: 2, 6: 1}   # pages owned by other sequences: filled slots
STEP, START, NSTEP = 3.4, 0.6, 4
DUR = round(START + STEP * NSTEP + 1.0, 2)
TL = Timeline(DUR)
BASE_X, BASE_Y = 652, 318      # score bars baseline


def page_xy(p):
    return PX0 + (p % 4) * (PW + PG), PY0 + (p // 4) * (PH + PG)


def slot_xy(p, k):
    x, y = page_xy(p)
    return x + 5 + k * 11, y + 20


def tok_page(j):
    return SEQ_PAGES[j // 4], j % 4


_rnd = random.Random(42)
RAW = [_rnd.uniform(14, 58) for _ in range(10)]
RAW[3], RAW[8] = 62, 56      # two tokens the query attends to strongly


def build():
    defs = [surface_defs(U, glow=(0.9, 0.05), glow_col=T.VIOLET, glow2=(0.1, 0.9), glow2_col=T.BLUE),
            clip_def(U, W, H)]
    body = [panel(U, W, H, glow2=True)]
    mo, st = [], []

    # ---------------------------------------------------------------- header
    p_, pw = pill(MONO_M, P["status"], 40, 28, col=T.VIOLET_HI, fill="#160F2A")
    body.append(p_)
    body.append(text(MONO_M, "PROJECT " + project_number("hopperkv"), 40 + pw + 14, 43, 10, T.DIM, track=1.6))
    body.append(text(SORA_B, P["name"], 38, 98, 42, T.ICE))
    body.append(text(SANS, P["sub"], 40, 126, 15.5, T.MUTED))
    body.append(text(MONO_M, "github.com/sanjog1000/hopper-weave", 960, 43, 10, T.DIM, anchor="end", track=0.6))
    body.append(text(MONO_M, "validated: NVIDIA A100 · target: NVIDIA Hopper", 960, 98, 11, T.MUTED, anchor="end"))

    # ---------------------------------------------------------------- frame
    fy0, fy1 = 150, 362
    body.append(f'<rect x="24.5" y="{fy0}.5" width="951" height="{fy1-fy0}" rx="8" fill="{T.BG}" fill-opacity=".45" '
                f'stroke="{T.VIOLET}" stroke-opacity=".55" stroke-dasharray="5 4"/>')
    tab = "SCHEMATIC DECODE DATAFLOW · ILLUSTRATIVE, NOT A PROFILED TRACE"
    tw = MONO_M.width(tab, 9.5, 1.3) + 20
    body.append(f'<rect x="40" y="{fy0-9}" width="{f(tw)}" height="18" rx="3" fill="{T.PANEL}" stroke="{T.VIOLET}" '
                f'stroke-opacity=".55"/>')
    body.append(text(MONO_M, tab, 50, fy0 + 3.5, 9.5, T.VIOLET_HI, track=1.3))

    # ---------------------------------------------------------------- column A: decode
    body.append(text(MONO_M, "DECODE STEP", 44, 182, 9.5, T.DIM, track=1.4))
    body.append(f'<rect x="44.5" y="190.5" width="180" height="42" rx="6" fill="{T.PANEL2}" stroke="{T.LINE2}"/>')
    body.append(text(MONO_M, "new token", 58, 216, 11, T.MUTED))
    for s in range(NSTEP + 1):
        n = 6 + s
        lab = text(SORA_S, f"t = {n:02d}", 210, 218, 17, T.ICE, anchor="end")
        if s == 0:
            ev = [(START, 0), (DUR - 0.6, 1)]
            mo.append(f'<g>{TL.discrete("opacity", ev, 1)}{lab}</g>')
        else:
            t0 = START + (s - 1) * STEP
            t1 = START + s * STEP if s < NSTEP else DUR - 0.6
            mo.append(show_between(TL, t0, t1, lab))
        if s == NSTEP:
            st.append(lab)
    # arrow + QKV block
    body.append(f'<path d="M134 233V248" stroke="{T.LINE2}" stroke-width="1.5"/><path d="M130 244l4 5 4-5" stroke="{T.LINE2}" stroke-width="1.5"/>')
    body.append(f'<rect x="44.5" y="252.5" width="180" height="50" rx="6" fill="{T.PANEL2}" stroke="{T.LINE2}"/>')
    body.append(text(SORA_S, "QKV PROJECTION", 58, 274, 12.5, T.ICE, track=0.5))
    body.append(text(MONO_M, "GEMM kernel", 58, 292, 10, T.MUTED))
    # q and kv chips
    body.append(f'<rect x="44.5" y="314.5" width="84" height="30" rx="5" fill="#0E1830" stroke="{T.BLUE}" stroke-opacity=".7"/>')
    body.append(text(SORA_S, "q", 86, 334, 13, T.BLUE_HI, anchor="middle"))
    body.append(f'<rect x="140.5" y="314.5" width="84" height="30" rx="5" fill="#160F2A" stroke="{T.VIOLET}" stroke-opacity=".7"/>')
    body.append(text(SORA_S, "k, v", 182, 334, 13, T.VIOLET_HI, anchor="middle"))

    # ---------------------------------------------------------------- column B: block table + pages
    body.append(text(MONO_M, "BLOCK TABLE", 256, 182, 9.5, T.DIM, track=1.4))
    body.append(text(MONO_M, "PHYSICAL KV PAGES · HBM", PX0, 182, 9.5, T.DIM, track=1.4))
    rows_y = [190, 218, 246]
    for i, p in enumerate(SEQ_PAGES):
        y = rows_y[i]
        row = (f'<rect x="256.5" y="{y}.5" width="112" height="22" rx="4" fill="{T.PANEL2}" stroke="{T.LINE2}"/>'
               + text(MONO_M, f"L{i}", 268, y + 15, 10.5, T.SOFT) + text(MONO_M, "→", 300, y + 15, 10.5, T.DIM)
               + text(MONO_M, f"P{p}", 330, y + 15, 10.5, T.VIOLET_HI))
        if i < 2:
            body.append(row)
        else:
            t_alloc = START + 2 * STEP + 0.45
            mo.append(show_between(TL, t_alloc, DUR - 0.6, row))
            st.append(row)
    body.append(text(MONO_M, "logical → physical", 256, 292, 9.5, T.DIM))
    body.append(text(MONO_M, "page = 4 tokens", 256, 306, 9.5, T.DIM))
    body.append(text(MONO_M, "free list → P9", 256, 320, 9.5, T.DIM))

    for p in range(12):
        x, y = page_xy(p)
        mine = p in SEQ_PAGES
        body.append(f'<rect x="{x}.5" y="{y}.5" width="{PW}" height="{PH}" rx="4" fill="{T.PANEL2}" '
                    f'stroke="{T.VIOLET if mine else T.LINE2}" stroke-opacity="{.8 if mine else 1}"/>')
        body.append(text(MONO_M, f"P{p}", x + 6, y + 13, 8.5, T.VIOLET_HI if mine else T.DIM, track=0.5))
        for k in range(4):
            sx, sy = slot_xy(p, k)
            body.append(f'<rect x="{sx}.5" y="{sy}.5" width="8" height="17" rx="1.5" fill="{T.BG}" stroke="{T.LINE2}"/>')
            if OTHER.get(p, 0) > k:
                body.append(f'<rect x="{sx+1}" y="{sy+1}" width="7" height="16" rx="1" fill="{T.VIOLET_DEEP}" fill-opacity=".55"/>')
    body.append(f'<rect x="{PX0}" y="341" width="8" height="8" rx="1" fill="{T.VIOLET_DEEP}" fill-opacity=".7"/>')
    body.append(text(MONO_M, "other sequences", PX0 + 14, 349, 9.5, T.DIM))
    body.append(f'<rect x="{PX0+118}" y="341" width="8" height="8" rx="1" fill="{T.VIOLET}"/>')
    body.append(text(MONO_M, "this sequence", PX0 + 132, 349, 9.5, T.DIM))

    # slot fills for this sequence (initial 6 + 4 written)
    for j in range(10):
        p, k = tok_page(j)
        sx, sy = slot_xy(p, k)
        r = f'<rect x="{sx+1}" y="{sy+1}" width="7" height="16" rx="1" fill="{T.VIOLET}"'
        if j < 6:
            body.append(r + "/>")
        else:
            s = j - 6
            t_w = START + s * STEP + 1.25
            mo.append(r + f' opacity="0">{TL.linear("opacity", [(t_w - .01, 0), (t_w, 1), (DUR - 0.6, 1), (DUR - 0.3, 0)])}</rect>')
            mo.append(f'<rect x="{sx-2}" y="{sy-2}" width="13" height="23" rx="2" stroke="{T.ICE}" opacity="0">'
                      f'{TL.linear("opacity", [(t_w - .01, 0), (t_w, 1), (t_w + .6, 0)])}</rect>')
            st.append(r + "/>")
    # free-list allocation flash on P9
    x9, y9 = page_xy(9)
    ta = START + 2 * STEP + 0.25
    mo.append(f'<rect x="{x9-3}" y="{y9-3}" width="{PW+7}" height="{PH+7}" rx="6" stroke="{T.VIOLET_HI}" stroke-width="1.5" '
              f'fill="{T.VIOLET}" fill-opacity=".15" opacity="0">'
              f'{TL.linear("opacity", [(ta - .01, 0), (ta, 1), (ta + .25, .3), (ta + .45, 1), (ta + 1.0, 0)])}</rect>')

    # kv write packets and q packets
    for s in range(NSTEP):
        t0 = START + s * STEP
        j = 6 + s
        p, k = tok_page(j)
        sx, sy = slot_xy(p, k)
        gap_x = page_xy(p)[0] - 3.5
        route = f"M224 329H240V356H{f(gap_x)}V{sy+8}H{sx+4}"
        kt = TL.kt(0, t0 + 0.55, t0 + 1.25, DUR)
        mo.append(f'<g opacity="0">{TL.discrete("opacity", [(t0 + .55, 1), (t0 + 1.25, 0)], 0)}'
                  f'<circle r="7" fill="{T.VIOLET}" fill-opacity=".3"/><circle r="3" fill="{T.VIOLET_HI}"/>'
                  f'<animateMotion dur="{f(DUR)}s" repeatCount="indefinite" path="{route}" keyPoints="0;0;1;1" '
                  f'keyTimes="{kt}" calcMode="spline" keySplines="0 0 1 1;{EASE};0 0 1 1"/></g>')
        qroute = "M86 345V356H236"
        # q waits at the attention unit: drawn as a lit q chip there
    # bus traces
    body.append(f'<path d="M224 329H240V356H{PX0+4*(PW+PG)-PG}" stroke="{T.TRACE}" stroke-width="1.5"/>')
    body.append(f'<path d="M86 345V356H240" stroke="{T.TRACE}" stroke-width="1.5"/>')
    body.append(f'<path d="M{PX0+4*(PW+PG)-PG} 356H{BASE_X-12}V{BASE_Y-60}" stroke="{T.TRACE}" stroke-width="1.5"/>')
    # QKV flash, q/kv chip flashes
    pts_g, pts_q, pts_kv = [], [], []
    for s in range(NSTEP):
        t0 = START + s * STEP
        pts_g += [(t0 + .05, 0), (t0 + .12, 1), (t0 + .6, 0)]
        pts_q += [(t0 + .45, 0), (t0 + .55, 1), (t0 + 2.9, 1), (t0 + 3.2, 0)]
        pts_kv += [(t0 + .45, 0), (t0 + .55, 1), (t0 + 1.3, 0)]
    mo.append(f'<rect x="44" y="252" width="181" height="51" rx="6" fill="{T.BLUE}" fill-opacity=".16" stroke="{T.BLUE_HI}" opacity="0">'
              f'{TL.linear("opacity", pts_g)}</rect>')
    mo.append(f'<rect x="44" y="314" width="85" height="31" rx="5" fill="{T.BLUE}" fill-opacity=".22" stroke="{T.BLUE_HI}" opacity="0">'
              f'{TL.linear("opacity", pts_q)}</rect>')
    mo.append(f'<rect x="140" y="314" width="85" height="31" rx="5" fill="{T.VIOLET}" fill-opacity=".22" stroke="{T.VIOLET_HI}" opacity="0">'
              f'{TL.linear("opacity", pts_kv)}</rect>')
    # q route pulse to attention (dash flow during scan)
    css = [".qf{stroke-dasharray:4 8;animation:qf .9s linear infinite}@keyframes qf{to{stroke-dashoffset:-24}}"]
    q_full = f"M86 345V356H{PX0+4*(PW+PG)-PG}H{BASE_X-12}V{BASE_Y-60}"
    mo.append(f'<path class="qf" d="{q_full}" stroke="{T.BLUE_HI}" stroke-width="1.5" opacity="0">'
              f'{TL.linear("opacity", [x for s in range(NSTEP) for x in ((START+s*STEP+.5, 0), (START+s*STEP+.6, 1), (START+s*STEP+2.6, 1), (START+s*STEP+2.8, 0))])}</path>')

    # ---------------------------------------------------------------- column C: attention
    body.append(text(MONO_M, "ATTENTION", BASE_X - 10, 182, 9.5, T.DIM, track=1.4))
    body.append(text(MONO_M, "q·k  →  softmax  →  p·v", 958, 182, 9.5, T.MUTED, anchor="end"))
    body.append(f'<path d="M{BASE_X-6} {BASE_Y}.5H{BASE_X+10*28+2}" stroke="{T.LINE2}"/>')
    for j in range(10):
        bx = BASE_X + j * 28
        body.append(text(MONO_M, f"{j}", bx + 9, BASE_Y + 14, 8.5, T.DIM, anchor="middle"))
    softmax = [math.exp(r / 10) for r in RAW]
    # bars: grow per page during the gather, then renormalise
    for j in range(10):
        bx = BASE_X + j * 28
        pts_h, pts_c = [], []
        first_step = max(0, j - 5)          # token j exists from this step on
        for s in range(NSTEP):
            if j >= 7 + s:
                continue
            t0 = START + s * STEP
            n = 7 + s
            pg = j // 4
            ts = t0 + 1.35 + pg * 0.42
            tot = sum(softmax[:n])
            hp = 74 * (softmax[j] / tot) / max(softmax[i] / tot for i in range(n))
            hp = max(hp, 2)
            hr = RAW[j] * 0.8
            pts_h += [(ts, 0), (ts + .25, f(hr)), (t0 + 2.6, f(hr)), (t0 + 2.95, f(hp)), (t0 + 3.15, f(hp)), (t0 + 3.3, 0)]
            pts_c += [(t0 + 2.6, 0), (t0 + 2.95, 1), (t0 + 3.15, 1), (t0 + 3.3, 0)]
        if not pts_h:
            continue
        mo.append(f'<rect x="{bx}" y="0" width="18" height="0" rx="2" fill="{T.VIOLET}" fill-opacity=".55" '
                  f'transform="matrix(1 0 0 -1 0 {BASE_Y})">{TL.linear("height", pts_h)}</rect>')
        mo.append(f'<rect x="{bx}" y="0" width="18" height="0" rx="2" fill="{T.BLUE}" opacity="0" '
                  f'transform="matrix(1 0 0 -1 0 {BASE_Y})">{TL.linear("height", pts_h)}{TL.linear("opacity", pts_c)}</rect>')
    # still: final step, renormalised
    n = 10
    tot = sum(softmax)
    for j in range(n):
        bx = BASE_X + j * 28
        hp = max(74 * softmax[j] / max(softmax), 2)
        st.append(f'<rect x="{bx}" y="{f(BASE_Y-hp)}" width="18" height="{f(hp)}" rx="2" fill="{T.BLUE}"/>')
    # gather highlight hopping pages in block-table order
    for s in range(NSTEP):
        t0 = START + s * STEP
        n = 7 + s
        npages = (n + 3) // 4
        for pg in range(npages):
            p = SEQ_PAGES[pg]
            x, y = page_xy(p)
            ts = t0 + 1.35 + pg * 0.42
            mo.append(f'<rect x="{x-2}" y="{y-2}" width="{PW+5}" height="{PH+5}" rx="5" stroke="{T.BLUE_HI}" stroke-width="1.6" '
                      f'fill="{T.BLUE}" fill-opacity=".12" opacity="0">{TL.linear("opacity", [(ts-.01, 0), (ts, 1), (ts+.42, 1), (ts+.5, 0)])}</rect>')
            ry = rows_y[pg]
            mo.append(f'<rect x="256" y="{ry}" width="113" height="23" rx="4" fill="{T.BLUE}" fill-opacity=".18" stroke="{T.BLUE_HI}" opacity="0">'
                      f'{TL.linear("opacity", [(ts-.01, 0), (ts, 1), (ts+.42, 1), (ts+.5, 0)])}</rect>')
    # stage labels under the bars
    lab_raw = text(MONO_M, "RAW SCORES  q·k", BASE_X - 6, 352, 9.5, T.VIOLET_HI, track=1.2)
    lab_sm = text(MONO_M, "SOFTMAX  p", BASE_X - 6, 352, 9.5, T.BLUE_HI, track=1.2)
    ev_raw, ev_sm = [], []
    for s in range(NSTEP):
        t0 = START + s * STEP
        ev_raw += [(t0 + 1.3, 1), (t0 + 2.6, 0)]
        ev_sm += [(t0 + 2.6, 1), (t0 + 3.3, 0)]
    mo.append(f'<g opacity="0">{TL.discrete("opacity", ev_raw, 0)}{lab_raw}</g>')
    mo.append(f'<g opacity="0">{TL.discrete("opacity", ev_sm, 0)}{lab_sm}</g>')
    st.append(lab_sm)
    # output chip
    ox = 900
    body.append(f'<rect x="{ox}.5" y="196.5" width="56" height="30" rx="5" fill="{T.PANEL2}" stroke="{T.LINE2}"/>')
    body.append(text(SORA_S, "o", ox + 28, 216, 13, T.SOFT, anchor="middle"))
    body.append(text(MONO_M, "next layer", ox + 56, 240, 9, T.DIM, anchor="end"))
    pts_o = [x for s in range(NSTEP) for x in ((START + s * STEP + 2.9, 0), (START + s * STEP + 3.0, 1), (START + s * STEP + 3.35, 0))]
    mo.append(f'<rect x="{ox}" y="196" width="57" height="31" rx="5" fill="{T.BLUE}" fill-opacity=".3" stroke="{T.ICE}" opacity="0">'
              f'{TL.linear("opacity", pts_o)}</rect>')

    # ---------------------------------------------------------------- status rows
    def chips(items, x, y, col, dashed):
        out = []
        for it in items:
            w = SANS.width(it, 12) + 22
            da = ' stroke-dasharray="3 3"' if dashed else ""
            out.append(f'<rect x="{f(x)}" y="{y}" width="{f(w)}" height="24" rx="5" fill="{T.PANEL2}" stroke="{col}" '
                       f'stroke-opacity=".7"{da}/>' + text(SANS, it, x + 11, y + 16.5, 12, T.SOFT))
            x += w + 8
        return "".join(out)

    body.append(text(MONO_M, "VALIDATED", 40, 394, 10, T.BLUE_HI, track=1.6))
    body.append(chips(P["built"], 128, 378, T.BLUE, False))
    body.append(text(MONO_M, "ONGOING", 40, 428, 10, T.VIOLET_HI, track=1.6))
    body.append(chips(P["ongoing"], 128, 412, T.VIOLET, False))
    hx = 128 + sum(SANS.width(it, 12) + 30 for it in P["ongoing"]) + 18
    body.append(text(MONO_M, "FUTURE · HOPPER", hx, 428, 10, T.VIOLET_HI, track=1.6))
    body.append(chips(P["planned"], hx + MONO_M.width("FUTURE · HOPPER", 10, 1.6) + 14, 412, T.VIOLET, True))
    body.append(f'<path d="M40 448.5H960" stroke="{T.LINE}"/>')
    body.append(text(MONO_M, P["stack"], 40, 468, 11, T.DIM))
    body.append(text(MONO_M, "no throughput or serving benchmark published yet", 960, 468, 11, T.DIM, anchor="end"))

    content = "".join(body) + f'<g class="mo">{"".join(mo)}</g><g class="st">{"".join(st)}</g>'
    desc = ("HopperKV. " + P["sub"] + ". Validated on NVIDIA A100. Foundations: " + ", ".join(P["built"][1:])
            + ". Ongoing: " + ", ".join(P["ongoing"]) + ". Future Hopper-specific work: " + ", ".join(P["planned"])
            + ". Schematic animation of a paged KV-cache decode step, illustrative and not a profiled trace.")
    return svg(W, H, "HopperKV: KV-cache and attention dataflow (conceptual)", desc, content, "".join(defs), "".join(css))
