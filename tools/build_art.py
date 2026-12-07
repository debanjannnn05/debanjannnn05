"""Builds every panel except the black hole (needs numpy). python tools/build_art.py [name ...]"""
import sys, math, random
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *
C30, S30 = math.cos(math.pi / 6), .5
def top(cx, cy, z=0, s=1): return f'matrix({C30*s:.4f} {S30*s:.4f} {-C30*s:.4f} {S30*s:.4f} {cx} {cy-z})'
def iso(cx, cy, x, y, z=0): return cx + (x - y) * C30, cy + (x + y) * S30 - z
def P(*pts): return " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
def slab(cx, cy, a, z0, z1, ct, cl, cr, stroke="none"):
    f = lambda *q: P(*[iso(cx, cy, *p) for p in q])
    return (f'<polygon points="{f((-a,a,z0),(a,a,z0),(a,a,z1),(-a,a,z1))}" fill="{cl}"/><polygon points="{f((a,-a,z0),(a,a,z0),(a,a,z1),(a,-a,z1))}" fill="{cr}"/>'
            f'<polygon points="{f((-a,-a,z1),(a,-a,z1),(a,a,z1),(-a,a,z1))}" fill="{ct}" stroke="{stroke}"/>')
def floorplan(a, seed=4, n=3):
    """Recursive block layout, like the functional units visible in a die photo."""
    r = random.Random(seed); out = []
    def cut(x, y, w, h, d):
        if d == 0 or min(w, h) < a * .16:
            c = r.choice(["#3b2a66", "#5a3326", "#27406a", "#6b4420", "#2c2f55", "#4a2c5e"]); g = 2
            out.append(f'<rect x="{x+g:.1f}" y="{y+g:.1f}" width="{w-2*g:.1f}" height="{h-2*g:.1f}" fill="{c}"/>')
            k = r.choice([3, 4, 6]); v = r.random() < .5
            for i in range(1, k):
                out.append(f'<path d="{f"M{x+w*i/k:.1f} {y+g+1:.1f}v{h-2*g-2:.1f}" if v else f"M{x+g+1:.1f} {y+h*i/k:.1f}h{w-2*g-2:.1f}"}" stroke="#ffd9a0" stroke-opacity=".16"/>')
            return
        q = r.uniform(.32, .68)
        if w > h: cut(x, y, w * q, h, d - 1); cut(x + w * q, y, w * (1 - q), h, d - 1)
        else: cut(x, y, w, h * q, d - 1); cut(x, y + h * q, w, h * (1 - q), d - 1)
    cut(-a, -a, 2 * a, 2 * a, n + 2); return "".join(out)
GL = f'<radialGradient id="ga"><stop offset="0" stop-color="{AMBER}" stop-opacity=".6"/><stop offset=".4" stop-color="{COPPER}" stop-opacity=".22"/><stop offset="1" stop-color="{COPPER}" stop-opacity="0"/></radialGradient>'
def traces(cx, cy, a, n, L, seed, dur=3.2, pulse=True):
    """Board traces leaving all four sides of a chip, with current running along them."""
    r = random.Random(seed); o = []
    for side in range(4):
        for i in range(n):
            u = (i - (n - 1) / 2) * (1.6 * a / n); k = r.uniform(.25, .6) * L; j = (i - (n - 1) / 2) * r.uniform(9, 16); e = L * r.uniform(.7, 1.25)
            pts = [(a + 12, u), (a + k, u), (a + k + abs(j), u + j), (a + e + abs(j), u + j)]
            rot = [lambda x, y: (x, y), lambda x, y: (-y, x), lambda x, y: (-x, -y), lambda x, y: (y, -x)][side]
            d = "M" + "L".join("%.0f %.0f" % rot(*p) for p in pts); ex, ey = rot(*pts[-1])
            o.append(f'<path d="{d}" fill="none" stroke="#6d4a35" stroke-opacity=".75" stroke-width="2.4"/><circle cx="{ex:.0f}" cy="{ey:.0f}" r="4.5" fill="{INK}" stroke="#a8683f" stroke-width="2.4"/>')
            if pulse: o.append(f'<path d="{d}" pathLength="100" fill="none" stroke="{AMBER}" stroke-width="3" stroke-linecap="round" stroke-dasharray="9 200"><animate attributeName="stroke-dashoffset" values="9;-100" dur="{dur*r.uniform(.7,1.3):.2f}s" begin="{-r.uniform(0,4):.2f}s" repeatCount="indefinite"/></path>')
    return f'<g transform="{top(cx, cy)}">{"".join(o)}</g>'
