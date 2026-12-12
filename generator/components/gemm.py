"""gemm-foundry: tiled + register-blocked GEMM, animated tile by tile.

For each output tile C(i,j) the kernel walks the K dimension:
  load A(i,k) and B(k,j) into shared memory (cooperative copy), synchronise,
  then every thread runs an outer-product update over its 4x4 register
  accumulators, and C(i,j) brightens by one k-step. After K/tile steps the
  tile is stored and the next tile starts. The kernel ladder on the right
  shows each implementation's current status, and the
  rung matching the current phase lights in step with the animation.
"""
import tokens as T
from content import PROJECTS, project_number
from kit import EASE, Timeline, clip_def, f, panel, pill, show_between, surface_defs, svg
from svgtext import MONO_M, SANS, SORA_B, SORA_S, text

W, H = 1000, 486
U = "g"
P = PROJECTS["gemm"]
TS = 22
A0, B0, C0 = (56, 262), (188, 158), (188, 262)
AS, BS = (346, 232), (402, 232)          # shared-memory slots (2x scale)
RG = (482, 228)                          # register grid origin
TILES = [(0, 1), (2, 3), (3, 0)]         # C tiles computed per cycle
KSTEP, START, STORE = 1.15, 0.6, 0.75
TILE_T = 4 * KSTEP + STORE
DUR = round(START + len(TILES) * TILE_T + 1.2, 2)
TL = Timeline(DUR)


def tile_rect(o, r, c):
    return o[0] + c * TS, o[1] + r * TS


