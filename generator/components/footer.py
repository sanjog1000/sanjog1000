"""Footer: wafer sort. A prober steps die by die in serpentine order across
a wafer; each probed die reports and turns blue. When the wafer is done the
yield readout completes, the wafer holds, then resets. The closing line is
the author's own phrase from the current README."""
import math

import tokens as T
from content import PROFILE
from kit import Timeline, clip_def, f, panel, show_between, surface_defs, svg
from svgtext import MONO_M, SANS, SORA_B, SORA_S, text

W, H = 1000, 230
U = "f"


def build():
    defs = [surface_defs(U, glow=(0.78, 0.5), glow2=(0.0, 0.0)), clip_def(U, W, H)]
    body = [panel(U, W, H, glow2=True)]
    mo, st = [], []

    body.append(text(MONO_M, "END OF LINE · WAFER SORT", 40, 50, 10, T.MUTED, track=1.6))
    body.append(text(SORA_B, "Build it. Measure it.", 38, 98, 30, T.ICE))
    body.append(text(SORA_B, "Understand it.", 38, 136, 30, T.BLUE_HI))
    body.append(text(SANS, "Building, measuring and understanding high-performance systems,", 40, 168, 13.5, T.MUTED))
    body.append(text(SANS, "not just using them.", 40, 186, 13.5, T.MUTED))
    body.append(text(MONO_M, "SANJOG SANTRA · IIEST SHIBPUR · 2026", 40, 212, 9.5, T.DIM, track=1.4))

    # wafer
    cx, cy, R = 760, 115, 92
    defs.append(f'<radialGradient id="wf" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#1B2640"/>'
                f'<stop offset="1" stop-color="{T.PANEL2}"/></radialGradient>')
    defs.append(f'<clipPath id="wc"><circle cx="{cx}" cy="{cy}" r="{R-3}"/></clipPath>')
    body.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#wf)" stroke="{T.LINE2}" stroke-width="1.5"/>')
    body.append(f'<path d="M{cx-7} {cy+R-1}l7-7 7 7" fill="{T.PANEL}" stroke="{T.LINE2}"/>')   # notch
    d = 17
    dies = []
    n = int(R * 2 / d) + 1
    for r in range(n):
        y = cy - R + 4 + r * d
        row = []
        for c in range(n):
            x = cx - R + 4 + c * d
            corners = [(x, y), (x + d - 2, y), (x, y + d - 2), (x + d - 2, y + d - 2)]
            if all(math.hypot(px - cx, py - cy) < R - 4 for px, py in corners):
                row.append((x, y))
        if r % 2:
            row.reverse()
        dies += row
    for x, y in dies:
        body.append(f'<rect x="{x}.5" y="{y}.5" width="{d-3}" height="{d-3}" rx="1.5" fill="{T.CELL}" stroke="{T.LINE2}"/>')
    # schedule
    STEPD = 0.11
    t0 = 0.6
    end_probe = t0 + len(dies) * STEPD
    HOLD = 3.0
    DUR = round(end_probe + HOLD + 0.6, 2)
    tl = Timeline(DUR)
    rnd = [((i * 37) % 23) for i in range(len(dies))]
    for i, (x, y) in enumerate(dies):
        tp = t0 + i * STEPD
        col = T.BLUE
        mo.append(f'<rect x="{x+1}" y="{y+1}" width="{d-4}" height="{d-4}" rx="1" fill="{col}" opacity="0">'
                  f'{tl.linear("opacity", [(tp, 0), (tp + .04, 1), (tp + .3, .7), (end_probe + HOLD, .7), (DUR - .2, 0)])}</rect>')
        st.append(f'<rect x="{x+1}" y="{y+1}" width="{d-4}" height="{d-4}" rx="1" fill="{col}" opacity=".7"/>')
    # prober head follows the serpentine
    xs = [(t0 + i * STEPD, f(x + (d - 3) / 2)) for i, (x, y) in enumerate(dies)]
    ys = [(t0 + i * STEPD, f(y + (d - 3) / 2)) for i, (x, y) in enumerate(dies)]
    x0, y0 = dies[0]
    head = (f'<g opacity="0">{tl.linear("opacity", [(t0 - .2, 0), (t0, 1), (end_probe, 1), (end_probe + .3, 0)])}'
            f'<circle r="11" stroke="{T.ICE}" stroke-opacity=".8" cx="{x0}" cy="{y0}">{tl.discrete("cx", xs, f(x0))}{tl.discrete("cy", ys, f(y0))}</circle>'
            f'<circle r="2.5" fill="{T.ICE}" cx="{x0}" cy="{y0}">{tl.discrete("cx", xs, f(x0))}{tl.discrete("cy", ys, f(y0))}</circle></g>')
    mo.append(head)
    # readout
    rx = 892
    body.append(text(MONO_M, "DIES", rx, 64, 9.5, T.DIM, track=1.4))
    body.append(text(MONO_M, "PROBED", rx, 120, 9.5, T.DIM, track=1.4))
    body.append(text(SORA_S, f"{len(dies)}", rx, 88, 20, T.ICE))
    # probed counter: stepped in tens
    steps = list(range(0, len(dies) + 1, 10))
    if steps[-1] != len(dies):
        steps.append(len(dies))
    for j, v in enumerate(steps):
        ta = t0 + v * STEPD
        tb = t0 + steps[j + 1] * STEPD if j + 1 < len(steps) else DUR - 0.2
        lab = text(SORA_S, f"{v}", rx, 144, 20, T.BLUE_HI if v == len(dies) else T.SOFT)
        mo.append(show_between(tl, ta, tb, lab, base=1 if j == 0 else 0))
        if v == len(dies):
            st.append(lab)
    body.append(text(MONO_M, "conceptual", rx, 172, 9, T.DIM))
    body.append(text(MONO_M, "serpentine", rx, 186, 9, T.DIM))
    content = "".join(body) + f'<g class="mo">{"".join(mo)}</g><g class="st">{"".join(st)}</g>'
    return svg(W, H, "Build it. Measure it. Understand it.",
               "Closing panel: a prober steps across a wafer die by die. " + PROFILE["quote"], content, "".join(defs))