def chip3d(cx, cy, a, seed=4, mono=True, die=.62):
    o = [f'<ellipse cx="{cx}" cy="{cy+a*.2}" rx="{a*2.6}" ry="{a*1.5}" fill="url(#ga)"/>', slab(cx, cy + 6, a, 0, 7, "#16182a", "#0a0b14", "#10121f")]
    n = 11
    for i in range(n):                                        # gold leads on the two visible sides
        u = (i - (n - 1) / 2) * (1.8 * a / n); w = a * .05
        for f in (lambda x, y, z: iso(cx, cy, x, y, z), lambda x, y, z: iso(cx, cy, y, x, z)):
            o.append(f'<polygon points="{P(f(u-w,a,8),f(u+w,a,8),f(u+w,a+a*.13,0),f(u-w,a+a*.13,0))}" fill="#e2b061"/>')
            o.append(f'<polygon points="{P(f(u-w,-a,8),f(u+w,-a,8),f(u+w,-a-a*.1,0),f(u-w,-a-a*.1,0))}" fill="#8d6535"/>')
    h = a * .16; o.append(slab(cx, cy, a, 6, 6 + h, "#1b1e33", "#0c0e1a", "#141728", "#4a4f78"))
    b = a * die; z = 6 + h; o.append(slab(cx, cy, b * 1.1, z, z + 3, "#c98d45", "#7c522a", "#9a6934")); o.append(slab(cx, cy, b, z + 3, z + 3 + a * .05, "#120f22", "#2a1c3d", "#3a2740"))
    zt = z + 3 + a * .05; g = floorplan(b, seed)
    if mono:
        s = b * 1.18 / 128; g += f'<rect x="{-b*.78}" y="{-b*.58}" width="{b*1.56}" height="{b*1.16}" fill="#0b0916" fill-opacity=".93" stroke="{COPPER}" stroke-width="1.5"/>' + monogram(-64 * s, -40 * s, s, AMBER, 13)
    o.append(f'<g transform="{top(cx, cy, zt)}">{g}<circle cx="{-a*.86+0}" cy="{a*.86}" r="{a*.045}" fill="#6a6f9c"/></g>')
    return "".join(o)

def banner():
    W, H = 1200, 420; cx, cy = 905, 285; r = random.Random(5); up = []
    for i in range(64):                                       # pixels leave the die and become stars
        x, y = iso(cx, cy, r.uniform(-50, 50), r.uniform(-50, 50), 30); dx = r.uniform(-150, 150); h = r.uniform(170, 290); d = r.uniform(4, 8); s = r.choice([2.5, 3.5, 5]); b = -r.uniform(0, 8); c = r.choice([AMBER, "#ffe6b8", ICE, VIOLET, "#fff"])
        up.append(f'<rect width="{s}" height="{s}" fill="{c}" opacity="0"><animateMotion path="M{x:.0f} {y:.0f}q0 {-h*.6:.0f} {dx:.0f} {-h:.0f}" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;.9;0" keyTimes="0;.12;.7;1" dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/></rect>')
    tw = "".join(f'<circle cx="{r.uniform(20,W-20):.0f}" cy="{r.uniform(12,230):.0f}" r="{r.uniform(1,2):.1f}" fill="#fff">{anim("opacity",[.1,1,.1],round(r.uniform(2.5,6),1))}</circle>' for _ in range(34))
    body = (f'<image x="-40" y="-40" width="1320" height="462" href="{jpg("sky.jpg")}" preserveAspectRatio="xMidYMid slice"><animate attributeName="x" values="-60;-10;-60" dur="50s" repeatCount="indefinite"/></image>'
      f'<rect width="{W}" height="{H}" fill="url(#l)"/><rect width="{W}" height="{H}" fill="url(#b)"/>{tw}' + traces(cx, cy + 6, 92, 7, 210, 8)
      + f'<polygon points="{P(iso(cx,cy,-55,55,34),iso(cx,cy,55,-55,34),(cx+185,0),(cx-185,0))}" fill="url(#bm)">{anim("opacity",[.55,1,.55],5)}</polygon>' + chip3d(cx, cy, 92) + "".join(up)
      + t(52, 168, "DEBANJAN", 104, TXT, "d", extra='letter-spacing="1"') + t(52, 264, "ROY", 104, AMBER, "d", extra='letter-spacing="1"')
      + t(56, 322, "Hardware, from the silicon lattice", 27) + t(56, 354, "to the edge of the galaxy.", 27))
    defs = GL + (f'<linearGradient id="l"><stop stop-color="{INK}" stop-opacity=".88"/><stop offset=".62" stop-color="{INK}" stop-opacity="0"/></linearGradient><linearGradient id="b" x2="0" y2="1"><stop offset=".35" stop-color="{INK}" stop-opacity="0"/><stop offset=".85" stop-color="{INK}" stop-opacity=".92"/></linearGradient>'
      f'<linearGradient id="bm" x2="0" y2="1"><stop stop-color="{AMBER}" stop-opacity="0"/><stop offset="1" stop-color="{AMBER}" stop-opacity=".42"/></linearGradient>')
    write("banner.svg", svg(W, H, body, "Debanjan Roy. Hardware, from the silicon lattice to the edge of the galaxy.", defs=defs))

def flatchip(S, live=True):
    """Top-down DR chip, centred on 0,0, body half-width S."""
    o = []; n = 9
    for k in range(4):
        for i in range(n):
            u = (i - (n - 1) / 2) * S * .2; o.append(f'<rect x="{u-S*.045:.1f}" y="{S*.98:.1f}" width="{S*.09:.1f}" height="{S*.2:.1f}" rx="2" fill="#dca85a" transform="rotate({k*90})"/>')
    c = S * .16; b = S * .74; s = b * 1.2 / 128
    o.append(f'<path d="M{-S+c} {-S}H{S}V{S}H{-S}V{-S+c}Z" fill="#171a2e" stroke="#4a4f78" stroke-width="{S*.012}"/><circle cx="{-S*.82}" cy="{S*.82}" r="{S*.05}" fill="none" stroke="#6a6f9c" stroke-width="{S*.015}"/>')
    o.append(f'<rect x="{-b*1.06}" y="{-b*1.06}" width="{b*2.12}" height="{b*2.12}" fill="#c98d45"/><rect x="{-b}" y="{-b}" width="{b*2}" height="{b*2}" fill="#120f22"/>{floorplan(b, 11, 4)}')
    o.append(f'<rect x="{-b*.8}" y="{-b*.58}" width="{b*1.6}" height="{b*1.16}" fill="#0b0916" stroke="{COPPER}" stroke-width="{S*.014}"/>')
    if live: o.append(f'<rect x="{-b*.8}" y="{-b*.58}" width="{b*1.6}" height="{b*1.16}" fill="url(#ga)">{anim("opacity",[.35,1,.35],2.8)}</rect>')
    return "".join(o) + monogram(-64 * s, -40 * s, s, AMBER, 12, live)
