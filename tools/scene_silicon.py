"""Sand to signal: furnace, wafer stage and package on one floor, orthographic so the SVG animation can sit exactly on top.
python scene_silicon.py base|print|chip|boule|head|die [scale]"""
import sys; from parts3d import *
OUT = Path(__file__).resolve().parents[1] / "assets" / "raster"; EXR = WORK / "exr"; A = sys.argv[1]; Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1; SPP = int(os.environ.get("SPP", 160 if Q == 1 else 64))
K, EL, WP, HP = 5.0, math.radians(35), 1200, 520; SE, CE = math.sin(EL), math.cos(EL); ROT = math.radians(-28)
gx = lambda px: (px - WP / 2) / K; gy = lambda py, z=0: ((HP / 2 - py) / K - z * CE) / SE                       # panel px -> floor position at height z
FX, FY, FS = gx(152), gy(404), .86; WX, WY, WZ, WR = gx(522), gy(306, 6.2), 6.2, 32.; PX_, PY_, PS = gx(966), gy(322, 5), 1.72
alpha = A in ("boule", "head", "die"); s = reset(int(1800 * Q), int(780 * Q), SPP, transparent=alpha, bounces=8); M = std()
def place(fn, loc, rot=0, sc=1):
    old = set(bpy.data.objects); r = fn(); T = Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Scale(sc, 4); bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - old: o.matrix_world = T @ o.matrix_world
    return r
def border(x0, y0, x1, y1): r = s.render; r.use_border = True; r.use_crop_to_border = False; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / WP, x1 / WP, 1 - y1 / HP, 1 - y0 / HP
HOT = (1, .27, .045)

# ---------------------------------------------------------------- 1. Czochralski furnace, cut away at the front
def furnace():
    gr = mat("graphite", (.035, .035, .038), .25, .55, bump=(1.5, .25, 6)); felt = mat("felt", (.055, .053, .055), 0, .95, bump=(2.2, .8, 8)); qz = mat("quartz", (.93, .90, .88), 0, .22, Transmission_Weight=.45, IOR=1.46, Subsurface_Weight=.5, Subsurface_Scale=2.5)
    cut = (math.radians(-90 + 58), math.radians(270 - 58)); st = M["steel"]
    cyl(41, 0, 3.2, st, b=.7, n=128); [cyl(1.3, 3.2, 4.6, M["tin"], (37.8 * math.cos(a), 37.8 * math.sin(a), 0), .2, 6) for a in np.arange(0, 6.28, math.pi / 9)]
    lathe([(31.5, 3.2), (35.6, 3.2), (35.6, 36), (31.5, 36), (31.5, 3.2)], felt, 90, ang=cut, smooth=False); lathe([(35.6, 3.2), (36.6, 3.2), (36.6, 36.6), (31.2, 36.6), (31.2, 36.0), (35.6, 36.0)], M["alu"], 90, ang=cut, smooth=False)
    ht = mat("heater", (.05, .02, .01), 0, .7, emit=(HOT, 3.2)); n = 30                         # picket heater, white-hot in the middle
    for i in range(n):
        a = cut[0] + (cut[1] - cut[0]) * (i + .5) / n; o = box((1.5, 4.0, 25), (28.4 * math.cos(a), 28.4 * math.sin(a), 18.2), ht, .25, 2, (0, 0, a)); o.lightgroup = group("melt")
        z = 31.2 if i % 2 else 5.6; o = box((1.5, 6.0, 1.6), (28.4 * math.cos(a + .055), 28.4 * math.sin(a + .055), z), ht, .2, 2, (0, 0, a + .055)); o.lightgroup = group("melt")
    lathe([(0, 5), (20, 5), (24.6, 8), (25.2, 12), (25.2, 25), (23.4, 25), (23.4, 12), (22, 9), (0, 7)], gr, 128); cyl(5, 3, 5.2, gr, n=48)
    lathe([(0, 7.2), (19, 7.4), (22.6, 11), (23.2, 15), (23.2, 30.5), (22.9, 31), (22.0, 31), (21.7, 30.5), (21.7, 15)], qz, 128)
    ml = mat("melt", (.6, .3, .15), .8, .06, emit=(HOT, 2.1)); N, L = ml.node_tree.nodes, ml.node_tree.links; tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .16; nz.inputs["Detail"].default_value = 5; nz.inputs["Distortion"].default_value = 1.6; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); ramp(cr, [(.30, (.75, .15, .02)), (.5, (1.15, .36, .07)), (.68, (1.7, .82, .28))]); L.new(nz.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], N["Principled BSDF"].inputs["Emission Color"])
    o = lathe([(0, MZ), (20.6, MZ), (21.75, MZ + .9)], ml, 128); o.lightgroup = group("melt")
