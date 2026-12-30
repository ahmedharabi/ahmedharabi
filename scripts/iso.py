"""A small isometric drawing kit that writes animated SVG.

World axes: x runs right and towards you, y runs left and towards you, z is up.
Everything is flat polygons, and all motion is CSS keyframes, because GitHub
shows README images with scripts and outside requests switched off.
"""
import base64, io
from contextlib import contextmanager
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

FONTS = Path(__file__).parent / "fonts"
OUT = "cubic-bezier(.16,1,.3,1)"      # arrivals
IO = "cubic-bezier(.65,0,.35,1)"      # travel
LIN = "linear"


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") if v else "0"


class Scene:
    def __init__(self, w, h, label, loop, cam=((.9, .32), (-.75, .38), .92), s=21, at=(0, 0)):
        self.w, self.h, self.label, self.loop = w, h, label, loop
        self.ex, self.ey, self.ez = cam
        self.s, self.at = s, at
        self.b, self.css, self.used, self.k = [], [], {}, 0

    # ---- projection
    def d(self, x, y, z=0):
        """Screen offset of a world move."""
        s = self.s
        return ((x * self.ex[0] + y * self.ey[0]) * s,
                (x * self.ex[1] + y * self.ey[1] - z * self.ez) * s)

    def p(self, x, y, z=0):
        a, b = self.d(x, y, z)
        return a + self.at[0], b + self.at[1]

    # ---- drawing
    def add(self, s):
        self.b.append(s)

    def poly(self, pts, fill, extra=""):
        q = " ".join(f"{n(a)},{n(b)}" for a, b in (self.p(*p) for p in pts))
        st = "" if "stroke" in extra or fill == "none" else f' stroke="{fill}" stroke-width=".6" stroke-linejoin="round"'
        self.add(f'<polygon points="{q}" fill="{fill}"{st} {extra}/>')

    def top(self, x, y, z, w, d, fill, extra=""):
        self.poly([(x, y, z), (x + w, y, z), (x + w, y + d, z), (x, y + d, z)], fill, extra)

    def left(self, x, y, z, w, h, fill, extra=""):
        """Rectangle standing on the face that looks towards +y."""
        self.poly([(x, y, z + h), (x + w, y, z + h), (x + w, y, z), (x, y, z)], fill, extra)

    def right(self, x, y, z, d, h, fill, extra=""):
        """Rectangle standing on the face that looks towards +x."""
        self.poly([(x, y, z + h), (x, y + d, z + h), (x, y + d, z), (x, y, z)], fill, extra)

    def box(self, x, y, z, w, d, h, m):
        self.left(x, y + d, z, w, h, m[1])
        self.right(x + w, y, z, d, h, m[2])
        self.top(x, y, z + h, w, d, m[0])

    def wire(self, x, y, z, w, d, h, c, extra=""):
        e = f'stroke="{c}" stroke-width="1.2" stroke-linejoin="round" {extra}'
        self.left(x, y + d, z, w, h, "none", e)
        self.right(x + w, y, z, d, h, "none", e)
        self.top(x, y, z + h, w, d, "none", e)

    def line(self, pts, c, w=2, extra=""):
        q = " ".join(f"{n(a)},{n(b)}" for a, b in (self.p(*p) for p in pts))
        self.add(f'<polyline points="{q}" fill="none" stroke="{c}" stroke-width="{w}" '
                 f'stroke-linejoin="round" stroke-linecap="round" {extra}/>')

    def rect(self, x, y, w, h, fill, r=0, extra=""):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>')

    def text(self, x, y, s, size, fill, f="Inter-700", anchor="start", track=0, extra=""):
        self.used.setdefault(f, set()).update(s)
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        t = f' letter-spacing="{track}"' if track else ""
        self.add(f'<text x="{n(x)}" y="{n(y)}" font-family="{f}" font-size="{size}" fill="{fill}"{a}{t} '
                 f'xml:space="preserve" {extra}>{escape(s)}</text>')

    def on_left(self, x, y, z, s, size, fill, f="Inter-700"):
        """Text painted on a face that looks towards +y."""
        a, b = self.p(x, y, z)
        self.text(0, 0, s, size, fill, f, extra=f'transform="matrix({self.ex[0]} {self.ex[1]} 0 1 {n(a)} {n(b)})"')

    # ---- motion
    def track(self, frames, origin=None):
        """frames: (seconds, {x,y,z | px,py | sx,sy | r | o | dash}, easing into the NEXT frame)."""
        self.k += 1
        name = f"k{self.k}"
        fr = sorted(frames, key=lambda f: f[0])
        if fr[0][0] > 0:
            fr.insert(0, (0, fr[0][1], LIN))
        if fr[-1][0] < self.loop:
            fr.append((self.loop, fr[-1][1], LIN))
        keys, out = set().union(*(f[1] for f in fr)), []
        for f in fr:
            v, css = f[1], []
            if keys & {"x", "y", "z", "px", "py", "sx", "sy", "r"}:
                a, b = self.d(v.get("x", 0), v.get("y", 0), v.get("z", 0))
                t = f"translate({n(a + v.get('px', 0))}px,{n(b + v.get('py', 0))}px)"
                if keys & {"sx", "sy"}:
                    t += f" scale({v.get('sx', 1):g},{v.get('sy', 1):g})"
                if "r" in keys:
                    t += f" rotate({v.get('r', 0):g}deg)"
                css.append("transform:" + t)
            if "o" in keys:
                css.append(f"opacity:{v.get('o', 1):g}")
            if "dash" in keys:
                css.append(f"stroke-dashoffset:{v.get('dash', 0):g}")
            css.append(f"animation-timing-function:{f[2] if len(f) > 2 else OUT}")
            out.append(f"{f[0] / self.loop * 100:.2f}%{{{';'.join(css)}}}")
        o = f"transform-box:fill-box;transform-origin:{origin};" if origin else ""
        self.css.append(f"@keyframes {name}{{{''.join(out)}}}.{name}{{{o}animation:{name} {self.loop}s infinite}}")
        return f'class="{name}"'

    @contextmanager
    def g(self, frames=None, origin=None, attr=""):
        self.add(f"<g {self.track(frames, origin) if frames else ''} {attr}>")
        yield
        self.add("</g>")

    @contextmanager
    def clip(self, polys):
        """Clip to screen-space polygons."""
        self.k += 1
        c = f"c{self.k}"
        self.add(f'<clipPath id="{c}">' + "".join(
            '<polygon points="' + " ".join(f"{n(a)},{n(b)}" for a, b in q) + '"/>' for q in polys)
            + f'</clipPath><g clip-path="url(#{c})">')
        yield
        self.add("</g>")

    @contextmanager
    def rise(self, x, y, z, w, d, h, t, end, dur=.7, back=.45):
        """Push a solid up out of the surface it stands on."""
        a, b, c = self.p(x, y + d, z), self.p(x + w, y + d, z), self.p(x + w, y, z)
        with self.clip([[(a[0] - 2, -999), (a[0] - 2, a[1]), (b[0], b[1] + 1), (c[0] + 2, c[1]), (c[0] + 2, -999)]]):
            gone, lo, hi = {"z": -h, "o": 0}, {"z": -h, "o": 1}, {"z": 0, "o": 1}
            with self.g([(0, gone, "step-end"), (t, lo, OUT), (t + dur, hi), (end, hi, IO), (end + back, lo, "step-end"),
                         (end + back + .01, gone)]):
                yield

    def hop(self, t, dur, a, b, up, steps=9):
        """Ballistic jump from world offset a to b, peaking `up` above the straight line."""
        fr = []
        for i in range(steps + 1):
            u = i / steps
            fr.append((t + dur * u, dict(x=a[0] + (b[0] - a[0]) * u, y=a[1] + (b[1] - a[1]) * u,
                                         z=a[2] + (b[2] - a[2]) * u + up * 4 * u * (1 - u)), LIN))
        return fr

    def run(self, pts, t, dur):
        """Constant-speed travel along a world polyline, as offsets from its first point."""
        L = [sum((q - p) ** 2 for p, q in zip(a, b)) ** .5 for a, b in zip(pts, pts[1:])]
        o, at, fr = pts[0], 0, []
        for i, q in enumerate(pts):
            fr.append((t + dur * at / sum(L), dict(x=q[0] - o[0], y=q[1] - o[1], z=q[2] - o[2]), LIN))
            at += L[i] if i < len(L) else 0
        return fr

    def log(self, x, y, lines, fill, size=13, w=390, font="Mono-500"):
        """One line of output at a time; each new line pushes the last one out."""
        h = size * 1.7
        with self.clip([[(x - 2, y - size * 1.15), (x + w, y - size * 1.15), (x + w, y + size * .5), (x - 2, y + size * .5)]]):
            for i, (t, s) in enumerate(lines):
                end = lines[i + 1][0] if i + 1 < len(lines) else None
                dn, up, on = {"py": h}, {"py": -h}, {"py": 0}
                if end:
                    fr = [(0, on if t == 0 else dn)] + ([(t, dn, OUT), (t + .4, on)] if t else []) + [(end, on, OUT), (end + .4, up)]
                    if not t:
                        fr += [(self.loop - .4, dn, OUT), (self.loop, on)]
                    # jump back below while clipped, out of sight
                    else:
                        fr += [(self.loop - .01, up, "step-end")]
                    if not t:
                        fr.insert(-2, (self.loop - .41, up, "step-end"))
                else:
                    fr = [(0, dn), (t, dn, OUT), (t + .4, on), (self.loop - .4, on, OUT), (self.loop, up)]
                with self.g(fr, attr="" if not end else 'data-tmp="1"'):
                    self.text(x, y, s, size, fill, font)

    def save(self, path):
        faces = ""
        for f, chars in self.used.items():
            t = TTFont(FONTS / f"{f}.woff2", recalcTimestamp=False)  # same input, same bytes
            sub = subset.Subsetter(subset.Options(layout_features=["kern"], notdef_outline=True))
            sub.populate(text="".join(sorted(chars)))
            sub.subset(t)
            buf = io.BytesIO()
            t.flavor = "woff2"
            t.save(buf)
            faces += (f"@font-face{{font-family:{f};src:url(data:font/woff2;base64,"
                      f"{base64.b64encode(buf.getvalue()).decode()}) format('woff2')}}")
        path.parent.mkdir(exist_ok=True)
        path.write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
            f'role="img" aria-label="{escape(self.label)}"><style>{faces}{"".join(self.css)}'
            f'@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}[data-tmp]{{display:none}}}}'
            f'</style>{"".join(self.b)}</svg>\n')
