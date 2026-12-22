"""Renders assets/black-hole.svg: the contribution graph falling into a ray-traced black hole.
Standard library only. With GITHUB_TOKEN + GH_USER it uses the real calendar; otherwise labelled sample data."""
import json, math, os, random, sys, urllib.request
from common import *
W, H, T = 1200, 560, 16.0
CX, CY, F, LOOP = 905, 318, 24, 7.2                    # hole centre, animation frames, seconds per disc loop
RO, SQ = math.radians(-13), .216                      # disc roll and tilt on screen, same as tools/hole.c
SCR = 'style="mix-blend-mode:screen"'

def fetch(user, token):
    q = "query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount weekday}}}}}}"
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"l": user}}).encode(), {"Authorization": "Bearer " + token, "User-Agent": "dr-singularity"})
    d = json.load(urllib.request.urlopen(r, timeout=30))
    if d.get("errors") or not d["data"]["user"]: sys.exit(f"GitHub query failed: {d.get('errors')}")
    c = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return [[(x["weekday"], x["contributionCount"]) for x in w["contributionDays"]] for w in c["weeks"]], c["totalContributions"]
def sample():
    r = random.Random(7); return [[(d, max(0, int(r.gauss(1.6 + 2.4 * math.sin(w / 5), 2.4)))) for d in range(7)] for w in range(53)], None

def place(i, d, n=53):
    """The calendar is a ribbon in perspective: it shrinks, dips into the plane of the disc and stretches as the tide takes hold."""
    f = lambda q: (46 + 14.6 * (1 - .9862 ** q) / .0138, 306 + 26 * (q / (n - 1)) ** 2.4); u = i / (n - 1); x, y = f(i); x2, y2 = f(i + .5); a = math.atan2(y2 - y, x2 - x); p = 14.6 * .9862 ** i; o = (d - 3) * p * (1 - .22 * u ** 3)
    return x - o * math.sin(a), y + o * math.cos(a), p, math.degrees(a), 1 + .55 * u ** 4, 1 - .30 * u ** 4

