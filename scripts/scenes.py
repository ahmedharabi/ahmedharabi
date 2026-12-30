"""The five project animations. Each one acts out what the project's code does."""
import base64
from pathlib import Path

from iso import IO, LIN, OUT, Scene

# accents, as (top, left, right) faces for solids; index 1 is the plain color
YELLOW = ("#FFE08A", "#FFC83D", "#DE9F14")
CORAL = ("#FFA38C", "#F56B4C", "#CC4A2E")
GREEN = ("#8CEBC0", "#30C287", "#1E9566")
POP = "cubic-bezier(.34,1.5,.64,1)"
DROP = "cubic-bezier(.5,0,.9,.6)"
CHECK = "M-4 .2l2.8 2.8 5.4-5.8"


def panel(s, w, h, fill, name, veil):
    """The card's background (rendered in scripts/3d), softened with `veil` of its own color."""
    data = base64.b64encode((Path(__file__).parent / "backgrounds" / f"{name}.webp").read_bytes()).decode()
    s.rect(0, 0, w, h, fill)
    s.add(f'<image width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" href="data:image/webp;base64,{data}"/>')
    s.rect(0, 0, w, h, fill, 0, f'fill-opacity="{veil}"')


def show(t, end, fade=.25, **frm):
    """Appear at t (optionally from an offset or scale) and leave at end."""
    rest = {k: (1 if k in ("sx", "sy") else 0) for k in frm}
    off, on = {**frm, "o": 0}, {**rest, "o": 1}
    return [(0, off, LIN), (t, off, POP if "sx" in frm else OUT), (t + max(fade, .4 if frm else 0), on, LIN),
            (end, on, LIN), (end + .25, {**rest, "o": 0}, LIN)]


def hide(t, end, fade=.2):
    """Visible until t, back again when the loop restarts."""
    return [(0, {"o": 1}, LIN), (t, {"o": 1}, LIN), (t + fade, {"o": 0}, LIN), (end, {"o": 0}, LIN), (end + .25, {"o": 1}, LIN)]


GONE = 'opacity="0" data-tmp="1"'


def typed(s, x, y, text, size, fill, bg, t, dur, font="Mono-500", caret=True):
    """Monospace text uncovered one letter at a time."""
    s.text(x, y, text, size, fill, font)
    w = len(text) * size * .6
    x0, x1, y0, y1 = x - 1, x + w + size, y - size, y + size * .36
    with s.clip([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]):
        f = [(0, {"px": 0}, LIN), (t, {"px": 0}, f"steps({len(text)})"), (t + dur, {"px": w}, LIN), (t + dur + .5, {"px": w}, "step-end"),
             (t + dur + .51, {"px": w + size * 2}, LIN), (s.loop - .02, {"px": w + size * 2}, "step-end")]
        with s.g(f, attr='data-tmp="1"'):
            s.rect(round(x, 1), round(y0, 1), round(w + size * 2, 1), round(size * 1.4, 1), bg)
            if caret:
                s.rect(round(x + 1, 1), round(y - size * .82, 1), round(size * .5, 1), round(size, 1), fill)


