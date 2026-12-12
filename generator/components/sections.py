"""Section rails: an index pad, the title, and a routed trace that carries a
signal pulse from the title to an output via. A faint probe band scans the
rail. Each rail has a slightly different period so stacked rails never pulse
in unison."""
import tokens as T
from content import SECTIONS
from kit import EASE, clip_def, f, panel, surface_defs, svg
from svgtext import MONO_M, SORA_S, text

W, H = 1000, 48
# README uses real Markdown headings, so rails are drawn as titled dividers
# only when SHOW_TITLE is True (image-only headings, as an alternative).
SHOW_TITLE = False


def rail(key, idx, title, net, n):
    U = "s"
    period = 5.2 + n * 0.37
    defs = [surface_defs(U, glow=(0.0, 0.5)), clip_def(U, W, H, 10)]
    body = [panel(U, W, H, r=10, seal=False, marks=False)]
    # index pad
    body.append(f'<rect x="18.5" y="16.5" width="31" height="31" rx="4" fill="#0E1830" stroke="{T.BLUE}" '
                f'stroke-opacity=".6"/>')
    body.append(text(SORA_S, idx, 34, 37, 13, T.BLUE_HI, anchor="middle"))
    if SHOW_TITLE:
        body.append(text(SORA_S, title, 64, 40, 21, T.ICE))
        tx = 64 + SORA_S.width(title, 21) + 18
    else:  # divider variant: the README carries the real heading text
        tx = 64
    nx = W - 24 - MONO_M.width(net, 10, 1.2)
    # routed trace: run, jog down two pixels like a real route, to the via
    vx = nx - 22
    mid = tx + (vx - tx) * 0.62
    route = f"M{f(tx)} 32H{f(mid)}L{f(mid+6)} 38H{f(vx)}"
    body.append(f'<path d="{route}" stroke="{T.LINE2}" stroke-width="1.5"/>')
    body.append(f'<circle cx="{f(tx)}" cy="32" r="2.5" fill="{T.BLUE}"/>')
    body.append(f'<circle cx="{f(vx)}" cy="38" r="4" stroke="{T.VIOLET}" stroke-width="1.5"/>'
                f'<circle cx="{f(vx)}" cy="38" r="1.5" fill="{T.VIOLET_HI}"/>')
    body.append(text(MONO_M, net, W - 24, 42, 10, T.DIM, anchor="end", track=1.2))
    # tick marks along the trace (routing grid)
    body.append("".join(f'<path d="M{f(x)} 46V49" stroke="{T.LINE}"/>' for x in range(int(tx) + 12, int(vx), 24)))

    # pulse: a dash that travels the route, eased, then rests
    L = (mid - tx) + 8.5 + (vx - mid - 6)
    seg = 70
    css = (f".p{{stroke-dasharray:{seg} {f(L+seg)};stroke-dashoffset:{seg};"
           f"animation:p {period:.2f}s cubic-bezier(.45,0,.25,1) infinite}}"
           f"@keyframes p{{0%{{stroke-dashoffset:{seg}}}55%,100%{{stroke-dashoffset:{f(-L)}}}}}"
           f".v{{opacity:0;transform-box:fill-box;transform-origin:center;animation:v {period:.2f}s ease-out infinite}}"
           f"@keyframes v{{0%,52%{{opacity:0;transform:scale(.4)}}56%{{opacity:1}}80%,100%{{opacity:0;transform:scale(2.6)}}}}")
    mo = [f'<path class="p" d="{route}" stroke="{T.BLUE_HI}" stroke-width="2" stroke-linecap="round"/>',
          f'<circle class="v" cx="{f(vx)}" cy="38" r="5" stroke="{T.VIOLET_HI}"/>']
    # probe band
    defs.append(f'<linearGradient id="pb" x1="0" x2="1"><stop offset="0" stop-color="{T.BLUE}" stop-opacity="0"/>'
                f'<stop offset=".5" stop-color="{T.BLUE}" stop-opacity=".09"/><stop offset="1" stop-color="{T.BLUE}" '
                f'stop-opacity="0"/></linearGradient>')
    mo.append(f'<g clip-path="url(#sclip)"><rect y="0" width="160" height="{H}" fill="url(#pb)">'
              f'<animate attributeName="x" dur="{period*2.1:.2f}s" repeatCount="indefinite" values="-160;1000;1000" '
              f'keyTimes="0;.45;1" calcMode="spline" keySplines="{EASE};0 0 1 1"/></rect></g>')
    content = body[0] + '<g transform="translate(0 -8)">' + "".join(body[1:]) + f'<g class="mo">{"".join(mo)}</g></g>'
    return svg(W, H, f"{idx} {title}", f"Section header {idx}: {title}.", content, "".join(defs), css)


def build():
    return {f"section-{k}.svg": rail(k, i, t, n_, n) for n, (k, i, t, n_) in enumerate(SECTIONS)}
