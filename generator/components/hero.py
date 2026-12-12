"""Hero: a conceptual GPU die floorplan driven by the typed taglines.

Choreography (one shared clock):
  1. A tagline types out character by character.
  2. When it completes, a launch packet leaves the caret and is routed
     orthogonally into the die's scheduler.
  3. The scheduler dispatches work: SM tiles light in a wave whose shape
     depends on the workload (dense GEMM, alternating scan, divergent BVH,
     one-sided memory-bound decode). HBM stacks glow with memory pressure.
  4. The tagline is deleted, the tiles retire, and the next one begins.
  An oscilloscope strip plots SM occupancy and HBM activity, computed from
  the same schedule, so the trace and the die never disagree.
"""
import random

import tokens as T
from content import PROFILE, TAGLINES
from kit import EASE, Timeline, clip_def, f, fiducial, panel, surface_defs, svg
from svgtext import MONO, MONO_M, SANS_M, SORA_B, text

W, H = 1000, 384
U = "h"

# ------------------------------------------------------------------ layout
TX, TY, TS = 132, 288, 16.5           # tagline origin and size
ADV = MONO.advances("x", TS)[0]
DIE = (612, 44, 908, 336)             # x0 y0 x1 y1
SCHED = (734, 160, 784, 220)
TILE_W, TILE_H = 29, 31
ROWS_Y = [62, 97, 239, 274]
SCOPE = (48, 322, 520, 360)


def tile_xy(c, r):
    return 626 + c * 33 + (6 if c >= 4 else 0), ROWS_Y[r]


TILES = [(c, r) for r in range(4) for c in range(8)]


def rank(c, r):  # distance from the scheduler, used for wave order
    return abs(c - 3.5) + abs(r - 1.5)


# workloads: (label, bound, tile selector, hbm intensity)
_rnd = random.Random(5)
_div = {t for t in TILES if _rnd.random() < 0.62}
WORK = [
    ("gemm", "compute-bound", lambda c, r: True, 0.25),
    ("ann search", "bandwidth-heavy scan", lambda c, r: (c + r) % 2 == 0, 0.6),
    ("bvh traversal", "divergent, irregular", lambda c, r: (c, r) in _div, 0.4),
    ("kv decode", "memory-bound", lambda c, r: c < 4 and r in (1, 2), 0.95),
]

# ------------------------------------------------------------------ schedule
CPS, DPS, HOLD, GAP, START, FLY = 0.052, 0.018, 2.7, 0.45, 0.5, 0.6
sched, t = [], START
for i, s in enumerate(TAGLINES):
    t0 = t
    tc = t0 + len(s) * CPS            # typed
    td = tc + HOLD                    # delete starts
    te = td + len(s) * DPS            # deleted
    sched.append(dict(s=s, t0=t0, tc=tc, ta=tc + FLY, td=td, te=te))
    t = te + GAP
DUR = round(t + 0.3, 2)
TL = Timeline(DUR)


def tile_window(i, c, r):
    """on/off times for a tile in phase i, or None if idle."""
    sc = sched[i]
    if not WORK[i][2](c, r):
        return None
    k = rank(c, r)
    on = sc["ta"] + 0.07 * k
    off = sc["td"] + 0.05 * (5 - k)
    return on, off