MZ = 25.5
def boule():
    """Silicon ingot: thin neck, conical shoulder, mirror-dark body with faint growth ridges. z=0 is the shoulder's top."""
    si = mat("ingot", (.40, .415, .45), 1, .17, bump=(.9, .015, 3)); N, L = si.node_tree.nodes, si.node_tree.links; r = np.random.default_rng(4); prof = [(0, 9.5), (.85, 9.5), (.85, 1.2), (1.3, .3), (3.2, -2.0), (6.3, -5.0), (8.8, -7.6), (9.7, -9.4), (10.05, -11)]
    for z in np.arange(-12, -62, -.55): prof.append((10.05 + .055 * math.sin(z * 2.7) + .09 * float(r.standard_normal()) * .5, float(z)))
    o = lathe(prof, si, 180); me = o.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); a = np.arctan2(co[:, 1], co[:, 0]); k = np.hypot(co[:, 0], co[:, 1]); f = 1 + .020 * np.exp(-(np.mod(a + .55, math.pi / 2) - math.pi / 4) ** 2 / .0035) * (k > 5); co[:, 0] *= f; co[:, 1] *= f; me.vertices.foreach_set("co", co.ravel()); me.update()
    cyl(.75, 8, 15, si, n=24); lathe([(0, 13), (1.7, 13), (2.3, 14.5), (2.3, 21), (1.7, 22.5), (.5, 24)], M["steel"], 48); cyl(2.55, 16.5, 18, M["steel"], b=.3, n=6); cyl(.32, 23, 90, M["steel"], n=16)

# ---------------------------------------------------------------- 2. wafer
P_ = .1966 * WR; CELLS = [(i, j) for j in range(-6, 6) for i in (range(-6, 6) if j % 2 else range(5, -7, -1)) if math.hypot((i + .5) * P_, (j + .5) * P_) < WR * .981]
def cie(l):
    g = lambda m, a, b: np.exp(-.5 * ((l - m) / np.where(l < m, a, b)) ** 2); X = 1.056 * g(599.8, 37.9, 31) + .362 * g(442, 16, 26.7) - .065 * g(501.1, 20.4, 26.2); Y = .821 * g(568.8, 46.9, 40.5) + .286 * g(530.9, 16.3, 31.1); Z = 1.217 * g(437, 11.8, 36) + .681 * g(459, 26, 13.8)
    return np.maximum(np.stack([3.2406 * X - 1.5372 * Y - .4986 * Z, -.9689 * X + 1.8758 * Y + .0415 * Z, .0557 * X - .2040 * Y + 1.0570 * Z], -1), 0).astype(np.float32)
