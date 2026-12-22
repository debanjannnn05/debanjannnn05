"""Assembles the panels from the rendered layers in assets/raster (standard library only). python tools/build_art.py [banner pinout tunnel ...]"""
import sys, math, random, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *
# ---- his details, shown in the quantum computing panel ----
ROLES = ["hardware", "founder", "physics"]
TOOLS = ["Arduino", "Verilog", "Python"]                 # one per gate
BUILDS = ["EUTOPIA", "Eutopia Ventures"]                 # one per outcome
EMAIL, INSTA = "thegreatcasts@gmail.com", "@proudly_nthdimensional"
meta = lambda n: json.loads(raster(f"{n}.json")); SCR = 'style="mix-blend-mode:screen"'
path = lambda pts: "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)

ARIES = [(492, 462, 2), (492, 360, 1), (492, 262, 2), (518, 168, 1), (466, 168, 1), (566, 88, 1), (418, 88, 1), (632, 46, 3), (352, 46, 2), (696, 66, 1), (288, 66, 1), (724, 128, 1), (260, 128, 1), (700, 186, 1), (284, 186, 1), (650, 196, 2), (334, 196, 2)]
LINKS = [(0, 1), (1, 2), (2, 3), (2, 4), (3, 5), (4, 6), (5, 7), (6, 8), (7, 9), (8, 10), (9, 11), (10, 12), (11, 13), (12, 14), (13, 15), (14, 16)]
def banner():
    """A real board floating in front of the Milky Way. Light leaves the die, builds his profile picture, and lights the board as it flickers."""
    W, H, D, B0 = 1200, 500, 14, -7.0; r = random.Random(5); m = meta("banner"); cx, cy = 905, 392; o = []; k = 300 / 786; hw, hh = 765 * k, 300; hx, hy = cx - hw * .425, 22
    o.append(img("banner-sky.webp", -35, -15, 1270, 530, "", loop("x", [-52, -18, -52], 60, spline=True)))
    for i in range(34): x, y, q = r.uniform(20, 1180), r.uniform(12, 300), r.choice([14, 18, 26]); o.append(f'<use href="#sb" transform="translate({x:.0f} {y:.0f}) scale({q/128:.3f})" opacity=".2">{loop("opacity", [.15, .95, .3, .8, .15], round(r.uniform(3, 8), 1), begin=-r.uniform(0, 8))}</use>')
    for i, (a, b) in enumerate(LINKS):                                          # the sign: hairlines between real-looking stars
        p, q = ARIES[a], ARIES[b]; L = math.dist(p[:2], q[:2]); ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L; d = f"M{p[0]+ux*9:.1f} {p[1]+uy*9:.1f}L{q[0]-ux*9:.1f} {q[1]-uy*9:.1f}"; t0 = .04 + i // 2 * .045
        o.append(f'<g fill="none" stroke-linecap="round" opacity=".8">{loop("opacity", [.18, .18, 1, .62, .62, .18], 11, [0, t0, t0 + .06, t0 + .25, .9, 1], -5)}<path d="{d}" stroke="#8fa6ff" stroke-opacity=".16" stroke-width="5"/><path d="{d}" stroke="#dfe6ff" stroke-opacity=".62" stroke-width="1"/></g>')
    for i, (x, y, z) in enumerate(ARIES): q = {1: .52, 2: .80, 3: 1.05}[z]; o.append(f'<use href="#{"sg" if z == 3 or i in (0, 13) else "sb"}" transform="translate({x} {y}) scale({q})">{loop("opacity", [1, .72, 1, .85, 1], round(r.uniform(3, 6), 1))}</use>')
    c = [(1010, -60), (690, 118)]; o.append(f'<g opacity="0">{loop("opacity", [0, .95, .95, 0, 0], 26, [0, .06, .55, .72, 1], -4)}{loop("", [f"{c[0][0]} {c[0][1]}", f"{c[1][0]} {c[1][1]}", f"{c[1][0]} {c[1][1]}"], 26, [0, .72, 1], -4, typ="translate")}<g transform="rotate(-20) scale(.62)">{img("comet.webp", -40, -200, 660, 260)}</g></g>')
    for x0, y0, x1, y1, dur, b, w in ((470, -20, 800, 170, 10, -8.5, .075), (110, -15, 410, 135, 14, -7, .06), (760, -20, 560, 150, 17, -3, .055)):
        a = math.degrees(math.atan2(y1 - y0, x1 - x0)); o.append(f'<g opacity="0">{loop("", [f"{x0} {y0}", f"{x1} {y1}", f"{x1} {y1}"], dur, [0, w, 1], b, typ="translate")}{loop("opacity", [0, 1, .9, 0, 0], dur, [0, w * .25, w * .6, w, 1], b)}<g transform="rotate({a:.1f})"><path d="M0 -1.1L-150 0L0 1.1Z" fill="url(#mt)"/><use href="#sb" transform="scale(.26)"/></g></g>')
    hb = m["holo"]; fl = ([.10, .10, .34, .2, 1, 1, .62, 1, 1, .5, .92, .10, .10], [0, .25, .29, .30, .38, .55, .56, .57, .79, .81, .83, .90, 1])
    o.append(img("banner-board.webp", 0, 0, W, H)); o.append(f'<g {SCR}>{loop("opacity", fl[0], D, fl[1], B0)}{img("banner-holo.webp", *hb)}</g>')
    o.append(f'<g>{loop("opacity", [.35, 1, .35], 3.6, spline=True)}{img("banner-dr.webp", *m["dr"])}</g>')
    rt = m["routes"]; rn = []
    for i in range(60):
        s = i // 15; u = i % 15
        if (i * 7) % 4 and u not in (3, 11): continue
        p = rt[i]; p = p if s in (0, 3) else p; rn.append(pulse(path(p[::-1] if r.random() < .3 else p), r.choice([AMBER, AMBER, "#ff9a3a", ICE]), round(r.uniform(3.2, 5.6), 1), -r.uniform(0, 6), .8, 11, window=.62))
    o.append(f'<g clip-path="url(#cb)">{"".join(rn)}</g>')
    o.append(img("banner-title.webp", 20, 90, 625, 300)); o.append(f'<g mask="url(#tm)" {SCR}><rect x="-300" y="80" width="150" height="320" fill="url(#gl)" transform="skewX(-22)">{loop("x", [-160, 900, 900], 8, [0, .30, 1], -1)}</rect></g>')
    vis = loop("opacity", [0, 0, .5, .25, .96, .96, .6, .96, .96, .5, .9, 0, 0], D, fl[1], B0); L3 = lambda e="": "".join(f'<g {SCR}>{loop("", [f"{-a} 0", f"{a} 0", f"{-a} 0"], 8.4, spline=True, typ="translate") if e == "" else ""}<use href="#h{n}"/></g>' for n, a in (("b", 1.4), ("h", 3.4), ("f", 6.6)))
    ex, ey = hx + 612 * k, hy + 747 * k; pf = meta("holo-points"); dots = []
    for x, y in pf[::3]:
        X, Y = hx + x * k, hy + y * k; sx, sy = cx + r.uniform(-34, 34), cy - 14 + r.uniform(-14, 14); t0 = .01 + .13 * r.random() + .05 * (1 - y / 786); t1 = t0 + r.uniform(.10, .16); t2 = .80 + .10 * y / 786 + r.uniform(0, .03); q = r.choice([.8, 1.0, 1.3]); c = r.choice([ICE, "#dff1ff", "#8fc0ff", "#cfe6ff"])
        mv = f'<animateTransform attributeName="transform" type="translate" values="{sx:.0f} {sy:.0f};{sx:.0f} {sy:.0f};{X:.0f} {Y:.0f};{X:.0f} {Y:.0f};{X+r.uniform(-80,140):.0f} {Y-r.uniform(80,240):.0f}" keyTimes="0;{t0:.3f};{t1:.3f};{t2:.3f};1" calcMode="spline" keySplines=".3 0 .3 1;.3 0 .3 1;.3 0 .3 1;.3 0 .3 1" dur="{D}s" begin="{B0}s" repeatCount="indefinite"/>'
        dots.append(f'<circle r="{q}" fill="{c}" opacity="0">{mv}{loop("opacity", [0, 0, 1, .95, .3, .3, .9, 0], D, [0, t0, t0 + .01, t1, t1 + .08, t2 - .02, t2, 1], B0)}</circle>')
    smoke = "".join(f'<circle r="3" fill="url(#sm)" opacity="0"><animateMotion path="M{ex:.0f} {ey:.0f}q{r.uniform(8,22):.0f} -42 {r.uniform(-6,12):.0f} -88t{r.uniform(8,34):.0f} -112" dur="6s" begin="{-i*.43:.2f}s" repeatCount="indefinite"/>{loop("r", [2, 22], 6, begin=-i*.43)}{loop("opacity", [0, .42, .2, 0], 6, begin=-i*.43)}</circle>' for i in range(14))
    o.append(f'<g>{vis}<ellipse cx="{cx-8}" cy="{hy+hh*.5}" rx="190" ry="185" fill="url(#dk)"/></g><g {SCR}>{vis}<g {SCR}>{loop("opacity", [.8, 1, .72, .95, .8], 2.9)}{img("beam.webp", 745, 196, 320, 190)}</g><g mask="url(#sl)" {SCR}>{L3()}<g opacity="0" {SCR}>{loop("opacity", [0, 0, .7, 0, .5, 0, 0], 4.7, [0, .60, .61, .63, .64, .66, 1])}<g transform="translate(8 0)" filter="url(#vi)">{L3("s")}</g></g></g>'
      f'<rect x="{hx:.0f}" width="{hw:.0f}" height="30" fill="url(#sb2)" {SCR}>{loop("y", [hy - 30, hy + hh], 3.6)}</rect></g><g>{vis}<g>{loop("", ["-6 0", "6 0", "-6 0"], 8.4, spline=True, typ="translate")}{smoke}<circle cx="{ex:.1f}" cy="{ey:.1f}" r="14" fill="url(#em)">{loop("r", [10, 17, 11, 15, 10], 2.3)}</circle><circle cx="{ex:.1f}" cy="{ey:.1f}" r="2.6" fill="#ffe9c4"/></g></g>' + "".join(dots))
    o.append(t(56, 362, "Hardware, from the silicon lattice", 27) + t(56, 394, "to the edge of the galaxy.", 27))
    ch = m["chip"]; hs = 'x="%.1f" y="%d" width="%.1f" height="%d"' % (hx, hy, hw, hh)
    defs = (f'<linearGradient id="mt"><stop stop-color="#ff7a5c" stop-opacity="0"/><stop offset=".55" stop-color="#8fffd0" stop-opacity=".35"/><stop offset="1" stop-color="#fff"/></linearGradient><linearGradient id="gl"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".75"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
      f'<radialGradient id="dk"><stop stop-color="#04060f" stop-opacity=".72"/><stop offset=".6" stop-color="#04060f" stop-opacity=".45"/><stop offset="1" stop-color="#04060f" stop-opacity="0"/></radialGradient><radialGradient id="em"><stop stop-color="#ffd9a0"/><stop offset=".25" stop-color="#ff7a1c" stop-opacity=".75"/><stop offset="1" stop-color="#ff4a00" stop-opacity="0"/></radialGradient>'
      f'<radialGradient id="sb2"><stop stop-color="{ICE}" stop-opacity=".30"/><stop offset="1" stop-color="{ICE}" stop-opacity="0"/></radialGradient><radialGradient id="sm"><stop stop-color="#cfe4ff" stop-opacity=".5"/><stop offset="1" stop-color="#cfe4ff" stop-opacity="0"/></radialGradient><filter id="vi"><feColorMatrix values=".9 0 0 0 0  0 .2 0 0 0  0 0 .9 0 0  0 0 0 1 0"/></filter>'
      f'<image id="hb" {hs} href="{jpg("holo-body.webp")}"/><image id="hh" {hs} href="{jpg("holo-head.webp")}"/><image id="hf" {hs} href="{jpg("holo-front.webp")}"/><g id="sb"><image x="-64" y="-64" width="128" height="128" href="{jpg("star-blue.webp")}"/></g><g id="sg"><image x="-64" y="-64" width="128" height="128" href="{jpg("star-gold.webp")}"/></g>'
      f'<mask id="tm" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}" style="mask-type:alpha"><image x="20" y="90" width="625" height="300" preserveAspectRatio="none" href="{jpg("banner-title.webp")}"/></mask><pattern id="ln" width="6" height="3" patternUnits="userSpaceOnUse"><rect width="6" height="3" fill="#a4a4a4"/><rect width="6" height="1.9" fill="#fff"/></pattern><mask id="sl" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="url(#ln)"/></mask>'
      f'<clipPath id="cb"><path clip-rule="evenodd" d="M0 0H{W}V{H}H0Z{path(ch)}Z"/></clipPath>')
    write("banner.svg", svg(W, H, "".join(o), "Debanjan Roy, in machined metal letters, with the Aries sign in the stars behind. A real circuit board floats in front of the Milky Way; its DR chip projects a hologram of his cat profile picture.", defs=defs))

