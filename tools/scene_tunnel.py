"""Quantum tunnelling as a wave tank. The surface is the exact 2-D solution psi(x,t) phi(y,t) of the Schrodinger equation
(split-step in x, free spreading in y). python scene_tunnel.py FRAME|all|base [scale]"""
import sys; from parts3d import *
OUT = Path(__file__).resolve().parents[1] / "assets" / "raster"; EXR = WORK / "exr"; A = sys.argv[1]; Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1; F = 96; WP, HP = 1200, 550

def solve():
    N = 2048; Lx = 400.; x = (np.arange(N) - N / 2) * Lx / N; k = np.fft.fftfreq(N, Lx / N) * 2 * np.pi; k0 = 1.0; E = k0**2 / 2; V0 = E * 1.22; wd = 2.6; V = np.where(abs(x) < wd / 2, V0, 0.)
    psi = np.exp(-((x + 58) / 13.) ** 2 / 2 + 1j * k0 * (x + 58)); psi /= np.sqrt((abs(psi) ** 2).sum() * Lx / N); dt = .05; tot = 118.; sub = int(tot / F / dt); fr = []
    for f in range(F + 1):
        fr.append((f * sub * dt, psi.copy()))
        for _ in range(sub): psi = psi * np.exp(-.5j * V * dt); psi = np.fft.ifft(np.fft.fft(psi) * np.exp(-.5j * k * k * dt)); psi = psi * np.exp(-.5j * V * dt)
    q = abs(psi) ** 2; print("transmitted", round(float(q[x > wd / 2].sum() * Lx / N), 3)); return x, fr, V0, E
xs, FR, V0, E = solve(); S0 = 9.0; nx, ny = 521, 131; X = np.linspace(-104, 104, nx); Y = np.linspace(-26, 26, ny); pk = max(abs(p).max() for _, p in FR[:20])
def field(f):
    t, p = FR[f]; px = np.interp(X, xs, p.real) + 1j * np.interp(X, xs, p.imag); s = S0 ** 2 * (1 + 1j * t / S0 ** 2); ph = np.exp(-Y ** 2 / (2 * s)) * np.sqrt(S0 ** 2 / s); P = (px[None] / pk) * ph[:, None]
    P = P * np.exp(-1j * .5 * t)                                                 # carrier phase, so crests run forward at the phase velocity
    return P
reset(int(1800 * Q), int(825 * Q), int(os.environ.get("SPP", 96)), transparent=False, bounces=10); M = std(); s = bpy.context.scene; s.cycles.caustics_refractive = False
# liquid
me = bpy.data.meshes.new("liq"); gx, gy = np.meshgrid(X, Y); co = np.stack([gx, gy, gx * 0], -1).reshape(-1, 3).astype(np.float32); ii = np.arange(nx * ny).reshape(ny, nx); fc = np.stack([ii[:-1, :-1], ii[:-1, 1:], ii[1:, 1:], ii[1:, :-1]], -1).reshape(-1, 4)
me.from_pydata(co.tolist(), [], fc.tolist()); at = me.color_attributes.new("glow", "FLOAT_COLOR", "POINT"); liq = mat("liq", (.004, .006, .012), 0, .045, IOR=1.36, Specular_IOR_Level=.62); n, L = liq.node_tree.nodes, liq.node_tree.links; va = n.new("ShaderNodeVertexColor"); va.layer_name = "glow"; L.new(va.outputs[0], n["Principled BSDF"].inputs["Emission Color"]); n["Principled BSDF"].inputs["Emission Strength"].default_value = 1; lo = link("liq", me, liq)
AMB, ICE_ = np.array([1, .30, .035]), np.array([.10, .42, 1.])
def pose(f, amp=1):
    P = field(f) * amp; d = np.abs(P) ** 2; rip = P.real; z = 3.4 * d + 2.3 * np.abs(P) ** .15 * rip; r = np.random.default_rng(3); z += .05 * np.sin(gx * .31 + gy * .17) + .04 * np.sin(gx * .13 - gy * .43)
    c = co.copy(); c[:, 2] = z.ravel(); me.vertices.foreach_set("co", c.ravel()); w = 1 / (1 + np.exp(-gx * 6)); g = d ** 1.15 * (.55 + .75 * np.clip(rip / (np.abs(P) + 1e-4), -1, 1) * .5 + .3); col = (AMB[None, None] * (1 - w[..., None]) * 2.4 + ICE_[None, None] * w[..., None] * 8.5) * g[..., None]
    at.data.foreach_set("color", np.dstack([col, np.ones_like(d)]).astype(np.float32).ravel()); me.update()
