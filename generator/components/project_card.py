"""Compact project card for "additional" projects: one reusable layout, no
per-project artwork. Everything comes from the project's registry entry in
content.py (status, sub, metrics, tags, repo).

Motion matches the featured cards: a signal packet runs along the header
trace, each metric cell lights as the packet passes it, and the status dot
breathes. The static layer is complete on its own, so reduced motion only
drops the decorative layer.
"""
import tokens as T
from content import PROJECTS, project_number
from kit import Timeline, clip_def, f, panel, pill, surface_defs, svg
from svgtext import MONO_M, SANS, SORA_B, SORA_S, text

W, H = 490, 224
DUR = 6.0


def _wrap(s, size, width):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if SANS.width((cur + " " + w).strip(), size) > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return lines + [cur]


def build_card(key):
    P = PROJECTS[key]
    U = "c"
    tl = Timeline(DUR)
    defs = [surface_defs(U, glow=(0.9, 0.0)), clip_def(U, W, H)]
    body = [panel(U, W, H)]
    mo = []

    p_, pw = pill(MONO_M, P["status"] or "PROJECT", 24, 22, col=T.BLUE_HI)
    body.append(p_)
    body.append(text(MONO_M, "PROJECT " + project_number(key), 24 + pw + 12, 37, 10, T.DIM, track=1.6))
    body.append(text(SORA_B, P["name"], 22, 82, 27, T.ICE))
    for j, ln in enumerate(_wrap(P["sub"], 13, W - 48)[:2]):
        body.append(text(SANS, ln, 24, 104 + j * 17, 13, T.MUTED))

    # header trace + metric cells
    ty = 140
    body.append(f'<path d="M24 {ty}.5H466" stroke="{T.TRACE}" stroke-width="1.5"/>')
    mets = P.get("metrics", [])[:3]
    cw = (W - 48 - 8 * (len(mets) - 1)) / max(len(mets), 1)
    for i, (val, lab) in enumerate(mets):
        x = 24 + i * (cw + 8)
        cell = (f'<rect x="{f(x)}" y="{ty+10}" width="{f(cw)}" height="44" rx="6" fill="{T.PANEL2}" stroke="{T.LINE2}"/>'
                + text(SORA_S, val, x + 12, ty + 33, 16, T.ICE) + text(MONO_M, lab, x + 12, ty + 47, 9, T.MUTED))
        body.append(cell)
        hit = (x + cw / 2 - 24) / 442 * (DUR - 1.0) + 0.3
        mo.append(f'<rect x="{f(x)}" y="{ty+10}" width="{f(cw)}" height="44" rx="6" fill="{T.BLUE}" fill-opacity=".1" '
                  f'stroke="{T.BLUE_HI}" stroke-opacity=".8" opacity="0">'
                  f'{tl.linear("opacity", [(hit - .05, 0), (hit, 1), (hit + 1.2, 0)])}</rect>')
    # packet along the trace
    kt = tl.kt(0, 0.3, DUR - 0.7, DUR)
    mo.append(f'<g><circle r="8" fill="{T.BLUE}" fill-opacity=".25"/><circle r="3" fill="{T.BLUE_HI}"/>'
              f'{tl.linear("opacity", [(0, 0), (0.3, 1), (DUR - 0.9, 1), (DUR - 0.7, 0)])}'
              f'<animateMotion dur="{f(DUR)}s" repeatCount="indefinite" path="M24 {ty+.5}H466" keyPoints="0;0;1;1" '
              f'keyTimes="{kt}" calcMode="linear"/></g>')
    mo.append(f'<circle cx="37" cy="33" r="6" fill="{T.BLUE_HI}" fill-opacity=".35">'
              f'<animate attributeName="r" values="3;7;3" dur="2s" repeatCount="indefinite"/>'
              f'<animate attributeName="fill-opacity" values=".45;0;.45" dur="2s" repeatCount="indefinite"/></circle>')

    body.append(f'<path d="M24 {H-34}.5H466" stroke="{T.LINE}"/>')
    body.append(text(MONO_M, " · ".join(P.get("tags", [])[:5]), 42, H - 14, 10.5, T.DIM))
    repo = (P["repo"] or "").replace("https://", "")
    body.append(text(MONO_M, repo, 466, H - 14, 9.5, T.DIM, anchor="end", track=0.4))

    content = "".join(body) + f'<g class="mo">{"".join(mo)}</g>'
    desc = (f'{P["name"]}. {P["sub"]}. '
            + "; ".join(f"{v} {l}" for v, l in mets) + (". " if mets else "")
            + "Stack: " + ", ".join(P.get("tags", [])) + ".")
    return svg(W, H, f'{P["name"]}: project card', desc, content, "".join(defs))