def easydeploy():
    s = Scene(840, 340, "EasyDeploy: paste a GitHub repo, press Deploy, and it is cloned, built with Railpack, pushed to ECR and "
                        "installed on EKS. The app opens at its own URL.", 14)
    end, blue, ink, soft, line = 13.3, "#1F56E8", "#10131A", "#69707D", "#D9DEE7"
    panel(s, 840, 340, blue, "easydeploy", .3)
    live = 9.5
    s.text(36, 146, "Paste a repo.", 46, "#FFFFFF", track=-1.5)
    with s.g([(0, {"o": .5}, LIN), (live, {"o": .38}, OUT), (live + .5, {"o": 1}, LIN), (end, {"o": 1}, LIN), (end + .4, {"o": .5}, LIN)]):
        s.text(36, 198, "Get a URL.", 46, "#FFFFFF", track=-1.5)
    s.text(38, 238, "No deployment config to write.", 18, "#D5E0FF", "Inter-500")

    X, W = 402, 402
    s.rect(X, 26, W, 288, "#FFFFFF", 12)
    # repo field and button
    s.rect(X + 18, 44, 268, 42, "#EFF2F7", 8)
    typed(s, X + 32, 70, "github.com/you/your-app", 14.5, ink, "#EFF2F7", .3, 1.3)
    click = 2.1
    f = [(0, {"sx": 1, "sy": 1}, LIN), (click, {"sx": 1, "sy": 1}, IO), (click + .1, {"sx": .94, "sy": .92}, OUT), (click + .35, {"sx": 1, "sy": 1}, LIN)]
    with s.g(f, origin="50% 50%"):
        s.rect(X + 296, 44, 88, 42, ink, 8)
        with s.g(show(click + .2, end)):
            s.rect(X + 296, 44, 88, 42, blue, 8)
        s.text(X + 340, 70, "Deploy", 15, "#FFFFFF", "Inter-600", "middle")

    # steps: a rail fills as each one finishes
    at = [2.5, 4.1, 6.0, 7.6, 9.2]
    names = ["Clone the repo", "Build image with Railpack", "Push to Amazon ECR", "Helm install on EKS"]
    cx = X + 32
    for i, name in enumerate(names):
        a, b, y = at[i], at[i + 1] - .1, 112 + i * 29
        if i < 3:
            s.rect(cx - 1, y + 10, 2, 9, line)
            with s.g([(0, {"sy": 0}, LIN), (b, {"sy": 0}, LIN), (b + .15, {"sy": 1}, LIN), (end, {"sy": 1}, "step-end"), (end + .25, {"sy": 0}, LIN)], origin="50% 0%"):
                s.rect(cx - 1, y + 10, 2, 9, GREEN[2])
        s.add(f'<circle cx="{cx}" cy="{y}" r="8" fill="none" stroke="{line}" stroke-width="2"/>')
        with s.g([(0, {"o": 0}, "step-end"), (a, {"o": 1}, "step-end"), (b, {"o": 0}, LIN)], attr=GONE):
            with s.g([(0, {"r": 0}, LIN), (a, {"r": 0}, LIN), (b, {"r": 360 * round((b - a) / .7)}, LIN)], origin="50% 50%"):
                s.add(f'<circle cx="{cx}" cy="{y}" r="9" fill="none"/><path d="M{cx} {y - 8}a8 8 0 0 1 8 8" fill="none" stroke="{blue}" stroke-width="2.5" stroke-linecap="round"/>'
                      f'<path d="M{cx} {y + 8}a8 8 0 0 1 -8 -8" fill="none" stroke="none"/>')
        with s.g(show(b, end, sx=.2, sy=.2), origin="50% 50%"):
            s.add(f'<circle cx="{cx}" cy="{y}" r="9" fill="{GREEN[2]}"/><path transform="translate({cx} {y})" d="{CHECK}" fill="none" '
                  f'stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
        with s.g([(0, {"o": .38}, LIN), (a, {"o": .38}, LIN), (a + .2, {"o": 1}, LIN), (end, {"o": 1}, LIN), (end + .25, {"o": .38}, LIN)]):
            s.text(cx + 22, y + 5.2, name, 15, ink, "Inter-600")
        # how far this step is
        bx, bw = X + 296, 88
        s.rect(bx, y - 2, bw, 4, "#EBEEF3", 2)
        mid = a + (b - a) * .45
        with s.g([(0, {"sx": 0}, LIN), (a, {"sx": 0}, OUT), (mid, {"sx": .55 + i * .06}, IO), (b, {"sx": 1}, LIN), (end, {"sx": 1}, "step-end"), (end + .25, {"sx": 0}, LIN)], origin="0% 50%"):
            s.rect(bx, y - 2, bw, 4, blue, 2)
            with s.g(show(b, end)):
                s.rect(bx, y - 2, bw, 4, GREEN[2], 2)

    # what the build engine prints
    ty, th, lh = 226, 72, 19
    s.rect(X + 18, ty, W - 36, th, ink, 8)
    log = [(2.5, "Cloning into '/app/repo'..."), (4.1, "railpack build . --name 42"), (5.4, "docker tag 42 $ECR_URL:42"),
           (6.0, "Pushing image to ECR..."), (7.1, "Configuring kubectl for EKS..."), (7.7, "Deploying to EKS (strategy=github)..."),
           (8.9, "STATUS: deployed")]
    with s.clip([[(X + 18, ty + 5), (X + W - 18, ty + 5), (X + W - 18, ty + th - 5), (X + 18, ty + th - 5)]]):
        f, off = [(0, {"py": 0}, LIN)], 0
        for i, (t, _) in enumerate(log):
            if i > 2:
                f += [(t, {"py": off}, OUT), (t + .3, {"py": off - lh}, LIN)]
                off -= lh
        with s.g(f + [(end + .3, {"py": off}, "step-end")]):
            for i, (t, q) in enumerate(log):
                with s.g(show(t, end, .15)):
                    s.text(X + 32, ty + 21 + i * lh, q, 12.5, GREEN[0] if i == 6 else "#C9D2E3", "Mono-500")

    # the deployed app slides in over the panel
    bx, by, bw, bh = X + 62, 92, 354, 232
    f = [(0, {"py": 260, "o": 0}, LIN), (live, {"py": 260, "o": 0}, "step-end"), (live + .01, {"py": 260, "o": 1}, OUT), (live + .8, {"py": 0, "o": 1}, LIN),
         (end, {"py": 0, "o": 1}, DROP), (end + .4, {"py": 260, "o": 1}, "step-end"), (end + .41, {"py": 260, "o": 0}, LIN)]
    with s.g(f):
        s.rect(bx - 1.5, by - 1.5, bw + 3, bh + 3, ink, 11.5)
        s.rect(bx, by, bw, bh, "#FFFFFF", 10)
        s.add(f'<path d="M{bx} {by + 38}v-28a10 10 0 0 1 10 -10h{bw - 20}a10 10 0 0 1 10 10v28z" fill="#E8ECF3"/>')
        for i, c in enumerate((CORAL, YELLOW, GREEN)):
            s.add(f'<circle cx="{bx + 18 + i * 15}" cy="{by + 19}" r="4.5" fill="{c[1]}"/>')
        s.rect(bx + 66, by + 8, bw - 78, 22, "#FFFFFF", 6)
        s.text(bx + 76, by + 23.5, "easydeploy-42.203.0.113.10.nip.io", 11.5, ink, "Mono-500")
        blocks = [(20, 58, 150, 18, ink, 4), (20, 86, 126, 7, line, 3), (20, 99, 138, 7, line, 3), (20, 120, 74, 24, CORAL[1], 6),
                  (200, 56, 134, 90, YELLOW[1], 8), (20, 164, 98, 50, GREEN[0], 8), (128, 164, 98, 50, "#AFC5FF", 8), (236, 164, 98, 50, CORAL[0], 8)]
        for i, (x, y, w, h, c, r) in enumerate(blocks):
            t = live + .6 + i * .08
            with s.g([(0, {"o": 0, "py": 14}, LIN), (t, {"o": 0, "py": 14}, OUT), (t + .45, {"o": 1, "py": 0}, LIN)]):
                s.rect(bx + x, by + y, w, h, c, r)
        t = live + 1.0
        with s.clip([[(bx + 200, by + 56), (bx + 334, by + 56), (bx + 334, by + 138), (bx + 200, by + 138)]]):
            with s.g([(0, {"py": 60}, LIN), (t, {"py": 60}, OUT), (t + .6, {"py": 0}, LIN)]):
                s.add(f'<path d="M{bx + 200} {by + 138}l38 -36 26 22 22 -16 48 30z" fill="{YELLOW[2]}"/>')
        with s.g([(0, {"o": 0, "py": 30}, LIN), (t + .1, {"o": 0, "py": 30}, OUT), (t + .8, {"o": 1, "py": 0}, LIN)]):
            s.add(f'<circle cx="{bx + 304}" cy="{by + 82}" r="11" fill="#FFFFFF"/>')

    # the pointer that presses Deploy
    f = [(0, {"px": 60, "py": 190, "o": 0}, LIN), (1.1, {"px": 60, "py": 190, "o": 0}, LIN), (1.2, {"px": 56, "py": 180, "o": 1}, IO),
         (click - .1, {"px": 0, "py": 0, "o": 1}, LIN), (click + .5, {"px": 0, "py": 0, "o": 1}, IO), (click + 1.1, {"px": 40, "py": 90, "o": 0}, LIN)]
    with s.g(f, attr=GONE):
        s.add(f'<path transform="translate({X + 348} 66)" d="M0 0v20l5-4.5 3.4 7.5 3.6-1.6-3.3-7.300h6.800z" fill="{ink}" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/>')
    return s


def k8s():
    s = Scene(412, 252, "Merged Kubernetes pull request 137461. With %s the wrapped error loses its cause and errors.Is returns false. "
                        "With %w the cause stays linked and errors.Is returns true.", 10)
    end, ink, red, green = 9.3, "#14181F", "#C4302B", "#0B7A3A"
    panel(s, 412, 252, "#ECEFEA", "k8s", 0)
    fix, link, hit = 2.0, 3.4, 4.7
    s.text(24, 34, "stateful_pod_control.go", 14, "#5B635C", "Mono-500")
    # the change
    s.rect(0, 50, 412, 34, "#FFD9D6")
    s.rect(160.5, 54, 24, 26, "#F9A8A2", 4)
    s.text(24, 73, '- "...policy: %s", err)', 16.5, "#8C1C18", "Mono-700")
    with s.g([(0, {"sx": 0}, LIN), (fix - .45, {"sx": 0}, IO), (fix - .1, {"sx": 1}, LIN), (end, {"sx": 1}, "step-end"), (end + .25, {"sx": 0}, LIN)], origin="0% 50%"):
        s.rect(41, 66, 211, 2, "#C4302B")
    with s.clip([[(0, 84), (412, 84), (412, 118), (0, 118)]]):
        with s.g([(0, {"py": -36}, LIN), (fix, {"py": -36}, OUT), (fix + .45, {"py": 0}, LIN), (end, {"py": 0}, IO), (end + .35, {"py": -36}, LIN)]):
            s.rect(0, 84, 412, 34, "#C9EFD4")
            with s.g([(0, {"sx": 1, "sy": 1}, LIN), (fix + .5, {"sx": 1, "sy": 1}, OUT), (fix + .65, {"sx": 1.25, "sy": 1.2}, POP), (fix + .95, {"sx": 1, "sy": 1}, LIN)], origin="50% 50%"):
                s.rect(160.5, 88, 24, 26, "#7FD79B", 4)
            s.text(24, 107, '+ "...policy: %w", err)', 16.5, "#0B5A2B", "Mono-700")

    # what the caller gets: the wrapped error, and its cause
    y = 136
    s.rect(24, y, 158, 42, "#FFFFFF", 8, f'stroke="{ink}" stroke-width="1.8"')
    s.text(103, y + 26.5, "wrapped error", 15, ink, "Inter-600", "middle")
    s.rect(280, y, 108, 42, "none", 8, 'stroke="#A9B1A8" stroke-width="1.8" stroke-dasharray="4 4"')
    with s.g(hide(link + .4, end), attr=GONE):
        s.text(334, y + 26.5, "cause", 15, "#929A91", "Inter-600", "middle")
        s.add(f'<path d="M182 {y + 21}h34M246 {y + 21}h34" stroke="#A9B1A8" stroke-width="2.2" stroke-linecap="round"/>'
              f'<path d="M225 {y + 15}l12 12m0 -12l-12 12" stroke="{red}" stroke-width="2.6" stroke-linecap="round"/>')
    f = [(0, {"dash": 1}, LIN), (link, {"dash": 1}, IO), (link + .5, {"dash": 0}, LIN), (end, {"dash": 0}, "step-end"), (end + .25, {"dash": 1}, LIN)]
    s.add(f'<path d="M182 {y + 21}h98" stroke="{green}" stroke-width="3" pathLength="1" stroke-dasharray="1 1.2" {s.track(f)}/>')
    with s.g(show(link + .4, end)):
        s.rect(280, y, 108, 42, "#FFFFFF", 8, f'stroke="{green}" stroke-width="1.8"')
        s.text(334, y + 26.5, "cause", 15, green, "Inter-600", "middle")
        with s.g(show(hit, end)):
            s.rect(280, y, 108, 42, green, 8)
            s.text(334, y + 26.5, "cause", 15, "#FFFFFF", "Inter-600", "middle")
    # errors.Is walks the chain: first it stops at the gap, later it gets through
    for t, dist, dur in ((.5, 32, .4), (hit - .7, 98, .65)):
        f = [(0, {"px": 0, "o": 0}, "step-end"), (t, {"px": 0, "o": 1}, IO), (t + dur, {"px": dist, "o": 1}, LIN), (t + dur + (.5 if dist < 50 else 0), {"px": dist, "o": 1}, LIN),
             (t + dur + (.7 if dist < 50 else .05), {"px": dist, "o": 0}, LIN)]
        with s.g(f, attr=GONE):
            s.add(f'<circle cx="182" cy="{y + 21}" r="6.5" fill="{ink}"/>')
    s.text(24, 224, "errors.Is(err, cause)", 15.5, ink, "Mono-700")
    with s.clip([[(270, 196), (400, 196), (400, 238), (270, 238)]]):
        with s.g([(0, {"py": 0}, LIN), (hit, {"py": 0}, OUT), (hit + .4, {"py": -46}, LIN), (end, {"py": -46}, "step-end"), (end + .3, {"py": -46}, "step-end"), (end + .31, {"py": 0}, LIN)], attr=GONE.replace('opacity="0" ', "")):
            s.text(388, 228, "false", 34, red, anchor="end", track=-1)
        with s.g([(0, {"py": 46}, LIN), (hit, {"py": 46}, OUT), (hit + .4, {"py": 0}, LIN), (end + .3, {"py": 0}, "step-end"), (end + .31, {"py": 46}, LIN)]):
            s.text(388, 228, "true", 34, green, anchor="end", track=-1)
    return s


def kubegentic():
    s = Scene(412, 252, "Kubegentic: each line you write in agent.yaml becomes something running in the cluster. The operator starts the agent, "
                        "connects its tool, scales it to three, and replaces one that crashes.", 15)
    end, bg, ink, plum = 14.3, "#FFB9CB", "#3B0A1F", "#7A1F48"
    panel(s, 412, 252, bg, "kubegentic", 0)
    # moments: agent, tool, scale, crash
    T = [1.5, 4.7, 7.9, 11.0]

    # the file you write
    s.rect(18, 18, 150, 176, "#FFFFFF", 10)
    s.text(32, 42, "agent.yaml", 13.5, "#A06A80", "Inter-600")
    s.rect(18, 53, 150, 1.5, "#FFE1E9")
    rows = [(78, T[0] - .1, 1.4), (124, T[1] - .1, 1.3), (170, T[2] - .1, 1.3)]
    for (y, t, hold), h, dy in zip(rows, (44, 44, 24), (0, 0, 0)):     # the line being applied
        with s.g([(0, {"o": 0}, LIN), (t, {"o": 0}, OUT), (t + .15, {"o": 1}, LIN), (t + hold, {"o": 1}, LIN), (t + hold + .4, {"o": 0}, LIN)], attr=GONE):
            s.rect(18, y - 17, 150, h, "#FFE39A")
    def key(x, y, k, v, t):
        with s.g(show(t, end, .15, py=5)):
            s.text(x, y, k, 13.5, plum, "Mono-500")
            if v:
                s.text(x + len(k) * 8.1, y, v, 13.5, ink, "Mono-700")
    key(32, 78, "kind: ", "Agent", .4)
    key(32, 97, "model: ", "llama3.2", .8)
    key(32, 124, "tools:", "", T[1] - .8)
    key(32, 143, "  - ", "kubectl", T[1] - .5)
    key(32, 170, "replicas: ", "", .8)
    with s.g(show(.8, end, .15, py=5)):
        with s.g(hide(T[2] - .3, end), attr=GONE):
            s.text(113, 170, "1", 13.5, ink, "Mono-700")
        with s.g(show(T[2] - .3, end, .1, py=-8)):
            s.text(113, 170, "3", 13.5, ink, "Mono-700")

    # the operator in the middle turns once for every change it applies
    ox, oy = 199, 106
    s.add(f'<circle cx="{ox}" cy="{oy}" r="20" fill="{ink}"/>')
    f, r = [(0, {"r": 0}, LIN)], 0
    for t in (T[0] + .35, T[1] + .35, T[2] + .35, T[3] + 1.0):
        f += [(t, {"r": r}, IO), (t + .8, {"r": r + 360}, LIN)]
        r += 360
    with s.g(f + [(14.98, {"r": r}, "step-end")], origin="50% 50%"):
        s.add(f'<circle cx="{ox}" cy="{oy}" r="13" fill="none"/><path d="M{ox - 8.8} {oy - 3}a9.3 9.3 0 0 1 17 -1.500M{ox + 8.8} {oy + 3}a9.3 9.3 0 0 1 -17 1.5" fill="none" '
              f'stroke="{YELLOW[1]}" stroke-width="2.6" stroke-linecap="round"/><path d="M{ox + 9.6} {oy - 10.5}v6.500h-6.500M{ox - 9.6} {oy + 10.5}v-6.500h6.5" fill="none" '
              f'stroke="{YELLOW[1]}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
    s.text(ox, oy + 37, "operator", 12, ink, "Inter-600", "middle")

    # what runs because of it
    ax, aw, ah, ys = 242, 74, 42, (18, 85, 152)
    tx, tw = 334, 66
    order = (1, 0, 2)
    born = {1: T[0] + 1.0, 0: T[2] + .95, 2: T[2] + 1.1}
    for i in order:                                            # change leaves the file, passes the operator, lands
        y = ys[i] + ah / 2
        d = f"M{ox + 20} {oy}H{ox + 32}V{y}H{ax}" if i != 1 else f"M{ox + 20} {oy}H{ax}"
        f = [(0, {"dash": 1}, LIN), (born[i] - .35, {"dash": 1}, IO), (born[i], {"dash": 0}, LIN), (end, {"dash": 0}, "step-end"), (end + .25, {"dash": 1}, LIN)]
        s.add(f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="2.2" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1.2" {s.track(f)}/>')
    for t, y in ((T[0], 88), (T[1], 134), (T[2], 166)):
        f = [(0, {"o": 0}, "step-end"), (t, {"px": 0, "py": 0, "o": 1}, IO), (t + .4, {"px": ox - 168, "py": oy - y, "o": 1}, "step-end"), (t + .41, {"px": ox - 168, "py": oy - y, "o": 0}, LIN)]
        with s.g(f, attr=GONE):
            s.add(f'<circle cx="168" cy="{y}" r="6" fill="{YELLOW[1]}" stroke="{ink}" stroke-width="2"/>')
    # wires between each agent and the tool
    wired = {1: T[1] + 1.3, 0: T[2] + 1.6, 2: T[2] + 1.75}
    for i in order:
        y, m = ys[i] + ah / 2, 106 + (i - 1) * 14
        d = f"M{ax + aw} {y}H{ax + aw + 12}V{m}H{tx}" if i != 1 else f"M{ax + aw} {y}H{tx}"
        f = [(0, {"dash": 1}, LIN), (wired[i], {"dash": 1}, IO), (wired[i] + .35, {"dash": 0}, LIN)]
        f += [(T[3], {"dash": 0}, "step-end"), (T[3] + .1, {"dash": 1}, LIN), (T[3] + 2.0, {"dash": 1}, IO), (T[3] + 2.3, {"dash": 0}, LIN)] if i == 0 else []
        f += [(end, {"dash": 0}, "step-end"), (end + .25, {"dash": 1}, LIN)]
        s.add(f'<path d="{d}" fill="none" stroke="{plum}" stroke-width="2.2" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1.2" {s.track(f)}/>')
    # the tool
    with s.g(show(T[1] + .85, end, sx=.5, sy=.5), origin="50% 50%"):
        s.rect(tx, 78, tw, 56, YELLOW[1], 8, f'stroke="{ink}" stroke-width="2"')
        s.text(tx + tw / 2, 101, "tool", 12.5, "#7A5200", "Inter-600", "middle")
        s.text(tx + tw / 2, 119, "kubectl", 13, ink, "Inter-700", "middle")
    # the agents
    for i in order:
        y = ys[i]
        f = show(born[i], end, sx=.5, sy=.5)
        if i == 0:
            f = f[:3] + [(T[3], {"sx": 1, "sy": 1, "o": 1}, LIN), (T[3] + .08, {"sx": 1, "sy": 1, "o": 1, "px": -4}, LIN), (T[3] + .16, {"sx": 1, "sy": 1, "o": 1, "px": 4}, LIN),
                         (T[3] + .24, {"sx": 1, "sy": 1, "o": 1, "px": -3}, DROP), (T[3] + .6, {"sx": .9, "sy": .9, "o": 0, "py": 16}, "step-end"),
                         (T[3] + .7, {"sx": .5, "sy": .5, "o": 0}, LIN), (T[3] + 1.6, {"sx": .5, "sy": .5, "o": 0}, POP), (T[3] + 2.0, {"sx": 1, "sy": 1, "o": 1}, LIN)] + f[3:]
            with s.g([(0, {"o": 0}, LIN), (T[3] + .3, {"o": 0}, LIN), (T[3] + .5, {"o": 1}, LIN), (T[3] + 1.6, {"o": 1}, LIN), (T[3] + 1.9, {"o": 0}, LIN)], attr=GONE):
                s.rect(ax, y, aw, ah, "none", 8, f'stroke="{plum}" stroke-width="2" stroke-dasharray="5 4"')
        with s.g(f, origin="50% 50%"):
            s.rect(ax, y, aw, ah, ink, 8)
            s.text(ax + aw / 2, y + 27, "agent", 16, "#FFFFFF", "Inter-700", "middle")
    # say it plainly
    s.log(18, 230, [(0, "Describe an agent and it runs"), (T[1] - .8, "List a tool and it gets connected"),
                    (T[2] - .5, "Ask for three and you get three"), (T[3], "One crashes and it is replaced")], ink, 15.5, 380, "Inter-600")
    return s


def kubecore():
    s = Scene(412, 252, "KubeCore: kcluster create boots three virtual machines on one Linux host, installs the RKE2 server on cp1, "
                        "then sends its join token to both workers.", 14)
    end, bg, host, ink = 13.2, "#0E3A31", "#15493E", "#0B2E27"
    lime, mint, pale, dim = "#B9F27C", "#A9D3C6", "#E9F7F1", "#2C6B5C"
    panel(s, 412, 252, bg, "kubecore", 0)
    s.rect(12, 14, 388, 32, "#0A2B24", 8)
    s.text(22, 36, "$", 15.5, lime, "Mono-700")
    typed(s, 40, 36, "kcluster create", 15.5, pale, "#0A2B24", .3, 1.0, "Mono-700")
    # the one machine everything runs on
    s.rect(12, 52, 388, 156, host, 10)
    s.text(26, 73, "One Linux host with KVM", 13, mint, "Inter-600")
    net = 192
    f = [(0, {"dash": 1}, LIN), (1.4, {"dash": 1}, IO), (2.0, {"dash": 0}, LIN), (end, {"dash": 0}, "step-end"), (end + .25, {"dash": 1}, LIN)]
    s.add(f'<path d="M80 {net}H332" fill="none" stroke="{mint}" stroke-width="2" pathLength="1" stroke-dasharray="1 1.2" {s.track(f)}/>')
    #       name   ip        memory   boot  install  ready
    vms = [("cp1", ".50.10", "4 GB", 1.9, 4.2, 6.0, "control plane"),
           ("wk1", ".50.11", "2 GB", 2.4, 7.5, 9.0, "worker"),
           ("wk2", ".50.12", "2 GB", 2.9, 10.0, 11.4, "worker")]
    w, h, y = 116, 88, 84
    for i, (name, ip, mem, boot, inst, ready, role) in enumerate(vms):
        x = 22 + i * 126
        s.rect(x, y, w, h, "none", 8, f'stroke="{dim}" stroke-width="1.5" stroke-dasharray="4 4"')
        with s.g(show(boot + .2, end)):
            s.rect(x + w / 2 - 1, y + h, 2, net - y - h, mint)
        with s.clip([[(x - 1, y - 1), (x + w + 1, y - 1), (x + w + 1, y + h + 1), (x - 1, y + h + 1)]]):
            f = [(0, {"py": h + 4}, LIN), (boot, {"py": h + 4}, OUT), (boot + .7, {"py": 0}, LIN), (end, {"py": 0}, IO), (end + .4, {"py": h + 4}, LIN)]
            with s.g(f):
                s.rect(x, y, w, h, pale, 8)
                with s.g(show(ready, end)):
                    s.rect(x, y, w, h, lime, 8)
                s.text(x + 12, y + 25, name, 18, ink, track=-.3)
                s.text(x + w - 11, y + 24, ip, 12, "#3F6B5E", "Mono-500", "end")
                s.text(x + 12, y + 44, "2 vCPU, " + mem, 12.5, "#3F6B5E", "Inter-500")
                # state: starts, installs with a filling bar, then has a role
                with s.clip([[(x + 8, y + 50), (x + w - 4, y + 50), (x + w - 4, y + 68), (x + 8, y + 68)]]):
                    H = 20
                    with s.g([(0, {"py": 0}, LIN), (inst, {"py": 0}, OUT), (inst + .35, {"py": -H}, LIN), (ready, {"py": -H}, OUT), (ready + .35, {"py": -2 * H}, LIN), (end + .5, {"py": -2 * H}, "step-end"), (end + .51, {"py": 0}, LIN)], attr=""):
                        s.text(x + 12, y + 64, "booted", 13.5, "#3F6B5E", "Inter-600")
                        s.text(x + 12, y + 64 + H, "installing RKE2", 12.5, ink, "Inter-600")
                        s.text(x + 12, y + 64 + 2 * H, role, 13.5, ink, "Inter-700")
                s.rect(x + 12, y + 74, w - 24, 5, "#C3DBD1", 2.5)
                k = ready - inst
                with s.g([(0, {"sx": 0}, LIN), (inst, {"sx": 0}, OUT), (inst + k * .4, {"sx": .45}, IO), (inst + k * .65, {"sx": .6}, IO), (ready, {"sx": 1}, LIN), (end + .5, {"sx": 1}, "step-end"), (end + .51, {"sx": 0}, LIN)], origin="0% 50%"):
                    s.rect(x + 12, y + 74, w - 24, 5, "#1E7A4E", 2.5)
    # the join token goes over the network from cp1 to each worker
    for t, dx in ((6.4, 126), (9.2, 252)):
        up, dn = {"py": -26, "o": 0}, {"py": 0, "o": 1}
        f = [(0, up, LIN), (t - .35, up, OUT), (t, dn, IO), (t + .7 + dx / 700, {**dn, "px": dx}, OUT), (t + 1.05 + dx / 700, {"px": dx, "py": -26, "o": 0}, LIN)]
        with s.g(f, attr=GONE):
            s.rect(53, net - 11, 54, 22, CORAL[1], 6, f'stroke="{host}" stroke-width="3"')
            s.text(80, net + 4.5, "token", 13, "#FFFFFF", "Inter-700", "middle")
    s.log(20, 234, [(0, " "), (1.5, "[INFO] Creating libvirt network..."), (2.1, "[INFO] Creating control plane..."), (3.6, "[INFO] Waiting for SSH..."),
                    (4.2, "[INFO] Installing RKE2 server..."), (6.0, "[INFO] Retrieving RKE2 token..."), (7.5, "[INFO] Installing worker 1..."),
                    (10.0, "[INFO] Installing worker 2..."), (11.7, "[INFO] Cluster creation complete.")], pale, 13)
    return s


def kubear():
    s = Scene(412, 348, "kubeAR: a webcam looks at a printed card, and the cluster's nodes and pods stand on it. "
                        "One pod moves to the other node.", 11, s=23, at=(218, 90))
    rack, ink = ("#43318C", "#2E2069", "#1D1147"), "#1D1147"
    paper = ("#FFFFFF", "#E6DFFF", "#D2C7FA")
    panel(s, 412, 252, "#CFC2FF", "kubear", 0)
    end = 10.1
    # table and card
    s.box(-2.9, -1.0, -.4, 10.6, 7.4, .4, ("#AD9AF8", "#8F7AE6", "#7762CF"))
    cx, cy, cw, cd = .2, .2, 6.6, 4.6
    s.box(cx, cy, 0, cw, cd, .08, paper)
    s.top(cx + .3, cy + .3, .085, cw - .6, cd - .6, "#EFEAFF")
    # what the camera sees, a cone from the lens to the card corners
    lens = (-2.35, 5.35, 2.25)
    f = [(0, {"o": 0}, LIN), (.4, {"o": 0}, LIN), (.7, {"o": 1}, LIN), (end, {"o": 1}, LIN), (end + .3, {"o": 0}, LIN)]
    with s.g(f):
        for a, b in (((cx, cy + cd), (cx, cy)), ((cx, cy), (cx + cw, cy)), ((cx, cy + cd), (cx + cw, cy + cd))):
            s.poly([lens, (*a, .09), (*b, .09)], "#FFFFFF", 'fill-opacity=".22" stroke="none"')
    # a scan line crosses the card once
    f = [(0, {"x": 0, "o": 0}, LIN), (.7, {"x": 0, "o": 0}, LIN), (.75, {"x": 0, "o": 1}, IO), (1.9, {"x": cw - .7, "o": 1}, LIN), (2.0, {"x": cw - .7, "o": 0}, LIN)]
    with s.g(f, attr='opacity="0" data-tmp="1"'):
        s.top(cx + .3, cy + .3, .09, .12, cd - .6, CORAL[1])
    racks = [(1.0, 1.2, 2.0), (4.2, 1.2, 2.3)]
    for i, (x, y, t0) in enumerate(racks):
        with s.rise(x, y, .09, 1.7, 2.6, 1.7, t0, end + i * .1, .9):
            s.box(x, y, .09, 1.7, 2.6, 1.7, rack)
            for r in range(3):
                s.left(x + .16, y + 2.6, .27 + r * .5, 1.38, .34, "#120A33")
                s.left(x + .28, y + 2.6, .4 + r * .5, .6, .08, "#A692FF")
                q = [(k * .5 + r * .17 + i * .1, {"o": 1 if (k + r) % 3 else .3}, "step-end") for k in range(21)]
                with s.g(q):
                    s.left(x + 1.22, y + 2.6, .38 + r * .5, .15, .12, GREEN[0])
    # pods float above their node, each on its own line
    c, z = .78, 3.0
    pods = [(0, 0, 3.0), (0, 1, 3.15), (0, 2, 3.3), (1, 0, 3.45), (1, 1, 3.6)]
    float_ = lambda ph: [(k * 1.1, {"z": .12 if (k + ph) % 2 else -.06}, "ease-in-out") for k in range(11)]
    for r, k, t0 in pods:
        x, y, _ = racks[r]
        px, py = x + .45, y + .05 + k * .9
        mv = (r, k) == (0, 2)
        f = [(0, {"dash": 1}, LIN), (t0, {"dash": 1}, OUT), (t0 + .4, {"dash": 0}, LIN)]
        f += [(6.0, {"dash": 0}, IO), (6.3, {"dash": 1}, LIN)] if mv else [(end - .3, {"dash": 0}, IO), (end, {"dash": 1}, LIN)]
        s.line([(px + c / 2, py + c / 2, 1.8), (px + c / 2, py + c / 2, z)], ink, 1.6,
               f'pathLength="1" stroke-dasharray="1 1.2" {s.track(f)}' + (' data-tmp="1"' if mv else ""))
        if mv:
            qx = racks[1][0] + .45
            f = [(0, {"dash": 1}, LIN), (7.0, {"dash": 1}, OUT), (7.4, {"dash": 0}, LIN), (end - .3, {"dash": 0}, IO), (end, {"dash": 1}, LIN)]
            s.line([(qx + c / 2, py + c / 2, 1.8), (qx + c / 2, py + c / 2, z)], ink, 1.6, f'pathLength="1" stroke-dasharray="1 1.2" {s.track(f)}')
    for r, k, t0 in pods:
        x, y, _ = racks[r]
        px, py = x + .45, y + .05 + k * .9
        mv = (r, k) == (0, 2)
        f = [(0, {"sx": 0, "sy": 0}, LIN), (t0 + .25, {"sx": 0, "sy": 0}, "cubic-bezier(.34,1.4,.64,1)"), (t0 + .65, {"sx": 1, "sy": 1}, LIN)]
        if mv:
            dx = racks[1][0] - racks[0][0]
            f += s.hop(6.2, .85, (0, 0, 0), (dx, 0, 0), 1.0) + [(end - .1, {"x": dx}, IO), (end + .2, {"x": dx, "sx": 0, "sy": 0}, LIN)]
        else:
            f += [(end - .1, {"sx": 1, "sy": 1}, IO), (end + .2, {"sx": 0, "sy": 0}, LIN)]
        with s.g(f, origin="50% 50%"):
            with s.g(float_(k + r)):
                s.box(px, py, z, c, c, c, GREEN if not mv else YELLOW)
    # webcam on its stand, closest to us
    s.box(-2.75, 4.75, 0, 1.3, 1.3, .16, rack)
    s.box(-2.2, 5.3, .16, .2, .2, 1.5, rack)
    s.box(-2.85, 4.85, 1.6, 1.5, 1.1, 1.0, paper)
    a, b = s.p(-1.35, 5.4, 2.1)
    s.add(f'<ellipse cx="{a:.1f}" cy="{b:.1f}" rx="6" ry="9" fill="{ink}" transform="rotate(8 {a:.1f} {b:.1f})"/>'
          f'<ellipse cx="{a + 1.5:.1f}" cy="{b - 2.5:.1f}" rx="2" ry="3" fill="{"#A692FF"}"/>')
    f = [(0, {"o": 0}, "step-end"), (.35, {"o": 1}, LIN), (end + .3, {"o": 1}, "step-end"), (end + .35, {"o": 0}, LIN)]
    with s.g(f):
        s.left(-2.6, 5.95, 2.25, .2, .16, CORAL[1])
    return s