# tray: machined black aluminium with a brass inlay, scale ticks and cap screws
an = rough_var(mat("anod", (.018, .019, .026), .9, .36, bump=(1.2, .04, 6)), .28, .44, .08, 6); br = rough_var(mat("brass", (.95, .58, .22), 1, .24), .18, .3, .1); T, TW, TH = 111, 32, 8
prism(rrect(2 * T, 2 * TW, 3), -TH, 1.9, an, .5, 3, holes=[rrect(208.2, 52.2, 1.2)]); box((209, 53, .5), (0, 0, -3), an)
prism(rrect(2 * T - 2.6, 2 * TW - 2.6, 2.2), 1.86, 1.96, br, holes=[rrect(2 * T - 3.4, 2 * TW - 3.4, 1.9)])
for i in range(-50, 51):
    h = 2.2 if i % 10 == 0 else 1.4 if i % 5 == 0 else .9; box((.22, h, .04), (i * 2, -28.0 - h / 2 + .9, 1.94), M["white"])
if A == "all" or os.environ.get("BORDER"):
    rd = s.render; rd.use_border = True; rd.use_crop_to_border = False; rd.border_min_x, rd.border_max_x, rd.border_min_y, rd.border_max_y = 0, 1, 1 - 470 / HP, 1 - 165 / HP
for sx in (-1, 1):
    for sy in (-1, 1):
        c = (sx * (T - 3.4), sy * (TW - 3.1), 1.9); cyl(1.5, 0, 1.3, M["steel"], c, .22, 40); cyl(.8, 1.28, 1.32, M["plastic"], c, 0, 6)
# glass wall, true to the simulated width, with clamps
gl = mat("wall", (.90, .86, 1), 0, .0, Transmission_Weight=1, IOR=1.52); n, L = gl.node_tree.nodes, gl.node_tree.links; lp = n.new("ShaderNodeLightPath"); mx = n.new("ShaderNodeMixShader"); tr = n.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (.86, .82, .95, 1)
mo = n["Material Output"]; L.new(n["Principled BSDF"].outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); L.new(mx.outputs[0], mo.inputs[0]); ab = n.new("ShaderNodeVolumeAbsorption"); ab.inputs[0].default_value = (.45, .30, 1, 1); ab.inputs[1].default_value = .035; L.new(ab.outputs[0], mo.inputs[1])
GH = 25; box((2.6, 60, GH + 2.5), (0, 0, GH / 2 - 1.2), gl, .28, 3)
for sy in (-1, 1):
    box((9, 3.6, 5.2), (0, sy * 30.0, 4.4), an, .4, 3); cyl(1.0, 0, 3.0, br, (-5.6, sy * 30.0, 4.6), .15, 40, (0, math.pi / 2, 0)); box((11, .5, .5), (0, sy * 30.0 - 1.9, 6.4), br, .1)
