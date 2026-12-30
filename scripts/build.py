#!/usr/bin/env python3
"""Draws the project cards of the profile README as animated SVGs.
The 3D images are rendered separately, see scripts/3d.

    pip install -r scripts/requirements.txt
    python scripts/build.py            # pull stars from GitHub, then draw
    python scripts/build.py --offline  # draw with the numbers in data.json

GitHub shows README SVGs as plain images: no JavaScript, no web fonts, no
outside requests. So all motion is CSS, and the letters each card needs are
embedded in the file itself.
"""
import base64, io, json, os, sys, urllib.request
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

import scenes

HERE = Path(__file__).parent
OUT = HERE.parent / "assets"
DATA = HERE / "data.json"
USER = "ahmedharabi"

# ---------------------------------------------------------------- content

PROJECTS = [  # scene, art height, name, description, language, repo for stars, badge
    (scenes.easydeploy, 340, "EasyDeploy",
     ["Takes a GitHub repo to a running app on Kubernetes. NestJS API, Go build engine,",
      "AWS infrastructure (VPC, EKS, ECR) in Terraform."], "TypeScript", "easydeploy-api", None),
    (scenes.kubegentic, 252, "Kubegentic",
     ["Kubernetes operator that runs AI agents as", "custom resources and keeps them healthy."], "Go", "kubegentic", None),
    (scenes.k8s, 252, "kubernetes #137461",
     ["Fixed error wrapping in the StatefulSet", "controller, in Kubernetes core."], "Go", "", "Merged"),
    (scenes.kubecore, 252, "KubeCore",
     ["A three-node RKE2 cluster on KVM, scripted", "in Bash and rebuilt with one command."], "Shell", "KubeCore-Platform", None),
    (scenes.kubear, 252, "kubeAR",
     ["Point a webcam at a printed card and see", "your live cluster. Unity and Node.js."], "C#", "kubeAR", None),
]

LANG = {"Go": "#00ADD8", "TypeScript": "#3178C6", "Shell": "#89E051",
        "C#": "#178600", "Python": "#3572A5", "HCL": "#844FBA"}

THEME = {
    "dark": dict(card="#13161C", line="#262B34", ink="#F2F4F7", mute="#9BA3AF",
                 grid="#1B1F27", pod="#39414E", node="#1A1E27", ok="#10B981", bad="#F2555A"),
    "light": dict(card="#F7F8FA", line="#DDE1E7", ink="#11141A", mute="#59616E",
                  grid="#ECEEF2", pod="#C3CAD5", node="#FFFFFF", ok="#0B9A6B", bad="#D9363C"),
}

# ---------------------------------------------------------------- fonts

FILES = {("i", 500): "Inter-500", ("i", 600): "Inter-600", ("i", 700): "Inter-700",
         ("m", 500): "Mono-500", ("m", 700): "Mono-700"}
_fonts = {}


def font(key):
    if key not in _fonts:
        f = TTFont(HERE / "fonts" / f"{FILES[key]}.woff2")
        _fonts[key] = (f, f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm)
    return _fonts[key]


def width(s, size, w=500, fam="i", track=0):
    _, cmap, hmtx, upm = font((fam, w))
    return sum(hmtx[cmap[ord(c)]][0] for c in s) * size / upm + track * len(s)


def embed(key, chars):
    f = TTFont(HERE / "fonts" / f"{FILES[key]}.woff2", recalcTimestamp=False)
    o = subset.Options(flavor="woff2", layout_features=["kern"], notdef_outline=True)
    s = subset.Subsetter(o)
    s.populate(text="".join(sorted(chars)))
    s.subset(f)
    buf = io.BytesIO()
    f.flavor = "woff2"
    f.save(buf)
    b = base64.b64encode(buf.getvalue()).decode()
    return (f"@font-face{{font-family:{key[0]}{key[1]};"
            f"src:url(data:font/woff2;base64,{b}) format('woff2')}}")


# ---------------------------------------------------------------- one SVG