def build(weeks, total, user):
    rnd = random.Random(3); top = max([c for w in weeks for _, c in w] + [1]); cells = []
    for i, w in enumerate(weeks[-53:]):
        for d, c in w: lv = 0 if c == 0 else min(4, 1 + int(3.999 * (c / top) ** .6)) if top > 1 else 3; cells.append((place(i, d), lv, i))
    cells.sort(key=lambda q: -q[0][0]); n = len(cells); back_, rest, fly = [], [], []
    for j, ((x, y, p, a, sx, sy), lv, i) in enumerate(cells):
        k = p / 88 * 1.02; R = f'transform="translate({x:.1f} {y:.1f}) rotate({a:.0f}) scale({k*sx:.3f} {k*sy:.3f})"'
        if lv == 0 and j % 3: back_.append(f'<use href="#t0" {R}/>'); continue        # a third of the empty days go in too
        back_.append(f'<use href="#t0" {R} opacity=".35"/>'); t0 = .5 + 9.6 * (j / n) ** .9 + rnd.uniform(-.25, .25); fl = 3.0 + 1.6 * (CX - x) / 900; a0, a1 = t0 / T, (t0 + fl) / T; b = .93 + .05 * (1 - j / n)
        rest.append(f'<use href="#t{lv}" {R}>' + anim("opacity", [1, 1, 0, 0, 1, 1], T, [0, a0, a0 + .004, b, b + .015, 1]) + "</use>")
        ux, uy = x - CX, y - CY; px = ux * math.cos(RO) + uy * math.sin(RO); py = -ux * math.sin(RO) + uy * math.cos(RO); r0, th = math.hypot(px, py / SQ if abs(py) < 20 else py), math.atan2(py, px); r0 = math.hypot(px, py); turn = rnd.uniform(.80, 1.12) * math.pi; end = rnd.uniform(96, 112); pts = []
        for q in range(15):
            u = q / 14; rr = r0 + (end - r0) * (1 - (1 - u) ** 1.35); an = th - turn * u ** 1.9; s = 1 + (SQ - 1) * min(1, u * 1.5) ** .8; X, Y = rr * math.cos(an), rr * math.sin(an) * s
            pts.append((CX + X * math.cos(RO) - Y * math.sin(RO), CY + X * math.sin(RO) + Y * math.cos(RO)))
        kt = f"0;{a0:.4f};{a1:.4f};1"; am = a0 + (a1 - a0) * .45
        fly.append(f'<g opacity="0"><animateMotion path="M{"L".join(f"{p_:.0f} {q_:.0f}" for p_, q_ in pts)}" rotate="auto" dur="{T}s" repeatCount="indefinite" calcMode="spline" keyPoints="0;0;1;1" keyTimes="{kt}" keySplines="0 0 1 1;.5 .05 .85 .6;0 0 1 1"/>{anim("opacity", [0, 0, 1, 1, 0, 0], T, [0, a0, a0 + .004, a1 - .02, a1, 1])}'
          f'<g transform="scale({k:.3f})"><g>{anim("opacity", [1, 1, .15, 0, 0], T, [0, am, am + (a1 - am) * .45, a1, 1])}<use href="#t{lv}"><animateTransform attributeName="transform" type="scale" values="1 1;1 1;1.5 .7;4.2 .16;4.2 .16" keyTimes="0;{a0:.4f};{am:.4f};{a1:.4f};1" dur="{T}s" repeatCount="indefinite"/></use></g><ellipse rx="60" ry="26" fill="url(#hs)" opacity="0">{anim("opacity", [0, 0, 1, 1], T, [0, a0 + (a1 - a0) * .22, am, 1])}{anim("rx", [50, 50, 90, 260, 260], T, [0, a0, am, a1, 1])}{anim("ry", [34, 34, 26, 9, 9], T, [0, a0, am, a1, 1])}</ellipse></g></g>')
    fr = []
    for i in range(F):                                                          # each frame fades in over the last, so the flow never steps
        a, b, c = (i - 1) / F, i / F, (i + 1) / F; v, k = ([1, 1, 0, 0], [0, c, c + 1e-4, 1]) if i == 0 else ([0, 0, 1, 1, 0, 0], [0, a, b, c, c + 1e-4, 1]) if i < F - 1 else ([0, 0, 1, 1], [0, a, b, 1]); fr.append(f'<g opacity="{int(i==0)}">{anim("opacity", v, LOOP, k)}{img(f"hole-{i:02d}.webp", 540, 100, 660, 390.4)}</g>')
    fr.append(f'<g opacity="0">{anim("opacity", [0, 0, 1], LOOP, [0, (F-1)/F, 1])}<use href="#f0"/></g>'); fr[0] = fr[0].replace("<image ", '<image id="f0" ', 1)
    if total is None: big, small = "Sample data", "Switches to the real graph on the first workflow run"
    else: big, small = f"{total:,} contribution{'' if total == 1 else 's'}", f"@{user}, past 12 months. Refreshed daily."
    leg = "".join(f'<use href="#t{i}" transform="translate({60+i*25} {H-105}) scale(.20)"/>' for i in range(5))
    body = (img("hole.webp", 0, 0, W, H) + f'<g mask="url(#fe)">{"".join(fr)}</g><g>{"".join(back_)}</g>{"".join(rest)}{"".join(fly)}{leg}' + t(50, H - 56, big, 32, AMBER, "d") + t(50, H - 28, small, 18, SUB))
    defs = '<linearGradient id="fg"><stop stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient><mask id="fe" maskUnits="userSpaceOnUse" x="540" y="100" width="660" height="391"><rect x="540" y="100" width="661" height="391" fill="#fff"/><rect x="540" y="100" width="34" height="391" fill="url(#fg)"/></mask>' + "".join(f'<g id="t{i}"><image x="-44" y="-44" width="88" height="88" href="{jpg(f"tile-{i}.webp")}"/></g>' for i in range(5)) + '<radialGradient id="hs"><stop stop-color="#fff4dc"/><stop offset=".35" stop-color="#ffb45a" stop-opacity=".85"/><stop offset="1" stop-color="#ff6a1e" stop-opacity="0"/></radialGradient>'
    write("black-hole.svg", svg(W, H, body, "Contribution graph squares spiralling into a ray-traced black hole", "No commit escapes", "Every square on the graph ends up past the horizon.", 10, defs))

if __name__ == "__main__":
    user, tok = os.getenv("GH_USER"), os.getenv("GITHUB_TOKEN")
    if user and tok: build(*fetch(user, tok), user)
    else: build(*sample(), None)
