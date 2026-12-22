"""Quantum computing panel as hardware: a dilution refrigerator beside a control panel. World units are SVG px; panel face is y=0, camera on -y.
python scene_qubits.py [scale]"""
import sys; from parts3d import *
OUT = Path(__file__).resolve().parents[1] / "assets" / "raster"; EXR = WORK / "exr"; Q = float(sys.argv[1]) if len(sys.argv) > 1 else 1; WP, HP, D = 1200, 690, 2600
reset(int(1800 * Q), int(1035 * Q), int(os.environ.get("SPP", 112 if Q == 1 else 48)), transparent=False, bounces=10); M = std(); R90 = (math.pi / 2, 0, 0)
P = lambda px, py, y=0: ((px - WP / 2) * (D + y) / D, y, (HP / 2 - py) * (D + y) / D)
camera((0, -D, 0), (0, 0, 0), lens=36 * D / WP); AMB, VIO, ICE_ = (1, .34, .04), (.34, .14, 1), (.18, .42, 1)
def em(name, col, p): return mat(name, (0, 0, 0), 0, 1, emit=(col, p))
def lg(o, g): o.lightgroup = group(g); return o
def disc(r, y0, y1, m, px, py, b=0, n=64): return cyl(r, 0, y1 - y0, m, P(px, py, y1), b, n, R90)       # cylinder facing the viewer, from depth y0 (front) to y1
def plate(poly, px, py, y0, y1, m, b=0, holes=()):                              # extruded outline facing the viewer
    o = prism(poly, 0, y1 - y0, m, b, 3, holes); o.rotation_euler = R90; c = P(px, py, y1); o.location = (c[0], (y0 + y1) / 2, c[2]); return o
M["gold"] = rough_var(mat("gold2", (1, .66, .27), 1, .22, bump=(.35, .02, 5)), .15, .30, .02, 5); M["cop"] = rough_var(mat("cop", (.94, .46, .26), 1, .24), .16, .32, .05); M["steel"] = rough_var(mat("steel2", (.66, .67, .70), 1, .2), .12, .28, .05); M["silver"] = mat("silver", (.80, .81, .84), 1, .2); M["blue"] = mat("bluejk", (.03, .07, .20), 0, .3, Coat_Weight=.5)

# ---------------------------------------------------------------- wall and control panel
wall = rough_var(mat("wall", (.0040, .0042, .0068), 0, .6, bump=(.02, .05, 8), Specular_IOR_Level=.10), .5, .7, .01); o = box((2600, 20, 1700), (0, 34, 0), wall)
al = mat("panel", (.0165, .0172, .0245), .82, .36); N, L = al.node_tree.nodes, al.node_tree.links; tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.012, 1, 1.6); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Detail"].default_value = 5; bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .05; bp.inputs["Distance"].default_value = .5; L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs["Vector"]); L.new(nz.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], N["Principled BSDF"].inputs["Normal"])       # brushed
x0, x1, y0, y1 = 346, 1184, 116, 676; plate(rrect(x1 - x0, y1 - y0, 12), (x0 + x1) / 2, (y0 + y1) / 2, 0, 12, al, 1.6)
def screw(px, py, r=6, y=0): disc(r, y - r * .55, y + .5, M["steel"], px, py, r * .28, 40); disc(r * .5, y - r * .58, y - r * .5, M["plastic"], px, py, 0, 6)
for a in (x0 + 17, x1 - 17):
    for b in (y0 + 17, y1 - 17): screw(a, b)

# ---------------------------------------------------------------- the circuit
ys = [204, 274, 344]; xa, xb = 500, 892; gx = [566, 668, 770]; mx = 852; yl = -16
def coax(pts, r=3.4, m=None): return tube(pts, r, m or M["cop"], res=6)
def sma(px, py, y=yl, k=1, s=1):                                                # connector, axis along x; k=+1 mates to the right
    for off, rr, ln, n in ((0, 6.2, 9, 6), (9, 4.8, 6, 40), (15, 5.4, 3, 40)): cyl(rr * s, 0, ln * s, M["gold"], P(px + k * off * s, py, y), .6, n, (0, k * math.pi / 2, 0))
