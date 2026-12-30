#!/usr/bin/env python3
"""Renders the 3D images. Only needed after changing one of the .html files.

    cd scripts/3d
    npm install && pip install playwright pillow && playwright install chromium
    python render.py                 # everything, 20 to 30 minutes
    python render.py scenes          # only one of: header, keys, scenes, backgrounds
"""
import functools, http.server, io, sys, threading
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
OUT = HERE.parent.parent / "assets"
ONLY = sys.argv[1:] or ["header", "keys", "scenes", "backgrounds"]
JOBS = ["navigateway", "headissue", "neoledge", "remiai", "qodexia"]
KEYS = ["website", "linkedin", "leetcode"]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(HERE.parent)))
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/3d/"


def frame(page, what, t, size=None):
    page.evaluate(f"draw({t})")
    im = Image.open(io.BytesIO(page.locator(what).screenshot(omit_background=True))).convert("RGBA")
    return im.resize(size, Image.LANCZOS) if size else im


with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    page = b.new_page(viewport={"width": 880, "height": 360}, device_scale_factor=2)
    for mode in ("dark", "light") if "header" in ONLY else ():
        page.goto(f"{url}header.html?m={mode}")
        page.wait_for_function("window.ready", timeout=120000)
        f = [frame(page, "#card", i / 20, (1512, 594)) for i in range(180)]
        f[0].save(OUT / f"hero-{mode}.webp", save_all=True, append_images=f[1:], duration=50, loop=0, quality=48, method=4, kmin=30, kmax=60)
        f[88].save(OUT / f"hero-still-{mode}.webp", quality=80, method=6)
    page.goto(f"{url}keys.html")
    page.wait_for_function("window.ready", timeout=120000)
    for i, k in enumerate(KEYS if "keys" in ONLY else []):
        page.evaluate(f'setKey("{k}", {i})')
        f = [frame(page, "#c", .4 + i * .42 + (n - 1) / 30) for n in range(28)]
        d = [400 + i * 420] + [33] * 26
        f[0].save(OUT / f"key-{k}.webp", save_all=True, append_images=f[1:], duration=d + [6000 - sum(d)], loop=0, quality=88, method=6)
    page.goto(f"{url}scenes.html")
    page.wait_for_function("window.ready", timeout=120000)
    for k in JOBS if "scenes" in ONLY else []:
        page.evaluate(f'load("{k}")')
        f = [frame(page, "#card", n * .04) for n in range(160)]
        name = f"job-{k}.webp"
        f[0].save(OUT / name, save_all=True, append_images=f[1:], duration=40, loop=0, quality=72, method=4, kmin=40, kmax=80)
    # stills behind the project cards; run ../build.py afterwards to put them in
    page.set_viewport_size({"width": 860, "height": 360})
    for k in ["easydeploy", "kubegentic", "k8s", "kubecore", "kubear"] if "backgrounds" in ONLY else []:
        page.evaluate(f'still("{k}")')
        im = Image.open(io.BytesIO(page.locator("#card").screenshot())).convert("RGB")
        im.resize((im.width * 3 // 4, im.height * 3 // 4), Image.LANCZOS).save(HERE.parent / "backgrounds" / f"{k}.webp", quality=62 if k == "easydeploy" else 90, method=6)