def build():
    defs = [surface_defs(U, glow=(0.78, 0.45), glow2=(0.05, 1.0)), clip_def(U, W, H)]
    css = [
        ".flow{stroke-dasharray:3 7;animation:fl 1.1s linear infinite}"
        "@keyframes fl{to{stroke-dashoffset:-20}}",
        ".clk{stroke-dasharray:2 14;animation:ck 2.4s linear infinite}"
        "@keyframes ck{to{stroke-dashoffset:-32}}",
    ]
    mo, st = [], []
    body = [panel(U, W, H, glow2=True, marks=False)]

    # ---------------------------------------------------------- left column
    body.append(text(MONO_M, "B.TECH CSE  ·  2ND YEAR  ·  IIEST SHIBPUR  ·  INDIA", 48, 46, 10.5,
                     T.MUTED, track=1.6))
    body.append(f'<rect x="48" y="58" width="22" height="2" fill="{T.BLUE}"/>'
                f'<rect x="74" y="58" width="6" height="2" fill="{T.VIOLET}"/>')

    # name: base fill + a scanning highlight copy (shared glyph group)
    first, last = PROFILE["name"].split()
    nm = (text(SORA_B, first, 46, 124, 60, None, track=3) +
          text(SORA_B, last, 46, 192, 60, None, track=3))
    defs.append(f'<g id="nm">{nm}</g>')
    defs.append(
        f'<linearGradient id="sw" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="260" y2="60">'
        f'<stop offset="0" stop-color="{T.BLUE_HI}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{T.BLUE_HI}" stop-opacity=".95"/>'
        f'<stop offset="1" stop-color="{T.BLUE_HI}" stop-opacity="0"/>'
        f'<animateTransform attributeName="gradientTransform" type="translate" dur="8.6s" '
        f'repeatCount="indefinite" keyTimes="0;.42;1" values="-320 0;520 0;520 0" '
        f'calcMode="spline" keySplines="{EASE};0 0 1 1"/></linearGradient>')
    body.append(f'<use href="#nm" fill="{T.ICE}"/>')
    mo.append('<use href="#nm" fill="url(#sw)"/>')

    # signal rule under the name with two vias; a pulse rides it
    body.append(f'<path d="M48 216H410" stroke="{T.LINE2}"/>'
                f'<circle cx="48" cy="216" r="3" fill="{T.BLUE}"/>'
                f'<circle cx="410" cy="216" r="3" fill="none" stroke="{T.VIOLET}"/>')
    mo.append(f'<rect y="215" width="46" height="2" fill="{T.BLUE_HI}">'
              f'<animate attributeName="x" dur="5.3s" repeatCount="indefinite" values="48;364;48" '
              f'keyTimes="0;.5;1" calcMode="spline" keySplines="{EASE};{EASE}"/></rect>')

    body.append(text(SANS_M, PROFILE["role"], 48, 249, 17, T.SOFT))

    # ---------------------------------------------------------- typed tagline
    body.append(f'<rect x="48" y="{TY-15}" width="72" height="21" rx="4" fill="#0E1830" '
                f'stroke="{T.BLUE}" stroke-opacity=".5"/>')
    body.append(text(MONO_M, "LAUNCH", 84, TY - 0.5, 10.5, T.BLUE_HI, anchor="middle", track=1.4))
    caret_ev = []
    for i, sc in enumerate(sched):
        s = sc["s"]
        adv = MONO.advances(s, TS)
        defs.append(f'<clipPath id="tc{i}"><rect x="{TX}" y="{TY-18}" height="26" width="0">')
        ev = [(sc["t0"] + (j + 1) * CPS, f(adv[j])) for j in range(len(s))]
        ev += [(sc["td"] + (j + 1) * DPS, f(adv[len(s) - j - 2]) if j < len(s) - 1 else 0)
               for j in range(len(s))]
        defs[-1] += TL.discrete("width", ev, 0) + "</rect></clipPath>"
        mo.append(f'<g clip-path="url(#tc{i})">{text(MONO, s, TX, TY, TS, T.ICE, liga=False)}</g>')
        caret_ev += [(tt, f(TX + float(v) + 2)) for tt, v in ev]
    caret = TL.discrete("x", caret_ev, TX + 2)
    mo.append(f'<rect x="{TX+2}" y="{TY-14}" width="9" height="18" fill="{T.BLUE}">{caret}'
              f'<animate attributeName="opacity" dur="0.9s" repeatCount="indefinite" values="1;1;.15;.15" '
              f'keyTimes="0;.5;.5;1"/></rect>')
    s0 = sched[0]["s"]
    st.append(text(MONO, s0, TX, TY, TS, T.ICE, liga=False))
    st.append(f'<rect x="{f(TX + MONO.width(s0, TS, liga=False) + 2)}" y="{TY-14}" width="9" height="18" '
              f'fill="{T.BLUE}"/>')

    # ---------------------------------------------------------- interposer + HBM
    body.append(f'<rect x="548.5" y="28.5" width="423" height="323" rx="10" fill="{T.PANEL2}" '
                f'fill-opacity=".55" stroke="{T.LINE2}"/>')
    defs.append(f'<pattern id="hz" width="5" height="5" patternUnits="userSpaceOnUse" '
                f'patternTransform="rotate(45)"><path d="M0 0V5" stroke="{T.LINE2}" stroke-width="1.4"/></pattern>')
    hbm = [(560, 56), (560, 204), (920, 56), (920, 204)]
    for k, (x, y) in enumerate(hbm):
        body.append(f'<rect x="{x}.5" y="{y}.5" width="40" height="120" rx="3" fill="{T.CELL}" stroke="{T.LINE2}"/>')
        body.append("".join(f'<path d="M{x+6} {y+18+l*24}H{x+35}" stroke="{T.FAINT}"/>' for l in range(5)))
        body.append(text(MONO_M, f"HBM{k}", x + 20.5, y + 114, 8.5, T.DIM, anchor="middle", track=0.8))
    # memory-pressure glow, keyed per workload
    hb_pts = []
    for i, sc in enumerate(sched):
        lv = WORK[i][3]
        hb_pts += [(sc["ta"] + 0.1, 0), (sc["ta"] + 0.45, f(lv)), (sc["td"], f(lv)), (sc["td"] + 0.4, 0)]
    hb_anim = TL.linear("opacity", hb_pts)
    mo.append(f'<g opacity="0">{hb_anim}' + "".join(
        f'<rect x="{x}" y="{y}" width="41" height="121" rx="3" fill="{T.VIOLET}" fill-opacity=".28" '
        f'stroke="{T.VIOLET_HI}"/>' for x, y in hbm) + "</g>")
    st.append('<g opacity=".25">' + "".join(
        f'<rect x="{x}" y="{y}" width="41" height="121" rx="3" fill="{T.VIOLET}" fill-opacity=".28" '
        f'stroke="{T.VIOLET_HI}"/>' for x, y in hbm) + "</g>")

    # ---------------------------------------------------------- die
    x0, y0, x1, y1 = DIE
    body.append(f'<rect x="{x0}.5" y="{y0}.5" width="{x1-x0}" height="{y1-y0}" rx="4" fill="{T.PANEL}" '
                f'stroke="{T.BLUE_DEEP}" stroke-opacity=".9"/>'
                f'<rect x="{x0+5}.5" y="{y0+5}.5" width="{x1-x0-10}" height="{y1-y0-10}" rx="2" '
                f'stroke="{T.LINE2}" stroke-dasharray="3 2"/>')
    # PHY strips facing the HBM stacks
    for px in (x0 + 7, x1 - 12):
        for py in (60, 208):
            body.append(f'<rect x="{px}" y="{py}" width="5" height="112" fill="url(#hz)"/>')
    # clock spine (H-tree) under the tiles
    clk = f"M759 54V326M626 {ROWS_Y[0]+33}H892M626 {ROWS_Y[2]+33}H892"
    body.append(f'<path d="{clk}" stroke="{T.TRACE}" stroke-width="2"/>')
    mo.append(f'<path class="clk" d="{clk}" stroke="{T.BLUE}" stroke-opacity=".55" stroke-width="2"/>')

    # SM tile symbol
    defs.append(
        f'<symbol id="sm" width="{TILE_W}" height="{TILE_H}" overflow="visible">'
        f'<rect x=".5" y=".5" width="{TILE_W-1}" height="{TILE_H-1}" rx="2" fill="{T.CELL}" stroke="{T.LINE2}"/>'
        f'<path d="M4 4h9v8H4zM16 4h9v8h-9zM4 14h9v8H4zM16 14h9v8h-9z" fill="{T.PANEL2}" stroke="{T.FAINT}" stroke-width=".6"/>'
        f'<rect x="4" y="25" width="21" height="2.5" fill="url(#hz)"/></symbol>')
    for c, r in TILES:
        x, y = tile_xy(c, r)
        body.append(f'<use href="#sm" x="{x}" y="{y}"/>')
    # GPC outlines + labels
    for gi, (gx, gy) in enumerate([(0, 0), (4, 0), (0, 2), (4, 2)]):
        ax, ay = tile_xy(gx, gy)
        bx, by = tile_xy(gx + 3, gy + 1)
        body.append(f'<rect x="{ax-3}.5" y="{ay-3}.5" width="{bx-ax+TILE_W+5}" height="{by-ay+TILE_H+5}" '
                    f'rx="3" stroke="{T.LINE2}" stroke-dasharray="1 2"/>')

    # lit overlays, one animate per tile encoding all four workloads
    lit_mo, lit_st = [], []
    for c, r in TILES:
        x, y = tile_xy(c, r)
        pts = []
        for i in range(len(sched)):
            w = tile_window(i, c, r)
            if w:
                on, off = w
                pts += [(on, 0), (on + 0.1, 1), (on + 0.5, 0.62), (off, 0.62), (off + 0.3, 0)]
        rect = (f'<rect x="{x}" y="{y}" width="{TILE_W}" height="{TILE_H}" rx="2" fill="{T.BLUE}" '
                f'fill-opacity=".38" stroke="{T.BLUE_HI}"')
        if pts:
            lit_mo.append(rect + f' opacity="0">{TL.linear("opacity", pts)}</rect>')
        if tile_window(0, c, r):
            lit_st.append(rect + ' opacity=".62"/>')
    mo.append("".join(lit_mo))
    st.append("".join(lit_st))

    # L2 slabs, crossbar, scheduler
    body.append(f'<rect x="626.5" y="160.5" width="100" height="60" rx="3" fill="url(#hz)" stroke="{T.LINE2}"/>'
                f'<rect x="792.5" y="160.5" width="100" height="60" rx="3" fill="url(#hz)" stroke="{T.LINE2}"/>')
    body.append(text(MONO_M, "L2", 676, 194, 11, T.MUTED, anchor="middle", track=1.5))
    body.append(text(MONO_M, "L2", 842, 194, 11, T.MUTED, anchor="middle", track=1.5))
    xbar = "M626 150H892M626 230H892M676 150V136M842 150V136M676 230V244M842 230V244"
    body.append(f'<path d="{xbar}" stroke="{T.LINE2}"/>')
    sx0, sy0, sx1, sy1 = SCHED
    body.append(f'<rect x="{sx0}.5" y="{sy0}.5" width="{sx1-sx0}" height="{sy1-sy0}" rx="3" fill="{T.CELL}" '
                f'stroke="{T.BLUE_DEEP}"/>')
    body.append(text(MONO_M, "SCHED", 759, 194, 9, T.SOFT, anchor="middle", track=1))
    # traffic during execution (flow lines, gated by workload)
    traffic = (f'{xbar}M726 190H734M784 190H792M626 190H619M892 190H899')
    tr_pts = []
    for i, sc in enumerate(sched):
        tr_pts += [(sc["ta"] + 0.2, 0), (sc["ta"] + 0.5, 1), (sc["td"], 1), (sc["td"] + 0.3, 0)]
    mo.append(f'<path class="flow" d="{traffic}" stroke="{T.BLUE_HI}" stroke-width="1.4" opacity="0">'
              f'{TL.linear("opacity", tr_pts)}</path>')
    # scheduler flash on each launch arrival
    fl_pts = []
    for sc in sched:
        fl_pts += [(sc["ta"] - 0.02, 0), (sc["ta"], 1), (sc["ta"] + 0.6, 0)]
    mo.append(f'<rect x="{sx0}" y="{sy0}" width="{sx1-sx0}" height="{sy1-sy0}" rx="3" fill="{T.BLUE}" '
              f'fill-opacity=".45" stroke="{T.ICE}" opacity="0">{TL.linear("opacity", fl_pts)}</rect>')

    # ---------------------------------------------------------- launch routes
    for i, sc in enumerate(sched):
        ex = TX + MONO.width(sc["s"], TS, liga=False) + 16
        route = f"M{f(ex)} {TY-5}H532V190H{sx0}"
        if i == 0:
            body.append(f'<path d="M532 {TY-5}V190H{sx0}" stroke="{T.TRACE}" stroke-width="1.5"/>')
        mo.append(f'<path d="{route}" stroke="{T.BLUE}" stroke-width="1.5" opacity="0">'
                  f'{TL.linear("opacity", [(sc["tc"]-0.01, 0), (sc["tc"], .9), (sc["ta"]+0.2, .35), (sc["ta"]+0.7, 0)])}</path>')
        kt = TL.kt(0, sc["tc"], sc["ta"], DUR)
        mo.append(
            f'<g opacity="0">{TL.discrete("opacity", [(sc["tc"], 1), (sc["ta"] + 0.05, 0)], 0)}'
            f'<circle r="8" fill="{T.BLUE}" fill-opacity=".25"/><circle r="3.2" fill="{T.ICE}"/>'
            f'<animateMotion dur="{f(DUR)}s" repeatCount="indefinite" path="{route}" '
            f'keyPoints="0;0;1;1" keyTimes="{kt}" calcMode="linear"/></g>')
    body.append(f'<circle cx="532" cy="190" r="2.5" fill="{T.LINE2}"/>')

    # ---------------------------------------------------------- workload readout
    ry = 372
    body.append(text(MONO_M, "WORKLOAD", 560, ry, 9.5, T.DIM, track=1.4))
    for i, (lab, bound, _, _) in enumerate(WORK):
        n = sum(1 for c, r in TILES if WORK[i][2](c, r))
        g = (text(MONO_M, lab.upper(), 628, ry, 9.5, T.BLUE_HI, track=1.2) +
             text(MONO, bound, 628 + MONO_M.width(lab.upper(), 9.5, 1.2) + 10, ry, 9.5, T.MUTED) +
             text(MONO_M, f"SM {n:02d}/32", 960, ry, 9.5, T.SOFT, anchor="end", track=1))
        sc = sched[i]
        nxt = sched[i + 1]["t0"] if i + 1 < len(sched) else DUR
        ev = [(sc["t0"], 1), (nxt, 0)]
        mo.append(f'<g opacity="{1 if i == 0 else 0}">{TL.discrete("opacity", ev, 0)}{g}</g>')
        if i == 0:
            st.append(g)

    # ---------------------------------------------------------- occupancy scope
    sx, sy, ex_, ey = SCOPE
    sw, sh = ex_ - sx, ey - sy
    body.append(text(MONO_M, "SM OCCUPANCY", sx, sy - 8, 9.5, T.BLUE_HI, track=1.4))
    body.append(text(MONO_M, "HBM ACTIVITY", sx + 100, sy - 8, 9.5, T.VIOLET_HI, track=1.4))
    body.append(text(MONO, f"computed from the die schedule · {DUR:.1f} s sweep", ex_, sy - 8, 9.5, T.DIM,
                     anchor="end"))
    body.append(f'<rect x="{sx}.5" y="{sy}.5" width="{sw}" height="{sh}" rx="3" fill="{T.BG}" fill-opacity=".6" '
                f'stroke="{T.LINE2}"/>')
    body.append("".join(f'<path d="M{sx + sw*k/8} {sy+2}V{ey-2}" stroke="{T.LINE}" stroke-dasharray="1 3"/>'
                        for k in range(1, 8)))
    body.append(f'<path d="M{sx+2} {sy+sh/2}H{ex_-2}" stroke="{T.LINE}" stroke-dasharray="1 3"/>')

    def env(tt):
        occ = 0.0
        for c, r in TILES:
            for i in range(len(sched)):
                w = tile_window(i, c, r)
                if w:
                    on, off = w
                    if on <= tt <= off + 0.3:
                        a = min(1, (tt - on) / 0.1) if tt < on + 0.1 else (
                            0.62 + 0.38 * max(0, 1 - (tt - on - 0.1) / 0.4) if tt < on + 0.5 else (
                                0.62 if tt <= off else 0.62 * (1 - (tt - off) / 0.3)))
                        occ += a / 0.62 if a <= 0.62 else 1
        hbm = 0.0
        for i, sc in enumerate(sched):
            lv = WORK[i][3]
            a, b, c2, d = sc["ta"] + 0.1, sc["ta"] + 0.45, sc["td"], sc["td"] + 0.4
            if a <= tt <= d:
                hbm = lv * (min(1, (tt - a) / (b - a)) if tt < b else (1 if tt <= c2 else 1 - (tt - c2) / (d - c2)))
        return min(occ / 32, 1), hbm

    N = 150
    samples = [env(DUR * k / N) for k in range(N + 1)]

    def poly(idx):
        pts = []
        for k, sm in enumerate(samples):
            px = sx + 3 + (sw - 6) * k / N
            py = ey - 4 - (sh - 8) * sm[idx]
            pts.append((round(px, 1), round(py, 1)))
        # drop collinear horizontal runs
        out = [pts[0]]
        for a, b in zip(pts[1:], pts[2:] + [None]):
            if b and a[1] == out[-1][1] == b[1]:
                continue
            out.append(a)
        return out

    occ_pts, hbm_pts = poly(0), poly(1)
    occ_d = "M" + "L".join(f"{x} {y}" for x, y in occ_pts)
    hbm_d = "M" + "L".join(f"{x} {y}" for x, y in hbm_pts)
    defs.append(f'<linearGradient id="oa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{T.BLUE}" '
                f'stop-opacity=".35"/><stop offset="1" stop-color="{T.BLUE}" stop-opacity="0"/></linearGradient>')
    area = occ_d + f"L{ex_-3} {ey-4}L{sx+3} {ey-4}Z"
    trace = (f'<path d="{area}" fill="url(#oa)"/>'
             f'<path d="{hbm_d}" stroke="{T.VIOLET_HI}" stroke-width="1.3" stroke-linejoin="round"/>'
             f'<path d="{occ_d}" stroke="{T.BLUE_HI}" stroke-width="1.5" stroke-linejoin="round"/>')
    # persistence (previous sweep) + live sweep revealed by a clip
    defs.append(f'<g id="trc">{trace}</g>')
    trace = '<use href="#trc"/>'
    mo.append(f'<g opacity=".18">{trace}</g>')
    defs.append(f'<clipPath id="sc"><rect x="{sx}" y="{sy}" height="{sh}" width="0">'
                f'<animate attributeName="width" dur="{f(DUR)}s" repeatCount="indefinite" values="0;{sw}"/>'
                f'</rect></clipPath>')
    mo.append(f'<g clip-path="url(#sc)">{trace}</g>')
    mo.append(f'<rect y="{sy+1}" width="1.5" height="{sh-1}" fill="{T.ICE}" opacity=".7">'
              f'<animate attributeName="x" dur="{f(DUR)}s" repeatCount="indefinite" values="{sx};{ex_-1.5}"/></rect>')
    st.append(trace)

    # die marking and fiducials
    body.append(text(MONO_M, "SS-1000 · CONCEPTUAL FLOORPLAN", 960, 22, 8.5, T.DIM, anchor="end", track=1.3))
    body.append(fiducial(560, 20, 4))

    # ambient probe scan over the die (low amplitude)
    defs.append(f'<linearGradient id="pb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{T.BLUE_HI}" '
                f'stop-opacity="0"/><stop offset="1" stop-color="{T.BLUE_HI}" stop-opacity=".16"/></linearGradient>')
    mo.append(f'<rect x="{x0+1}" width="{x1-x0-2}" height="34" fill="url(#pb)">'
              f'<animate attributeName="y" dur="11.3s" repeatCount="indefinite" values="{y0-34};{y1};{y1}" '
              f'keyTimes="0;.32;1"/><animate attributeName="opacity" dur="11.3s" repeatCount="indefinite" '
              f'values="0;1;1;0;0" keyTimes="0;.03;.29;.32;1"/></rect>')

    content = "".join(x for x in body if x) + f'<g class="mo">{"".join(mo)}</g><g class="st">{"".join(st)}</g>'
    title = "Sanjog Santra: CUDA, GPU architecture, HPC and efficient AI infrastructure"
    desc = ("Animated hero. Sanjog Santra, B.Tech CSE second year at IIEST Shibpur. Typed taglines: "
            + "; ".join(TAGLINES) + ". Each finished line launches work into a conceptual GPU die floorplan "
            "whose SM tiles, HBM stacks and an occupancy oscilloscope respond to the workload.")
    return svg(W, H, title, desc, content, "".join(defs), "".join(css))