for py in ys:
    coax([P(xa + 6, py, yl), P(xb, py, yl)]); sma(xa + 18, py, k=-1); sma(xb - 12, py, k=1)
    for q in (612, 712, 812): box((7, 12, 14), P(q, py, -7), M["anodk"] if "anodk" in M else M.setdefault("anodk", mat("anodk", (.02, .02, .028), .8, .35)), 1.2)
def gate(px, py, s, col, g, face):                                              # milled gold module with a dark lid and a light-pipe seam
    box((2 * s, 30, 2 * s), P(px, py, -17), M["gold"], 3.2, 4); sm = plate(rrect(2 * s - 6, 2 * s - 6, 5), px, py, -33.0, -31, em("e" + g, col, 7), 0, [rrect(2 * s - 9.5, 2 * s - 9.5, 4)]); lg(sm, g); plate(rrect(2 * s - 10.5, 2 * s - 10.5, 4), px, py, -34, -31, M["epoxy"], .7)
    for a in (-1, 1):
        for b in (-1, 1): disc(1.7, -34.8, -33.6, M["steel"], px + a * (s - 9.5), py + b * (s - 9.5), .3, 24)
    for k in (-1, 1): sma(px + k * (s - 1), py, k=k, s=.8)
    face(px, py)
def word(px, py, s, size, m, y=-34.3): o = text(s, FONT7, size, .9, m, (0, 0, 0), R90, .12, "CENTER"); c = P(px, py, y); o.location = (c[0], c[1], c[2] - size * .20); return o
ivory = mat("ivory", (.80, .77, .68), 0, .45); gate(gx[0], ys[0], 27, AMB, "gH", lambda a, b: word(a, b, "H", 60, ivory))
vm = rough_var(mat("vio", (.17, .085, .46), .95, .3), .2, .36, .08)
for i, (px, a, b) in enumerate(((gx[1], 0, 1), (gx[2], 1, 2))):
    g = f"gC{i}"; tube([P(px, ys[a], -20), P(px, ys[b], -20)], 3.0, vm, res=6); disc(24, -30, 0, vm, px, ys[b], 2.6, 96); lg(lathe([(18.6, 0), (20.2, 0)], em("e" + g, VIO, 10), 96, P(px, ys[b], -30.3), R90, False), g); disc(18, -32, -29, M["epoxy"], px, ys[b], .8, 96)
    for sz in ((23, 1, 3.6), (3.6, 1, 23)): box(sz, P(px, ys[b], -32.2), ivory, .4, 2)
    disc(12.5, -18, 0, M["anodk"], px, ys[a], 1.5, 64); s = lathe([(9.6 * math.sin(t), 9.6 * math.cos(t)) for t in np.linspace(0, math.pi, 25)], mat("bead" + g, (.62, .48, 1), 0, .03, Transmission_Weight=.9, IOR=1.5), 64, P(px, ys[a], -25)); c = lathe([(4.6 * math.sin(t), 4.6 * math.cos(t)) for t in np.linspace(0, math.pi, 15)], em("c" + g, VIO, 14), 32, P(px, ys[a], -25)); lg(c, g)
# analog meters
S_ = cairo.ImageSurface(cairo.FORMAT_RGB24, 512, 512); c = cairo.Context(S_); c.set_source_rgb(.93, .88, .74); c.paint(); c.set_source_rgb(.10, .09, .08); c.translate(256, 256 + 95); c.set_line_width(7); c.arc(0, 0, 190, math.radians(-135), math.radians(-45)); c.stroke()
for i in range(11):
    a = math.radians(-135 + 9 * i); l = 34 if i % 5 == 0 else 20; c.set_line_width(8 if i % 5 == 0 else 5); c.move_to(190 * math.cos(a), 190 * math.sin(a)); c.line_to((190 + l) * math.cos(a), (190 + l) * math.sin(a)); c.stroke()