def wafer_tex(name, light, n=2400):
    """Every functional block is a diffraction grating with its own pitch: colour = grating equation for this light, this camera, this spot."""
    die_art(); d = cv2.imread(str(TEX / "die_col.png")).astype(np.float32)[..., ::-1] / 255; c = int(P_ / (2 * WR) * n); dc = cv2.resize(d[90:-90, 90:-90], (c - 7, c - 7), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(dc, (0, 0), 2.2); pit = 850 + 1500 * np.clip(b[..., 0] * .9 + b[..., 2] * .35 - .12, 0, 1); lum = dc.mean(-1)
    cx, cy = int(c * .5), int(c * .5); pit[cy-int(c*.2):cy+int(c*.2), cx-int(c*.29):cx+int(c*.29)] = 1500
    T = np.zeros((n, n, 3), np.float32) + np.array([.055, .045, .085], np.float32); D = np.zeros((n, n), np.float32); U = np.zeros((n, n), np.float32)
    for i, j in CELLS: x, y = int(n / 2 + i * c + 3), int(n / 2 - (j + 1) * c + 3); D[y:y+c-7, x:x+c-7] = pit; U[y:y+c-7, x:x+c-7] = .35 + 1.1 * lum
    g = ((np.arange(n) + .5) / n - .5) * 2 * WR; X, Y = np.meshgrid(g, -g); L = np.stack([light[0] - X, light[1] - Y, 0 * X + light[2]], -1); L /= np.linalg.norm(L, axis=-1, keepdims=True); v = Matrix.Rotation(-ROT, 3, "Z") @ Vector((0, -CE, SE)); hx, hy = L[..., 0] + v[0], L[..., 1] + v[1]; C = np.zeros((n, n, 3), np.float32)
    for h, o in ((hx, hy), (hy, hx)):
        for m in (1, 2, 3, 4): C += cie(D * np.abs(h) / m) * (np.exp(-(o / .42) ** 2) / m ** .75)[..., None]
    sp = np.exp(-(hx ** 2 + hy ** 2) / .035)[..., None]; C = C * U[..., None] * 1.15 + sp * U[..., None] * .5; m = (D > 0)[..., None]; T = np.where(m, C * .85 + .035 * U[..., None] * np.array([.8, .7, 1.1]), T); T = np.clip(T, 0, 1.6) / 1.6
    p = TEX / f"waf_{name}.png"; cv2.imwrite(str(p), (np.clip(T, 0, 1)[..., ::-1] ** (1 / 2.2) * 65535).astype(np.uint16)); return p
def wafer(printed=None):
    lathe([(0, 0), (37, 0), (38, .8), (38, 3.2), (37.2, 4), (34.6, 4), (34.2, 3.6), (33.4, 3.6), (33.2, 5.6), (0, 5.6)], M["anod"], 200); lathe([(34.9, 4.02), (36.8, 4.02)], M["gold"], 200, smooth=False)
    for a in np.arange(.3, 6.28, 2 * math.pi / 3): box((2.6, 3.2, 3.2), (35.6 * math.cos(a), 35.6 * math.sin(a), 5.2), M["steel"], .35, 3, (0, 0, a)); cyl(.8, 6.7, 7.4, M["gold"], (35.6 * math.cos(a), 35.6 * math.sin(a), 0), .15, 24)
    e = [(WR - .18, 5.65), (WR, 5.8), (WR, 6.0), (WR - .18, 6.18)]; lathe(e, M["si"], 256); out = [(WR * .996 * math.cos(t), WR * .996 * math.sin(t)) for t in np.linspace(-math.pi / 2 + .022, 1.5 * math.pi - .022, 256)] + [(0, -WR * .965)]
    if printed: m = mat("wafP", (.060, .062, .078), .95, .09, emit=((1, 1, 1), 1)); N, L = m.node_tree.nodes, m.node_tree.links; ti = N.new("ShaderNodeTexImage"); ti.image = image(printed); mu = N.new("ShaderNodeVectorMath"); mu.operation = "SCALE"; mu.inputs[3].default_value = 1.9; L.new(ti.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], N["Principled BSDF"].inputs["Emission Color"])
    else: m = mat("wafB", (.20, .15, .30), .9, .09, Thin_Film_Thickness=330, Thin_Film_IOR=1.6)
    uvplane(2 * WR, 2 * WR, m, 6.18, outline=out)