class Svg:
    """Collects shapes and keyframes. Every shape is drawn in its finished
    state, so with animation switched off the card still reads correctly."""

    def __init__(self, w, h, label, loop=10):
        self.w, self.h, self.label, self.loop = w, h, label, loop
        self.body, self.css, self.used, self.n = [], [], {}, 0

    def add(self, s):
        self.body.append(s)

    def rect(self, x, y, w, h, fill, r=0, extra=""):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>')

    def text(self, x, y, s, size, fill, w=500, fam="i", anchor="start", track=0, extra=""):
        self.used.setdefault((fam, w), set()).update(s)
        t = f' letter-spacing="{track}"' if track else ""
        a = f' text-anchor="{anchor}"' if anchor != "start" else ""
        self.add(f'<text x="{x}" y="{y}" font-family="{fam}{w}" font-size="{size}" '
                 f'fill="{fill}"{a}{t} xml:space="preserve" {extra}>{escape(s)}</text>')

    def anim(self, frames, ease="ease-out", origin=None):
        """frames: [(seconds, css)] over one loop. Returns a class attribute."""
        self.n += 1
        k = f"a{self.n}"
        body = "".join(f"{t / self.loop * 100:.2f}%{{{c}}}" for t, c in frames)
        o = f"transform-box:fill-box;transform-origin:{origin};" if origin else ""
        self.css.append(f"@keyframes {k}{{{body}}}"
                        f".{k}{{{o}animation:{k} {self.loop}s {ease} infinite}}")
        return f'class="{k}"'

    def show(self, start, end=None, dy=0):
        """Hidden until `start`, visible until `end`."""
        end = end or self.loop - .35
        off, on = "opacity:0", "opacity:1"
        if dy:
            off += f";transform:translateY({dy}px)"
            on += ";transform:none"
        return self.anim([(0, off), (start, off), (start + .3, on), (end, on),
                          (min(end + .3, self.loop), "opacity:0" + (";transform:none" if dy else "")),
                          (self.loop, off)])

    def typed(self, x, y, s, size, fill, bg, start, dur, w=500):
        """Monospace text uncovered letter by letter."""
        self.text(x, y, s, size, fill, w, "m")
        tw, n = width(s, size, w, "m"), len(s)
        self.n += 1
        k, p = f"a{self.n}", lambda t: f"{t / self.loop * 100:.2f}%"
        self.css.append(
            f"@keyframes {k}{{0%{{transform:none}}"
            f"{p(start)}{{transform:none;animation-timing-function:steps({n})}}"
            f"{p(start + dur)}{{transform:translateX({tw:.1f}px)}}"
            f"{p(self.loop - .3)}{{transform:translateX({tw:.1f}px);opacity:1}}"
            f"{p(self.loop - .29)}{{transform:translateX({tw:.1f}px);opacity:0}}"
            f"100%{{transform:none;opacity:0}}}}"
            f".{k}{{animation:{k} {self.loop}s linear infinite}}")
        c = f"c{self.n}"
        self.add(f'<clipPath id="{c}"><rect x="{x - 1}" y="{y - size}" width="{tw + 12:.1f}" height="{size * 1.4:.1f}"/></clipPath>'
                 f'<g clip-path="url(#{c})"><g class="{k} cover">'
                 f'<rect x="{x}" y="{y - size}" width="{tw + 14:.1f}" height="{size * 1.4:.1f}" fill="{bg}"/>'
                 f'<rect x="{x + 1}" y="{y - size * .82:.1f}" width="{size * .5:.1f}" height="{size:.1f}" fill="{fill}"/></g></g>')

    def save(self, name):
        faces = "".join(embed(k, v) for k, v in self.used.items())
        OUT.mkdir(exist_ok=True)
        (OUT / f"{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img" aria-label="{escape(self.label)}">'
            f'<style>{faces}{"".join(self.css)}'
            f'@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.cover{{display:none}}}}'
            f'</style>{"".join(self.body)}</svg>\n')


STAR = "M8 1.6l1.9 4 4.4.6-3.2 3 .8 4.4L8 11.5l-3.9 2.1.8-4.4-3.2-3 4.4-.6z"


