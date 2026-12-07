"""Renders assets/black-hole.svg: the contribution graph falling into a ray-traced black hole.
Standard library only. With GITHUB_TOKEN + GH_USER it uses the real calendar; otherwise labelled sample data."""
import json, math, os, random, sys, urllib.request
from common import *
W, H, T = 1200, 560, 16.0
CX, CY, HW = 905, 322, 640            # hole centre and drawn width
HH = HW * 2 / 3
LV = ["#1d2036", "#7a3f2c", "#c4622f", "#ff9a35", "#ffe0a0"]

def fetch(user, token):
    q = "query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount weekday}}}}}}"
    r = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"l": user}}).encode(), {"Authorization": "Bearer " + token, "User-Agent": "dr-singularity"})
    d = json.load(urllib.request.urlopen(r, timeout=30))
    if d.get("errors") or not d["data"]["user"]: sys.exit(f"GitHub query failed: {d.get('errors')}")
    c = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return [[(x["weekday"], x["contributionCount"]) for x in w["contributionDays"]] for w in c["weeks"]], c["totalContributions"]
def sample():
    r = random.Random(7); return [[(d, max(0, int(r.gauss(1.6 + 2.4 * math.sin(w / 5), 2.4)))) for d in range(7)] for w in range(53)], None

def build(weeks, total, user):
    rnd = random.Random(3); top = max([c for w in weeks for _, c in w] + [1]); cells = []
    ro = math.radians(-13); P = 12.6
    for i, w in enumerate(weeks):
        for d, c in w:
            x, y = 50 + i * P, 262 + d * P + 22; dx, dy = CX - x, CY - y; r = math.hypot(dx, dy)
            pull = 5200 / r ** 1.02 if r else 0; k = min(pull / r, .3) * (210 / r) ** 1.6     # space sags toward the hole
            x += dx * k; y += dy * k; s = 1 + 1.4 * k
            lv = 0 if c == 0 else min(4, 1 + int(3.999 * (c / top) ** .6)) if top > 1 else 3
            cells.append((math.hypot(CX - x, CY - y), x, y, s, math.degrees(math.atan2(dy, dx)) * min(1, 5 * k), lv))
    cells.sort(); n = len(cells); slots, rest, fly = [], [], []
    for j, (r, x, y, s, a, lv) in enumerate(cells):
        R = f'<rect x="-4.9" y="-4.9" width="9.8" height="9.8" rx="2" transform="translate({x:.1f} {y:.1f}) rotate({a:.0f}) scale({s:.2f} {1/s:.2f})"'
        slots.append(R + "/>")
        if lv == 0 and j % 3: continue                  # a third of the empty days go in too, as dust
        t0 = .7 + 9.2 * (j / n) ** .9 + rnd.uniform(-.25, .25); fl = 2.5 + 1.3 * r / 900; a0, a1 = t0 / T, (t0 + fl) / T
        col = LV[lv] if lv else "#3a3f63"; back = .93 + .05 * (1 - j / n)
        rest.append(f'{R} fill="{col}">' + anim("opacity", [1, 1, 0, 0, 1, 1], T, [0, a0, a0 + .004, back, back + .015, 1]) + "</rect>")
        # in-spiral in the tilted plane of the disc
        ux, uy = x - CX, y - CY; px = ux * math.cos(-ro) - uy * math.sin(-ro); py = (ux * math.sin(-ro) + uy * math.cos(-ro))
        r0, th = math.hypot(px, py), math.atan2(py, px); turn = rnd.uniform(1.25, 1.75) * math.pi; pts = []
        for q in range(19):
            u = q / 18; rr = r0 + (90 - r0) * (1 - (1 - u) ** 1.45) ; an = th - turn * u ** 2.1; sq = 1 - .7 * min(1, u * 1.6)
            if u > .85: sq += (u - .85) * 2.2
            X, Y = rr * math.cos(an), rr * math.sin(an) * sq
            pts.append((CX + X * math.cos(ro) - Y * math.sin(ro), CY + X * math.sin(ro) + Y * math.cos(ro)))
        dd = "M" + "L".join(f"{p:.0f} {q:.0f}" for p, q in pts); kt = f"0;{a0:.4f};{a1:.4f};1"
        fly.append(f'<rect x="-5" y="-4" width="10" height="8" rx="2" fill="{col}" opacity="0"><animateMotion path="{dd}" rotate="auto" dur="{T}s" repeatCount="indefinite" calcMode="spline" keyPoints="0;0;1;1" keyTimes="{kt}" keySplines="0 0 1 1;.5 .05 .85 .6;0 0 1 1"/>'
            + anim("opacity", [0, 0, 1, 1, 0, 0], T, [0, a0, a0 + .004, a1 - .012, a1, 1]) + anim("width", [10, 10, 26, 26], T, [0, a0 + (a1 - a0) * .4, a1, 1]) + anim("height", [8, 8, 2, 2], T, [0, a0 + (a1 - a0) * .4, a1, 1]) + "</rect>")
    C, Rw = 6, 6; N = C * Rw; x0, y0 = CX - HW / 2, CY - HH / 2
    xs = [f"{-(i % C) * HW:.0f}" for i in range(N)]; ys = [f"{-(i // C) * HH:.2f}" for i in range(N)]
    sheet = (f'<svg x="{x0}" y="{y0:.1f}" width="{HW}" height="{HH:.1f}" viewBox="0 0 {HW} {HH:.2f}" overflow="hidden" style="mix-blend-mode:screen"><image width="{HW*C}" height="{HH*Rw:.2f}" preserveAspectRatio="none" href="{jpg("hole-sheet.jpg")}">'
             + anim("x", xs, 3.6, None, 'calcMode="discrete"') + anim("y", ys, 3.6, None, 'calcMode="discrete"') + "</image></svg>")
    sp = [p for p in ((rnd.uniform(0, W), rnd.uniform(0, H)) for _ in range(140)) if math.dist(p, (CX, CY)) > 130]
    st = "".join(f'<circle cx="{a:.0f}" cy="{b:.0f}" r="{rnd.choice([.7,.9,1.3])}" opacity="{rnd.uniform(.2,.8):.2f}"/>' for a, b in sp)
    if total is None: big, small = "Sample data", "Switches to the real graph on the first workflow run"
    else: big, small = f"{total:,} contribution{'' if total == 1 else 's'}", f"@{user}, past 12 months. Refreshed daily."
    leg = "".join(f'<rect x="{50+i*22}" y="{H-112}" width="15" height="15" rx="3" fill="{c}"/>' for i, c in enumerate(LV))
    body = (f'<g fill="#dfe4ff">{st}</g><ellipse cx="{CX}" cy="{CY}" rx="420" ry="250" fill="url(#hz)"/><circle cx="{CX}" cy="{CY}" r="80" fill="#030308"/><g fill="#14172a">{"".join(slots)}</g>{"".join(rest)}'
            + sheet + "".join(fly) + leg + t(50, H - 56, big, 32, AMBER, "d") + t(50, H - 28, small, 18, DIM))
    defs = f'<radialGradient id="hz"><stop offset="0" stop-color="{COPPER}" stop-opacity=".22"/><stop offset="1" stop-color="{COPPER}" stop-opacity="0"/></radialGradient>'
    write("black-hole.svg", svg(W, H, body, "Contribution graph squares spiralling into a ray-traced black hole", "No commit escapes", "Every square on the graph ends up past the horizon.", 10, defs))

if __name__ == "__main__":
    user, tok = os.getenv("GH_USER"), os.getenv("GITHUB_TOKEN")
    if user and tok: build(*fetch(user, tok), user)
    else: build(*sample(), None)