def logo():
    for nm, live in (("chip-logo.svg", True), ("chip-logo-static.svg", False)):
        write(nm, f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" role="img" aria-label="DR chip logo"><defs>{GL}</defs><rect width="512" height="512" fill="{INK}"/><circle cx="256" cy="256" r="256" fill="url(#ga)" opacity=".7"/><g transform="translate(256 256)">{flatchip(168, live)}</g></svg>')

def pinout():
    W, H = 1200, 500; cx, cy, S = 600, 290, 128; o = []
    L = [("Semiconductors", "lattices, doping, junctions"), ("Chip making", "wafer, mask, etch, package"), ("Transistors and logic", "switches that add up to thought"), ("Neural networks", "and the silicon that runs them")]
    R = [("Quantum computing", "qubits, gates, entanglement"), ("Quantum tunnelling", "walls that are only probably there"), ("Black holes", "gravity with no off switch"), ("The Milky Way", "home, seen from the inside")]
    cols = [COPPER, AMBER, ICE, VIOLET]
    for sd, lst in ((-1, L), (1, R)):
        for i, (a, b) in enumerate(lst):
            y = 152 + i * 92; py = cy + (i - 1.5) * S * .4; x0 = cx + sd * 262; x1 = cx + sd * (S * 1.2); k = abs(y - py); m = x1 + sd * (34 + (12 if i in (0, 3) else 0)); c = cols[i] if sd < 0 else cols[3 - i]
            d = f"M{x0} {y}H{m+sd*k:.0f}L{m:.0f} {py:.0f}H{x1:.0f}" if sd * (x0 - (m + sd * k)) > 0 else f"M{x0} {y}L{m:.0f} {py:.0f}H{x1:.0f}"
            o.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-opacity=".38" stroke-width="3"/><path d="{d}" pathLength="100" fill="none" stroke="{c}" stroke-width="4.5" stroke-linecap="round" stroke-dasharray="12 200"><animate attributeName="stroke-dashoffset" values="12;-100" dur="2.8s" begin="{-i*.7-(sd>0)*.35:.2f}s" repeatCount="indefinite"/></path><circle cx="{x0}" cy="{y}" r="7" fill="{INK}" stroke="{c}" stroke-width="4"/>')
            an = "end" if sd < 0 else "start"; tx = x0 + sd * 20; o.append(t(tx, y + 2, a, 27, TXT, "d", an) + t(tx, y + 28, b, 19, DIM, "e", an))
    grid = "".join(f'<circle cx="{x}" cy="{y}" r="1.3"/>' for x in range(30, W, 30) for y in range(20, H, 30))
    body = f'<g fill="#1c2036">{grid}</g><circle cx="{cx}" cy="{cy}" r="290" fill="url(#ga)" opacity=".75"/>' + "".join(o) + f'<g transform="translate({cx} {cy})">{flatchip(S)}</g>'
    write("pinout.svg", svg(W, H, body, "Pinout of the DR chip: semiconductors, chip making, transistors and logic, neural networks, quantum computing, quantum tunnelling, black holes, the Milky Way", "Pinout", "What I&#39;m wired to.", defs=GL))

def tunnel():
    """Real physics: a Gaussian wave packet hits a barrier taller than its energy (split-step Fourier, hbar = m = 1)."""
    W, H = 1200, 430; N = 2048; Lx = 400.; x = (np.arange(N) - N / 2) * Lx / N; k = np.fft.fftfreq(N, Lx / N) * 2 * np.pi
    k0 = 1.0; E = k0**2 / 2; V0 = E * 1.22; wd = 2.6; V = np.where(abs(x) < wd / 2, V0, 0.)
    psi = np.exp(-((x + 52) / 13.) ** 2 / 2 + 1j * k0 * x); psi /= np.sqrt((abs(psi) ** 2).sum() * Lx / N)
    dt = .05; F, tot = 64, 112.; sub = int(tot / F / dt); fr, PR = [], []
    for f in range(F + 1):
        q = abs(psi) ** 2; fr.append(q); PR.append(q[x > wd / 2].sum() * Lx / N)
        for _ in range(sub): psi = psi * np.exp(-.5j * V * dt); psi = np.fft.ifft(np.fft.fft(psi) * np.exp(-.5j * k * k * dt)); psi = psi * np.exp(-.5j * V * dt)
    Tr = PR[-1]; print("  transmitted:", round(Tr, 3), "norm", round(float((abs(psi)**2).sum() * Lx / N), 4))
    xs = np.linspace(-104, 104, 400); X = 44 + (xs + 104) / 208 * 1112; base = 340; sc = 178 / max(q.max() for q in fr) 
    ds = ["M44 %d" % base + "".join(f"L{a:.0f} {base - np.interp(b, x, q) * sc:.0f}" for a, b in zip(X, xs)) + f"L1156 {base}Z" for q in fr]
    D = 9; hold = F / (F + 6); kt = [i / F * hold for i in range(F + 1)] + [1]; A_ = anim("d", ds + [ds[-1]], D, kt); fade = anim("opacity", [0, 1, 1, 0], D, [0, .03, .95, 1])
    bw = 16; bx = 600 - bw / 2; ey = base - 150
    pc = lambda v: f"{v*100:.0f}%"
    body = (f'<path d="M44 {base}H1156" stroke="{LINE}" stroke-width="2"/><g>{fade}<g clip-path="url(#cl)"><use href="#psi" fill="url(#wa)" stroke="{AMBER}"/></g><g clip-path="url(#cr)"><use href="#psi" fill="url(#wi)" stroke="{ICE}"/></g></g>'
      f'<rect x="{bx}" y="{base-183}" width="{bw}" height="183" fill="url(#ba)" stroke="{VIOLET}" stroke-width="2"/><path d="M44 {ey}H1156" stroke="{TXT}" stroke-opacity=".35" stroke-width="1.5" stroke-dasharray="3 8"/>'
      + t(44, ey - 10, "particle energy", 18, DIM) + t(bx - 14, base - 168, "barrier, 22% too high", 18, "#c3b1ff", "e", "end")
      + t(44, 392, f"{pc(1-Tr)} bounces back", 26, AMBER, "d") + t(1156, 392, f"{pc(Tr)} is already on the other side", 26, ICE, "d", "end") + t(600, 392, "Classical physics says 0%", 20, DIM, "e", "middle"))
    g = lambda i, c: f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="150" y2="340"><stop stop-color="{c}" stop-opacity=".6"/><stop offset="1" stop-color="{c}" stop-opacity=".06"/></linearGradient>'
    defs = f'<path id="psi" d="{ds[12]}" stroke-width="2.5" stroke-linejoin="round">{A_}</path>' + g("wa", AMBER) + g("wi", ICE) + g("ba", VIOLET) + f'<clipPath id="cl"><rect width="600" height="{H}"/></clipPath><clipPath id="cr"><rect x="600" width="600" height="{H}"/></clipPath>'
    write("tunnelling.svg", svg(W, H, body, f"Simulated wave packet hitting a barrier: {pc(Tr)} tunnels through", "Quantum tunnelling", "Solved from the Schr&#246;dinger equation, not drawn.", -9, defs))

def qubits():
    W, H, D = 1200, 420, 9; o = []; ys = [170, 250, 330]; x0, x1 = 400, 850
    T_ = lambda x: .08 + (x - x0) / (x1 - x0) * .5
    for i, y in enumerate(ys):
        o.append(t(x0 - 14, y + 7, "|0&gt;", 22, TXT, "m", "end") + f'<path d="M{x0} {y}H{x1}" stroke="#4a4f70" stroke-width="2.5"/>')
        o.append(f'<path d="M{x0} {y}H{x1}" pathLength="1" stroke="{AMBER}" stroke-width="3.5" stroke-dasharray="1 1">' + anim("stroke-dashoffset", [1, 1, 0, 0, 1], D, [0, .08, .58, .97, 1]) + "</path>")
    def lit(x, c0, c1): a = T_(x); return anim("fill", [c0, c0, c1, c1, c0], D, [0, a - .01, a + .01, .97, 1])
    hx = 480; o.append(f'<rect x="{hx-25}" y="{ys[0]-25}" width="50" height="50" rx="4" fill="{INK2}" stroke="{AMBER}" stroke-width="2.5">{lit(hx,INK2,"#7a4a12")}</rect>' + t(hx, ys[0] + 10, "H", 29, TXT, "d", "middle"))
    for x, a, b in ((590, 0, 1), (690, 1, 2)):
        o.append(f'<path d="M{x} {ys[a]}V{ys[b]+17}" stroke="{VIOLET}" stroke-width="3"/><circle cx="{x}" cy="{ys[a]}" r="8" fill="{VIOLET}"/><circle cx="{x}" cy="{ys[b]}" r="17" fill="{INK2}" stroke="{VIOLET}" stroke-width="3">{lit(x,INK2,"#43307e")}</circle><path d="M{x-17} {ys[b]}h34M{x} {ys[b]-17}v34" stroke="{TXT}" stroke-width="2.5"/>')
    mx = 800
    for y in ys: o.append(f'<rect x="{mx-25}" y="{y-25}" width="50" height="50" rx="4" fill="{INK2}" stroke="{ICE}" stroke-width="2.5">{lit(mx,INK2,"#23506f")}</rect><path d="M{mx-14} {y+9}a14 14 0 0 1 28 0M{mx} {y+9}l10-19" fill="none" stroke="{TXT}" stroke-width="2.5"/>')
    o.append(f'<path d="M0 138V362" stroke="{TXT}" stroke-opacity=".6" stroke-width="2"><animateTransform attributeName="transform" type="translate" values="{x0} 0;{x0} 0;{x1} 0;{x1} 0" keyTimes="0;.08;.58;1" dur="{D}s" repeatCount="indefinite"/>{anim("opacity",[0,1,1,0,0],D,[0,.08,.56,.6,1])}</path>')
    # Bloch sphere of qubit 0: |0>, then |+> after H, then it shrinks to the centre once entangled
    bx, by, R = 185, 250, 92; h, c = T_(hx), T_(590)
    px, py = bx - R * .55, by + R * .3
    o.append(f'<circle cx="{bx}" cy="{by}" r="{R}" fill="url(#bl)" stroke="#565b84" stroke-width="2"/><ellipse cx="{bx}" cy="{by}" rx="{R}" ry="{R*.32}" fill="none" stroke="#565b84" stroke-width="1.5" stroke-dasharray="4 5"/><ellipse cx="{bx}" cy="{by}" rx="{R*.32}" ry="{R}" fill="none" stroke="#565b84" stroke-opacity=".6" stroke-width="1.5" stroke-dasharray="4 5"/>')
    vx = [bx, bx, bx - R * .42, px, px, bx, bx, bx]; vy = [by - R, by - R, by - R * .55, py, py, by, by, by - R]; kt = [0, h, h + .035, h + .07, c, c + .05, .97, 1]
    f = lambda v: [f"{q:.0f}" for q in v]
    o.append(f'<line x1="{bx}" y1="{by}" x2="{bx}" y2="{by-R}" stroke="{AMBER}" stroke-width="5" stroke-linecap="round">{anim("x2",f(vx),D,kt)}{anim("y2",f(vy),D,kt)}</line><circle cx="{bx}" cy="{by-R}" r="8" fill="{AMBER}">{anim("cx",f(vx),D,kt)}{anim("cy",f(vy),D,kt)}</circle>')
    o.append(t(bx, by - R - 14, "|0&gt;", 20, DIM, "m", "middle") + t(bx, by + R + 28, "|1&gt;", 20, DIM, "m", "middle"))
    for s, a, b in (("first qubit: certain", 0, h), ("first qubit: both at once", h + .02, c), ("first qubit: shared with the others", c + .02, .97)):
        if a == 0: an = anim("opacity", [1, 1, 0, 0, 1], D, [0, b, b + .02, .98, 1])
        else: an = anim("opacity", [0, 0, 1, 1, 0, 0], D, [0, a, a + .02, b, b + .02, 1])
        o.append(f'<g opacity="{int(a==0)}">{an}{t(bx, by+R+58, s, 19, TXT, "e", "middle")}</g>')
    m = T_(mx) + .02
    for i in range(8):
        X = 912 + i * 31; on = i in (0, 7); hh = 150 if on else 3; o.append(f'<rect x="{X}" y="{330-hh}" width="22" height="{hh}" fill="{ICE if on else "#3a3f5e"}">' + (anim("height", [3, 3, 163, 150, 150, 3], D, [0, m, m + .06, m + .09, .97, 1]) + anim("y", [327, 327, 167, 180, 180, 327], D, [0, m, m + .06, m + .09, .97, 1]) if on else "") + "</rect>")
        if on: o.append(t(X + 11, 357, f"{i:03b}", 19, TXT, "m", "middle") + "<g>" + anim("opacity", [0, 0, 1, 1, 0], D, [0, m + .05, m + .08, .97, 1]) + t(X + 11, 166, "50%", 20, ICE, "d", "middle") + "</g>")
    o.append(f'<path d="M905 331H1160" stroke="#4a4f70" stroke-width="2"/>' + t(1156, 389, "They always agree", 19, DIM, "e", "end"))
    defs = f'<radialGradient id="bl" cx=".35" cy=".3"><stop stop-color="{VIOLET}" stop-opacity=".35"/><stop offset="1" stop-color="{VIOLET}" stop-opacity=".04"/></radialGradient>'
    write("qubits.svg", svg(W, H, "".join(o), "A three-qubit GHZ circuit runs: Hadamard, two CNOTs, measurement. Only 000 and 111 appear.", "Quantum computing", "Entangling three qubits into a GHZ state.", -4, defs))

def fab():
    W, H, D = 1200, 520, 12; o = []; cx, cy, R = 515, 322, 178
    # 1. crystal pulled from the melt
    o.append(f'<ellipse cx="150" cy="405" rx="165" ry="80" fill="url(#ga)"/><g><animateTransform attributeName="transform" type="translate" values="0 26;0 -4;0 26" keyTimes="0;.9;1" dur="{D}s" repeatCount="indefinite"/><path d="M150 130V196" stroke="#8a8fb0" stroke-width="3"/><path d="M146 194L108 238V410H192V238L154 194Z" fill="url(#bo)"/><path d="M122 240V405M136 226V405" stroke="#fff" stroke-opacity=".18" stroke-width="3"/></g>'
             f'<path d="M62 392V420Q62 452 150 452T238 420V392Z" fill="#23263c"/><ellipse cx="150" cy="392" rx="88" ry="22" fill="#34385a"/><ellipse cx="150" cy="393" rx="76" ry="17" fill="url(#me)">{anim("opacity",[.8,1,.8],1.7)}</ellipse><path d="M108 372H192V392Q150 404 108 392Z" fill="url(#hot)"/>')
    # 2. wafer under EUV
    p = 35; cells = [(i, j) for j in range(-5, 5) for i in (range(-5, 5) if j % 2 else range(4, -6, -1)) if max(math.hypot((i + a) * p, (j + b) * p) for a in (0, 1) for b in (0, 1)) < R - 8]
    n = len(cells); t0, t1 = .04, .56; tm = lambda q: t0 + (t1 - t0) * q / n; pick = cells.index((3, 0)) if (3, 0) in cells else n // 2
    o.append(f'<ellipse cx="{cx}" cy="{cy+9}" rx="{R*1.2247:.0f}" ry="{R*.7071:.0f}" fill="#3c3f5c"/><g transform="{top(cx, cy)}"><circle r="{R}" fill="#1c1d33"/><circle r="{R}" fill="url(#ir)"><animateTransform attributeName="transform" type="rotate" values="0;360" dur="24s" repeatCount="indefinite"/></circle>')
    for q, (i, j) in enumerate(cells):
        a = tm(q); X, Y = i * p + 2, j * p + 2; w = p - 4; last = [.78, .78, .15] if q != pick else [.78, 0, 0]
        kk = [0, a, a + .006, a + .05] + ([.93, .96] if q != pick else [.6, .601]) + [1]
        o.append(f'<rect x="{X}" y="{Y}" width="{w}" height="{w}" fill="{AMBER}" opacity=".5">' + anim("fill", ["#4b4f78", "#4b4f78", "#e9dfff", AMBER, AMBER, "#4b4f78", "#4b4f78"], D, [0, a, a + .006, a + .05, .93, .96, 1]) + anim("opacity", [.35, .35, 1] + ([.72, .72, .35, .35] if q != pick else [.72, .72, 0, .35]), D, kk)
                 + f'</rect><path d="M{X+6} {Y+w/2}h{w-12}M{X+w/2} {Y+6}v{w-12}M{X+w*.75} {Y+6}v{w*.4:.0f}" stroke="{INK}" stroke-opacity=".55" stroke-width="2"/>')
    o.append(f'<circle r="{R}" fill="none" stroke="#8d92bd" stroke-width="2.5"/></g>')
    lens = (cx, 168); pts, ks = [], []
    for q, (i, j) in enumerate(cells):
        c4 = [iso(cx, cy, (i + a) * p, (j + b) * p) for a, b in ((0, 1), (1, 1), (1, 0))]; s = P((lens[0] - 9, lens[1]), *c4, (lens[0] + 9, lens[1])); pts.append(s); ks.append(tm(q))
    o.append(f'<polygon points="{pts[n//2]}" fill="url(#eu)" style="mix-blend-mode:screen">' + anim("points", [pts[0]] + pts + [pts[-1]], D, [0] + ks + [1], 'calcMode="discrete"') + anim("opacity", [0, 1, 1, 0, 0], D, [0, t0, t1, t1 + .01, 1]) + "</polygon>")
    o.append(f'<path d="M{cx-64} 112H{cx+64}L{cx+40} 138H{cx-40}Z" fill="#2b2e4a" stroke="#565b84" stroke-width="2"/><rect x="{cx-24}" y="138" width="48" height="22" fill="#3a3560" stroke="{VIOLET}" stroke-width="2"/>')
    # 3. one die flies into its package and powers up
    qx, qy, a = 970, 330, 100; i, j = cells[pick]; sx, sy = iso(cx, cy, (i + .5) * p, (j + .5) * p); on = .76
    pw = anim("opacity", [0, 0, 1, 1, 0], D, [0, on, on + .03, .95, 1])
    pkg = slab(qx, qy + 6, a, 0, 7, "#16182a", "#0a0b14", "#10121f")
    full = chip3d(qx, qy, a)
    o.append(f'<g opacity=".4">{traces(qx, qy+6, a, 6, 48, 3, pulse=False)}</g>' + f'<g><g>{pkg}{slab(qx, qy, a, 6, 22, "#1b1e33", "#0c0e1a", "#141728", "#4a4f78")}{slab(qx, qy, a*.68, 22, 25, "#7c5a30", "#50361d", "#64452a")}</g></g>')
    o.append(f'<g>{pw}{traces(qx, qy+6, a, 6, 48, 3, 1.5)}{full}</g>')
    dz = f'<g transform="{top(0,0)}"><rect x="-18" y="-18" width="36" height="36" fill="{AMBER}"/><path d="M-12 0h24M0-12v24" stroke="{INK}" stroke-opacity=".55" stroke-width="2"/></g>'
    o.append(f'<g opacity="0"><animateMotion path="M{sx:.0f} {sy:.0f}C{sx+40:.0f} {sy-210:.0f} {qx-40} {qy-230} {qx} {qy-26}" dur="{D}s" repeatCount="indefinite" calcMode="spline" keyPoints="0;0;1;1" keyTimes="0;.6;{on};1" keySplines="0 0 1 1;.45 0 .4 1;0 0 1 1"/>{anim("opacity",[0,0,1,1,0,0],D,[0,.598,.6,on+.02,on+.03,1])}<g><animateTransform attributeName="transform" type="scale" values="1;1;3.4;3.4" keyTimes="0;.6;{on};1" dur="{D}s" repeatCount="indefinite"/>{dz}</g></g>')
    o.append(f'<ellipse cx="{qx}" cy="{qy-20}" rx="70" ry="40" fill="none" stroke="{AMBER}" stroke-width="3" opacity="0">{anim("rx",[60,60,260,260],D,[0,on+.02,on+.12,1])}{anim("ry",[35,35,150,150],D,[0,on+.02,on+.12,1])}{anim("opacity",[0,0,.9,0,0],D,[0,on+.02,on+.03,on+.12,1])}</ellipse>')
    for x, s in ((150, "Pull the crystal"), (cx, "Print it with light"), (qx, "Package and power on")): o.append(t(x, 498, s, 22, TXT, "d", "middle", f'stroke="{INK}" stroke-width="7" paint-order="stroke"'))
    defs = GL + ('<linearGradient id="bo"><stop stop-color="#3f4468"/><stop offset=".3" stop-color="#c9cfee"/><stop offset=".55" stop-color="#7a80a8"/><stop offset="1" stop-color="#2a2d47"/></linearGradient>'
      f'<radialGradient id="me"><stop stop-color="#fff0c4"/><stop offset=".5" stop-color="{AMBER}"/><stop offset="1" stop-color="#c2431a"/></radialGradient><linearGradient id="hot" x2="0" y2="1"><stop stop-color="{COPPER}" stop-opacity="0"/><stop offset="1" stop-color="#ffd27a"/></linearGradient>'
      '<linearGradient id="ir" x2="1" y2="1"><stop stop-color="#ff5fa2" stop-opacity=".55"/><stop offset=".25" stop-color="#ffb43a" stop-opacity=".45"/><stop offset=".45" stop-color="#46e0b0" stop-opacity=".4"/><stop offset=".65" stop-color="#4aa3ff" stop-opacity=".5"/><stop offset="1" stop-color="#9b5bff" stop-opacity=".6"/></linearGradient>'
      f'<linearGradient id="eu" x2="0" y2="1"><stop stop-color="#e6dcff" stop-opacity=".95"/><stop offset="1" stop-color="{VIOLET}" stop-opacity=".5"/></linearGradient>')
    write("silicon.svg", svg(W, H, "".join(o), "Silicon to chip: a crystal is pulled from the melt, a wafer is exposed die by die, one die flies into a package and lights up", "Sand to signal", "Silicon becoming a chip, every twelve seconds.", -2, defs))

G = {"D": "11110 10001 10001 10001 10001 10001 11110", "E": "11111 10000 10000 11110 10000 10000 11111", "B": "11110 10001 10001 11110 10001 10001 11110", "A": "01110 10001 10001 11111 10001 10001 10001", "N": "10001 11001 10101 10101 10011 10001 10001",
     "J": "00111 00010 00010 00010 00010 10010 01100", "R": "11110 10001 10001 11110 10100 10010 10001", "O": "01110 10001 10001 10001 10001 10001 01110", "Y": "10001 10001 01010 00100 00100 00100 00100"}
def neural():
    """A real 35-12-9 network, trained here on noisy 5x7 letters; the glow is its actual activations."""
    r = np.random.default_rng(1); K = list(G); X0 = np.array([[int(c) for c in G[k].replace(" ", "")] for k in K], float); nh = 12
    W1 = r.normal(0, .3, (35, nh)); b1 = np.zeros(nh); W2 = r.normal(0, .3, (nh, 9)); b2 = np.zeros(9)
    def fw(x): h = np.tanh(x @ W1 + b1); z = h @ W2 + b2; e = np.exp(z - z.max(1, keepdims=True)); return h, e / e.sum(1, keepdims=True)
    for _ in range(5000):
        y = r.integers(0, 9, 64); x = X0[y] + r.normal(0, .35, (64, 35)); h, p = fw(x); g = p.copy(); g[np.arange(64), y] -= 1; g /= 64; gh = g @ W2.T * (1 - h * h)
        W2 -= .25 * (h.T @ g + 1e-4 * W2); b2 -= .25 * g.sum(0); W1 -= .25 * (x.T @ gh + 1e-4 * W1); b1 -= .25 * gh.sum(0)
    y = r.integers(0, 9, 20000); acc = (fw(X0[y] + r.normal(0, .35, (20000, 35)))[1].argmax(1) == y).mean(); print("  accuracy on fresh noisy letters:", acc)
    word = "DEBANJANROY"; ids = [K.index(c) for c in word]; x = np.clip(X0[ids] + r.normal(0, .2, (11, 35)), 0, 1); h, p = fw(x); assert (p.argmax(1) == ids).all()
    W, H = 1200, 520; n = 11; D = n * 1.1; ed = .18
    def seq(v, lag):
        """step through one value per letter with a short ease, delayed so the signal visibly moves left to right"""
        vs, ks = [v[-1]], [0]
        for i in range(n): a = (i + lag) / n; vs += [v[i - 1], v[i]]; ks += [a, a + ed / n]
        return vs + [v[-1]], ks + [1]
    o = []; gx, gy, s = 60, 160, 32; pos = [(gx + (i % 5) * s + s / 2, gy + (i // 5) * s + s / 2) for i in range(35)]
    hp = [(520 + (34 if i % 2 else -34), 142 + i * 25.5) for i in range(nh)]; op = [(850, 142 + i * 35) for i in range(9)]
    e1 = [];
    for j in range(nh):
        for i in np.argsort(-abs(W1[:, j]))[:11]:
            v = np.abs(x[:, i] * W1[i, j]); e1.append((i, j, v))
    mx = max(v.max() for *_, v in e1)
    for i, j, v in e1:
        a, k = seq([f"{.05+.75*q/mx:.2f}" for q in v], .12); (x0, y0), (x1, y1) = pos[i], hp[j]; o.append(f'<path d="M{x0:.0f} {y0:.0f}C{x0+150:.0f} {y0:.0f} {x1-150:.0f} {y1:.0f} {x1:.0f} {y1:.0f}" stroke="{AMBER if W1[i,j]>0 else VIOLET}">{anim("stroke-opacity",a,D,k)}</path>')
    c = np.abs(h[:, :, None] * W2[None]); 
    for j in range(nh):
        for q in range(9):
            if abs(W2[j, q]) < np.quantile(abs(W2), .35): continue
            a, k = seq([f"{.04+.8*u/c.max():.2f}" for u in c[:, j, q] * (.35 + .65 * p[:, q])], .3); (x0, y0), (x1, y1) = hp[j], op[q]; o.append(f'<path d="M{x0:.0f} {y0:.0f}C{x0+110:.0f} {y0:.0f} {x1-110:.0f} {y1:.0f} {x1:.0f} {y1:.0f}" stroke="{AMBER if W2[j,q]>0 else VIOLET}">{anim("stroke-opacity",a,D,k)}</path>')
    o = [f'<g fill="none" stroke-width="1.8">{"".join(o)}</g><rect x="{gx-8}" y="{gy-8}" width="{5*s+16}" height="{7*s+16}" fill="{INK}" stroke="{LINE}" stroke-width="2"/>']
    for i, (a, b) in enumerate(pos): v, k = seq([f"{.07+.93*q:.2f}" for q in x[:, i]], 0); o.append(f'<rect x="{a-s/2+2}" y="{b-s/2+2}" width="{s-4}" height="{s-4}" rx="3" fill="{AMBER}" opacity="{.07+.93*x[0,i]:.2f}">{anim("opacity",v,D,k)}</rect>')
    for j, (a, b) in enumerate(hp):
        v, k = seq([f"{abs(q):.2f}" for q in h[:, j]], .22); cv, _ = seq([AMBER if q > 0 else VIOLET for q in h[:, j]], .22)
        o.append(f'<circle cx="{a}" cy="{b:.0f}" r="12" fill="{INK2}" stroke="#565b84" stroke-width="2"/><circle cx="{a}" cy="{b:.0f}" r="11" fill="{AMBER}" opacity="{abs(h[0,j]):.2f}">{anim("opacity",v,D,k)}{anim("fill",cv,D,k)}</circle>')
    for q, (a, b) in enumerate(op):
        v, k = seq([f"{u:.2f}" for u in p[:, q]], .42); wv, _ = seq([f"{4+190*u:.0f}" for u in p[:, q]], .42)
        o.append(f'<rect x="{a-15}" y="{b-15}" width="30" height="30" rx="4" fill="{INK2}" stroke="#565b84" stroke-width="2"/><rect x="{a-15}" y="{b-15}" width="30" height="30" rx="4" fill="#a8631a" opacity="{p[0,q]:.2f}">{anim("opacity",v,D,k)}</rect>{t(a, b+8, K[q], 22, TXT, "d", "middle")}<rect x="{a+28}" y="{b-5}" width="{4+190*p[0,q]:.0f}" height="10" fill="{ICE}">{anim("width",wv,D,k)}</rect>')
    for i, ch in enumerate(word):
        a = (i + .55) / n; X = 60 + (i + (i > 7) * .7) * 31
        o.append(f'<g>{anim("opacity",[.16,.16,1,1,.16],D,[0,a,a+.01,.992,1])}{t(X, 490, ch, 40, AMBER, "d")}</g>')
    o.append(t(520, 490, "35 inputs, 12 neurons, 9 letters", 20, DIM, "e") + t(1156, 490, f"{acc*100:.1f}% right on noisy input", 20, DIM, "e", "end"))
    write("neural.svg", svg(W, H, "".join(o), "A small trained neural network reads D E B A N J A N R O Y one letter at a time", "Neural network", "A real trained network reading my name.", -1))

def milky():
    W, H = 1200, 540; cx, cy, S = 800, 300, 900; sq = .52; T = 150; ro = -14; u = S * .0268 * 8.7; rx, ry = u, u * sq
    r = random.Random(9); st = "".join(f'<circle cx="{r.uniform(0,W):.0f}" cy="{r.uniform(0,H):.0f}" r="{r.choice([.8,1,1.5])}" opacity="{r.uniform(.2,.9):.2f}"/>' for _ in range(170))
    orb = f"M{-rx:.1f} 0A{rx:.1f} {ry:.1f} 0 1 0 {rx:.1f} 0A{rx:.1f} {ry:.1f} 0 1 0 {-rx:.1f} 0"
    body = (f'<g fill="#dfe4ff">{st}</g><g transform="translate({cx} {cy}) rotate({ro})"><g transform="scale(1 {sq})" style="mix-blend-mode:screen"><image x="{-S/2}" y="{-S/2}" width="{S}" height="{S}" href="{jpg("galaxy.jpg")}"><animateTransform attributeName="transform" type="rotate" values="360;0" dur="{T}s" repeatCount="indefinite"/></image></g>'
      f'<path d="{orb}" fill="none" stroke="{AMBER}" stroke-opacity=".55" stroke-width="1.8" stroke-dasharray="3 7"/><g><animateMotion path="{orb}" dur="{T}s" repeatCount="indefinite"/><g transform="rotate({-ro})"><circle r="6" fill="#fff3d0"/><circle r="6" fill="none" stroke="{AMBER}" stroke-width="2.5">{anim("r",[6,26],2.4)}{anim("opacity",[1,0],2.4)}</circle><path d="M6-6L26-30H44" fill="none" stroke="{AMBER}" stroke-width="2"/>{t(50,-23,"the Sun",22,AMBER,"d",extra=f"stroke=\'{INK}\' stroke-width=\'5\' paint-order=\'stroke\'")}</g></g></g><rect width="470" height="{H}" fill="url(#l)"/>')
    for i, (a, b) in enumerate((("100,000 light-years", "from edge to edge"), ("26,000 light-years", "from here to the black hole in the middle"), ("230 million years", "for the Sun to go round once"))):
        body += t(44, 210 + i * 86, a, 30, TXT, "d") + t(44, 238 + i * 86, b, 20, DIM)
    body += t(44, 492, "Thanks for travelling this far.", 24, AMBER, "d")
    write("milky-way.svg", svg(W, H, body, "The Milky Way turning, with the Sun marked on its orbit", "You are here", "The Milky Way, on fast-forward.", 21, f'<linearGradient id="l"><stop offset=".45" stop-color="{INK}" stop-opacity=".8"/><stop offset="1" stop-color="{INK}" stop-opacity="0"/></linearGradient>'))
ALL = [banner, logo, pinout, tunnel, qubits, fab, neural, milky]
for f in ALL:
    if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f()
