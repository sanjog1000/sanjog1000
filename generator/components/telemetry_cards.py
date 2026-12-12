"""GitHub telemetry rendered in the profile's own type system from
data/telemetry.json (public data only, written by telemetry.py).

telemetry/overview.svg       readouts, weekly sparkline, language floorplan
telemetry/contributions.svg  contribution calendar swept by a wavefront
"""
import json
from pathlib import Path

import tokens as T
from kit import clip_def, f, panel, surface_defs, svg
from svgtext import MONO_M, SANS, SORA_S, text

DATA = Path(__file__).resolve().parents[2] / "data" / "telemetry.json"
LANG_NAME = {"Cuda": "CUDA"}


def load():
    return json.loads(DATA.read_text(encoding="utf-8"))


def overview(d):
    W, H, U = 1000, 260, "o"
    defs = [surface_defs(U, glow=(0.2, 0.0)), clip_def(U, W, H)]
    body = [panel(U, W, H)]
    css = []
    body.append(text(MONO_M, "TELEMETRY · PUBLIC ACTIVITY", 28, 34, 10, T.MUTED, track=1.6))
    body.append(text(MONO_M, f"snapshot {d['snapshot_utc']} UTC", 972, 34, 10, T.DIM, anchor="end"))

    # --- weekly contributions sparkline
    cal = d["calendar"]
    weeks = [sum(x["count"] for x in cal[i:i + 7]) for i in range(0, len(cal), 7)]
    x0, y0, w, h = 28, 64, 520, 96
    body.append(text(SORA_S, str(d["contributions_year"]), x0, y0 + 26, 30, T.ICE))
    body.append(text(MONO_M, "contributions · last 12 months", x0 + SORA_S.width(str(d["contributions_year"]), 30) + 12,
                     y0 + 24, 10.5, T.MUTED))
    gx, gy, gw, gh = x0, y0 + 44, w, 64
    body.append(f'<rect x="{gx}.5" y="{gy}.5" width="{gw}" height="{gh}" rx="5" fill="{T.BG}" fill-opacity=".6" stroke="{T.LINE2}"/>')
    body.append("".join(f'<path d="M{gx + gw*k/12:.1f} {gy+3}V{gy+gh-3}" stroke="{T.LINE}" stroke-dasharray="1 3"/>' for k in range(1, 12)))
    mx = max(weeks) or 1
    pts = [(gx + 6 + (gw - 12) * i / (len(weeks) - 1), gy + gh - 6 - (gh - 14) * v / mx) for i, v in enumerate(weeks)]
    line = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts)
    area = line + f"L{f(pts[-1][0])} {gy+gh-6}L{f(pts[0][0])} {gy+gh-6}Z"
    defs.append(f'<linearGradient id="sa" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{T.BLUE}" stop-opacity=".4"/>'
                f'<stop offset="1" stop-color="{T.BLUE}" stop-opacity="0"/></linearGradient>')
    body.append(f'<path d="{area}" fill="url(#sa)"/>')
    L = sum(((pts[i+1][0]-pts[i][0])**2 + (pts[i+1][1]-pts[i][1])**2) ** .5 for i in range(len(pts)-1))
    css.append(f".sp{{stroke-dasharray:{L:.0f};animation:sp 10s cubic-bezier(.4,0,.2,1) infinite}}"
               f"@keyframes sp{{0%{{stroke-dashoffset:{L:.0f}}}35%,92%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:-{L:.0f}}}}}")
    body.append(f'<path d="{line}" stroke="{T.LINE2}" stroke-width="1.5"/>')
    body.append(f'<path class="sp" d="{line}" stroke="{T.BLUE_HI}" stroke-width="1.8" stroke-linejoin="round"/>')
    # peak week marker
    pk = weeks.index(mx)
    px_, py_ = pts[pk]
    body.append(f'<circle cx="{f(px_)}" cy="{f(py_)}" r="3.5" fill="{T.ICE}"/>')
    body.append(text(MONO_M, f"peak week {mx}", px_ + 8, py_ + 4 if py_ < gy + 20 else py_ - 6, 9, T.SOFT))
    body.append(text(MONO_M, cal[0]["date"][:7], gx, gy + gh + 14, 9, T.DIM))
    body.append(text(MONO_M, cal[-1]["date"][:7], gx + gw, gy + gh + 14, 9, T.DIM, anchor="end"))

    # --- readouts
    reads = [("ACTIVE DAYS", d["active_days"]), ("LONGEST STREAK", f"{d['longest_streak']} d"),
             ("CURRENT STREAK", f"{d['current_streak']} d"), ("PUBLIC REPOS", d["public_repos"]),
             ("FOLLOWERS", d["followers"])]
    for i, (lab, val) in enumerate(reads):
        x = 28 + i * 106
        y = 222
        body.append(f'<path d="M{x}.5 {y-18}V{y+12}" stroke="{T.BLUE if i < 3 else T.VIOLET}" stroke-width="2"/>')
        body.append(text(SORA_S, str(val), x + 10, y + 2, 17, T.ICE))
        body.append(text(MONO_M, lab, x + 10, y + 16, 8, T.DIM, track=0.6))

    # --- language floorplan
    langs = d["languages"]
    tot = sum(langs.values())
    top = list(langs.items())[:4]
    rest = tot - sum(v for _, v in top)
    items = [(LANG_NAME.get(k, k), v) for k, v in top] + ([("other", rest)] if rest else [])
    lx, ly, lw, lh = 580, 64, 392, 140
    body.append(text(MONO_M, "LANGUAGE AREA · bytes in public repos", lx, 58, 9.5, T.DIM, track=1))
    body.append(f'<rect x="{lx}.5" y="{ly+6}.5" width="{lw}" height="{lh}" rx="5" fill="{T.BG}" stroke="{T.LINE2}"/>')
    # slice-and-dice treemap: first block full height, the rest split vertically
    cols = [T.BLUE, T.VIOLET, "#3E6BD8", "#6A4BC4", "#2A3550"]
    x = lx + 4
    inner_w = lw - 8
    y_top, ih = ly + 10, lh - 8
    rects = []
    first_w = inner_w * items[0][1] / tot
    rects.append((x, y_top, first_w - 3, ih, items[0]))
    x2 = x + first_w
    rem = items[1:]
    rem_tot = sum(v for _, v in rem)
    w2 = inner_w - first_w
    second_w = w2 * rem[0][1] / rem_tot
    rects.append((x2, y_top, second_w - 3, ih, rem[0]))
    x3 = x2 + second_w
    w3 = inner_w - first_w - second_w
    rem2 = rem[1:]
    rt = sum(v for _, v in rem2)
    yy = y_top
    for it in rem2:
        hh = ih * it[1] / rt
        rects.append((x3, yy, w3, hh - 3, it))
        yy += hh
    css.append(".lb{animation:lb 11s ease-out infinite both;transform-box:fill-box;transform-origin:left}"
               "@keyframes lb{0%{transform:scaleX(0);opacity:0}8%{transform:scaleX(1);opacity:1}93%{opacity:1}100%{opacity:0}}")
    for i, (rx, ry, rw, rh, (name, v)) in enumerate(rects):
        col = cols[i]
        pct = 100 * v / tot
        body.append(f'<g class="lb" style="animation-delay:{0.2 + i*0.18:.2f}s">'
                    f'<rect x="{f(rx)}" y="{f(ry)}" width="{f(rw)}" height="{f(rh)}" rx="3" fill="{col}" fill-opacity=".28" stroke="{col}"/>'
                    f'<path d="M{f(rx)} {f(ry+rh-4)}h{f(rw)}" stroke="{col}" stroke-opacity=".5" stroke-dasharray="2 2"/>')
        if rh > 26 and rw > 44:
            body.append(text(SORA_S if rw > 80 else MONO_M, name, rx + 8, ry + 18, 12 if rw > 80 else 9.5, T.ICE))
            body.append(text(MONO_M, f"{pct:.1f}%", rx + 8, ry + (34 if rw > 80 else 30), 9.5, T.SOFT))
        body.append("</g>")
    # legend for small blocks
    lg_y = ly + lh + 30
    lgx = lx
    other_names = ", ".join(LANG_NAME.get(k, k) for k in list(langs)[4:])
    for i, (_, _, rw_, rh_, (name, v)) in enumerate(rects):
        if rh_ > 26 and rw_ > 44:
            continue
        pct = 100 * v / tot
        lab = f"{name} {pct:.1f}%" + (f" ({other_names})" if name == "other" else "")
        body.append(f'<rect x="{lgx}" y="{lg_y-8}" width="8" height="8" rx="1.5" fill="{cols[i]}"/>')
        body.append(text(MONO_M, lab, lgx + 12, lg_y, 9, T.MUTED))
        lgx += MONO_M.width(lab, 9) + 26
    # probe across the language die
    css.append(".lp{animation:lpp 11s cubic-bezier(.45,0,.55,1) infinite;opacity:0}"
               f"@keyframes lpp{{0%,20%{{transform:translateX(0);opacity:0}}22%{{opacity:1}}48%{{opacity:1}}50%,100%{{transform:translateX({lw-10}px);opacity:0}}}}")
    body.append(f'<g class="mo"><rect class="lp" x="{lx+4}" y="{ly+8}" width="2" height="{lh-4}" fill="{T.ICE}"/></g>')
    body.append(text(MONO_M, d["source"].split(";")[0], 972, 248, 8.5, T.DIM, anchor="end"))
    desc = (f"GitHub telemetry snapshot {d['snapshot_utc']} UTC: {d['contributions_year']} public contributions in the last year, "
            f"{d['active_days']} active days, longest streak {d['longest_streak']} days, current streak {d['current_streak']} days, "
            f"{d['public_repos']} public repositories, {d['followers']} followers. Languages by bytes: "
            + ", ".join(f"{n} {100*v/tot:.1f}%" for n, v in items) + ".")
    return svg(W, H, "GitHub telemetry", desc, "".join(body), "".join(defs), "".join(css))