def pinout():
    """Macro photo of the DR chip. A pulse leaves each labelled pin and lights the LED beside its label."""
    W, H = 1200, 500; m = meta("pinout"); o = [img("pinout.webp", 0, 0, W, H), f'<g {SCR}>{loop("opacity", [0, .9, .25, .75, 0], 13, spline=True)}{img("pinout-sweep.webp", 0, 0, W, H)}</g>', f'<g>{loop("opacity", [.25, .9, .25], 3.4, spline=True)}{img("pinout-dr.webp", *m["dr"])}</g>']
    LAB = [[("Semiconductors", "lattices, doping, junctions"), ("Chip making", "wafer, mask, etch, package"), ("Transistors and logic", "switches that add up to thought"), ("Neural networks", "and the silicon that runs them")], [("Quantum computing", "qubits, gates, entanglement"), ("Quantum tunnelling", "walls that are only probably there"), ("Black holes", "gravity with no off switch"), ("Astrophysics", "stars, galaxies, spacetime")]]
    C = dict(copper="#ff6a35", amber=AMBER, ice="#7fc4ff", violet=VIOLET); D = 6.4
    for i, q in enumerate(m["routes"]):
        sd, k = q["side"], q["row"]; a, b = LAB[0 if sd < 0 else 1][k]; x0, y0 = q["pts"][-1]; ph = -(k * 1.6 + (sd > 0) * .8); an = "end" if sd < 0 else "start"; tx = x0 + (30 if sd > 0 else -32)
        o.append(pulse(path(q["pts"][:-1] + [(x0 - sd * 13, y0)]), C[q["col"]], D, ph, 1.0, 16, window=.22)); o.append(f'<g opacity=".9">{loop("opacity", [.10, .10, 1, .9, .10, .10], D, [0, .17, .205, .50, .80, 1], ph)}{img(f"pinout-led{i}.webp", *m[f"L{i}"])}</g>')
        o.append(t(tx, y0 + 2, a, 27, TXT, "d", an) + t(tx, y0 + 28, b, 19, SUB, "e", an))
    write("pinout.svg", svg(W, H, "".join(o), "Pinout of the DR chip: semiconductors, chip making, transistors and logic, neural networks, quantum computing, quantum tunnelling, black holes, astrophysics", "Pinout", "What I&#39;m wired to."))