fr = mat("ground", (.62, .54, .95), 0, .45, Transmission_Weight=.55, Subsurface_Weight=.3, emit=((.42, .28, 1), .10))                   # ground edges catch the light
for sy in (-1, 1): box((2.0, .16, GH + 1.6), (0, sy * 30.03, GH / 2 - 1.0), fr, .05, 1)
box((2.0, 59.4, .16), (0, 0, GH + .06), fr, .05, 1)
breadboard((1600, 900), -TH - .02, 24, 2.7, TEX, loc=(12, 200)); dk = mat("dk", (.02, .02, .026), .8, .35)
def post(x, y, h, r=5, ring=0, col=None):                                     # optics standing further back on the table
    cyl(r * 1.9, -TH, -TH + 3, dk, (x, y, 0), .5, 48); cyl(r, -TH + 3, h, M["steel"], (x, y, 0), .5, 48)
    if ring: lathe([(ring - 3, -3), (ring, -3), (ring, 3), (ring - 3, 3), (ring - 3, -3)], dk, 64, (x, y, h + ring), (math.pi / 2, 0, .35)); lathe([(0, 1.6), (ring * .5, 1.2), (ring - 3, 0), (ring * .5, -1.2), (0, -1.6)], M["glass"], 48, (x, y, h + ring), (math.pi / 2, 0, .35))
    if col: cyl(1.5, 0, .4, mat("pl", (0, 0, 0), 0, 1, emit=(col, 30)), (x, y - r - .3, h * .5), rot=(math.pi / 2, 0, 0), n=24)
post(92, 122, 12, 5, 17); post(150, 96, 8, 5, 13, (.15, .45, 1)); post(38, 150, 20, 5, 15); post(-14, 176, 10, 6, 0, (1, .30, .04)); box((60, 30, 26), (190, 160, 5), dk, 1.5); box((44, 26, 20), (-112, 150, 2), dk, 1.5)
for x, c in ((176, (1, .33, .05)), (184, (.15, .45, 1)), (192, (.15, .45, 1)), (-96, (.40, .2, 1))): cyl(1.3, 0, .4, mat("pl", (0, 0, 0), 0, 1, emit=(c, 26)), (x, 144.6 if x > 0 else 136.8, 8), rot=(math.pi / 2, 0, 0), n=24)
world(.6, (.010, .011, .022))
area((0, 460, 230), (0, 0, 0), (1000, 260), 420000, (.46, .47, 1)); area((-60, 190, 250), (-10, 0, 0), (330, 60), 190000, (.70, .70, 1)); area((-230, -20, 120), (-40, 0, 0), (40, 110), 190000, (1, .66, .38)); area((230, 60, 100), (40, 0, 0), (30, 100), 150000, (.36, .56, 1)); area((0, -170, 240), (0, 0, 0), (200, 80), 130000, (.92, .92, 1), vis=False)
az, el, D = math.radians(-19), math.radians(25), 430; Tg = Vector((3, 0, 2)); v = Vector((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
cam = camera(Tg + v * D, Tg, lens=36 * D / 216, shift=(.002, .034), fstop=.036 * D / 216 / 9, focus=(0, -12, 4))
if A in ("base", "all") and Q == 1:
    e = GH / 1.22; j = dict(transmitted=float((abs(FR[-1][1]) ** 2)[xs > 1.3].sum() * (xs[1] - xs[0])), energy=project([(-T, 27, e), (T, 27, e)], WP, HP), top=project([(0, -30, GH), (0, 30, GH)], WP, HP), tray=project([(-T, -TW, 1.9), (T, -TW, 1.9), (T, TW, 1.9), (-T, TW, 1.9)], WP, HP)); json.dump(j, open(OUT / "tunnel.json", "w")); print(j)
if A == "base": pose(0, 0); render(EXR / "tun_base.exr")
elif A == "all":
    for f in range(int(os.environ.get("F0", 0)), F, int(os.environ.get("STEP", 1))):
        if (EXR / f"tun_{f:03d}.exr").exists(): continue
        pose(f, min(1, (f + 1) / 6)); render(EXR / f"tun_{f:03d}.exr")
else: pose(int(A), 1); render(EXR / "tun_t.exr")