def contributions(d):
    W, H, U = 1000, 212, "c"
    defs = [surface_defs(U, glow=(0.5, 1.0)), clip_def(U, W, H)]
    body = [panel(U, W, H)]
    cal = d["calendar"]
    body.append(text(MONO_M, "CONTRIBUTION WAVEFRONT", 28, 34, 10, T.MUTED, track=1.6))
    body.append(text(MONO_M, f"{d['contributions_year']} contributions · {d['active_days']} active days", 972, 34, 10, T.SOFT, anchor="end"))
    pitch, cs = 16, 12
    first_dow = (__import__("datetime").date.fromisoformat(cal[0]["date"]).weekday() + 1) % 7   # Sunday = 0
    gx, gy = 70, 56
    levels = [T.CELL, "#1C3570", "#2C55B8", T.BLUE, T.BLUE_HI]
    days = ["", "Mon", "", "Wed", "", "Fri", ""]
    for r, lab in enumerate(days):
        if lab:
            body.append(text(MONO_M, lab, gx - 10, gy + r * pitch + 10, 9, T.DIM, anchor="end"))
    PER = 12.0
    css = [f".w{{animation:w {PER}s cubic-bezier(.2,.7,.3,1) infinite both}}"
           "@keyframes w{0%{opacity:.18}2%{opacity:1}92%{opacity:1}100%{opacity:.18}}",
           f".k{{opacity:0;animation:k {PER}s ease-out infinite both}}"
           "@keyframes k{0%{opacity:0}.4%{opacity:1}6%{opacity:0}100%{opacity:0}}"]
    cols = {}
    last_month = None
    for i, day in enumerate(cal):
        idx = i + first_dow
        c, r = idx // 7, idx % 7
        x, y = gx + c * pitch, gy + r * pitch
        m = day["date"][5:7]
        if r == 0 or i == 0:
            if m != last_month and c < 52:
                import calendar as _c
                body.append(text(MONO_M, _c.month_abbr[int(m)], x, gy - 8, 9, T.DIM))
                last_month = m
        cols.setdefault(c, []).append(
            f'<rect x="{x}" y="{y}" width="{cs}" height="{cs}" rx="2.5" fill="{levels[day["level"]]}"'
            + (f' stroke="{T.BLUE_HI}" stroke-opacity=".6"' if day["level"] >= 3 else "") + "/>")
        if day["count"]:
            cols[c].append(f'<rect class="k" x="{x-2}" y="{y-2}" width="{cs+4}" height="{cs+4}" rx="3.5" stroke="{T.ICE}" '
                           f'style="animation-delay:{0.3 + c*0.075:.2f}s"/>')
    for c, items in cols.items():
        body.append(f'<g class="w" style="animation-delay:{0.3 + c*0.075:.2f}s">{"".join(items)}</g>')
    ncol = max(cols) + 1
    # wavefront bar
    span = ncol * pitch
    T_SW = ncol * 0.075
    frac = T_SW / PER * 100
    css.append(f".wf{{animation:wf {PER}s linear .3s infinite both;opacity:0}}"
               f"@keyframes wf{{0%{{transform:translateX(0);opacity:1}}{frac:.1f}%{{transform:translateX({span}px);opacity:1}}"
               f"{frac+1:.1f}%,100%{{transform:translateX({span}px);opacity:0}}}}")
    defs.append(f'<linearGradient id="wg" x1="0" x2="1"><stop offset="0" stop-color="{T.BLUE}" stop-opacity="0"/>'
                f'<stop offset="1" stop-color="{T.BLUE_HI}" stop-opacity=".45"/></linearGradient>')
    body.append(f'<g class="mo"><g class="wf"><rect x="{gx-40}" y="{gy-4}" width="40" height="{7*pitch+4}" fill="url(#wg)"/>'
                f'<rect x="{gx-1}" y="{gy-6}" width="2" height="{7*pitch+8}" fill="{T.ICE}"/></g></g>')
    # legend
    ly = gy + 7 * pitch + 18
    body.append(text(MONO_M, "less", gx, ly + 9, 9, T.DIM))
    for i, col in enumerate(levels):
        body.append(f'<rect x="{gx + 30 + i*16}" y="{ly}" width="12" height="12" rx="2.5" fill="{col}"/>')
    body.append(text(MONO_M, "more", gx + 30 + 5 * 16 + 4, ly + 9, 9, T.DIM))
    body.append(text(MONO_M, f"public calendar · snapshot {d['snapshot_utc']} UTC", 972, ly + 9, 9, T.DIM, anchor="end"))
    desc = f"Contribution calendar for the last year: {d['contributions_year']} public contributions on {d['active_days']} days."
    return svg(W, H, "Contribution calendar", desc, "".join(body), "".join(defs), "".join(css))


def build():
    d = load()
    return {"telemetry/overview.svg": overview(d), "telemetry/contributions.svg": contributions(d)}