# ---------------------------------------------------------------- 3. package on its board
RT = []
def package(empty):
    B = 43; bd = Board("sil", B, B, ppm=64); H = 14
    for sd in range(4):
        for i in range(15):
            R = Matrix.Rotation(sd * math.pi / 2, 2); f = lambda x, y: tuple(R @ Vector((x, y))); u = i - 7; bd.pad(*f(u * 1.5, H + 1.95), .95, 2.5, sd * math.pi / 2); k = H + 3.3; e = u * 1.5 + (1 if u > 0 else -1 if u < 0 else 0) * (.5 if abs(u) % 2 else 1.0); RT.append(bd.trace([f(u * 1.5, H + 1.95), f(u * 1.5, k), f(e, k + abs(e - u * 1.5)), f(e, 19.2 + (i % 2) * 1.1)], .34)); bd.via(*f(e, 19.2 + (i % 2) * 1.1), .46, .22)
    for a in (-1, 1):
        for b in (-1, 1): bd.via(a * 19, b * 19, 1.5, .85)
    out = rrect(B, B, 2.2, 10); uvplane(B, B, bd.material(rough=.27), outline=out); prism(out, -1.6, -.02, M["fr4"], .06, 2); drm = mat("dr", (1, .62, .22), 1, .22, emit=((1, .33, .05), 1.3)); old = set(bpy.data.objects); chip(M, dr=drm, emptycav=empty)
    for o in set(bpy.data.objects) - old:
        if o.data and getattr(o.data, "materials", None) and drm.name in [m.name for m in o.data.materials if m]: o.lightgroup = group("dr")
def head():
    """Projection lens barrel. z=0 is the bottom glass."""
    al, an = M["alu"], M["anod"]; lathe([(0, 1.2), (5.2, 1.0), (6.6, 0), (7.4, 0), (8.6, 3.5), (8.6, 7)], an, 96); g = lathe([(0, -.2), (3.5, .1), (5.3, .9)], mat("lens", (.5, .4, 1), 0, .02, emit=((.40, .22, 1), 5)), 64); g.lightgroup = group("uv")
    z = 7
    for r, h, m in ((10.2, 5, al), (9.4, 1.2, an), (12.0, 8, al), (11.2, 1.2, an), (13.4, 3, M["gold"]), (12.6, 13, al), (11.6, 1.2, an), (14, 4, al), (12.8, 22, an)):
        cyl(r, z, z + h, m, b=.45, n=128)
        if h in (5, 8, 4):
            for a in np.arange(0, 6.28, math.pi / 7): cyl(.62, 0, .7, M["tin"], ((r - .05) * math.cos(a), (r - .05) * math.sin(a), z + h / 2), .1, 6, (0, math.pi / 2, a))
        z += h
    tube([(12.6, -3, 26), (17, -5, 27), (19, -6, 34), (18, -6, 48), (15, -4, 64)], .8, M["copper"], True); tube([(12.6, -5, 24), (18.5, -8, 25), (21, -9, 34), (20, -9, 50), (16, -7, 64)], .8, M["plastic"], True)

M["alu"] = rough_var(mat("alu2", (.80, .81, .84), 1, .3, bump=(.8, .01, 2)), .24, .33, .05, 3); M["steel"] = rough_var(mat("steel3", (.60, .61, .64), 1, .28), .22, .33, .06, 3); M["anod"] = rough_var(mat("anod", (.022, .023, .031), .9, .34, bump=(1.4, .03, 6)), .26, .42, .08, 6); M["si"] = mat("si", (.16, .165, .19), 1, .16)
cam = camera((0, -200 * CE, 200 * SE), (0, 0, 0), ortho=WP / K, fstop=None); vw = Vector((0, -CE, SE))
if A in ("base", "print", "chip"):
    fl = rough_var(mat("floor", (.0075, .0078, .0115), 0, .16, bump=(.12, .012, 5), Specular_IOR_Level=.16), .10, .24, .022, 7); uvplane(900, 700, fl); 
    if A == "base": place(furnace, (FX, FY, 0), 0, FS)
    if A in ("base", "print"): place(lambda: wafer(wafer_tex(os.environ["LV"], json.loads(os.environ["LP"])) if A == "print" else None), (WX, WY, 0), ROT)
    if A in ("base", "chip"): place(lambda: package(A == "base"), (PX_, PY_, 1.62 * PS), ROT, PS)
    if A == "print": border(332, 188, 712, 424)
    if A == "chip": border(790, 190, 1150, 440)
