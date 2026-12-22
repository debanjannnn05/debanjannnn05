"""Banner: the DR board floating in space (board), and the name cut from metal (title). python scene_banner.py board|title [scale]"""
import sys; from parts3d import *
OUT = Path(__file__).resolve().parents[1] / "assets" / "raster"; EXR = WORK / "exr"; Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1
CX, CY, K = 905, 392, 8.2                                                       # chip centre on the panel and px per mm

def hull(p):
    from shapely.geometry import MultiPoint; return [(round(x, 1), round(y, 1)) for x, y in MultiPoint(p).convex_hull.exterior.coords]

def board():
    s = reset(int(1800 * Q), int(750 * Q), 220 if Q == 1 else 80); M = std(); B = 70; bd = Board("ban", B, B, ppm=64); H = 14; r = random.Random(11); el, az = math.radians(32), math.radians(32)
    R = lambda p, k: tuple(Matrix.Rotation(k * math.pi / 2, 2) @ Vector(p)); routes = []
    for sd in range(4):
        for i in range(15):
            u = i - 7; x = u * 1.5; bd.pad(*R((x, H + 1.95), sd), .95, 2.5, sd * math.pi / 2); lane = abs(u); k = H + 3.3 + (7 - lane) * .46; e = u * (2.5 if sd in (0, 2) else 2.35); y1 = k + abs(e - x)
            end = {0: 34, 1: 34, 2: 31.2, 3: 30.6}[sd] - (i % 3) * 1.3 * (sd != 1); pts = [R(p, sd) for p in ((x, H + 1.95), (x, k), (e, y1), (e, max(end, y1 + .6)))]; bd.trace(pts, .34); bd.via(*pts[-1], .52, .25); routes.append(pts)
    for a in (-1, 1):                                                           # corners: mounting holes, then parts between the fan-outs
        for b in (-1, 1): bd.via(a * 31, b * 31, 2.5, 1.45)
    P = [("e", -25.6, 25.4, 3.0, 5.6), ("e", -25.8, 17.8, 2.4, 4.4), ("x", 24.6, 25.2, 0), ("i", 26.2, 18.6, 5.2, "4R7"), ("s", -25.4, -24.6, 0, "LM358"), ("i", 24.4, -25.2, 6.0, "100"), ("e", 17.6, -26.4, 2.4, 4.4)]
    for p in P:
        if p[0] == "e": ecap(M, p[1], p[2], p[3], p[4], bd)
        if p[0] == "x": crystal(M, p[1], p[2], p[3])
        if p[0] == "i": inductor(M, p[1], p[2], p[3], bd, p[4])
        if p[0] == "s": soic(M, p[1], p[2], p[3], 4, 3.9, 1.27, bd, p[4])
    for i, (x, y, a, k) in enumerate([(-19.6, 20.4, 0, "C"), (-19.6, 23.0, 0, "C"), (-19.6, 25.6, 0, "R"), (19.0, 20.2, 1, "C"), (21.8, 14.6, 1, "R"), (-20.0, -19.4, 1, "C"), (-23.0, -19.4, 1, "C"), (-26.0, -19.4, 1, "R"), (-29.0, -19.4, 1, "R"), (19.6, -19.2, 0, "C"), (19.6, -21.8, 0, "R"), (29.6, -19.2, 1, "C"), (32.0, -19.2, 1, "C"), (-18.4, -26.6, 1, "C"), (30.0, 12.4, 0, "R"), (-31.0, 12.6, 1, "C"), (31.4, 24.8, 1, "R")]): smd(M, x, y, a * math.pi / 2, k, 1, bd, r.choice(["103", "472", "0R0", "221"]))
    led(M, -31.6, -13.2, math.pi / 2, (1, .30, .03), 40, "dr", bd); led(M, -31.6, -8.6, math.pi / 2, (1, .30, .03), 40, "dr", bd)
    for x in np.arange(-26, 27, 3.25):
        for y in (-33.4, 33.4): bd.via(float(x), y, .4, .2)
    g = H + 5.2
    for a, b in ((-1, 1), (1, 1), (-1, -1), (1, -1)): bd.line([(a * g, b * (g - 2)), (a * g, b * g), (a * (g - 2), b * g)], .2)
    bd.label(-21.4, -29.4, "DR-1  REV A", 1.7, anchor=0, bold=True); bd.label(-21.4, -31.6, "EUTOPIA VENTURES", 1.25, anchor=0, bold=False); bd.label(24.6, 29.0, "Y1", 1.3, anchor=.5, bold=False); bd.label(-19.6, 28.0, "R12", 1.1, anchor=.5, bold=False)
    out = rrect(B, B, 3, 10); uvplane(B, B, bd.material(rough=.27), outline=out); prism(out, -1.6, -.02, M["fr4"], .06, 2); drm = mat("dr", (1, .62, .22), 1, .22, emit=((1, .33, .05), 1.1)); chip(M, dr=drm)
    for o in bpy.data.objects:
        if o.data and getattr(o.data, "materials", None) and drm.name in [m.name for m in o.data.materials if m]: o.lightgroup = group("dr")
    D = 300; T = Vector((0, 0, 1.5)); v = Vector((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    camera(T + v * D, T, lens=36 * D / (1200 / K), shift=((600 - CX) / 1200, (CY - 250) / 1200), fstop=36 * D / (1200 / K) / 1000 / 5.2, focus=(0, 0, 2)); sc = s.camera
    h = mat("holo", (0, 0, 0), 0, 1); n, L = h.node_tree.nodes, h.node_tree.links; ti = n.new("ShaderNodeTexImage"); ti.image = image(TEX / "holo_emit.png"); em = n.new("ShaderNodeEmission"); em.inputs[1].default_value = 9; L.new(ti.outputs[0], em.inputs[0]); tr = n.new("ShaderNodeBsdfTransparent"); ads = n.new("ShaderNodeAddShader"); L.new(em.outputs[0], ads.inputs[0]); L.new(tr.outputs[0], ads.inputs[1]); L.new(ads.outputs[0], n["Material Output"].inputs[0])
    pz = K * math.cos(el); z0, z1 = 1.5 + (CY - 322) / pz, 1.5 + (CY - 22) / pz; pl = uvplane(300 * .973 / K, z1 - z0, h); pl.location = (0, 0, (z0 + z1) / 2); pl.rotation_euler = (math.pi / 2, 0, -az); pl.visible_camera = False; pl.lightgroup = group("holo")
    point((0, 0, 12), 900, (.30, .58, 1), 3, "holo")
    f = lambda x, y, z: Matrix.Rotation(-az, 3, "Z") @ Vector((x, y, z))         # light positions in camera-facing axes: x right, y away
    world(.10, (.42, .46, .85), "key"); area(f(-70, 95, 60), (0, 0, 0), (90, 26), 90000, (.66, .66, 1), "key"); area(f(-95, -10, 62), (0, 0, 0), (40, 40), 64000, (1, .86, .72), "key"); area(f(90, 60, 30), (0, 0, 0), (16, 60), 40000, (1, .62, .34), "key"); area(f(20, -60, 90), (0, 0, 0), (30, 30), 16000, (1, .95, .9), "key")
    if Q == 1:
        pj = [project([(x, y, .02) for x, y in p], 1200, 500) for p in routes]; json.dump(dict(routes=[[(round(a, 1), round(b, 1)) for a, b in p] for p in pj], die=project([(x, y, 2.0) for x, y in ((-5.7, -5.7), (5.7, -5.7), (5.7, 5.7), (-5.7, 5.7))], 1200, 500), chip=hull(project([(a * 14.2, b * 14.2, z) for a in (-1, 1) for b in (-1, 1) for z in (.3, 2.9)], 1200, 500))), open(OUT / "banner.json", "w"))
    if os.environ.get("META"): return
    render(EXR / "banner.exr")

def title():
    """Type stands 1 unit = 1 SVG px so it lands exactly where the old lettering was."""
    reset(int(1000 * Q), int(480 * Q), 128 if Q == 1 else 48); w, h = 625, 300                  # crop of the panel: x 20..645, y 90..390
    M = std(); a = rough_var(mat("plat", (.93, .90, .85), 1, .3, bump=(1.2, .012, 2)), .24, .34, .02, 6); g = rough_var(mat("au", (1, .60, .19), 1, .3, bump=(1.2, .012, 2)), .22, .32, .02, 6)
    X = lambda x: x - 20 - w / 2; Y = lambda y: h / 2 - (y - 90)
    def word(t, x0, x1, base, m):                                              # fit the glyphs to the old lettering: cap height 73, flush with x0..x1
        o = text(t, FONT7, 100, 11, m, b=1.35, seg=4); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); c = np.array([v.co for v in me.vertices]); lo, hi = c.min(0), c.max(0)
        sx, sy = (x1 - x0) / (hi[0] - lo[0]), 74.5 / (hi[1] - lo[1]); o.scale = (sx, sy, 1); o.location = (X(x0) - lo[0] * sx, Y(base) - .75 - lo[1] * sy, 0)
    word("DEBANJAN", 56, 597, 208, a); word("ROY", 56, 261, 304, g)
    camera((60, -40, 1500), (0, 0, 0), lens=36 * 1502 / w); bpy.context.scene.camera.rotation_euler = (0, 0, 0); cd = bpy.context.scene.camera.data; cd.shift_x = -60 / w; cd.shift_y = 40 / w
    world(1, grad=[(0, (.012, .014, .035)), (.44, (.03, .03, .06)), (.55, (.30, .26, .30)), (.72, (.06, .06, .12)), (1, (.10, .10, .13))], grp="key")
    area((-260, 330, 900), (-100, 60, 0), (760, 420), 9.0e6, (1, .96, .90), "key"); area((300, -60, 1000), (100, 0, 0), (500, 300), 1.6e6, (.80, .84, 1), "key"); area((900, 60, 300), (150, 0, 0), (160, 700), 1.3e7, (.34, .58, 1), "key"); area((0, -900, 260), (0, 0, 0), (1200, 120), 7.0e6, (.60, .42, 1), "key"); area((-900, 200, 200), (-150, 0, 0), (120, 600), 6.0e6, (1, .68, .4), "key")
    render(EXR / "title.exr")
{"board": board, "title": title}[sys.argv[1]]()
