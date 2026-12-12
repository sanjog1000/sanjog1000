"""Text-to-outline engine.

SVG shown through GitHub's <img> proxy cannot load web fonts, so every string
is shaped with HarfBuzz and emitted as vector outlines. Each distinct glyph is
written once per SVG file as a <path> in font units inside <defs>; every
occurrence is a <use> placed at its shaped advance. This keeps files small
and typography identical on every platform.

Usage:
    reset_glyphs()                  # at the start of each SVG file
    text(SORA_B, "Title", x, y, 40, fill)
    glyph_defs()                    # inside <defs>, after all text() calls
"""
from __future__ import annotations

import io
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

FONT_DIR = Path(__file__).parent / "fonts"

# glyphs referenced by the current SVG file: key -> path data (font units)
_USED: dict[str, str] = {}


class CompactPen(BasePen):
    """Relative, integer-rounded path data: ~40% smaller than absolute."""

    def __init__(self, gs):
        super().__init__(gs)
        self.out, self.cx, self.cy, self.sx, self.sy = [], 0, 0, 0, 0

    @staticmethod
    def _n(*vals):
        s = ""
        for v in vals:
            t = str(int(round(v)))
            s += t if (t.startswith("-") or not s) else " " + t
        return s

    def _rel(self, x, y):
        return round(x) - self.cx, round(y) - self.cy

    def _moveTo(self, pt):
        dx, dy = self._rel(*pt)
        self.out.append("m" + self._n(dx, dy))
        self.cx, self.cy = round(pt[0]), round(pt[1])
        self.sx, self.sy = self.cx, self.cy

    def _lineTo(self, pt):
        dx, dy = self._rel(*pt)
        if dy == 0:
            self.out.append("h" + self._n(dx))
        elif dx == 0:
            self.out.append("v" + self._n(dy))
        else:
            self.out.append("l" + self._n(dx, dy))
        self.cx, self.cy = round(pt[0]), round(pt[1])

    def _qCurveToOne(self, p1, p2):
        a = self._rel(*p1)
        b = self._rel(*p2)
        self.out.append("q" + self._n(*a, *b))
        self.cx, self.cy = round(p2[0]), round(p2[1])

    def _curveToOne(self, p1, p2, p3):
        a, b, c = self._rel(*p1), self._rel(*p2), self._rel(*p3)
        self.out.append("c" + self._n(*a, *b, *c))
        self.cx, self.cy = round(p3[0]), round(p3[1])

    def _closePath(self):
        self.out.append("z")
        self.cx, self.cy = self.sx, self.sy

    def getCommands(self):
        return "".join(self.out)


def _r(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


@dataclass(eq=False)
class Font:
    file: str
    key: str                      # short id used in glyph ids
    tt: TTFont = field(init=False, repr=False)
    face: hb.Face = field(init=False, repr=False)
    upem: int = field(init=False)

    def __post_init__(self):
        raw = TTFont(FONT_DIR / self.file)       # woff2 -> needs brotli
        raw.flavor = None
        buf = io.BytesIO()
        raw.save(buf)
        data = buf.getvalue()
        self.tt = TTFont(io.BytesIO(data))
        self.face = hb.Face(data)
        self.upem = self.tt["head"].unitsPerEm
        self._gs = self.tt.getGlyphSet()
        self._order = self.tt.getGlyphOrder()
        self._cmap = self.tt.getBestCmap()

    # ---------------------------------------------------------------- shaping
    @lru_cache(maxsize=4096)
    def shape(self, s: str, liga: bool = True):
        font = hb.Font(self.face)
        buf = hb.Buffer()
        buf.add_str(s)
        buf.guess_segment_properties()
        feats = {} if liga else {"liga": False, "calt": False, "dlig": False}
        hb.shape(font, buf, feats)
        return tuple(
            (i.codepoint, p.x_advance, p.x_offset, p.y_offset)
            for i, p in zip(buf.glyph_infos, buf.glyph_positions)
        )

    def missing(self, s: str) -> set[str]:
        return {c for c in s if c not in " \n" and ord(c) not in self._cmap}

    def width(self, s: str, size: float, track: float = 0.0, liga=True) -> float:
        g = self.shape(s, liga)
        adv = sum(a for _, a, _, _ in g) * size / self.upem
        return adv + track * max(len(g) - 1, 0)

    def advances(self, s: str, size: float, track: float = 0.0) -> list[float]:
        """Cumulative x after each character (ligatures disabled, so one glyph
        per character for the Latin subsets used here)."""
        g = self.shape(s, False)
        assert len(g) == len(s), f"glyph/char mismatch in {s!r}"
        out, x = [], 0.0
        for _, a, _, _ in g:
            x += a * size / self.upem
            out.append(x)
            x += track
        return out

    def cap(self, size: float) -> float:
        os2 = self.tt["OS/2"]
        ch = getattr(os2, "sCapHeight", 0) or int(self.upem * 0.7)
        return ch * size / self.upem

    # ---------------------------------------------------------------- outlines
    def _glyph_ref(self, gid: int) -> str | None:
        name = self._order[gid]
        k = f"{self.key}{gid}"
        if k not in _USED:
            pen = CompactPen(self._gs)
            self._gs[name].draw(pen)
            d = pen.getCommands()
            _USED[k] = d
        return k if _USED[k] else None


def reset_glyphs():
    _USED.clear()


def glyph_defs() -> str:
    return "".join(f'<path id="{k}" d="{d}"/>' for k, d in _USED.items() if d)


def text(font: Font, s: str, x: float, y: float, size: float, fill: str = "#fff",
         anchor: str = "start", track: float = 0.0, liga: bool = True,
         extra: str = "", opacity: float | None = None) -> str:
    """Outlined text. y is the baseline. Returns a <g>."""
    if not s:
        return ""
    miss = font.missing(s)
    if miss:
        raise ValueError(f"{font.file} lacks {sorted(miss)} in {s!r}")
    w = font.width(s, size, track, liga)
    if anchor == "middle":
        x -= w / 2
    elif anchor == "end":
        x -= w
    sc = size / font.upem
    tr_fu = track / sc
    uses, pen = [], 0.0
    for gid, adv, xo, yo in font.shape(s, liga):
        ref = font._glyph_ref(gid)
        if ref:
            ya = f' y="{_r(yo)}"' if yo else ""
            uses.append(f'<use href="#{ref}" x="{_r(pen + xo)}"{ya}/>')
        pen += adv + tr_fu
    op = f' opacity="{opacity}"' if opacity is not None else ""
    fl = f' fill="{fill}"' if fill is not None else ""
    s5 = f"{sc:.5f}".rstrip("0")
    return (f'<g transform="matrix({s5} 0 0 -{s5} {_r(x)} {_r(y)})"'
            f'{fl}{op}{extra}>{"".join(uses)}</g>')


# ----------------------------------------------------------------- font roles
SORA_B = Font("sora-latin-700-normal.woff2", "A")       # display / titles
SORA_S = Font("sora-latin-600-normal.woff2", "B")       # metrics, section titles
SANS = Font("ibm-plex-sans-latin-400-normal.woff2", "C")  # body copy
SANS_M = Font("ibm-plex-sans-latin-500-normal.woff2", "D")
SANS_S = Font("ibm-plex-sans-latin-600-normal.woff2", "E")
MONO = Font("IBMPlexMono-Regular.ttf", "F")  # labels, consoles
MONO_M = Font("IBMPlexMono-Medium.ttf", "G")
MONO_S = Font("IBMPlexMono-SemiBold.ttf", "H")