elif A == "boule": place(boule, (FX, FY, 60), 0, FS); border(80, 0, 230, 520); o = cyl(19, -2, -1, mat("ml", (0, 0, 0), 0, 1, emit=(HOT, 7)), (FX, FY, 6), n=64); o.visible_camera = False; o.lightgroup = group("melt")
elif A == "head": place(head, (0, 0, 0)); 
elif A == "die":
    box((11.5, 11.5, .6), (0, 0, .3), M["si"], .03, 2, (0, 0, ROT)); o = uvplane(11.46, 11.46, die_mat(), .604); o.rotation_euler = (0, 0, ROT); dr = mat("dr", (1, .62, .22), 1, .22, emit=((1, .33, .05), .5)); box((11.5 * .655, 11.5 * .465, .03), (0, 0, .612), mat("poly", (.012, .008, .022), 0, .32), .01, 1, (0, 0, ROT))
    for o in dr3d(11.5 * .46, .63, .08, dr, b=.02): o.rotation_euler = (0, 0, ROT)
world(.055, (.40, .45, .85), "key")
area((-10, 170, 120), (0, -20, 0), (330, 60), 330000, (.62, .66, 1), "key"); area((-190, 30, 130), (-20, -20, 0), (70, 120), 210000, (1, .87, .74), "key"); area((200, 60, 90), (60, -20, 0), (40, 110), 150000, (.80, .62, 1), "key"); area((30, -150, 170), (0, -20, 0), (180, 60), 100000, (1, .97, .94), "key", vis=False)
if A == "head": border(300, 0, 900, 520); area((-70, -60, 60), (0, 0, 40), (14, 120), 90000, (1, .92, .84), "key"); area((80, -20, 60), (0, 0, 40), (16, 120), 80000, (.55, .55, 1), "key")
if A == "boule": area((FX - 70, FY - 45, 45), (FX, FY, 40), (12, 130), 120000, (1, .95, .9), "key"); area((FX + 75, FY - 20, 45), (FX, FY, 40), (18, 130), 90000, (.60, .66, 1), "key"); area((FX - 8, FY - 110, 60), (FX, FY, 40), (5, 120), 26000, (1, 1, 1), "key")
if Q == 1 and A == "base":
    R3 = Matrix.Rotation(ROT, 3, "Z"); a = lambda p: ((p[0] * K + WP / 2), HP / 2 - (p[1] * SE + p[2] * CE) * K); O = a((WX, WY, WZ)); ux = a(Vector((WX, WY, WZ)) + R3 @ Vector((1, 0, 0))); uy = a(Vector((WX, WY, WZ)) + R3 @ Vector((0, 1, 0)))
    json.dump(dict(wafer=[ux[0]-O[0], ux[1]-O[1], uy[0]-O[0], uy[1]-O[1], O[0], O[1]], R=WR, p=P_, melt=[*a((FX, FY, MZ * FS)), 10.05 * FS * K, 10.05 * FS * K * SE], meltr=[21 * FS * K, 21 * FS * K * SE], boule0=a((FX, FY, 60)), die=a((PX_, PY_, (1.62 + 1.6) * PS)), ps=PS, head=a((0, 0, 0)), routes=[[[round(q, 1) for q in a(Vector((PX_, PY_, 1.62 * PS)) + R3 @ (Vector((x, y, 0)) * PS))] for x, y in r] for r in RT], k=K, se=SE, ce=CE), open(OUT / "silicon.json", "w"))
if not os.environ.get("META"): render(EXR / f"sil_{A}{os.environ.get('LV', '')}.exr")
