"""LuminaryRenderer: progressive sample accumulation over the real render.

The final frame is the actual 2500 x 1600, 150 SPP render from the
repository. Monte Carlo noise is illustrated by grain layers whose opacity
follows sigma ~ 1/sqrt(N) as the sample counter steps 1 -> 150; a small
plot draws the same curve with a marker that tracks the counter. The card
labels this as an illustrative noise model."""
import math

import tokens as T
from content import PROJECTS, project_number
from kit import Timeline, clip_def, embed_jpeg, f, mc_noise_png, panel, pill, show_between, surface_defs, svg
from svgtext import MONO_M, SANS, SORA_B, SORA_S, text

W, H = 490, 500
U = "l"
P = PROJECTS["luminary"]
SPP = [1, 2, 4, 8, 16, 32, 64, 150]


def build():
    defs = [surface_defs(U, glow=(0.85, 0.0), glow_col=T.VIOLET), clip_def(U, W, H)]
    body = [panel(U, W, H)]
    mo, st = [], []

    p_, pw = pill(MONO_M, P["status"], 24, 24, col=T.BLUE_HI)
    body.append(p_)
    body.append(text(MONO_M, "PROJECT " + project_number("luminary"), 24 + pw + 12, 39, 10, T.DIM, track=1.6))
    body.append(text(SORA_B, P["name"], 22, 86, 31, T.ICE))
    body.append(text(SANS, "C++17 Monte Carlo renderer: thin-lens depth of field,", 24, 110, 13.5, T.MUTED))
    body.append(text(SANS, "value noise, HDR tone mapping, gamma and bloom", 24, 128, 13.5, T.MUTED))

    ix, iy, iw, ih = 24, 144, 442, 236
    defs.append(f'<clipPath id="ri"><rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" rx="6"/></clipPath>')
    body.append(f'<image x="{ix}" y="{iy}" width="{iw}" height="{ih}" preserveAspectRatio="xMidYMid slice" '
                f'clip-path="url(#ri)" href="{embed_jpeg("luminary-final.png", iw, ih, scale=1.45, quality=70, focus=0.45)}"/>')

    # timeline: stage durations grow, then hold on the clean frame
    durs = [0.55, 0.55, 0.6, 0.7, 0.8, 0.9, 1.0, 3.4]
    starts, t = [], 0.4
    for d in durs:
        starts.append(t)
        t += d
    DUR = round(t + 0.25, 2)
    tl = Timeline(DUR)
    # grain layers: three different patterns alternate per stage, opacity ~ 1/sqrt(N)
    for k in range(3):
        defs.append(f'<pattern id="nz{k}" width="64" height="64" patternUnits="userSpaceOnUse" '
                    f'patternTransform="scale(1.15)"><image width="64" height="64" style="image-rendering:pixelated" '
                    f'href="{mc_noise_png(100 + k)}"/></pattern>')
    noise = []
    for k in range(3):
        pts = [(0, 0)]
        for i, (s, n) in enumerate(zip(starts, SPP)):
            op = 0.92 / math.sqrt(n) if i % 3 == k else 0
            op = op if n < 150 else 0
            pts += [(s, f(op)), (s + durs[i] - 0.01, f(op))]
        pts.append((DUR - 0.25, 0))
        pts.append((DUR, f(0.92) if k == 0 else 0))
        # discrete steps (accumulation arrives batch by batch)
        ev = [(tt, v) for tt, v in pts]
        noise.append(f'<rect x="{ix}" y="{iy}" width="{iw}" height="{ih}" fill="url(#nz{k})" clip-path="url(#ri)" opacity="{f(.92) if k == 0 else 0}">'
                  f'{tl.discrete("opacity", ev, f(.92) if k == 0 else 0)}</rect>')
    body.append(f'<g class="mo">{"".join(noise)}</g>')
    body.append(f'<rect x="{ix}.5" y="{iy}.5" width="{iw-1}" height="{ih-1}" rx="6" stroke="{T.LINE2}"/>')
    # SPP counter chip
    body.append(f'<rect x="{ix+10}" y="{iy+10}" width="118" height="30" rx="5" fill="{T.BG}" fill-opacity=".82" stroke="{T.LINE2}"/>')
    body.append(text(MONO_M, "SPP", ix + 20, iy + 30, 10, T.DIM, track=1.4))
    for i, n in enumerate(SPP):
        lab = text(SORA_S, str(n), ix + 118, iy + 32, 16, T.ICE if n == 150 else T.BLUE_HI, anchor="end")
        end = starts[i + 1] if i + 1 < len(starts) else DUR
        mo.append(show_between(tl, starts[i], end, lab, base=1 if i == 0 else 0))
        if n == 150:
            st.append(lab)
    body.append(f'<rect x="{ix+iw-168}" y="{iy+ih-28}" width="158" height="18" rx="3" fill="{T.BG}" fill-opacity=".78"/>')
    body.append(text(MONO_M, "actual 150 SPP render", ix + iw - 18, iy + ih - 15, 9.5, T.SOFT, anchor="end", track=0.4))

    # ------------------------------------------------------------ noise plot
    px0, py0, pw_, ph = 24, 398, 250, 66
    body.append(text(MONO_M, "NOISE  ~ 1/√N", px0, py0 - 4, 9.5, T.DIM, track=1.2))
    body.append(f'<rect x="{px0}.5" y="{py0+4}.5" width="{pw_}" height="{ph}" rx="4" fill="{T.BG}" fill-opacity=".6" stroke="{T.LINE2}"/>')
    def map_(n, s):
        u = math.log2(n) / math.log2(150)
        return px0 + 8 + u * (pw_ - 16), py0 + 10 + (1 - s) * (ph - 14)
    curve = [map_(n, 1 / math.sqrt(n)) for n in [1 + i * 149 / 60 for i in range(61)]]
    d = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in curve)
    body.append(f'<path d="{d}" stroke="{T.VIOLET_HI}" stroke-width="1.5"/>')
    for n in SPP:
        x, y = map_(n, 1 / math.sqrt(n))
        body.append(f'<path d="M{f(x)} {py0+ph}v3" stroke="{T.FAINT}"/>')
    ev_x = [(s, f(map_(n, 1 / math.sqrt(n))[0])) for s, n in zip(starts, SPP)]
    ev_y = [(s, f(map_(n, 1 / math.sqrt(n))[1])) for s, n in zip(starts, SPP)]
    x0_, y0_ = map_(1, 1)
    mo.append(f'<circle r="4" fill="{T.ICE}" cx="{f(x0_)}" cy="{f(y0_)}">{tl.discrete("cx", ev_x, f(x0_))}{tl.discrete("cy", ev_y, f(y0_))}</circle>')
    xe, ye = map_(150, 1 / math.sqrt(150))
    st.append(f'<circle r="4" fill="{T.ICE}" cx="{f(xe)}" cy="{f(ye)}"/>')
    body.append(text(MONO_M, "1", px0 + 8, py0 + ph + 16, 8.5, T.DIM))
    body.append(text(MONO_M, "150 spp", px0 + pw_ - 8, py0 + ph + 16, 8.5, T.DIM, anchor="end"))

    # metrics
    body.append(text(SORA_S, "150", 300, 420, 20, T.ICE))
    body.append(text(MONO_M, "samples / pixel", 300, 436, 9, T.MUTED))
    body.append(text(SORA_S, "2500×1600", 300, 466, 20, T.ICE))
    body.append(text(MONO_M, "final frame · CPU", 300, 482, 9, T.MUTED))
    body.append(text(MONO_M, "illustrative grain model", px0 + pw_, py0 - 4, 9, T.VIOLET_HI, anchor="end"))

    content = "".join(body) + f'<g class="mo">{"".join(mo)}</g><g class="st">{"".join(st)}</g>'
    desc = ("LuminaryRenderer, a C++17 CPU Monte Carlo path tracer. The actual 2500 by 1600 render at 150 samples per pixel "
            "is shown while an illustrative grain layer fades as one over the square root of the sample count, with a "
            "matching noise plot.")
    return svg(W, H, "LuminaryRenderer: progressive sample accumulation", desc, content, "".join(defs))