def milky():
    """Our galaxy from outside, turning. The disc is one high-resolution image rotated in a tilted plane; the bulge glow sits still on top."""
    W, H = 1200, 540; cx, cy, S = 800, 300, 960; sq = .52; T = 170; ro = -14; u = S / 2 / 17.2 * 8.2; rx, ry = u, u * sq; sz = S
    orb = f"M{-rx:.1f} 0A{rx:.1f} {ry:.1f} 0 1 0 {rx:.1f} 0A{rx:.1f} {ry:.1f} 0 1 0 {-rx:.1f} 0"; r = random.Random(9)
    tw = "".join(f'<use href="#sb" transform="translate({r.uniform(0,W):.0f} {r.uniform(0,H):.0f}) scale({r.choice([.09,.12,.17])})">{loop("opacity", [.1, .9, .1], round(r.uniform(3, 8), 1), begin=-r.uniform(0, 8))}</use>' for _ in range(26))
    o = [img("deepfield.webp", 0, 0, W, H), tw, f'<g transform="translate({cx} {cy}) rotate({ro})"><g transform="scale(1 {sq})"><image x="{-sz/2}" y="{-sz/2}" width="{sz}" height="{sz}" href="{jpg("galaxy.webp")}"><animateTransform attributeName="transform" type="rotate" values="360;0" dur="{T}s" repeatCount="indefinite"/></image></g>'
      f'<ellipse rx="250" ry="140" fill="url(#ha)" {SCR}/><ellipse rx="86" ry="58" fill="url(#bu)" {SCR}/><path d="{orb}" fill="none" stroke="{AMBER}" stroke-opacity=".42" stroke-width="1.2" stroke-dasharray="1.5 6" stroke-linecap="round"/>'
      f'<g><animateMotion path="{orb}" dur="{T}s" repeatCount="indefinite"/><g transform="rotate({-ro})"><use href="#sg" transform="scale(.85)"/><circle r="6" fill="none" stroke="{AMBER}" stroke-width="1.6">{anim("r", [7, 28], 2.8)}{anim("opacity", [.9, 0], 2.8)}</circle><path d="M7-7L26-28H44" fill="none" stroke="{AMBER}" stroke-width="1.6"/>{t(50, -21, "the Sun", 22, AMBER, "d", extra="stroke=\'#05060c\' stroke-opacity=\'.5\' stroke-width=\'3.5\' stroke-linejoin=\'round\' paint-order=\'stroke\'")}</g></g></g><rect width="560" height="{H}" fill="url(#l)"/>']
    for i, (a, b) in enumerate((("100,000 light-years", "from edge to edge"), ("26,000 light-years", "from here to the black hole in the middle"), ("230 million years", "for the Sun to go round once"))): o.append(t(44, 210 + i * 86, a, 30, TXT, "d") + t(44, 238 + i * 86, b, 20, SUB))
    o.append(t(44, 492, "Thanks for travelling this far.", 24, AMBER, "d"))
    defs = (f'<linearGradient id="l"><stop offset=".40" stop-color="#05060c" stop-opacity=".80"/><stop offset="1" stop-color="#05060c" stop-opacity="0"/></linearGradient><radialGradient id="bu"><stop stop-color="#fff3d6" stop-opacity=".85"/><stop offset=".35" stop-color="#ffdca0" stop-opacity=".42"/><stop offset="1" stop-color="#ffb45a" stop-opacity="0"/></radialGradient><radialGradient id="ha"><stop stop-color="#ffcf90" stop-opacity=".20"/><stop offset="1" stop-color="#8f7bff" stop-opacity="0"/></radialGradient>'
      f'<g id="sb"><image x="-64" y="-64" width="128" height="128" href="{jpg("star-blue.webp")}"/></g><g id="sg"><image x="-64" y="-64" width="128" height="128" href="{jpg("star-gold.webp")}"/></g>')
    write("milky-way.svg", svg(W, H, "".join(o), "The Milky Way turning, with the Sun marked on its orbit", "You are here", "The Milky Way, on fast-forward.", 21, defs))

