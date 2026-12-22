"""Contact nameplates and the square chip portrait. python scene_extras.py plates|logo [scale]"""
import sys; from parts3d import *
OUT = Path(__file__).resolve().parents[1] / "assets"; EXR = WORK / "exr"; A = sys.argv[1]; Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1; R90 = (math.pi / 2, 0, 0)
def plates():
    """Two engraved control-panel plates, each with a jewelled pilot lamp. 1 unit = 1 px, 420 x 76 each."""
    WP, HP, D = 440, 184, 1500; reset(int(WP * 2.5 * Q), int(HP * 2.5 * Q), 160 if Q == 1 else 48, transparent=True, bounces=10); M = std(); P = lambda px, py, y=0: ((px - WP / 2) * (D + y) / D, y, (HP / 2 - py) * (D + y) / D); camera((0, -D, 0), (0, 0, 0), lens=36 * D / WP)
    def plate(poly, px, py, y0, y1, m, b=0, holes=()): o = prism(poly, 0, y1 - y0, m, b, 3, holes); o.rotation_euler = R90; c = P(px, py, y1); o.location = (c[0], (y0 + y1) / 2, c[2]); return o
    al = mat("pl", (.020, .021, .030), .85, .34); N, L = al.node_tree.nodes, al.node_tree.links; tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.02, 2, 2); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Detail"].default_value = 5; bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .06; bp.inputs["Distance"].default_value = .4; L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs["Vector"]); L.new(nz.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], N["Principled BSDF"].inputs["Normal"])
    for i, (py, col) in enumerate(((46, (1, .33, .035)), (138, (.36, .14, 1)))):
        plate(rrect(420, 72, 10), 220, py, -7, 0, al, 2.2); plate(rrect(408, 60, 6), 220, py, -7.5, -6.8, M["gold"], .15, [rrect(405.4, 57.4, 5)])
        for a in (23, 417):
            if a > 100: cyl(5, 0, 3, M["steel"], P(a - 6, py, -7), 1.2, 40, R90); cyl(2.5, 0, .3, M["plastic"], P(a - 6, py, -9.9), 0, 6, R90)
        c = P(48, py, -7); lathe([(13, 0), (18.5, 0), (18.5, 3), (16.5, 5.5), (14, 5.5), (13, 4)], M["gold"], 80, c, R90); g = lathe([(13.4 * math.sin(t), 9 * math.cos(t) + 2) for t in np.linspace(math.pi / 2, .001, 12)], mat(f"jw{i}", tuple(.25 * v + .05 for v in col), 0, .06, Coat_Weight=1, emit=(col, 3.2)), 24, c, R90, False); g.lightgroup = group(f"p{i}")
    world(1, grad=[(0, (.01, .01, .02)), (.45, (.02, .02, .04)), (.56, (.10, .09, .12)), (.75, (.03, .03, .06)), (1, (.01, .01, .02))], grp="key"); area((-260, -420, 360), (0, 0, 0), (420, 160), 6.5e6, (1, .94, .87), "key"); area((380, -260, 120), (0, 0, 0), (60, 320), 2.6e6, (.58, .62, 1), "key"); render(EXR / "plates.exr")
    L = layers(EXR / "plates.exr"); f = lambda z: film(bloom(z, 1.0, .10, (4, 12, 40)), 0, 1.16, 1.10); k = L["key"]; S = 2.5 * Q; b = f(k + .35 * (L["p0"] + L["p1"])); t = f(k + 1.5 * (L["p0"] + L["p1"])); al_ = L["alpha"]
    for i, n in enumerate(("email", "instagram")):
        r = np.s_[int((8 + 92 * i) * S):int((84 + 92 * i) * S), int(8 * S):int(432 * S)]; save(OUT / "raster" / f"plate-{n}.webp", b[r], al_[r], 88); c = np.clip((t - b) / np.maximum(1 - b, .05), 0, 1)[r] * al_[r][..., None]; q = c[:, :int(150 * S)]; y, x = np.mgrid[0:q.shape[0], 0:q.shape[1]].astype(np.float32); q = q * np.clip((150 * S - x) / (40 * S), 0, 1)[..., None]; c_, a_ = glow_rgba(np.clip(q, 0, 1)); a_[a_ < .012] = 0; save(OUT / "raster" / f"plate-{n}-lit.webp", c_, a_, 80)
    cv2.imwrite(str(WORK / "r" / "plates.png"), (t * al_[..., None] * 255)[..., ::-1])
def logo():
    s = reset(int(1024 * Q), int(1024 * Q), 200 if Q == 1 else 48); M = std(); bd = Board("lg", 46, 46, ppm=90)
    for sd in range(4):
        R = Matrix.Rotation(sd * math.pi / 2, 2)
        for i in range(15): u = i - 7; f = lambda x, y: tuple(R @ Vector((x, y))); bd.pad(*f(u * 1.5, 15.95), .95, 2.5, sd * math.pi / 2); k = 17.6 + (7 - abs(u)) * .34; e = u * 2.05; bd.trace([f(u * 1.5, 15.95), f(u * 1.5, k), f(e, k + abs(e - u * 1.5)), f(e, 30)], .36)
    uvplane(46, 46, bd.material()); drm = mat("dr", (1, .62, .22), 1, .22, emit=((1, .33, .05), .75)); chip(M, dr=drm); world(.12, (.45, .5, .8))
    area((-40, 30, 48), (0, 0, 0), (34, 24), 24000, (1, .90, .80)); area((40, 30, 30), (0, 0, 0), (10, 50), 14000, (.60, .62, 1)); area((6, -4, 110), (0, 0, 0), (26, 26), 12000, (1, .96, .92)); area((10, -60, 26), (0, 0, 0), (50, 10), 9000, (1, .62, .35)); camera((0, 0, 170), (0, 0, 0), lens=36 * 170 / 41); render(EXR / "logo.exr")
    L = layers(EXR / "logo.exr"); save(OUT / "chip-logo.png", film(bloom(L[""], 1, .10, (3, 10, 34)), .05, 1.18, 1.10))
{"plates": plates, "logo": logo}[A]()
