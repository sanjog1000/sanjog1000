"""Shared SVG building blocks: document wrapper, surface textures, die-frame
panels, chips, and timeline helpers.

Motion / still convention
-------------------------
SMIL animation ignores `prefers-reduced-motion`, so every component that uses
SMIL places its moving layer in <g class="mo"> and a complete, readable final
frame in <g class="st">. The stylesheet hides `.st` normally and swaps the two
under reduced motion, where CSS animations are also disabled. CSS-animated
elements always use their finished state as the base style.
"""
from __future__ import annotations

import base64
import io
import random

from PIL import Image

import tokens as T
from svgtext import glyph_defs, reset_glyphs

RM_CSS = (".st{display:none}"
          "@media (prefers-reduced-motion:reduce){"
          ".mo{display:none}.st{display:inline}"
          "*{animation:none!important;transition:none!important}}")


def f(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


# ------------------------------------------------------------------ timeline
class Timeline:
    """Author motion in absolute seconds; emit normalised keyTimes."""

    def __init__(self, dur: float):
        self.dur = dur

    def kt(self, *secs: float) -> str:
        return ";".join(f"{min(max(s / self.dur, 0), 1):.4f}".rstrip("0").rstrip(".") or "0"
                        for s in secs)

    def steps(self, events, base) -> tuple[str, str]:
        """Discrete values from [(t, value)], starting at t=0 with base."""
        ev = sorted(events)
        ts, vs = [0.0], [base]
        for t, v in ev:
            if t <= 0:
                vs[0] = v
                continue
            ts.append(t)
            vs.append(v)
        if ts[-1] < self.dur:
            pass
        return self.kt(*ts), ";".join(str(v) for v in vs)

    def discrete(self, attr: str, events, base, extra: str = "") -> str:
        kts, vals = self.steps(events, base)
        return (f'<animate attributeName="{attr}" dur="{f(self.dur)}s" repeatCount="indefinite" '
                f'calcMode="discrete" keyTimes="{kts}" values="{vals}"{extra}/>')

    def linear(self, attr: str, pts, extra: str = "", spline: str | None = None) -> str:
        """pts: [(t, value)] with t in seconds; first t must be 0 and last = dur."""
        pts = list(pts)
        if pts[0][0] > 0:
            pts.insert(0, (0, pts[0][1]))
        if pts[-1][0] < self.dur:
            pts.append((self.dur, pts[-1][1]))
        kts = self.kt(*[p[0] for p in pts])
        vals = ";".join(str(p[1]) for p in pts)
        sp = ""
        if spline:
            sp = f' calcMode="spline" keySplines="{";".join([spline] * (len(pts) - 1))}"'
        return (f'<animate attributeName="{attr}" dur="{f(self.dur)}s" repeatCount="indefinite" '
                f'keyTimes="{kts}" values="{vals}"{sp}{extra}/>')


EASE = "0.4 0 0.2 1"      # standard ease-in-out for position changes
EASE_OUT = "0.2 0.7 0.3 1"


# ------------------------------------------------------------------ textures
def _noise_png(seed=11, size=72) -> str:
    rnd = random.Random(seed)
    im = Image.new("LA", (size, size))
    im.putdata([(255, rnd.randint(0, 13)) for _ in range(size * size)])
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


_NOISE = _noise_png()


def surface_defs(uid: str, glow=(0.85, 0.1), glow_col=T.BLUE, glow2=None, glow2_col=T.VIOLET) -> str:
    g2 = ""
    if glow2:
        g2 = (f'<radialGradient id="{uid}g2" cx="{glow2[0]}" cy="{glow2[1]}" r="0.6">'
              f'<stop offset="0" stop-color="{glow2_col}" stop-opacity=".16"/>'
              f'<stop offset="1" stop-color="{glow2_col}" stop-opacity="0"/></radialGradient>')
    return (
        f'<pattern id="{uid}gr" width="{T.GRID}" height="{T.GRID}" patternUnits="userSpaceOnUse">'
        f'<path d="M{T.GRID} 0H0V{T.GRID}" fill="none" stroke="#fff" stroke-opacity=".028"/></pattern>'
        f'<pattern id="{uid}gr4" width="{T.GRID*4}" height="{T.GRID*4}" patternUnits="userSpaceOnUse">'
        f'<path d="M{T.GRID*4} 0H0V{T.GRID*4}" fill="none" stroke="#fff" stroke-opacity=".035"/></pattern>'
        f'<pattern id="{uid}nz" width="72" height="72" patternUnits="userSpaceOnUse">'
        f'<image width="72" height="72" href="data:image/png;base64,{_NOISE}"/></pattern>'
        f'<radialGradient id="{uid}g1" cx="{glow[0]}" cy="{glow[1]}" r="0.75">'
        f'<stop offset="0" stop-color="{glow_col}" stop-opacity=".20"/>'
        f'<stop offset=".55" stop-color="{glow_col}" stop-opacity=".05"/>'
        f'<stop offset="1" stop-color="{glow_col}" stop-opacity="0"/></radialGradient>' + g2
    )


def panel(uid: str, w: float, h: float, r: float = T.R_CARD, glow2=False, seal=True,
          marks=True) -> str:
    """Die-frame card: fill, floorplan grid, glow, grain, seal ring, fiducials."""
    out = [
        f'<rect width="{w}" height="{h}" rx="{r}" fill="{T.PANEL}"/>',
        f'<g clip-path="url(#{uid}clip)">',
        f'<rect width="{w}" height="{h}" fill="url(#{uid}gr)"/>',
        f'<rect width="{w}" height="{h}" fill="url(#{uid}gr4)"/>',
        f'<rect width="{w}" height="{h}" fill="url(#{uid}g1)"/>',
    ]
    if glow2:
        out.append(f'<rect width="{w}" height="{h}" fill="url(#{uid}g2)"/>')
    out.append(f'<rect width="{w}" height="{h}" fill="url(#{uid}nz)" opacity=".7"/></g>')
    if seal:  # double seal ring like a die edge
        out.append(f'<rect x="6.5" y="6.5" width="{w-13}" height="{h-13}" rx="{max(r-5,3)}" fill="none" '
                   f'stroke="{T.LINE}" stroke-dasharray="2 3"/>')
    out.append(f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="{r}" fill="none" stroke="{T.LINE2}"/>')
    if marks:
        out.append(fiducial(w - 22, 22) + fiducial(22, h - 22))
    return "".join(out)


def fiducial(x, y, s=5, col=T.FAINT) -> str:
    return (f'<g stroke="{col}" fill="none" stroke-width="1"><circle cx="{f(x)}" cy="{f(y)}" r="{s}"/>'
            f'<path d="M{f(x-s-3)} {f(y)}H{f(x+s+3)}M{f(x)} {f(y-s-3)}V{f(y+s+3)}"/></g>')


def clip_def(uid: str, w, h, r=T.R_CARD) -> str:
    return f'<clipPath id="{uid}clip"><rect width="{w}" height="{h}" rx="{r}"/></clipPath>'


def svg(w: float, h: float, title: str, desc: str, body: str, defs: str = "", css: str = "") -> str:
    """Single document wrapper. Call reset_glyphs() before building `body`."""
    out = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(w)} {f(h)}" width="{f(w)}" height="{f(h)}" '
        f'role="img" aria-labelledby="t d" fill="none">'
        f'<title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>'
        f'<style>{css}{RM_CSS}</style>'
        f'<defs>{defs}{glyph_defs()}</defs>{body}</svg>'
    )
    reset_glyphs()
    return out


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