def build():
    defs = [surface_defs(U, glow=(0.55, 0.0), glow2=(1.0, 1.0)), clip_def(U, W, H)]
    body = [panel(U, W, H, glow2=True)]
    mo, st = [], []
    css = []

    # ---------------------------------------------------------------- header
    p_, pw = pill(MONO_M, P["status"], 40, 28, col=T.BLUE_HI)
    body.append(p_)
    body.append(text(MONO_M, "PROJECT " + project_number("gemm"), 40 + pw + 14, 43, 10, T.DIM, track=1.6))
    body.append(text(SORA_B, P["name"], 38, 98, 42, T.ICE))
    body.append(text(SANS, P["sub"], 40, 126, 15.5, T.MUTED))
    body.append(text(MONO_M, "github.com/sanjog1000/gemm-foundry", 960, 43, 10, T.DIM, anchor="end", track=0.6))
    body.append(text(MONO_M, "C ← alpha · op(A) · op(B) + beta · C", 960, 98, 12, T.BLUE_HI, anchor="end"))

    fy0, fy1 = 146, 362
    body.append(f'<rect x="24.5" y="{fy0}.5" width="951" height="{fy1-fy0}" rx="8" fill="{T.BG}" fill-opacity=".45" '
                f'stroke="{T.LINE2}"/>')
    tab = "TILED + REGISTER-BLOCKED KERNEL · ILLUSTRATIVE TILE SIZES"
    tw = MONO_M.width(tab, 9.5, 1.3) + 20
    body.append(f'<rect x="40" y="{fy0-9}" width="{f(tw)}" height="18" rx="3" fill="{T.PANEL}" stroke="{T.BLUE}" stroke-opacity=".5"/>')
    body.append(text(MONO_M, tab, 50, fy0 + 3.5, 9.5, T.BLUE_HI, track=1.3))

    # ---------------------------------------------------------------- matrices
    def grid(o, lab, sub, lx, ly, anchor="start"):
        out = [f'<rect x="{o[0]}.5" y="{o[1]}.5" width="{TS*4}" height="{TS*4}" fill="{T.PANEL2}" stroke="{T.LINE2}"/>']
        for i in range(1, 8):
            out.append(f'<path d="M{o[0]+i*TS/2} {o[1]+1}V{o[1]+TS*4-1}M{o[0]+1} {o[1]+i*TS/2}H{o[0]+TS*4-1}" stroke="#fff" stroke-opacity=".03"/>')
        for i in range(1, 4):
            out.append(f'<path d="M{o[0]+i*TS}.5 {o[1]}V{o[1]+TS*4}M{o[0]} {o[1]+i*TS}.5H{o[0]+TS*4}" stroke="{T.LINE}"/>')
        out.append(text(SORA_S, lab, lx, ly, 14, T.ICE, anchor=anchor))
        out.append(text(MONO_M, sub, lx + (0 if anchor == "start" else 0), ly + 14, 9.5, T.DIM, anchor=anchor))
        return "".join(out)

    body.append(grid(A0, "A", "M × K", 56, 236))
    body.append(grid(B0, "B", "K × N", 290, 172))
    body.append(grid(C0, "C", "M × N", 290, 276))

    # ---------------------------------------------------------------- shared memory + registers
    body.append(f'<rect x="330.5" y="196.5" width="132" height="122" rx="6" fill="{T.PANEL2}" stroke="{T.LINE2}"/>')
    body.append(text(MONO_M, "SHARED MEMORY", 340, 214, 9.5, T.SOFT, track=1.3))
    for (x, y), lab in ((AS, "As"), (BS, "Bs")):
        body.append(f'<rect x="{x}.5" y="{y}.5" width="44" height="44" rx="3" fill="{T.BG}" stroke="{T.LINE2}" stroke-dasharray="2 2"/>')
        body.append(text(MONO_M, lab, x + 22, y + 62, 10, T.MUTED, anchor="middle"))
    body.append(f'<rect x="476.5" y="196.5" width="104" height="122" rx="6" fill="{T.PANEL2}" stroke="{T.LINE2}"/>')
    body.append(text(MONO_M, "REGISTERS", 486, 214, 9.5, T.SOFT, track=1.3))
    for r in range(4):
        for c in range(4):
            x, y = RG[0] + 6 + c * 22, RG[1] + 4 + r * 18
            body.append(f'<rect x="{x}.5" y="{y}.5" width="18" height="14" rx="2" fill="{T.BG}" stroke="{T.LINE2}"/>')
    body.append(text(MONO_M, "4×4 acc / thread", 528, 312, 9, T.DIM, anchor="middle"))
    body.append(text(MONO_M, "__syncthreads()", 396, 340, 9.5, T.DIM, anchor="middle"))
    body.append(text(MONO_M, "FMA  acc += a·b", 528, 340, 9.5, T.DIM, anchor="middle"))
    # wires: A/B -> smem -> regs -> C
    body.append(f'<path d="M144 {A0[1]-6}V188H330M{B0[0]+TS*4} 188H330" stroke="{T.TRACE}" stroke-width="1.5" fill="none"/>'
                if False else "")
    body.append(f'<path d="M462 257H476M529 319V350H{C0[0]+TS*2}V{C0[1]+TS*4}" stroke="{T.TRACE}" stroke-width="1.5"/>')

    # ---------------------------------------------------------------- schedule
    a_x, a_y, a_o, b_x, b_y, b_o = [], [], [], [], [], []
    hl_a, hl_b, hl_c = [], [], []
    sync_pts, fma_pts, stage_ev = [], [], []
    for n, (i, j) in enumerate(TILES):
        tb = START + n * TILE_T
        cx, cy = tile_rect(C0, i, j)
        hl_c.append((tb, f"{cx} {cy}"))
        cfill = []
        for k in range(4):
            t0 = tb + k * KSTEP
            ax, ay = tile_rect(A0, i, k)
            bx, by = tile_rect(B0, k, j)
            hl_a.append((t0, f"{ax} {ay}"))
            hl_b.append((t0, f"{bx} {by}"))
            # copy packets fly from source tile into the smem slot (scale grows 1x -> 2x)
            for xs, ys, xd, yd, o in ((ax, ay, AS[0], AS[1], (a_x, a_y, a_o)), (bx, by, BS[0], BS[1], (b_x, b_y, b_o))):
                o[0].extend([(t0, xs), (t0 + 0.4, xd)])
                o[1].extend([(t0, ys), (t0 + 0.4, yd)])
                o[2].extend([(t0 - 0.01, 0), (t0, 1), (t0 + 0.4, 1), (t0 + 0.55, 0)])
            sync_pts += [(t0 + 0.42, 0), (t0 + 0.47, 1), (t0 + 0.7, 0)]
            fma_pts += [(t0 + 0.5, 0), (t0 + 0.55, 1), (t0 + 1.05, 0)]
            cfill += [(t0 + 0.95, f((k + 1) * 0.2)), (t0 + 1.05, f((k + 1) * 0.2))]
            stage_ev += [(t0, 1), (t0 + 0.5, 2)]
        stage_ev.append((tb + 4 * KSTEP, 0))
        # accumulation fill of this C tile
        pts = [(tb, 0)] + cfill + [(tb + 4 * KSTEP + 0.2, 0.85), (DUR - 0.5, 0.85), (DUR - 0.2, 0)]
        mo.append(f'<rect x="{cx}" y="{cy}" width="{TS}" height="{TS}" fill="{T.BLUE}" opacity="0">{TL.linear("opacity", pts)}</rect>')
        st.append(f'<rect x="{cx}" y="{cy}" width="{TS}" height="{TS}" fill="{T.BLUE}" opacity=".85"/>')
        # store flash
        ts = tb + 4 * KSTEP + 0.1
        mo.append(f'<rect x="{cx-3}" y="{cy-3}" width="{TS+6}" height="{TS+6}" stroke="{T.ICE}" stroke-width="1.5" opacity="0">'
                  f'{TL.linear("opacity", [(ts-.01, 0), (ts, 1), (ts + .5, 0)])}</rect>')

    def hl(events, col, size, dash=""):
        kts, vals = TL.steps(events, events[0][1])
        return (f'<rect x="0" y="0" width="{size}" height="{size}" stroke="{col}" stroke-width="1.8" fill="{col}" fill-opacity=".18"{dash}>'
                f'<animateTransform attributeName="transform" type="translate" dur="{f(DUR)}s" repeatCount="indefinite" '
                f'calcMode="discrete" keyTimes="{kts}" values="{vals}"/></rect>')
    # highlight rows/cols of A and B for the current C tile
    # row panel of A and column panel of B feeding the current C tile
    pa = [(START + n * TILE_T, f"0 {i*TS}") for n, (i, j) in enumerate(TILES)]
    pb = [(START + n * TILE_T, f"{j*TS} 0") for n, (i, j) in enumerate(TILES)]
    for o, ev, w_, h_ in ((A0, pa, TS * 4, TS), (B0, pb, TS, TS * 4)):
        kts, vals = TL.steps(ev, ev[0][1])
        mo.append(f'<g transform="translate({o[0]} {o[1]})"><rect width="{w_}" height="{h_}" fill="{T.BLUE}" fill-opacity=".12">'
                  f'<animateTransform attributeName="transform" type="translate" dur="{f(DUR)}s" repeatCount="indefinite" '
                  f'calcMode="discrete" keyTimes="{kts}" values="{vals}"/></rect></g>')
    mo.append(hl(hl_a, T.BLUE_HI, TS))
    mo.append(hl(hl_b, T.BLUE_HI, TS))
    mo.append(hl(hl_c, T.ICE, TS, ' stroke-dasharray="3 2"'))
    # packets
    for xs, ys, os_, col in ((a_x, a_y, a_o, T.BLUE_HI), (b_x, b_y, b_o, T.BLUE_HI)):
        mo.append(f'<rect width="44" height="44" rx="3" fill="{T.BLUE}" fill-opacity=".35" stroke="{col}" opacity="0">'
                  f'{TL.linear("x", xs)}{TL.linear("y", ys)}{TL.linear("opacity", os_)}</rect>')
    # smem slots filled while resident
    res = []
    for n in range(len(TILES)):
        for k in range(4):
            t0 = START + n * TILE_T + k * KSTEP
            res += [(t0 + 0.38, 0), (t0 + 0.42, 1), (t0 + 1.0, 1), (t0 + 1.1, 0)]
    for x, y in (AS, BS):
        mo.append(f'<rect x="{x+1}" y="{y+1}" width="43" height="43" rx="2" fill="{T.BLUE}" fill-opacity=".45" opacity="0">'
                  f'{TL.linear("opacity", res)}</rect>')
        # row / column being broadcast inside the slot
    # register outer-product wave
    for r in range(4):
        for c in range(4):
            x, y = RG[0] + 6 + c * 22, RG[1] + 4 + r * 18
            pts = []
            for n in range(len(TILES)):
                for k in range(4):
                    t0 = START + n * TILE_T + k * KSTEP + 0.5 + 0.045 * (r + c)
                    lv = 0.25 + 0.17 * k
                    pts += [(t0, f(max(lv - .17, 0) if k else 0)), (t0 + .06, 1), (t0 + .3, f(lv))]
                tend = START + n * TILE_T + 4 * KSTEP
                pts += [(tend, f(0.76)), (tend + 0.25, 0)]
            mo.append(f'<rect x="{x}" y="{y}" width="19" height="15" rx="2" fill="{T.BLUE}" opacity="0">'
                      f'{TL.linear("opacity", pts)}</rect>')
            st.append(f'<rect x="{x}" y="{y}" width="19" height="15" rx="2" fill="{T.BLUE}" opacity=".6"/>')
    mo.append(f'<g opacity="0">{TL.linear("opacity", sync_pts)}<rect x="340" y="326" width="112" height="20" rx="4" '
              f'fill="{T.BLUE}" fill-opacity=".18" stroke="{T.BLUE_HI}"/></g>')
    mo.append(f'<g opacity="0">{TL.linear("opacity", fma_pts)}<rect x="478" y="326" width="100" height="20" rx="4" '
              f'fill="{T.BLUE}" fill-opacity=".18" stroke="{T.BLUE_HI}"/></g>')

    # readout: tile and k step
    for n, (i, j) in enumerate(TILES):
        for k in range(4):
            t0 = START + n * TILE_T + k * KSTEP
            lab = (text(SORA_S, f"C({i},{j})", 56, 184, 17, T.ICE) +
                   text(MONO_M, f"k-step {k+1} / 4", 56, 202, 10, T.BLUE_HI, track=0.6))
            mo.append(show_between(TL, t0, t0 + KSTEP if k < 3 else t0 + KSTEP + STORE, lab))
            if n == 0 and k == 3:
                st.append(text(SORA_S, f"C({i},{j})", 56, 184, 17, T.ICE) +
                          text(MONO_M, "stored", 56, 202, 10, T.BLUE_HI, track=0.6))

    # ---------------------------------------------------------------- kernel ladder
    lx0, lx1, ly = 604, 958, 170
    body.append(text(MONO_M, "KERNEL LADDER", lx0, ly, 9.5, T.DIM, track=1.4))
    body.append(text(MONO_M, "status · Dec 2026", lx1, ly, 9.5, T.DIM, anchor="end"))
    style = {"validated": (T.BLUE, T.BLUE_HI, ""), "implemented": (T.BLUE, T.BLUE_HI, ""), "validating": (T.BLUE, T.BLUE_HI, ' stroke-dasharray="3 2"'),
             "in progress": (T.VIOLET, T.VIOLET_HI, ' stroke-dasharray="3 2"'), "planned": (T.VIOLET, T.VIOLET_HI, ' stroke-dasharray="1 3"')}
    for n, (name, status) in enumerate(P["ladder"]):
        y = ly + 12 + n * 29
        col, hi, da = style[status]
        body.append(f'<rect x="{lx0}.5" y="{y}.5" width="{lx1-lx0}" height="23" rx="4" fill="{T.PANEL2}" stroke="{T.LINE2}"/>')
        body.append(f'<rect x="{lx0+8}.5" y="{y+7}.5" width="9" height="9" rx="2" stroke="{col}"{da} '
                    f'fill="{col if status in ("implemented", "validated") else "none"}"/>')
        body.append(text(MONO_M, f"{n+1}", lx0 + 30, y + 16, 10, T.DIM))
        body.append(text(SANS, name, lx0 + 48, y + 16.5, 12.5, T.ICE if status in ("implemented", "validated") else T.SOFT))
        body.append(text(MONO_M, (status + " · A100" if status == "validated" else status).upper(), lx1 - 10, y + 16, 9, hi, anchor="end", track=1.1))
    # rung sync: tiled lights during loads, register-blocked during FMA
    for rung, stage in ((1, 1), (2, 2)):
        y = ly + 12 + rung * 29
        ev = [(t, 1 if s == stage else 0) for t, s in stage_ev]
        mo.append(f'<g opacity="0">{TL.discrete("opacity", ev, 0)}<rect x="{lx0}" y="{y}" width="{lx1-lx0+1}" height="24" rx="4" '
                  f'fill="{T.BLUE}" fill-opacity=".14" stroke="{T.BLUE_HI}"/></g>')
    # connector from the animated stage boxes to the ladder
    body.append(f'<path d="M580 257H592V{ly+12+29+11}H{lx0}M592 {ly+12+29+11}V{ly+12+58+11}H{lx0}" stroke="{T.TRACE}" stroke-width="1.5"/>')

    # ---------------------------------------------------------------- metrics
    mx = [40, 290, 500]
    for (num, lab), x in zip(P["metrics"], mx):
        body.append(text(SORA_S, num, x, 404, 24, T.ICE))
        body.append(text(MONO_M, lab, x, 424, 10, T.MUTED, track=0.3))
    body.append(text(MONO_M, "results: not yet published", 960, 424, 10, T.VIOLET_HI, anchor="end"))
    body.append(f'<path d="M40 444.5H960" stroke="{T.LINE}"/>')
    body.append(text(MONO_M, P["stack"], 40, 466, 11, T.DIM))
    body.append(text(MONO_M, "Turing · Ampere · Hopper · Blackwell targets", 960, 466, 11, T.DIM, anchor="end"))

    content = "".join(x for x in body if x) + f'<g class="mo">{"".join(mo)}</g><g class="st">{"".join(st)}</g>'
    desc = ("gemm-foundry, validated on NVIDIA A100 and under optimization. " + P["sub"] + ". Kernel status: "
            + "; ".join(f"{a} {b}" for a, b in P["ladder"]) + ". Comparative benchmarking against cuBLAS is under way; "
            "no results published yet. "
            "Animation: tiles of A and B load into shared memory and accumulate into C through register blocking.")
    return svg(W, H, "gemm-foundry: tiled GEMM animation", desc, content, "".join(defs), "".join(css))