c.set_source_rgb(.75, .12, .06); c.set_line_width(15); c.arc(0, 0, 176, math.radians(-70), math.radians(-45)); c.stroke(); S_.flush(); a = np.frombuffer(S_.get_data(), np.uint8).reshape(512, 512, 4)[..., :3]; cv2.imwrite(str(TEX / "dial.png"), a)
dm = mat("dial", (1, 1, 1), 0, .7); N, L = dm.node_tree.nodes, dm.node_tree.links; ti = N.new("ShaderNodeTexImage"); ti.image = image(TEX / "dial.png"); L.new(ti.outputs[0], N["Principled BSDF"].inputs["Base Color"]); dl = mat("diall", (0, 0, 0), 0, 1, emit=((1, 1, 1), 1)); N, L = dl.node_tree.nodes, dl.node_tree.links; ti = N.new("ShaderNodeTexImage"); ti.image = image(TEX / "dial.png"); mu = N.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1; mu.inputs[7].default_value = (.40, .70, 1.15, 1); L.new(ti.outputs[0], mu.inputs[6]); L.new(mu.outputs[2], N["Principled BSDF"].inputs["Emission Color"])
for i, py in enumerate(ys):
    box((56, 24, 56), P(mx, py, -12), M["epoxy"], 3.5, 4); plate(rrect(56, 56, 6), mx, py, -30, -24, M["plastic"], 1.6, [rrect(45, 45, 3)]); o = uvplane(45, 45, dm); o.rotation_euler = R90; o.location = P(mx, py, -24.4); o = uvplane(45, 45, dl); o.rotation_euler = R90; o.location = P(mx, py, -24.41); o.visible_camera = True; o.visible_shadow = False; lg(o, "mt")
    N, L = dl.node_tree.nodes, dl.node_tree.links
    if i == 0: tb = N.new("ShaderNodeBsdfTransparent"); ad = N.new("ShaderNodeAddShader"); L.new(N["Principled BSDF"].outputs[0], ad.inputs[0]); L.new(tb.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], N["Material Output"].inputs[0]); N["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
    plate([(-22.5, -22.5), (22.5, -22.5), (22.5, -11.5), (9, -11.5), (6.5, -8), (-6.5, -8), (-9, -11.5), (-22.5, -11.5)], mx, py, -27.5, -24.6, M["plastic"], .5); disc(3.4, -29.5, -27, M["steel"], mx, py + 10, .5, 40)
    gm = mat(f"mg{i}", (1, 1, 1), 0, .01, Transmission_Weight=1, IOR=1.15, Specular_IOR_Level=.5); box((46, 1.2, 46), P(mx, py, -29.4), gm)
coax([P(mx, 374, -12), P(mx, 440, -12), P(mx, 468, -8)], 4.2, M["cop"]); disc(8, -20, 0, M["gold"], mx, 378, 1.2, 6)

# ---------------------------------------------------------------- eight discharge tubes: the outcome histogram
bx, by, pitch = 938, 352, 29; gt = mat("tubeglass", (.96, .98, 1), 0, .0, Transmission_Weight=1, IOR=1.5); gt.node_tree.nodes["Principled BSDF"].inputs["Thin Wall"].default_value = True
box((8 * pitch + 14, 30, 16), P(bx + 3.5 * pitch + 11, by + 8, -14), M["anodk"], 2.5, 3); box((8 * pitch + 6, 1, 1.6), P(bx + 3.5 * pitch + 11, by + 2.5, -29.4), M["gold"], .2)
for i in range(8):
    c = P(bx + i * pitch + 11, by, -16); cyl(8.6, 0, 9, M["epoxy"], c, 1, 40); cyl(9.0, 8.2, 10, M["gold"], c, .3, 40); h = 168; prof = [(7.6, 8), (7.6, h - 7)] + [(7.6 * math.cos(t), h - 7 + 7.6 * math.sin(t)) for t in np.linspace(.15, 1.45, 8)] + [(1.6, h + 2.5), (.01, h + 5.5)]; lathe(prof, gt, 48, c)
    cyl(.8, 8, h - 4, M["silver"], c, 0, 12); lathe([(4.9, 12), (4.9, h - 14)], mat(f"mesh{i}", (.5, .5, .55), 1, .3, Alpha=.10), 24, c)
    if i in (0, 7): lg(cyl(4.1, 9.5, 150, em(f"gas{i}", (.20, .46, 1), 7.5), c, 3, 32), "bars")

# ---------------------------------------------------------------- display module
cx0, cy0, cw, ch = 634, 462, 522, 168; plate(rrect(cw + 22, ch + 22, 9), cx0 + cw / 2, cy0 + ch / 2, -13, 0, M["anodk"], 2.4, [rrect(cw - 4, ch - 4, 4)]); plate(rrect(cw + 2, ch + 2, 5), cx0 + cw / 2, cy0 + ch / 2, -13.6, -11, M["steel"], .7, [rrect(cw - 3, ch - 3, 4)])
gl = mat("vfd", (.0035, .0042, .0072), 0, .035, Coat_Weight=1, Coat_Roughness=.02); o = uvplane(cw, ch, gl); o.rotation_euler = R90; o.location = P(cx0 + cw / 2, cy0 + ch / 2, -7.5)
for a in (-1, 1):
    for b in (-1, 1): screw(cx0 + cw / 2 + a * (cw / 2 + 5), cy0 + ch / 2 + b * (ch / 2 + 5), 3.2, -13)

# ---------------------------------------------------------------- Bloch sphere: crystal ball on a brass ring stand
sx, sy, R = 470, 536, 80; c = P(sx, sy, -96); sg = mat("ball", (.90, .89, 1), 0, 0, Transmission_Weight=1, IOR=1.62); sg.node_tree.nodes["Principled BSDF"].inputs["Thin Wall"].default_value = True; lathe([(R * math.sin(t), R * math.cos(t)) for t in np.linspace(0, math.pi, 97)], sg, 160, c)
ring = lambda r, rot, z=0: (lambda q: q)(tube([(r * math.cos(t), r * math.sin(t), 0) for t in np.linspace(0, 2 * math.pi, 97)[:-1]], .75, M["gold"], cyc=True, res=3)); tilt = math.radians(16)
for r_, z in ((R * .955, 0), (R * .955 * .80, R * .955 * .60), (R * .955 * .80, -R * .955 * .60)): o = ring(r_, 0); o.rotation_euler = (tilt, 0, 0); o.location = Vector(c) + Vector((0, -z * math.sin(tilt), z * math.cos(tilt)))
for a in (20, 80, 140): o = ring(R * .955, 0); o.rotation_euler = (Matrix.Rotation(tilt, 3, "X") @ Matrix.Rotation(math.radians(a), 3, "Z") @ Matrix.Rotation(math.pi / 2, 3, "X")).to_euler(); o.location = c
disc_ = lathe([(33, -3), (37, -1.5), (39, 2.5), (37.4, 4), (34.5, 1), (32, -1.5), (33, -3)], M["gold"], 96, (c[0], c[1], c[2] - R + 5)); cyl(5, -16, -3, M["gold"], (c[0], c[1], c[2] - R + 2), .8); cyl(30, -22, -15, M["gold"], (c[0], c[1], c[2] - R + 2), 2, 96); box((92, 90, 5), (c[0], c[1] + 40, c[2] - R - 22.5), M["anodk"], 1.5)

# ---------------------------------------------------------------- dilution refrigerator, tipped 10 degrees towards us
old = set(bpy.data.objects); rn = random.Random(8); Zs = [150, 76, -4, -74, -138]; Rs = [104, 93, 81, 71, 61]; cx = 190; lines = []
for z, r in zip(Zs, Rs):
    o = cyl(r, z - 3, z + 3, M["gold"], b=1.0, n=160)
    for k in range(int(r / 4)): a = k / int(r / 4) * 6.283; cyl(1.5, 3, 4.4, M["steel"], ((r - 5) * math.cos(a), (r - 5) * math.sin(a), z), .3, 6)
    for k in range(26):                                                         # connectors bristling through every plate
        a, q = rn.uniform(0, 6.283), rn.uniform(.24, .80) * r; cyl(2.1, 2, 7, M["gold"], (q * math.cos(a), q * math.sin(a), z), .3, 6); cyl(1.5, 6, 10, M["silver"], (q * math.cos(a), q * math.sin(a), z), .2, 12)
for i in range(4):
    z1, z0, r = Zs[i], Zs[i + 1], Rs[i + 1] - 9
    for k in range(6): a = k * math.pi / 3 + .3 + i * .12; q = (r * math.cos(a), r * math.sin(a), 0); cyl(2.5, z0 + 3, z1 - 3, M["steel"], q, n=24); cyl(4.2, z0 + 3, z0 + 9, M["gold"], q, .6, 32); cyl(4.2, z1 - 9, z1 - 3, M["gold"], q, .6, 32)
    n = 22                                                                      # coax, each with a stress-relief bend
    for k in range(n):
        a = k / n * 6.283 + rn.uniform(-.05, .05); q = r * rn.choice([.50, .66, .82]); xh, yh = q * math.cos(a), q * math.sin(a); tx, ty = -math.sin(a), math.cos(a); amp = rn.choice([3.5, 6, 8.5]); hgt = z1 - z0; nb = rn.choice([1, 1.5, 2]); pts = []
        for t in np.linspace(0, 1, 22): e = min(1, 6 * t, 6 * (1 - t)); w = amp * math.sin(t * nb * 2 * math.pi) * e; pts.append((xh + tx * w, yh + ty * w, z1 - 3 - t * (hgt - 6)))
        tube(pts, 1.15, rn.choice([M["cop"], M["silver"], M["cop"], M["blue"]]), res=3); cyl(2.3, z1 - 13, z1 - 3, M["gold"], (xh, yh, 0), .3, 6); cyl(2.3, z0 + 3, z0 + 11, M["gold"], (xh, yh, 0), .3, 6)
        if i in (1, 2, 3): box((5.2, 5.2, 11), (xh, yh, z1 - 19), M["steel"] if k % 3 else M["gold"], .7, 2, (0, 0, a))
        if yh < -q * .55 and len(lines) < 14 and k % 2 == 0: lines.append((i, pts))
cyl(17, Zs[1] + 3, Zs[0] - 3, M["steel"], n=64); cyl(20, Zs[1] + 3, Zs[1] + 16, M["cop"], b=1.5); cyl(20, Zs[2] + 3, Zs[2] + 30, M["cop"], b=2); cyl(13, Zs[2] + 30, Zs[1] - 3, M["steel"])
cyl(25, Zs[3] + 3, Zs[3] + 40, M["gold"], b=3, n=96); cyl(15, Zs[3] + 40, Zs[2] - 3, M["steel"]); hx = [(16 * math.cos(t), 16 * math.sin(t), Zs[4] + 6 + (Zs[3] - Zs[4] - 12) * t / 56.5) for t in np.linspace(0, 56.5, 300)]; tube(hx, 2.4, M["silver"], res=4)
cyl(23, Zs[4] - 32, Zs[4] - 3, M["gold"], b=3, n=96); cyl(9, Zs[4] - 60, Zs[4] - 32, M["cop"], b=1)
for k in range(3): a = 1.1 + k * 2.1; cyl(4.6, Zs[0] + 3, 420, M["steel"], (52 * math.cos(a), 52 * math.sin(a), 0), n=32)
for k in range(9): a = k * .698 + .2; cyl(1.3, Zs[0] + 3, 420, M["cop"] if k % 2 else M["silver"], (74 * math.cos(a), 74 * math.sin(a), 0), n=12)
bpy.context.view_layer.update(); hub = Vector(P(cx, 345, -150)); T = Matrix.Translation(hub) @ Matrix.Rotation(math.radians(10), 4, "X")
for o in set(bpy.data.objects) - old: o.matrix_world = T @ o.matrix_world
W3 = [[tuple(T @ Vector(p)) for p in pts] for _, pts in lines]
# sample holder: gold frame facing us with the DR chip
qx, qy, s = 192, 578, 38; Y = -165; plate(rrect(2 * s, 2 * s, 5), qx, qy, Y - 10, Y, M["gold"], 1.6, [rrect(2 * s - 22, 2 * s - 22, 3)]); plate(rrect(2 * s - 20, 2 * s - 20, 2), qx, qy, Y - 5, Y, M["epoxy"]); plate(rrect(40, 40, 1.5), qx, qy, Y - 8.5, Y - 4, M["ceramic"], .5); plate(rrect(33, 33, 1), qx, qy, Y - 9.1, Y - 8.4, M["gold"], .1, [rrect(28, 28, .5)])
for a in (-1, 1):
    for b in (-1, 1): disc(2.2, Y - 11.4, Y - 9.5, M["steel"], qx + a * (s - 5.5), qy + b * (s - 5.5), .4, 6)
for k in range(9):
    for q in range(4): u = (k - 4) * 2.9; c_, s_ = [(1, 0), (0, 1), (-1, 0), (0, -1)][q]; X, Z = u * c_ - 23.5 * s_, u * s_ + 23.5 * c_; box((1.1 if q % 2 == 0 else 5.5, .8, 5.5 if q % 2 == 0 else 1.1), P(qx + X, qy - Z, Y - 6.4), M["gold"])
for k in range(7):
    u = (k - 3) * 8.4; p0 = T @ Vector((u * 1.4, -14, Zs[4] - 4)); e = Vector(P(qx + u, qy - s + 1, Y - 5)); tube([tuple(p0), tuple(p0 + Vector((0, -8, -22))), tuple(e + Vector((0, 0, 24))), tuple(e)], 1.25, M["cop"], True, res=4); cyl(2.6, 0, 9, M["gold"], tuple(e), .3, 6)
drm = mat("dr", (1, .62, .22), 1, .22, emit=((1, .33, .05), 2.0))
for o in dr3d(23, 0, .8, drm, b=.12): o.rotation_euler = R90; o.location = P(qx, qy, Y - 9.4); lg(o, "dr")

world(1, grad=[(0, (.004, .004, .010)), (.40, (.012, .012, .026)), (.56, (.060, .055, .085)), (.75, (.020, .020, .045)), (1, (.008, .008, .02))], grp="key")
area((-700, -900, 900), (100, 0, -40), (900, 420), 3.6e7, (1, .94, .87), "key"); area((900, -700, 500), (200, 0, 0), (180, 900), 2.2e7, (.56, .62, 1), "key"); area((-900, -300, 0), (-400, -100, 0), (120, 900), 0.45e7, (1, .74, .48), "key"); area((-80, -420, 720), (-400, -150, 0), (420, 60), 0.5e7, (.95, .9, 1), "key"); area((150, -1500, -700), (0, 0, 0), (1400, 200), 0.8e7, (.6, .55, 1), "key")
if Q == 1 or os.environ.get("META"):
    pr = lambda q: [(round(a, 1), round(b, 1)) for a, b in project(q, WP, HP)]; json.dump(dict(lines=[pr(p) for p in W3], plates=pr([tuple(T @ Vector((-r, 0, z))) for z, r in zip(Zs, Rs)]), dr=[qx, qy]), open(OUT / "qubits.json", "w"))
if not os.environ.get("META"): render(EXR / "qubits.exr")