def fab():
    """Furnace, scanner and package on one floor. Twelve seconds from melt to a powered chip."""
    W, H, D = 1200, 520, 12; m = meta("silicon"); o = [img("sil-base.webp", 0, 0, W, H), f'<g {SCR}>{loop("opacity", [.15, .8, .35, .95, .25, .15], 4.3)}{img("sil-melt.webp", *m["melt_box"])}</g>']
    mx, my, rx, ry = m["melt"]; bx = m["boule_box"]; y0 = m["boule0"][1]; a0, a1 = my - 4 - y0, my - 128 - y0; mv = f'<animateTransform attributeName="transform" type="translate" values="0 {a0:.1f};0 {a1:.1f};0 {a1-26:.1f}" keyTimes="0;.95;1" dur="{D}s" repeatCount="indefinite"/>'; clip = f"M0 0H330V{my:.1f}H{mx+rx:.1f}A{rx:.1f} {ry:.1f} 0 0 1 {mx-rx:.1f} {my:.1f}H0Z"
    ref = f'<g opacity=".30" clip-path="url(#cm)"><g clip-path="url(#cl)"><g transform="translate(0 {2*(my+.8*ry):.1f}) scale(1 -1)"><g>{mv}<use href="#bo"/></g></g></g></g>'
    o.append(f'<g>{loop("opacity", [0, 1, 1, 0], D, [0, .05, .955, 1])}{ref}<ellipse cx="{mx:.1f}" cy="{my+2:.1f}" rx="{rx+7:.1f}" ry="{ry+4.5:.1f}" fill="none" stroke="#fff0cf" stroke-opacity=".55" stroke-width="2.4"/><g clip-path="url(#cf)" mask="url(#fa)"><g>{mv}<use href="#bo"/></g><g mask="url(#bm)"><rect x="{mx-60:.0f}" y="{my-150:.0f}" width="120" height="190" fill="url(#ht)">{loop("opacity", [.85, 1, .8, .95, .85], 3.1)}</rect></g></g><path d="M{mx-rx:.1f} {my:.1f}A{rx:.1f} {ry:.1f} 0 0 0 {mx+rx:.1f} {my:.1f}" fill="none" stroke="#ffe9bd" stroke-opacity=".9" stroke-width="1.8"/></g>')
    # wafer: every die appears only once the lens has printed it
    w = m["wafer"]; R_, p = m["R"], m["p"]; at = lambda x, y, z=0: (w[4] + x * w[0] + y * w[2], w[5] + x * w[1] + y * w[3] - z * m["ce"] * m["k"]); cells = [(i, j) for j in range(5, -7, -1) for i in (range(-6, 6) if j % 2 else range(5, -7, -1)) if math.hypot((i + .5) * p, (j + .5) * p) < R_ * .981]
    n = len(cells); t0, t1 = .05, .56; tm = lambda q: t0 + (t1 - t0) * q / n; pick = cells.index((3, -1)); mk, fl = [], []
    for q, (i, j) in enumerate(cells):
        a = tm(q + .5); rc = f'<rect x="{i*p:.2f}" y="{j*p:.2f}" width="{p:.2f}" height="{p:.2f}"'; end = [.93, .97] if q != pick else [.598, .6]
        mk.append(rc + ' fill="#fff" opacity="0">' + anim("opacity", [0, 0, 1, 1, 0, 0], D, [0, a, a + .02, *end, 1]) + "</rect>"); fl.append(rc + ' fill="#cdbcff" opacity="0">' + anim("opacity", [0, 0, .6, 0, 0], D, [0, a - .006, a, a + .03, 1]) + "</rect>")
    wm = "matrix(" + " ".join(f"{v:.4f}" for v in w) + ")"; pb = m["print_box"]
    o.append(f'<g mask="url(#dm)">{img("sil-printA.webp", *pb)}<g opacity="0">{loop("opacity", [0, 1, 0, 0, 0], 9, spline=True)}{img("sil-printB.webp", *pb)}</g><g opacity="0">{loop("opacity", [0, 0, 0, 1, 0], 9, spline=True)}{img("sil-printC.webp", *pb)}</g></g><g transform="{wm}" {SCR}>{"".join(fl)}</g>')
    hv = 9; pos = [at((i + .5) * p, (j + .5) * p) for i, j in cells]; f0, l0 = pos[0], pos[-1]; vals = [(f0[0], f0[1] - 90)] + pos + [l0, (l0[0], l0[1] - 120), (f0[0], f0[1] - 120), (f0[0], f0[1] - 90)]; kt = [0] + [tm(q + .5) for q in range(n)] + [t1 + .005, t1 + .06, .95, 1]
    go = f'<animateTransform attributeName="transform" type="translate" values="{";".join(f"{a:.1f} {b:.1f}" for a, b in vals)}" keyTimes="{";".join(f"{q:.4f}" for q in kt)}" dur="{D}s" repeatCount="indefinite"/>'; u, v = (w[0] * p / 2, w[1] * p / 2), (w[2] * p / 2, w[3] * p / 2); Q = [(s * u[0] + t_ * v[0], s * u[1] + t_ * v[1]) for s, t_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; xs = sorted(Q); up = hv * m["ce"] * m["k"]; poly = f"M{xs[0][0]:.1f} {xs[0][1]:.1f}L{max(Q, key=lambda c: c[1])[0]:.1f} {max(Q, key=lambda c: c[1])[1]:.1f}L{xs[-1][0]:.1f} {xs[-1][1]:.1f}L24 {-up:.1f}A24 13 0 0 0 -24 {-up:.1f}Z"
    hb = m["head_box"]; hp = m["head"]; o.append(f'<g opacity="0">{go}{loop("opacity", [0, 1, 1, 0, 0], D, [0, .04, t1 + .02, t1 + .06, 1])}<ellipse cx="10" cy="6" rx="86" ry="44" fill="url(#sh)"/><g>{loop("opacity", [0, 0, 1, 1, 0, 0], D, [0, t0, t0 + .004, t1, t1 + .004, 1])}<ellipse rx="96" ry="52" fill="url(#vg)" {SCR}/><path d="{poly}" fill="url(#eu)" {SCR}>{loop("opacity", [1, .6, 1], round((t1 - t0) * D / n, 3))}</path></g></g><g mask="url(#fh)"><g opacity="0">{go}{loop("opacity", [0, 1, 1, 0, 0], D, [0, .04, t1 + .02, t1 + .06, 1])}{img("sil-head.webp", round(hb[0] - hp[0], 1), round(hb[1] - hp[1] - up, 1), hb[2], hb[3])}</g></g>')
    # one die leaves the wafer, lands in the package and powers up
    i, j = cells[pick]; sx, sy = at((i + .5) * p, (j + .5) * p); qx, qy = m["die"]; on = .76; db = m["die_box"]; s0, s1 = p / 11.5, m["ps"]; pw = loop("opacity", [0, 0, 1, 1, 0], D, [0, on, on + .025, .95, 1])
    o.append(f'<g opacity="0">{pw}{img("sil-chip.webp", *m["chip_box"])}</g>'); live = "".join(pulse(path(q), AMBER if k_ % 3 else ICE, 1.7, -(k_ * .37) % 1.7, .8, 16) for k_, q in enumerate(m["routes"][::3])); o.append(f'<g opacity="0">{loop("opacity", [0, 0, 1, 1, 0], D, [0, on + .03, on + .06, .95, 1])}{live}<g>{loop("opacity", [.35, 1, .5, 1, .35], 2.2)}{img("sil-dr.webp", *m["dr_box"])}</g></g>')
    o.append(f'<g opacity="0"><animateMotion path="M{sx:.0f} {sy:.0f}C{sx+50:.0f} {sy-190:.0f} {qx-50:.0f} {qy-215:.0f} {qx:.1f} {qy:.1f}" dur="{D}s" repeatCount="indefinite" calcMode="spline" keyPoints="0;0;1;1" keyTimes="0;.6;{on};1" keySplines="0 0 1 1;.45 0 .4 1;0 0 1 1"/>{loop("opacity", [0, 0, 1, 1, 0, 0], D, [0, .598, .6, on + .02, on + .03, 1])}<g>{loop("", [f"{s0:.3f}", f"{s0:.3f}", f"{s1:.3f}", f"{s1:.3f}"], D, [0, .6, on, 1], typ="scale")}{img("sil-die.webp", round(db[0] - 600, 2), round(db[1] - 260, 2), db[2], db[3])}</g></g>')
    o.append(f'<ellipse cx="{qx:.0f}" cy="{qy:.0f}" rx="60" ry="35" fill="url(#wv)" opacity="0" {SCR}>{anim("rx", [60, 60, 300, 300], D, [0, on + .02, on + .12, 1])}{anim("ry", [35, 35, 172, 172], D, [0, on + .02, on + .12, 1])}{anim("opacity", [0, 0, .7, 0, 0], D, [0, on + .02, on + .03, on + .12, 1])}</ellipse><rect y="430" width="{W}" height="90" fill="url(#ft)"/>')
    for x, s in ((mx, "Pull the crystal"), (w[4], "Print it with light"), (qx, "Package and power on")): o.append(t(round(x), 498, s, 22, TXT, "d", "middle"))
    defs = (f'<g id="bo">{img("sil-boule.webp", *bx)}</g><clipPath id="cf"><path d="{clip}"/></clipPath><clipPath id="cl"><path d="M0 {my:.1f}H{mx-rx:.1f}A{rx:.1f} {ry:.1f} 0 0 0 {mx+rx:.1f} {my:.1f}H330V{H}H0Z"/></clipPath><clipPath id="cm"><ellipse cx="{mx:.1f}" cy="{my:.1f}" rx="{m["meltr"][0]-4:.1f}" ry="{m["meltr"][1]-3:.1f}"/></clipPath><linearGradient id="fg" x2="0" y2="1"><stop offset=".20" stop-color="#000"/><stop offset=".30" stop-color="#fff"/></linearGradient><mask id="fa" maskUnits="userSpaceOnUse" x="0" y="0" width="330" height="{H}"><rect width="330" height="{H}" fill="url(#fg)"/></mask>'
      f'<mask id="bm" maskUnits="userSpaceOnUse" x="0" y="0" width="330" height="{H}" style="mask-type:alpha"><g>{mv}<use href="#bo"/></g></mask><linearGradient id="ht" x2="0" y2="1"><stop stop-color="#ff5a12" stop-opacity="0"/><stop offset=".45" stop-color="#ff5a12" stop-opacity=".18"/><stop offset=".72" stop-color="#ff7a24" stop-opacity=".62"/><stop offset=".9" stop-color="#ffc067" stop-opacity=".95"/></linearGradient>'
      f'<mask id="dm" maskUnits="userSpaceOnUse" x="{pb[0]}" y="{pb[1]}" width="{pb[2]}" height="{pb[3]}"><g transform="{wm}">{"".join(mk)}</g></mask><radialGradient id="wv"><stop offset=".45" stop-color="#ffb45a" stop-opacity="0"/><stop offset=".86" stop-color="#ffc67a" stop-opacity=".55"/><stop offset="1" stop-color="#ffb45a" stop-opacity="0"/></radialGradient><linearGradient id="fk" x2="0" y2="1"><stop offset=".21" stop-color="#000"/><stop offset=".36" stop-color="#fff"/></linearGradient><mask id="fh" maskUnits="userSpaceOnUse" x="250" y="0" width="560" height="{H}"><rect x="250" width="560" height="{H}" fill="url(#fk)"/></mask><radialGradient id="sh"><stop stop-color="#02030a" stop-opacity=".62"/><stop offset="1" stop-color="#02030a" stop-opacity="0"/></radialGradient><radialGradient id="vg"><stop stop-color="#8f6bff" stop-opacity=".85"/><stop offset="1" stop-color="#6a3fff" stop-opacity="0"/></radialGradient><linearGradient id="eu" x2="0" y2="1"><stop stop-color="#efe8ff" stop-opacity=".95"/><stop offset="1" stop-color="#7a55ff" stop-opacity=".45"/></linearGradient><linearGradient id="ft" x2="0" y2="1"><stop stop-color="#05060c" stop-opacity="0"/><stop offset=".7" stop-color="#05060c" stop-opacity=".72"/></linearGradient>')
    write("silicon.svg", svg(W, H, "".join(o), "Silicon to chip: a crystal is pulled from the melt, a wafer is exposed die by die, one die flies into a package and lights up", "Sand to signal", "Silicon becoming a chip, every twelve seconds.", -2, defs))

def glow_t(x, y, s, size, fill, cls="m", anchor="start", w=7):
    """Text that glows like a vacuum-fluorescent display."""
    return f'<g><text x="{x}" y="{y}" class="{cls}" font-size="{size}" text-anchor="{anchor}" fill="none" stroke="{fill}" stroke-opacity=".10" stroke-width="{w}" stroke-linejoin="round">{s}</text><text x="{x}" y="{y}" class="{cls}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" stroke="{fill}" stroke-opacity=".28" stroke-width="{w*.38:.1f}" stroke-linejoin="round" paint-order="stroke">{s}</text></g>'
def smooth(pt):
    d = f"M{pt[0][0]:.1f} {pt[0][1]:.1f}"
    for a in range(len(pt) - 1): p0, p1, p2, p3 = pt[max(a - 1, 0)], pt[a], pt[a + 1], pt[min(a + 2, len(pt) - 1)]; d += "C" + " ".join(f"{v:.1f}" for v in (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2))
    return d
def qubits():
    """A GHZ circuit whose three qubits are his three roles, wired up as lab hardware. Gates carry his tools, outcomes his builds, and measuring reveals how to reach him."""
    W, H, D = 1200, 690, 11; m = meta("qubits"); rnd = random.Random(6); o = [img("qubits.webp", 0, 0, W, H)]; cap = lambda s, x, y, sz, c, a, anc="middle": f'<g opacity="0">{anim("opacity", [0, 0, 1, 1, 0], D, [0, a, a + .03, .97, 1])}{t(x, y, s, sz, c, "d", anc)}</g>'
    for i, ln in enumerate(m["lines"]): o.append(pulse(smooth(ln[::3] + [ln[-1]]), [AMBER, ICE, "#c9b6ff"][i % 3], round(rnd.uniform(2.2, 3.4), 1), -rnd.uniform(0, 3), .95, 14, window=.6))
    o.append(f'<g>{loop("opacity", [.35, 1, .35], 3, spline=True)}{img("qb-dr.webp", 192 + m["dr_"][0], 578 + m["dr_"][1], *m["dr_"][2:])}</g>')
    for i, s, q in ((0, "50 K", 0), (1, "4 K", 1), (4, "0.01 K", 4)): x, y = m["plates"][q]; o.append(f'<path d="M{x-5:.0f} {y+1:.0f}h-{12 if q < 4 else 22}" stroke="#8b8fae" stroke-width="1.2"/>' + t(x - 21 if q < 4 else x - 32, y + 6, s, 16, SUB, "m", "end"))
    ys = [204, 274, 344]; x0, x1 = 508, 886; gx = [566, 668, 770]; mx = 852; s0, s1 = .05, .45; T_ = lambda x: s0 + (x - 500) / 392 * (s1 - s0); M_ = T_(mx) + .015; cols = [COPPER, AMBER, ICE]
    for i, y in enumerate(ys):                                                  # each qubit line heats up as the signal passes, then stays live
        o.append(t(486, y + 8, ROLES[i], 25, cols[i], "d", "end")); cut = [[(gx[0], 29), (gx[1], 11)], [(gx[1], 25), (gx[2], 11)], [(gx[2], 25)]][i]; e = [x0] + [v for a, b in cut for v in (a - b, a + b)] + [mx - 30]
        for a, b in zip(e[::2], e[1::2]):
            for w, op, c in ((13, .13, AMBER), (6, .34, AMBER), (2, .95, "#fff0cf")): o.append(f'<path d="M{a} {y}H{b}" pathLength="1" fill="none" stroke="{c}" stroke-opacity="{op}" stroke-width="{w}" stroke-linecap="round" stroke-dasharray="1 2" {SCR} opacity="0">' + anim("stroke-dashoffset", [1, 1, 0, 0], D, [0, T_(a), T_(b), 1]) + anim("opacity", [0, 0, 1, 1, 0], D, [0, T_(a), T_(a) + .004, .97, 1]) + "</path>")
    on = lambda x: loop("opacity", [0, 0, 1, .7, .82, .7, 0], D, [0, T_(x) - .008, T_(x) + .008, T_(x) + .06, .7, .97, 1])
    for g, x in (("gH", gx[0]), ("gC0", gx[1]), ("gC1", gx[2])): b = m[g]; o.append(f'<g opacity="0">{on(x)}{img(f"qb-{g}.webp", b[0] + b[2], b[1] + b[3], b[4], b[5])}</g>')
    for x, nm, y in zip(gx, TOOLS, (170, 184, 254)): o.append(t(x, 154, nm, 21, TXT, "d", "middle") + (f'<path d="M{x} 163V{y+3}" stroke="#a9acc6" stroke-opacity=".7" stroke-width="1.3" stroke-dasharray="1.5 4" stroke-linecap="round"/>' if y > 170 else ""))
    o.append(f'<g opacity="0">{loop("opacity", [.34, .34, 1, .86, .86, .34], D, [0, M_ - .01, M_ + .02, M_ + .08, .97, 1])}{img("qb-mt.webp", *m["mt"])}</g>')
    for y in ys:
        n = f'<animateTransform attributeName="transform" type="rotate" values="-41 {mx} {y+10};-41 {mx} {y+10};45 {mx} {y+10};30 {mx} {y+10};36 {mx} {y+10};34 {mx} {y+10};-41 {mx} {y+10}" keyTimes="0;{M_:.3f};{M_+.02:.3f};{M_+.035:.3f};{M_+.05:.3f};.97;1" dur="{D}s" repeatCount="indefinite"/>'
        o.append(f'<g transform="translate(1.6 1.8)" opacity=".35"><path d="M{mx} {y+9}V{y-13}" stroke="#000" stroke-width="1.6">{n}</path></g><path d="M{mx} {y+9}V{y-13}" stroke="#16120f" stroke-width="1.5" stroke-linecap="round">{n}</path>')
    o.append(cap("Three roles, one person", 668, 412, 25, AMBER, T_(gx[2]) + .03)); bx, by, pitch = 938, 352, 29; b = m["bars"]
    o.append(f'<g mask="url(#bc)">{img("qb-bars.webp", *b)}</g>'); rise = lambda a, c: anim(a, c, D, [0, M_, M_ + .05, M_ + .08, .97, 1])
    for i in (0, 7): X = bx + i * pitch + 11; o.append(cap("50%", X, 172, 20, "#cfe9ff", M_ + .05) + t(X, by + 32, "000" if i == 0 else "111", 17, SUB, "m", "middle"))
    o.append(cap(BUILDS[0], bx - 8, by + 60, 20, TXT, M_ + .05, "start") + cap(BUILDS[1], 1166, by + 86, 20, TXT, M_ + .05, "end"))
    sx, sy, R = 470, 536, 80; h_, c1 = T_(gx[0]), T_(gx[1]); py = R * .92; px_, py_ = sx - R * .60, sy + R * .22; kt = [0, h_, h_ + .035, h_ + .07, c1, c1 + .05, .97, 1]; vx = [sx, sx, sx - R * .46, px_, px_, sx, sx, sx]; vy = [sy - py, sy - py, sy - R * .54, py_, py_, sy, sy, sy - py]; f = lambda v: [f"{q:.0f}" for q in v]      # Bloch vector: a filament inside the globe
    ln = "".join(f'<line x1="{sx}" y1="{sy}" x2="{sx}" y2="{sy-py:.0f}" stroke="{c}" stroke-opacity="{op}" stroke-width="{w}" stroke-linecap="round">{anim("x2", f(vx), D, kt)}{anim("y2", f(vy), D, kt)}</line>' for w, op, c in ((15, .10, AMBER), (7, .28, AMBER), (2.4, 1, "#fff0cf")))
    o.append(f'<g {SCR}><circle cx="{sx}" cy="{sy}" r="74" fill="url(#am)" opacity="0">{anim("opacity", [0, 0, 1, .6, 1, .6, 1, 0], D, [0, c1, c1 + .05, .5, .65, .8, .97, 1])}</circle>{ln}<circle cx="{sx}" cy="{sy-py:.0f}" r="17" fill="url(#am)">{anim("cx", f(vx), D, kt)}{anim("cy", f(vy), D, kt)}</circle><circle cx="{sx}" cy="{sy}" r="4" fill="#ffdf9e"/></g>')
    st = (("Debanjan: one thing at a time", 0, h_), ("Debanjan: undecided", h_ + .02, c1), ("Debanjan: all three at once", c1 + .02, .97))
    for s, a, b in st: an = anim("opacity", [1, 1, 0, 0, 1], D, [0, b, b + .02, .98, 1]) if a == 0 else anim("opacity", [0, 0, 1, 1, 0, 0], D, [0, a, a + .02, b, b + .02, 1]) if b < .9 else anim("opacity", [0, 0, 1, 1, 0], D, [0, a, a + .02, .97, 1]); o.append(f'<g opacity="{int(a==0)}">{an}{t(386, 663, s, 20, TXT, "d")}</g>')
    cx0, cy0, cw, ch = 634, 462, 522, 168; ab = "abcdefghkmnopqrstuvwxyz0123456789@._"; o.append(pulse(f"M{mx} 380V{cy0-10}", ICE, D, -D * (1 - M_), 1.0, 30, window=.06) + f'<g clip-path="url(#dc)"><ellipse cx="{cx0+cw*.42:.0f}" cy="{cy0+ch*.5}" rx="330" ry="120" fill="url(#ic)" opacity="0" {SCR}>{anim("opacity", [0, 0, .8, .55, .55, 0], D, [0, M_ + .03, M_ + .05, M_ + .12, .97, 1])}</ellipse>')
    for q, (lab, val) in enumerate((("email", EMAIL), ("instagram", INSTA))):
        y = cy0 + 44 + q * 70; o.append(t(cx0 + 28, y, lab, 18, SUB))
        for z in range(3): o.append(f'<g opacity="0">{anim("opacity", [.5 * (z == v) for v in (0, 1, 2)], .42, None, "calcMode=\"discrete\"")}<g>{anim("opacity", [1, 1, 0, 0, 1], D, [0, M_ + .04, M_ + .06, .98, 1])}{t(cx0 + 28, y + 33, "".join(rnd.choice(ab) for _ in val), 29, "#7ea6d8", "m")}</g></g>')
        o.append(f'<g opacity="0">{anim("opacity", [0, 0, 1, 1, 0], D, [0, M_ + .05 + q * .03, M_ + .08 + q * .03, .97, 1])}{glow_t(cx0 + 28, y + 33, val, 29, "#bfe6ff" if q else "#ffc562")}</g>')
    o.append(f'<path d="M{cx0+cw*.55:.0f} {cy0}h150l-120 {ch}h-150z" fill="#dfe8ff" fill-opacity=".035"/></g>')
    defs = (f'<radialGradient id="am"><stop stop-color="#ffd58a" stop-opacity=".85"/><stop offset=".4" stop-color="{AMBER}" stop-opacity=".28"/><stop offset="1" stop-color="{AMBER}" stop-opacity="0"/></radialGradient><radialGradient id="ic"><stop stop-color="#4f9ae6" stop-opacity=".30"/><stop offset="1" stop-color="#4f9ae6" stop-opacity="0"/></radialGradient><clipPath id="dc"><rect x="{cx0+1}" y="{cy0+1}" width="{cw-2}" height="{ch-2}" rx="4"/></clipPath>'
      f'<linearGradient id="bf" gradientUnits="objectBoundingBox" x2="0" y2="1"><stop stop-color="#000"/><stop offset=".12" stop-color="#fff"/></linearGradient><mask id="bc" maskUnits="userSpaceOnUse" x="860" y="120" width="340" height="330"><rect x="860" width="340" y="352" height="0" fill="url(#bf)">{rise("y", [352, 352, 168, 186, 186, 352])}{rise("height", [0, 0, 280, 262, 262, 0])}</rect></mask>')
    write("qubits.svg", svg(W, H, "".join(o), f"A gold dilution-refrigerator quantum computer entangles three qubits named {', '.join(ROLES)}. Gates: {', '.join(TOOLS)}. Outcomes: {', '.join(BUILDS)}. Measuring reveals {EMAIL} and {INSTA} on Instagram.", "Quantum computing", "Three sides of me, entangled.", -4, defs))

def neural():
    """Every lamp in the machine is driven by the real activations of a trained 35-12-9 network."""
    import numpy as np; from net import train, bez, HP, NX, OP, POS, K, WORD
    W, H = 1200, 520; m = meta("neural"); N = train(); x, h, p = N["x"], N["h"], N["p"]; n = 11; D = n * 1.1; ed = .18; o = [img("neural.webp", 0, 0, W, H)]
    def seq(v, lag):
        """Step through one value per letter with a short ease, delayed so the signal visibly moves left to right."""
        vs, ks = [v[-1]], [0]
        for i in range(n): a = (i + lag) / n; vs += [v[i - 1], v[i]]; ks += [a, a + ed / n]
        return vs + [v[-1]], ks + [1]
    def line(a, b, k, v, lag, col):
        q = bez(a, b, k); d = "M%.0f %.0fC%.0f %.0f %.0f %.0f %.0f %.0f" % (*q[0], *q[1], *q[2], *q[3]); vs, ks = seq([f"{z:.2f}" for z in v], lag); return f'<g opacity="{v[0]:.2f}">{anim("opacity", vs, D, ks)}<path d="{d}" stroke="{col}" stroke-opacity=".24" stroke-width="6"/><path d="{d}" stroke="{col}" stroke-width="2"/></g>'
    A1 = [np.abs(x[:, i] * w) for i, j, w in N["e1"]]; mx = max(v.max() for v in A1); f1 = "".join(line(POS[i], HP[j], 150, np.clip((v / mx) ** .92 * 1.12, 0, 1), .12, "#ffb04a" if w > 0 else "#a98bff") for (i, j, w), v in zip(N["e1"], A1))
    A2 = [np.abs(h[:, j] * w) * (.30 + .70 * p[:, k]) for j, k, w in N["e2"]]; mx = max(v.max() for v in A2); f2 = "".join(line(HP[j], OP[k], 110, np.clip((v / mx) ** .85 * 1.12, 0, 1), .30, "#ffb04a" if w > 0 else "#a98bff") for (j, k, w), v in zip(N["e2"], A2))
    o.append(f'<g fill="none" stroke-linecap="round" clip-path="url(#fc)" {SCR}>{f1}{f2}</g>')
    for i, (a, b) in enumerate(POS): v, k = seq([f"{q ** 1.3:.2f}" for q in x[:, i]], 0); o.append(f'<use href="#px" x="{a}" y="{b}" opacity="{x[0,i]**1.3:.2f}">{anim("opacity", v, D, k)}</use>')
    for j, (a, b) in enumerate(HP):
        for g, sg in (("na", 1), ("nv", -1)): z = np.clip(h[:, j] * sg, 0, 1); v, k = seq([f"{q:.2f}" for q in z], .22); o.append(f'<use href="#{g}" x="{a}" y="{b:.1f}" opacity="{z[0]:.2f}">{anim("opacity", v, D, k)}</use>')
    clips = []; bx = 880
    for q, (a, b) in enumerate(OP):
        v, k = seq([f"{u:.2f}" for u in p[:, q]], .42); wv, _ = seq([f"{9.72 * round(20 * u) + 1:.1f}" for u in p[:, q]], .42); gv, _ = seq([f"{round(20 * u) / 20:.3f}" for u in p[:, q]], .42); lv, _ = seq([f"{.55 + .45 * u:.2f}" for u in p[:, q]], .42); clips.append(f'<clipPath id="b{q}"><rect x="{bx-.4}" y="{b-22}" width="{9.72*round(20*p[0,q])+1:.1f}" height="44">{anim("width", wv, D, k)}</rect></clipPath>')
        o.append(f'<use href="#ob" x="{a}" y="{b}" opacity="{p[0,q]:.2f}">{anim("opacity", v, D, k)}</use><g opacity=".6">{anim("opacity", lv, D, k)}{t(a, b + 7.5, K[q], 21, "#fff3dc", "d", "middle")}</g><g transform="translate(880 {b})" {SCR}><ellipse cx="97" rx="118" ry="21" fill="url(#bg)">{loop("", [f"{max(.001, float(z)):.3f} 1" for z in gv], D, k, typ="scale")}</ellipse></g><g clip-path="url(#b{q})"><use href="#br" x="{a}" y="{b}"/></g>')
    for i in range(n): a = (i + .55) / n; b = m[f"x{i}"]; o.append(f'<g opacity="0">{anim("opacity", [0, 0, .35, .1, 1, .9, 1, 1, 0, 0], D, [0, a, a + .003, a + .006, a + .012, a + .02, a + .03, .985, .993, 1] if a < .94 else [0, a, a + .003, a + .006, a + .012, a + .016, a + .02, .985, .993, 1])}{img(f"nn-x{i:02d}.webp", round(b[0] + b[2], 1), round(b[1] + b[3], 1), b[4], b[5])}</g>')
    o.append(t(478, 490, "35 inputs, 12 neurons, 9 letters", 20, SUB, "e") + t(1140, 490, f"{N['acc']*100:.1f}% right on noisy input", 20, SUB, "e", "end")); sp = lambda i, f: f'<g id="{i}">{img(f, *m[i])}</g>'; circ = lambda a, b, r: f"M{a-r:.1f} {b:.1f}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0Z"
    defs = sp("px", "nn-px.webp") + sp("na", "nn-na.webp") + sp("nv", "nn-nv.webp") + sp("ob", "nn-ob.webp") + sp("br", "nn-br.webp") + "".join(clips) + f'<radialGradient id="bg"><stop stop-color="#3f9bff" stop-opacity=".55"/><stop offset=".55" stop-color="#2f7fff" stop-opacity=".22"/><stop offset="1" stop-color="#2f7fff" stop-opacity="0"/></radialGradient><clipPath id="fc"><path clip-rule="evenodd" d="M240 110H833V450H240Z{"".join(circ(a, b, 15.4) for a, b in HP)}"/></clipPath>'
    write("neural.svg", svg(W, H, "".join(o), "A hand-built neural network of lamps and optical fibres reads D E B A N J A N R O Y one letter at a time and lights it up on nixie tubes", "Neural network", "A real trained network reading my name.", -1, defs))

def tunnel():
    """The exact solution of the Schrodinger equation, path-traced as a wave tank. 96 frames at 12 a second."""
    W, H, D = 1200, 550, 9; m = meta("tunnel"); fr = m["frames"]; n = len(fr); hold = 8 / 9; o = [img("tunnel.webp", 0, 0, W, H)]; T_ = m.get("transmitted", .215); pc = lambda v: f"{v*100:.0f}%"
    for i, b in enumerate(fr):
        if not b: continue
        a, c = i / n * hold, (i + 1) / n * hold; k = f"0;{a:.5f};{c:.5f};1" if i else f"0;{c:.5f};1"; v = "none;inline;none;none" if i else "inline;none;none"
        if i == n - 1: k, v = f"0;{a:.5f};1", "none;inline;inline"
        o.append(f'<g display="none"><animate attributeName="display" values="{v}" keyTimes="{k}" calcMode="discrete" dur="{D}s" repeatCount="indefinite"/>{img(f"tun-{i:02d}.webp", *b, inner=loop("opacity", [1, 1, 0, 0], D, [0, hold, .985, 1]) if i == n - 1 else "")}</g>')
    e0, e1 = m["energy"]; tp = m["top"]; ex = lambda q: e0[1] + (e1[1] - e0[1]) * (q - e0[0]) / (e1[0] - e0[0])
    o.append(f'<path d="M{max(24,e0[0]):.0f} {ex(max(24,e0[0])):.0f}L{min(1176,e1[0]):.0f} {ex(min(1176,e1[0])):.0f}" stroke="{TXT}" stroke-opacity=".5" stroke-width="1.4" stroke-dasharray="1.5 7" stroke-linecap="round"/>' + t(1150, round(ex(1150) - 9, 1), "particle energy", 18, SUB, "e", "end", f'transform="rotate({math.degrees(math.atan2(e1[1] - e0[1], e1[0] - e0[0])):.2f} 1150 {ex(1150):.1f})"') + t(tp[0][0] - 14, tp[0][1] + 2, "barrier, 22% too high", 18, "#cfc0ff", "e", "end"))
    o.append(t(44, 520, f"{pc(1-T_)} bounces back", 26, AMBER, "d") + t(1156, 520, f"{pc(T_)} is already on the other side", 26, ICE, "d", "end") + t(570, 520, "Classical physics says 0%", 20, SUB, "e", "middle"))
    write("tunnelling.svg", svg(W, H, "".join(o), f"A simulated quantum wave rolls through a tank and hits a glass wall taller than its energy; {pc(T_)} tunnels through", "Quantum tunnelling", "Solved from the Schr&#246;dinger equation, not drawn.", -9))

def plates():
    """The two contact links as engraved plates with pilot lamps (linked from the README)."""
    for n, lab, val, c, b in (("email", "Email", EMAIL, "#ffc562", 0), ("instagram", "Instagram", INSTA, "#c9b2ff", -1.6)):
        W, H = 424, 76; o = f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" role="img" aria-label="{lab} {val}">{fonts()}{img(f"plate-{n}.webp", 0, 0, W, H)}<g>{loop("opacity", [.25, 1, .25], 3.2, begin=b, spline=True)}{img(f"plate-{n}-lit.webp", 0, 0, 150, H)}</g>{t(78, 30, lab, 15, SUB)}{glow_t(78, 54, val, 19, c, w=5)}</svg>'; write(f"plate-{n}.svg", o)

if __name__ == "__main__":
    for n in sys.argv[1:] or ["banner", "pinout", "tunnel", "qubits", "fab", "neural", "milky", "plates"]: globals()[n]()
