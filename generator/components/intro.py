"""Identity panel: a query console that types a command and writes back a
profile record (keys, routed leaders, values typed at output speed), next to
a methodology loop where a token circulates IMPLEMENT -> VERIFY -> MEASURE ->
OPTIMIZE. The console loops with a long hold so it is never missed."""
import tokens as T
from content import METHOD, PROFILE, WHOAMI
from kit import EASE, Timeline, clip_def, f, panel, show_between, surface_defs, svg, typed
from svgtext import MONO, SANS, SORA_S, text

W, H = 1000, 318
U = "i"


def build():
    defs = [surface_defs(U, glow=(0.95, 0.0), glow2=(0.0, 1.0)), clip_def(U, W, H)]
    body = [panel(U, W, H, glow2=True)]
    mo, st, under, nodes_l = [], [], [], []

    # ------------------------------------------------------------ console frame
    cx0, cx1 = 24, 604
    body.append(f'<rect x="{cx0}.5" y="22.5" width="{cx1-cx0}" height="{H-45}" rx="9" fill="{T.BG}" '
                f'fill-opacity=".72" stroke="{T.LINE2}"/>')
    body.append(f'<path d="M{cx0} 52.5H{cx1}" stroke="{T.LINE2}"/>')
    body.append(f'<rect x="40" y="33" width="8" height="8" rx="1.5" fill="{T.BLUE}"/>'
                f'<rect x="52" y="33" width="8" height="8" rx="1.5" stroke="{T.LINE2}"/>'
                f'<rect x="64" y="33" width="8" height="8" rx="1.5" stroke="{T.LINE2}"/>')
    body.append(text(MONO, "IDENTITY CONSOLE", 86, 41, 10, T.MUTED, track=1.6))
    body.append(text(MONO, "tty0 · utf-8", cx1 - 16, 41, 10, T.DIM, anchor="end"))

    DUR = 19.0
    tl = Timeline(DUR)
    HIDE = 17.4                     # wipe and restart
    x, y0, lh, sz = 44, 82, 24.5, 13.5
    # prompt + command
    prompt = text(MONO, "sanjog@iiest", x, y0, sz, T.BLUE_HI) + text(MONO, ":~$", x + MONO.width("sanjog@iiest", sz), y0, sz, T.DIM)
    cmd_x = x + MONO.width("sanjog@iiest:~$ ", sz)
    mo.append(show_between(tl, 0.3, HIDE, prompt))
    st.append(prompt)
    cmd = "query --profile sanjog1000 --verbose"
    cd, el, t, car = typed(MONO, cmd, cmd_x, y0, sz, T.ICE, 0.6, 0.045, tl, "c0", HIDE)
    defs.append(cd); mo.append(el)
    st.append('<use href="#c0t"/>')
    caret_ev = [(0.0, f(cmd_x + 1))] + [(a, f(b)) for a, b in car]
    t += 0.45

    # records
    kx, vx = x + 14, x + 132
    for n, (k, v) in enumerate(WHOAMI):
        yy = y0 + 14 + (n + 1) * lh - 6
        key = text(MONO, k, kx, yy, 12.5, T.DIM)
        bullet = f'<rect x="{x}" y="{yy-7}" width="5" height="5" fill="{T.VIOLET if n in (4, 5) else T.BLUE}"/>'
        lead_x0 = kx + MONO.width(k, 12.5) + 8
        lead = f'<path d="M{f(lead_x0)} {yy-4}H{vx-10}" stroke="{T.LINE2}" stroke-dasharray="1 3"/>'
        mo.append(show_between(tl, t, HIDE, bullet + key))
        # leader grows toward the value
        mo.append(show_between(tl, t + 0.05, HIDE, lead))
        col = T.ICE if n == 0 else T.SOFT
        cd, el, tend, car = typed(MONO, v, vx, yy, 12.5, col, t + 0.12, 0.014, tl, f"c{n+1}", HIDE)
        defs.append(cd); mo.append(el)
        caret_ev += [(a, f(b)) for a, b in car]
        st.append(bullet + key + lead + f'<use href="#c{n+1}t"/>')
        t = tend + 0.2
    # final prompt
    yy = y0 + 14 + (len(WHOAMI) + 1) * lh - 2
    fp = text(MONO, "sanjog@iiest", x, yy, sz, T.BLUE_HI) + text(MONO, ":~$", x + MONO.width("sanjog@iiest", sz), yy, sz, T.DIM)
    mo.append(show_between(tl, t, HIDE, fp))
    st.append(fp)
    # caret: follows command, jumps along values, parks on the final prompt
    caret_ev.append((t, f(cmd_x + 1)))
    caret_ev.append((HIDE, f(cmd_x + 1)))
    # caret y follows the line currently being written
    ys_ev = [(0.0, y0 - 11)]
    tt = 0.6 + len(cmd) * 0.045 + 0.45
    for n, (k, v) in enumerate(WHOAMI):
        ys_ev.append((tt + 0.12, y0 + 14 + (n + 1) * lh - 6 - 10.5))
        tt = tt + 0.12 + len(v) * 0.014 + 0.2
    ys_ev.append((t, yy - 11))
    ys_ev.append((HIDE, y0 - 11))
    mo.append(f'<rect width="8" height="14" fill="{T.BLUE}" x="{f(cmd_x+1)}" y="{y0-11}">'
              f'{tl.discrete("x", caret_ev, f(cmd_x + 1))}'
              f'{tl.discrete("y", [(a, f(b)) for a, b in ys_ev], y0 - 11)}'
              f'<animate attributeName="opacity" dur="1s" repeatCount="indefinite" values="1;1;.1;.1" keyTimes="0;.5;.5;1"/></rect>')
    st.append(f'<rect width="8" height="14" fill="{T.BLUE}" x="{f(cmd_x+1)}" y="{yy-11}"/>')
    # wipe band at restart
    mo.append(f'<rect x="{cx0+1}" width="{cx1-cx0-2}" height="20" fill="{T.BLUE}" fill-opacity=".10" opacity="0">'
              f'{tl.linear("y", [(HIDE - 0.5, 50), (HIDE, H - 40)])}'
              f'{tl.linear("opacity", [(HIDE - 0.52, 0), (HIDE - 0.5, 1), (HIDE, 1), (HIDE + 0.05, 0)])}</rect>')

    # ------------------------------------------------------------ method loop
    body.append(text(MONO, "METHOD", 630, 46, 10, T.MUTED, track=1.6))
    body.append(text(MONO, "how each project is built", 948, 46, 10, T.DIM, anchor="end"))
    nodes = [(640, 72), (820, 72), (820, 192), (640, 192)]
    subs = ["write it from scratch", "check against a reference", "find where time goes", "change one thing, re-test"]
    nw, nh = 142, 64
    # loop route through node centres, orthogonal with rounded corners
    cxs = [(nx + nw / 2, ny + nh / 2) for nx, ny in nodes]
    loop = (f"M{cxs[0][0]} {cxs[0][1]}H{cxs[1][0]}V{cxs[2][1]}H{cxs[3][0]}Z")
    body.append(f'<path d="{loop}" stroke="{T.LINE2}" stroke-width="2"/>')
    css = (f".lp{{stroke-dasharray:3 9;animation:lp 1.6s linear infinite}}@keyframes lp{{to{{stroke-dashoffset:-24}}}}")
    under.append(f'<path class="lp" d="{loop}" stroke="{T.BLUE}" stroke-opacity=".5" stroke-width="2"/>')
    P = 8.0
    ltl = Timeline(P)
    for i, ((nx, ny), lab, sub) in enumerate(zip(nodes, METHOD, subs)):
        nodes_l.append(f'<rect x="{nx}.5" y="{ny}.5" width="{nw}" height="{nh}" rx="6" fill="{T.PANEL2}" stroke="{T.LINE2}"/>')
        nodes_l.append(text(MONO, f"0{i+1}", nx + 12, ny + 22, 9.5, T.DIM, track=1))
        nodes_l.append(text(SORA_S, lab, nx + 12, ny + 42, 14.5, T.ICE, track=0.8))
        nodes_l.append(text(SANS, sub, nx + 12, ny + 57, 10.5, T.MUTED))
        # node lights when the token arrives (quarter of the period each)
        ta = i * P / 4
        pts = [(0, 0), (ta, 0), (ta + 0.12, 1), (ta + 1.6, 0.25), (ta + 2.0, 0)] if i else \
              [(0, 1), (1.6, .25), (2.0, 0), (P - 0.12, 0), (P, 1)]
        pts = sorted(pts)
        mo.append(f'<rect x="{nx}" y="{ny}" width="{nw+1}" height="{nh+1}" rx="6" fill="{T.BLUE}" fill-opacity=".14" '
                  f'stroke="{T.BLUE_HI}" opacity="0">{ltl.linear("opacity", pts)}</rect>')
    # token: rides the loop, dwelling briefly at each node centre
    seg = [abs(cxs[1][0] - cxs[0][0]), abs(cxs[2][1] - cxs[1][1]), abs(cxs[3][0] - cxs[2][0]), abs(cxs[0][1] - cxs[3][1])]
    tot = sum(seg)
    kp, kt, acc = [], [], 0
    for i in range(4):
        a = acc / tot
        acc += seg[i]
        b = acc / tot
        kp += [a, a, b]
        kt += [i / 4, i / 4 + 0.08, (i + 1) / 4]
    kp_s = ";".join(f"{v:.4f}" for v in kp)
    kt_s = ";".join(f"{v:.4f}" for v in kt)
    under.append(f'<g><circle r="9" fill="{T.BLUE}" fill-opacity=".22"/><circle r="4" fill="{T.ICE}"/>'
              f'<animateMotion dur="{P}s" repeatCount="indefinite" path="{loop}" keyPoints="{kp_s}" '
              f'keyTimes="{kt_s}" calcMode="spline" keySplines="{";".join([("0 0 1 1" if j % 3 == 0 else EASE) for j in range(len(kp)-1)])}"/></g>')
    # centre badge
    body.append(f'<rect x="742.5" y="150.5" width="100" height="26" rx="13" fill="{T.BG}" stroke="{T.VIOLET}" stroke-opacity=".6"/>')
    body.append(text(MONO, "BASELINE FIRST", 792.5, 167.5, 8.5, T.VIOLET_HI, anchor="middle", track=1.1))
    # quote under loop
    body.append(f'<path d="M630 276.5H976" stroke="{T.LINE}"/>')
    body.append(text(SANS, "“Optimizing an incorrect result makes it harder to understand", 630, 288, 11, T.MUTED))
    body.append(text(SANS, "both the algorithm and the hardware.”  — from my portfolio", 630, 302, 11, T.MUTED))

    content = "".join(body) + f'<g class="mo">{"".join(under)}</g>' + "".join(nodes_l) + f'<g class="mo">{"".join(mo)}</g><g class="st">{"".join(st)}</g>'
    desc = ("Identity console. " + "; ".join(f"{k}: {v}" for k, v in WHOAMI) +
            ". Method loop: implement, verify, measure, optimize.")
    return svg(W, H, "Identity: Sanjog Santra", desc, content, "".join(defs), css)