# ------------------------------------------------------------------ primitives
def pill(font, label: str, x, y, size=10.5, col=T.BLUE, fill="#0E1830", track=1.2, h=22, dot=True):
    from svgtext import text
    w = font.width(label, size, track) + (34 if dot else 20)
    tx = x + (24 if dot else 10)
    out = (f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{h}" rx="{h/2}" fill="{fill}" '
           f'stroke="{col}" stroke-opacity=".55"/>')
    if dot:
        out += f'<circle cx="{f(x+13)}" cy="{f(y+h/2)}" r="3" fill="{col}"/>'
    out += text(font, label, tx, y + h / 2 + size * 0.36, size, col, track=track)
    return out, w


def css_anim(name: str, frames: str) -> str:
    return f"@keyframes {name}{{{frames}}}"


def typed(font, s, x, y, size, fill, t0, cps, tl: Timeline, cid: str, t_hide=None, track=0.0):
    """Character-by-character reveal of outlined text via a stepped clip.
    Returns (clip_def, element, t_end, caret_events[(t, x)])."""
    from svgtext import text
    adv = font.advances(s, size, track)
    ev = [(t0 + (j + 1) * cps, f(adv[j] + 1)) for j in range(len(s))]
    if t_hide is not None:
        ev.append((t_hide, 0))
    cd = (f'<clipPath id="{cid}"><rect x="{f(x)}" y="{f(y - size * 1.1)}" height="{f(size * 1.5)}" width="0">'
          f'{tl.discrete("width", ev, 0)}</rect></clipPath>'
          f'<g id="{cid}t">{text(font, s, x, y, size, fill, liga=False, track=track)}</g>')
    el = f'<use href="#{cid}t" clip-path="url(#{cid})"/>'
    caret = [(tt, x + float(v) + 1) for tt, v in ev[:len(s)]]
    return cd, el, t0 + len(s) * cps, caret


def show_between(tl: Timeline, t_on, t_off=None, inner="", base=0):
    """Group visible from t_on (to t_off) on the shared clock."""
    ev = [(t_on, 1)] + ([(t_off, 0)] if t_off is not None else [])
    return f'<g opacity="{base}">{tl.discrete("opacity", ev, 0)}{inner}</g>'


def embed_jpeg(path, w, h, scale=1.4, quality=72, focus=0.5) -> str:
    """Crop (centre-weighted) to w:h, resize to scale*w, return a data URI."""
    from pathlib import Path
    im = Image.open(Path(__file__).parent / "media" / path).convert("RGB")
    W0, H0 = im.size
    ar = w / h
    if W0 / H0 > ar:
        cw = int(H0 * ar)
        x0 = int((W0 - cw) * focus)
        im = im.crop((x0, 0, x0 + cw, H0))
    else:
        ch = int(W0 / ar)
        y0 = int((H0 - ch) * focus)
        im = im.crop((0, y0, W0, y0 + ch))
    im = im.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def mc_noise_png(seed, size=64) -> str:
    """Monte Carlo style noise tile: dark holes and bright fireflies, palette PNG."""
    rnd = random.Random(seed)
    pal = [(0, 0, 0, 0), (0, 0, 0, 255), (8, 8, 12, 200), (255, 250, 235, 255), (255, 214, 150, 230),
           (150, 190, 255, 220), (30, 30, 36, 160), (255, 255, 255, 140)]
    im = Image.new("RGBA", (size, size))
    px = []
    for _ in range(size * size):
        r = rnd.random()
        px.append(pal[0] if r < 0.35 else pal[1 + int((r - 0.35) / 0.65 * 7) % 7])
    im.putdata(px)
    q = im.quantize(colors=8, method=Image.FASTOCTREE)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