def stars(s, right, y, n, t):
    if not n:
        return right
    x = right - width(str(n), 14, 600)
    s.text(round(x, 1), y, str(n), 14, t["ink"], 600)
    s.add(f'<path transform="translate({x - 20:.1f} {y - 12.6})" d="{STAR}" fill="#E3A008"/>')
    return x - 32


def frame(s, t):
    s.rect(.5, .5, s.w - 1, s.h - 1, t["card"], 14, f'stroke="{t["line"]}"')


def art(s, h, fill):
    """The coloured stage at the top of a card, clipped to its corners."""
    s.add(f'<clipPath id="art"><rect x="8" y="8" width="{s.w - 16}" height="{h}" rx="8"/></clipPath>'
          f'<g clip-path="url(#art)">')
    s.rect(8, 8, s.w - 16, h, fill)


def footer(s, y, t, name, lines, lang, n=0, badge=None):
    s.add(f'<circle cx="25" cy="{y - 6}" r="5" fill="{LANG[lang]}"/>')
    s.text(38, y, name, 18, t["ink"], 700, track=-.2)
    if badge:
        bw = width(badge, 12.5, 600) + 20
        s.rect(round(s.w - 20 - bw, 1), y - 19, round(bw, 1), 25, "#8250DF", 12.5)
        s.text(round(s.w - 20 - bw / 2, 1), y - 2, badge, 12.5, "#fff", 600, anchor="middle")
    else:
        right = stars(s, s.w - 20, y - 1, n, t)
        s.text(right, y - 1, lang, 14, t["mute"], anchor="end")
    for i, l in enumerate(lines):
        s.text(20, y + 27 + i * 20, l, 14, t["mute"])


# ---------------------------------------------------------------- cards

def project(scene, t, ah, name, lines, lang, n=0, badge=None):
    """Frame an animated scene the same way as every other card."""
    s = scene()
    drawn, w = s.b, s.w
    k = (w - 16) / w
    y = 8 + ah * k
    s.b, s.h = [], round(y + 40 + 27 + 20 * (len(lines) - 1) + 19)
    frame(s, t)
    s.add(f'<clipPath id="art"><rect x="8" y="8" width="{w - 16}" height="{y - 8:.1f}" rx="8"/></clipPath>'
          f'<g clip-path="url(#art)"><g transform="translate(8 8) scale({k:.4f})">')
    s.b += drawn
    s.add("</g></g>")
    plain, face = s.text, {("i", 500): "Inter-500", ("i", 600): "Inter-600", ("i", 700): "Inter-700"}
    s.text = lambda x, y, q, size, fill, w=500, fam="i", **o: plain(x, y, q, size, fill, face[fam, w], **o)
    footer(s, y + 40, t, name, lines, lang, n, badge)
    return s


# ---------------------------------------------------------------- run

def refresh(d):
    """Update star counts. Keeps the last known number if GitHub says no."""
    head = {"Accept": "application/vnd.github+json", "User-Agent": USER}
    if os.getenv("GITHUB_TOKEN"):
        head["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    for repo in [k for k in d if not k.startswith("_")]:
        try:
            req = urllib.request.Request(f"https://api.github.com/repos/{USER}/{repo}", headers=head)
            with urllib.request.urlopen(req, timeout=20) as r:
                d[repo]["stars"] = json.load(r)["stargazers_count"]
        except Exception as e:
            print(f"{repo}: kept {d[repo]['stars']} stars ({e})", file=sys.stderr)
    DATA.write_text(json.dumps(d, indent=2) + "\n")


def main():
    d = json.loads(DATA.read_text())
    if "--offline" not in sys.argv:
        refresh(d)
    for mode, t in THEME.items():
        for f, ah, name, lines, lang, n, badge in PROJECTS:
            project(f, t, ah, name, lines, lang, d.get(n, {}).get("stars", 0), badge).save(OUT / f"{f.__name__}-{mode}.svg")


if __name__ == "__main__":
    main()
