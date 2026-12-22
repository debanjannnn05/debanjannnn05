"""Electronics parts: die artwork, circuit board textures, ceramic quad flat pack with bond wires, small components."""
from lib3d import *
import cairocffi as cairo
from pathlib import Path
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union
TEX = WORK / "tex"
for _f in ("cp700.ttf", "cp500.ttf", "jm500.ttf", "holo_emit.png"):              # fonts for engraved text, unpacked on first use
    if not (TEX / _f).exists():
        import zipfile; (TEX / _f).write_bytes(zipfile.ZipFile(ROOT / "tools" / "layers.zip").read("src/" + _f))
FONT7, FONT5, MONO = TEX / "cp700.ttf", TEX / "cp500.ttf", TEX / "jm500.ttf"
D_ = [[(0, 0), (34, 0), (54, 20), (54, 60), (34, 80), (0, 80), (0, 0)]]
R_ = [[(74, 80), (74, 0), (110, 0), (126, 16), (126, 32), (110, 48), (74, 48)], [(102, 48), (128, 80)]]
VIAS = [(0, 0), (0, 80), (74, 80), (128, 80)]

def dr_polys(w=11, ring=True):
    """DR monogram as filled outlines in a 128 x 80 box, y down."""
    g = unary_union([LineString(p).buffer(w / 2, cap_style="round", join_style="mitre") for p in D_ + R_])
    if ring:
        g = unary_union([g] + [Point(v).buffer(11) for v in VIAS]); g = g.difference(unary_union([Point(v).buffer(5.6) for v in VIAS]))
    return [g] if g.geom_type == "Polygon" else list(g.geoms)

def dr3d(size, z, depth, m, loc=(0, 0), b=.0, w=11):
    s = size / 128; f = lambda ring: [((x - 64) * s, -(y - 40) * s) for x, y in list(ring.coords)[:-1]]
    return [prism(f(p.exterior), 0, depth, m, b, 2, [f(h) for h in p.interiors], (loc[0], loc[1], z)) for p in dr_polys(w)]

# ---------------------------------------------------------------- die artwork
def die_art(n=2048, seed=7, clear=(.66, .47)):
    p = TEX / "die_col.png"
    if p.exists(): return
    r = np.random.default_rng(seed); C = np.zeros((n, n, 3), np.float32) + np.array([.10, .085, .12], np.float32); H = np.zeros((n, n), np.float32)
    cool = [np.array(c, np.float32) for c in ([.36, .30, .56], [.27, .33, .55], [.24, .42, .52], [.46, .34, .54])]        # memories: thin-film violets and blues
    warm = [np.array(c, np.float32) for c in ([.60, .40, .30], [.66, .50, .32], [.56, .36, .42], [.48, .42, .40])]        # logic: copper, gold, rose
    yy, xx = np.mgrid[0:n, 0:n]
    low = cv2.resize(r.random((9, 9), np.float32), (n, n), interpolation=cv2.INTER_CUBIC)
    def sram(x, y, w, h, c):
        s = np.s_[y:y+h, x:x+w]; bw, bh = r.choice([44, 60, 76]), r.choice([56, 84, 120]); u, v = xx[s] - x, yy[s] - y
        t = 1 + .10 * np.sin(v * 2.1) + .07 * np.sin(u * 1.25); bank = r.random((h // bh + 2, w // bw + 2), np.float32)[v // bh, u // bw] * .16; g = ((u % bw) < 5) | ((v % bh) < 6)
        C[s] = (c * (.86 + bank)[..., None]) * t[..., None]; C[s][g] = c * .42 + .10; H[s] = .5 + .1 * t; H[s][g] = .2
    def logic(x, y, w, h, c, c2):
        s = np.s_[y:y+h, x:x+w]; rows = h // 5 + 1; q = r.random((rows, w // 3 + 1), np.float32); q = np.where(r.random(q.shape) < .5, np.roll(q, 1, 1), q); q = cv2.resize(q, (w, rows * 5), interpolation=cv2.INTER_NEAREST)[:h]
        k = np.clip((low[s] - .35) * 2 + .3 * (cv2.resize(r.random((max(2, h // 60), max(2, w // 60)), np.float32), (w, h), interpolation=cv2.INTER_CUBIC) - .5), 0, 1)[..., None]
        C[s] = (c * (1 - k) + c2 * k) * (.52 + .62 * q)[..., None]; C[s][(yy[s] - y) % 5 == 0] *= .72; H[s] = .3 + .35 * q
    def path(x, y, w, h, c):
        s = np.s_[y:y+h, x:x+w]; L = w if r.random() < .6 else h; b = np.repeat(r.random(L // 4 + 1, np.float32), 4)[:L]; b = np.tile(b[:max(16, L // 5)], 6)[:L]; g = np.broadcast_to(b[None, :], (h, L)) if L == w else np.broadcast_to(b[:, None], (L, w))
        C[s] = c * (.55 + .7 * g)[..., None]; H[s] = .3 + .4 * g
    def fill(x, y, w, h):
        g = 3; x, y, w, h = x + g, y + g, w - 2 * g, h - 2 * g
        if w < 10 or h < 10: return
        k = r.random(); big = w * h > 26000; j = r.uniform(.86, 1.12)
        if k < (.72 if big else .34): sram(x, y, w, h, cool[r.integers(4)] * j)
        elif k < .93: logic(x, y, w, h, warm[r.integers(4)] * j, warm[r.integers(4)] if r.random() < .7 else cool[r.integers(4)])
        else: path(x, y, w, h, warm[3] * j)
    def cut(x, y, w, h, d):
        if d == 0 or min(w, h) < 46 or (max(w, h) < 330 and r.random() < .16): return fill(x, y, w, h)
        q = r.uniform(.3, .7)
        if w > h * r.uniform(.8, 1.2): a = int(w * q); cut(x, y, a, h, d - 1); cut(x + a, y, w - a, h, d - 1)
        else: a = int(h * q); cut(x, y, w, a, d - 1); cut(x, y + a, w, h - a, d - 1)
    e = 96; m = n - 2 * e; cw, ch = m // 4, int(m * .30)                       # four mirrored cores top and bottom, like a real CPU
    cut(e, e, cw, ch, 7); core, hc = C[e:e+ch, e:e+cw].copy(), H[e:e+ch, e:e+cw].copy()
    for i in range(4):
        for j in (0, 1):
            f = (lambda a: a[:, ::-1] if i % 2 else a); g = (lambda a: a[::-1] if j else a); y = n - e - ch if j else e
            C[y:y+ch, e+i*cw:e+(i+1)*cw] = g(f(core)); H[y:y+ch, e+i*cw:e+(i+1)*cw] = g(f(hc))
    y0, y1 = e + ch, n - e - ch; cut(e, y0, m, y1 - y0, 7)
    for i in range(e, n - e, 58): C[e:n-e, i:i+4] = C[e:n-e, i:i+4] * .6 + np.array([.34, .24, .13]) * .5
    for i in range(e, n - e, 87): C[i:i+5, e:n-e] = C[i:i+5, e:n-e] * .6 + np.array([.34, .24, .13]) * .5
    cw, ch = int(n * clear[0] / 2), int(n * clear[1] / 2); c = n // 2; s = np.s_[c-ch:c+ch, c-cw:c+cw]     # quiet area under the monogram
    C[s] = np.array([.030, .024, .046]) * (1 + .25 * ((xx[s] % 12 < 2) | (yy[s] % 12 < 2)))[..., None]; H[s] = .1
    for t in (0, 14):
        for a, b in (((c-cw+t, c-ch+t), (c+cw-t, c-ch+t+5)), ((c-cw+t, c+ch-t-5), (c+cw-t, c+ch-t)), ((c-cw+t, c-ch+t), (c-cw+t+5, c+ch-t)), ((c+cw-t-5, c-ch+t), (c+cw-t, c+ch-t))): cv2.rectangle(C, a, b, (.78, .40, .20), -1)
    C[:e-14] = C[-e+14:] = [.05, .05, .07]; C[:, :e-14] = C[:, -e+14:] = [.05, .05, .07]; pad = np.zeros((n, n), np.float32); k = 15
    for i in range(k):                                                         # bond pads on the edge
        u = int(n / 2 + (i - (k - 1) / 2) * (n - 2 * e) / k)
        for x, y in ((u, 44), (u, n - 44), (44, u), (n - 44, u)): cv2.rectangle(pad, (x - 26, y - 26), (x + 26, y + 26), 1, -1); cv2.rectangle(C, (x - 26, y - 26), (x + 26, y + 26), (.8, .8, .82), -1); H[y-26:y+26, x-26:x+26] = .8
    for t in (6, 14): cv2.rectangle(C, (t, t), (n - t, n - t), (.5, .44, .3), 3)
    C = np.clip(C, 0, 1); cv2.imwrite(str(p), (C[..., ::-1] * 255).astype(np.uint8)); cv2.imwrite(str(TEX / "die_h.png"), (np.clip(H, 0, 1) * 255).astype(np.uint8)); cv2.imwrite(str(TEX / "die_pad.png"), (pad * 255).astype(np.uint8))

def die_mat(thin=380, sat=1.0):
    die_art(); m = mat("die", metal=.72, rough=.27); n, L = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
    ti = lambda f, lin: (lambda q: (setattr(q, "image", image(TEX / f, lin)), q)[1])(n.new("ShaderNodeTexImage"))
    c, h = ti("die_col.png", False), ti("die_h.png", True); L.new(c.outputs[0], b.inputs["Base Color"]); bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .12; bp.inputs["Distance"].default_value = .02; L.new(h.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    mr = n.new("ShaderNodeMapRange"); mr.inputs[3].default_value = thin * .72; mr.inputs[4].default_value = thin * 1.35; L.new(h.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], b.inputs["Thin Film Thickness"]); b.inputs["Thin Film IOR"].default_value = 1.46
    return m

# ---------------------------------------------------------------- the DR chip: ceramic quad flat pack, open cavity
def chip(M, S=28, n=15, pitch=1.5, die=11.5, seat=.35, dr=None, emptycav=False, wires=True, lead=2.6):
    """Centred on the origin, board surface at z=0. Returns z of the die surface."""
    z0, z1 = seat, seat + 2.5; cav, ring = S * .62, S * .72; o = []
    prism(rrect(S, S, .5, cut=2.4), z0, z0 + 1.15, M["ceramic"], .12); hole = rrect(cav + .7, cav + .7, .5)
    prism(rrect(S - .5, S - .5, .5, cut=2.3), z0 + 1.15, z1, M["ceramic"], .16, holes=[hole])
    prism(rrect(ring + 1.5, ring + 1.5, .6), z1 - .01, z1 + .07, M["gold"], .025, 2, holes=[rrect(ring - 1.1, ring - 1.1, .5)])         # seal ring
    zs = z0 + 1.18                                                              # bond shelf, then the die pad
    prism(rrect(cav + 1, cav + 1, .3), zs - .02, zs, M["ceramic"], holes=[rrect(die + 1.9, die + 1.9, .2)]); zf = zs - .55; uvplane(die + 2.2, die + 2.2, M["gold"], zf + .01)
    zd = zf + .62
    if not emptycav:
        box((die, die, .6), (0, 0, zf + .3), M.setdefault("si", mat("si", (.16, .165, .19), 1, .16)), .03, 2); uvplane(die - .04, die - .04, M.setdefault("die", die_mat()), zd + .004)
        if dr: box((die * .655, die * .465, .03), (0, 0, zd + .012), M.setdefault('polyimide', mat('polyimide', (.012, .008, .022), 0, .32, bump=(6, .03, 3))), .01, 1); [setattr(o, 'location', o.location) for o in dr3d(die * .46, zd + .03, .08, dr, b=.02)]
    fan = []; wr = []
    for i in range(n):
        u = (i - (n - 1) / 2); a = u * (die * .905) / n; f0 = u * (cav - 2.0) / n; f1 = u * (cav - .4) / n
        for s in range(4):
            R = Matrix.Rotation(s * math.pi / 2, 3, "Z"); T = lambda x, y, z: tuple(R @ Vector((x, y, z)))
            q = [T(f0 - .27, die / 2 + 1.05, zs + .015), T(f0 + .27, die / 2 + 1.05, zs + .015), T(f1 + .33, cav / 2 + .3, zs + .015), T(f1 - .33, cav / 2 + .3, zs + .015)]; fan.append(q)
            if wires and not emptycav:
                p0, p3 = Vector(T(a, die / 2 - .25, zd + .02)), Vector(T(f0 * 1.01, die / 2 + 1.45, zs + .03)); d = p3 - p0; hgt = .62 + .10 * math.sin(i * 2.4 + s)
                wr.append([tuple(p0), tuple(p0 + Vector((0, 0, hgt * .8))), tuple(p0 + d * .28 + Vector((0, 0, hgt))), tuple(p0 + d * .72 + Vector((0, 0, hgt * .62))), tuple(p3)])
    me = bpy.data.meshes.new("fing"); me.from_pydata([v for q in fan for v in q], [], [tuple(range(4 * k, 4 * k + 4)) for k in range(len(fan))]); link("fing", me, M["gold"], smooth=False)
    if wr:
        cu = bpy.data.curves.new("wires", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .045; cu.bevel_resolution = 3; cu.materials.append(M["wire"])
        for w in wr:
            sp = cu.splines.new("NURBS"); sp.points.add(4); sp.order_u = 4; sp.use_endpoint_u = True; sp.resolution_u = 6
            for p, c in zip(sp.points, w): p.co = (*c, 1)
        bpy.context.collection.objects.link(bpy.data.objects.new("wires", cu))
        for w in wr:                                                            # ball bonds
            pass
    zl = z0 + 1.15; wl, tl = .62, .16; H = S / 2                                 # gull-wing leads
    prof = [(H - .25, zl), (H + .55, zl), (H + .95, zl - .18), (H + 1.25, .28), (H + 1.6, .1), (H + lead, .1)]
    v, f = [], []
    for k, (y, z) in enumerate(prof):
        dn = (0, -tl) if k in (0, 1) or k >= 4 else (-tl, -tl * .3)
        v += [(-wl/2, y, z), (wl/2, y, z), (wl/2, y + dn[0], z + dn[1]), (-wl/2, y + dn[0], z + dn[1])]
    for k in range(len(prof) - 1):
        for j in range(4): a, b = 4 * k + j, 4 * k + (j + 1) % 4; f.append((a, b, b + 4, a + 4))
    f += [(3, 2, 1, 0), tuple(4 * (len(prof) - 1) + j for j in range(4))]
    me = bpy.data.meshes.new("lead"); me.from_pydata(v, [], f); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); L0 = link("lead", me, M["gold"]); bev(L0, .035, 2, .5)
    sm = solder(1.0, 1.9, .2, M["tin"])
    for s in range(4):
        for i in range(n):
            u = (i - (n - 1) / 2) * pitch; R = Matrix.Rotation(s * math.pi / 2, 3, "Z"); inst(L0, R @ Vector((u, 0, 0)), (0, 0, s * math.pi / 2)); inst(sm, R @ Vector((u, H + 1.95, .0)), (0, 0, s * math.pi / 2))
    for q in (L0, sm): q.location = (0, 0, -500)
    return zd

def solder(w, l, h, m):
    """Concave fillet hugging a lead: wide foot, thin crown."""
    v, f = [], []; K = 7
    for k in range(K):
        t = k / (K - 1); s = 1 - .55 * t ** .5; z = h * (t ** 1.9); g = 1 - .30 * t ** .5
        v += [(-w/2 * s, -l/2 * g, z), (w/2 * s, -l/2 * g, z), (w/2 * s, l/2 * g, z), (-w/2 * s, l/2 * g, z)]
    for k in range(K - 1):
        for j in range(4): a, b = 4 * k + j, 4 * k + (j + 1) % 4; f.append((a, b, b + 4, a + 4))
    f.append(tuple(4 * (K - 1) + j for j in range(4))); me = bpy.data.meshes.new("s"); me.from_pydata(v, [], f); o = link("s", me, m); b = o.modifiers.new("b", "BEVEL"); b.width = min(w, l) * .16; b.segments = 3; b.limit_method = "ANGLE"; b.angle_limit = .5; return o

# ---------------------------------------------------------------- circuit board
class Board:
    """Draws copper, solder mask openings, silkscreen and holes in mm, then turns them into one material."""
    def __init__(s, name, w, h, ppm=48, pour=True, clear=.32):
        s.name, s.w, s.h, s.k, s.pour, s.clear = name, w, h, ppm, pour, clear; s.tr, s.pads, s.vias, s.silk, s.keep = [], [], [], [], []
    def trace(s, pts, w=.3): s.tr.append((pts, w)); return pts
    def pad(s, x, y, w, h, rot=0, r=.12): s.pads.append((x, y, w, h, rot, r))
    def via(s, x, y, ro=.55, rh=.28): s.vias.append((x, y, ro, rh))
    def line(s, pts, w=.16): s.silk.append(("l", pts, w))
    def label(s, x, y, t, size, font="Chakra Petch", anchor=0, rot=0, bold=True): s.silk.append(("t", x, y, t, size, anchor, rot, bold))
    def surf(s):
        S = cairo.ImageSurface(cairo.FORMAT_A8, int(s.w * s.k), int(s.h * s.k)); c = cairo.Context(S); c.translate(S.get_width() / 2, S.get_height() / 2); c.scale(s.k, -s.k); c.set_line_cap(1); c.set_line_join(1); return S, c
    def arr(s, S): S.flush(); return np.frombuffer(S.get_data(), np.uint8).reshape(S.get_height(), S.get_stride())[:, :S.get_width()].astype(np.float32) / 255
    def rr(s, c, x, y, w, h, rot, r, g=0):
        c.save(); c.translate(x, y); c.rotate(rot); w, h, r = w / 2 + g, h / 2 + g, r + g; c.new_path()
        for a, (px, py) in enumerate(((w - r, h - r), (-w + r, h - r), (-w + r, -h + r), (w - r, -h + r))): c.arc(px, py, r, a * math.pi / 2, (a + 1) * math.pi / 2)
        c.close_path(); c.restore()
    def poly(s, c, pts): c.new_path(); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]
    def maps(s):
        S, c = s.surf(); g = s.clear                                             # copper
        if s.pour:
            c.paint(); c.set_operator(cairo.OPERATOR_CLEAR)
            for p, w in s.tr: s.poly(c, p); c.set_line_width(w + 2 * g); c.stroke()
            for x, y, w, h, a, r in s.pads: s.rr(c, x, y, w, h, a, r, g); c.fill()
            for x, y, ro, rh in s.vias: c.arc(x, y, ro + g, 0, 7); c.fill()
            for k in s.keep: s.rr(c, *k); c.fill()
            c.set_operator(cairo.OPERATOR_OVER)
        for p, w in s.tr: s.poly(c, p); c.set_line_width(w); c.stroke()
        for x, y, w, h, a, r in s.pads: s.rr(c, x, y, w, h, a, r); c.fill()
        for x, y, ro, rh in s.vias: c.arc(x, y, ro, 0, 7); c.fill()
        cu = s.arr(S); S, c = s.surf()                                          # exposed gold
        for x, y, w, h, a, r in s.pads: s.rr(c, x, y, w, h, a, r); c.fill()
        for x, y, ro, rh in s.vias: c.arc(x, y, ro * .93, 0, 7); c.fill()
        au = s.arr(S); S, c = s.surf()
        for x, y, ro, rh in s.vias: c.arc(x, y, rh, 0, 7); c.fill()
        ho = s.arr(S); S, c = s.surf()                                          # silkscreen
        from fontTools.ttLib import TTFont; from fontTools.pens.recordingPen import DecomposingRecordingPen
        fonts = {True: TTFont(str(FONT7)), False: TTFont(str(FONT5))}
        for q in s.silk:
            if q[0] == "l": s.poly(c, q[1]); c.set_line_width(q[2]); c.stroke(); continue
            _, x, y, t, size, an, rot, bold = q; F = fonts[bold]; gs, cm = F.getGlyphSet(), F.getBestCmap(); k = size / F["head"].unitsPerEm; nm = [cm.get(ord(z), "space") for z in t]; W_ = sum(gs[z].width for z in nm) * k
            c.save(); c.translate(x, y); c.rotate(rot); c.translate(-W_ * an, 0); c.scale(k, k)
            for z in nm:
                pen = DecomposingRecordingPen(gs); gs[z].draw(pen); c.new_path()
                for op, a in pen.value:
                    if op == "moveTo": c.move_to(*a[0])
                    elif op == "lineTo": c.line_to(*a[0])
                    elif op == "curveTo": c.curve_to(*a[0], *a[1], *a[2])
                    elif op == "qCurveTo":
                        p = list(a)
                        for i in range(len(p) - 1):
                            e = p[i + 1] if i == len(p) - 2 else ((p[i][0] + p[i+1][0]) / 2, (p[i][1] + p[i+1][1]) / 2); u0 = c.get_current_point(); q1 = p[i]
                            c.curve_to(u0[0] + 2/3 * (q1[0] - u0[0]), u0[1] + 2/3 * (q1[1] - u0[1]), e[0] + 2/3 * (q1[0] - e[0]), e[1] + 2/3 * (q1[1] - e[1]), *e)
                    else: c.close_path()
                c.fill(); c.translate(gs[z].width, 0)
            c.restore()
        return cu, au, ho, s.arr(S)
    def material(s, mask=(.0085, .0095, .0150), over=(.021, .021, .031), rough=.34, seed=3):
        cu, au, ho, si = s.maps(); r = np.random.default_rng(seed); h, w = cu.shape; sm = cv2.GaussianBlur(cu, (0, 0), s.k * .045)
        wv = np.sin(np.arange(w) * 2 * np.pi / (s.k * .55))[None, :] * np.sin(np.arange(h) * 2 * np.pi / (s.k * .55))[:, None]          # glass weave telegraphing through the mask
        hgt = .42 * sm * (1 - au) + .30 * au + .10 * si + .012 * wv * (1 - cu) + .010 * cv2.GaussianBlur(r.standard_normal((h, w), np.float32), (0, 0), 2) * 3; hgt *= 1 - ho
        t = np.array(mask, np.float32) * (1 - sm[..., None]) + np.array(over, np.float32) * sm[..., None]; e = lambda k, c: k[..., None] * np.array(c, np.float32)
        t = t * (1 - au[..., None]) + e(au, (1, .70, .32)); t = t * (1 - si[..., None] * .92) + e(si * .92, (.66, .65, .60)); t *= 1 - ho[..., None] * .97
        me = au * (1 - si) * (1 - ho); ro = rough * (1 - au) + .27 * au; ro = ro * (1 - si) + .7 * si; sr = np.where(t <= .0031308, t * 12.92, 1.055 * np.maximum(t, 1e-6) ** (1 / 2.4) - .055)
        P = lambda n: str(TEX / f"{s.name}_{n}.png"); cv2.imwrite(P("c"), (np.clip(sr, 0, 1)[..., ::-1] * 65535).astype(np.uint16)); cv2.imwrite(P("mr"), (np.dstack([hgt * 0, ro, me]) * 255).astype(np.uint8)); cv2.imwrite(P("h"), (np.clip(hgt * .8 + .1, 0, 1) * 65535).astype(np.uint16))
        m = mat(s.name, rough=rough); n, L = m.node_tree.nodes, m.node_tree.links; b = n["Principled BSDF"]
        def ti(f, lin): q = n.new("ShaderNodeTexImage"); q.image = image(P(f), lin); q.interpolation = "Cubic"; return q
        c, mr, hh = ti("c", False), ti("mr", True), ti("h", True); L.new(c.outputs[0], b.inputs["Base Color"]); sp = n.new("ShaderNodeSeparateColor"); L.new(mr.outputs[0], sp.inputs[0]); L.new(sp.outputs[0], b.inputs["Metallic"])
        nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 6; tc = n.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], nz.inputs["Vector"]); ad = n.new("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .22; L.new(nz.outputs[0], ad.inputs[0]); sb = n.new("ShaderNodeMath"); sb.operation = "SUBTRACT"; sb.inputs[1].default_value = .11; L.new(sp.outputs[1], sb.inputs[0]); L.new(sb.outputs[0], ad.inputs[2]); L.new(ad.outputs[0], b.inputs["Roughness"])
        bp = n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1; bp.inputs["Distance"].default_value = .10; L.new(hh.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"]); b.inputs["Specular IOR Level"].default_value = .55
        return m

# ---------------------------------------------------------------- small components (board surface at z=0)
def smd(M, x, y, rot=0, kind="C", s=1.0, bd=None, txt=None):
    """0805-ish chip part; draws its pads on the board if given."""
    L, Wd, H = 2.0 * s, 1.25 * s, (.55 if kind == "R" else .95) * s; c, sn = math.cos(rot), math.sin(rot); pos = lambda u, v, z=0: (x + u * c - v * sn, y + u * sn + v * c, z); e = .42 * s
    if bd:
        for k in (-1, 1): bd.pad(*pos(k * L * .5, 0)[:2], 1.0 * s, 1.4 * s, rot)
    body = M["mlcc"] if kind == "C" else M["alumina"]; z = .08
    box((L - 2 * e, Wd * .97, H * .96), pos(0, 0, z + H / 2), body, .05 * s, 2, (0, 0, rot))
    if kind == "R":
        box((L - 2 * e - .02, Wd * .9, .05), pos(0, 0, z + H + .005), M["epoxy"], .02, 1, (0, 0, rot))
        if txt: q = text(txt, FONT5, .78 * s, .01, M["white"], pos(-.52 * s, -.27 * s, z + H + .035), (0, 0, rot))
    for k in (-1, 1):
        box((e, Wd, H), pos(k * (L - e) / 2, 0, z + H / 2), M["tin"], .10 * s, 3, (0, 0, rot)); q = solder(1.25 * s, .85 * s, H * .62, M["tin"]); q.location = pos(k * (L / 2 + .12 * s), 0, 0); q.rotation_euler = (0, 0, rot + math.pi / 2)

def soic(M, x, y, rot=0, n=4, w=3.9, pitch=1.27, bd=None, txt=None):
    L = n * pitch + .6; c, sn = math.cos(rot), math.sin(rot); pos = lambda u, v, z=0: (x + u * c - v * sn, y + u * sn + v * c, z)
    box((L, w, 1.35), pos(0, 0, .85), M["epoxy"], .14, 3, (0, 0, rot)); d = cyl(.32, 0, .02, M["plastic"], pos(-L / 2 + .7, -w / 2 + .7, 1.515), n=24)
    for i in range(n):
        u = (i - (n - 1) / 2) * pitch
        for k in (-1, 1):
            tube([pos(u, k * (w / 2 - .1), .85), pos(u, k * (w / 2 + .35), .85), pos(u, k * (w / 2 + .6), .14), pos(u, k * (w / 2 + 1.15), .12)], .17, M["tin"]); q = solder(.75, 1.3, .22, M["tin"]); q.location = pos(u, k * (w / 2 + .95), 0); q.rotation_euler = (0, 0, rot)
            if bd: bd.pad(*pos(u, k * (w / 2 + .95))[:2], .7, 1.6, rot)
    if txt: text(txt, FONT5, .95, .008, M["white"], pos(-L / 2 + 1.2, -.35, 1.53), (0, 0, rot))

def ecap(M, x, y, r=3.1, h=5.6, bd=None):
    box((2 * r + .5, 2 * r + .5, .9), (x, y, .5), M["plastic"], .2); b = .35
    lathe([(0, .9), (r - .15, .9), (r - .15, 1.35), (r - .32, 1.6), (r - .15, 1.85), (r - .1, h - b)] + [(r - .1 - b + b * math.cos(t * math.pi / 8), h - b + b * math.sin(t * math.pi / 8)) for t in range(1, 5)] + [(r - .75, h - .02), (r - .9, h - .12), (0, h - .12)], M["alu"], 96, (x, y, 0))
    lathe([(0, h - .10), (r - .95, h - .10)], M["epoxy"], 48, (x, y, 0), ang=(math.radians(200), math.radians(340)), smooth=False)
    if bd: bd.pad(x - r - .1, y, 1.6, 1.4); bd.pad(x + r + .1, y, 1.6, 1.4)

def crystal(M, x, y, rot=0, bd=None, txt="16.000"):
    c = rrect(10.6, 4.2, 2.05, 12); p = lambda k: [(a * k * math.cos(rot) - b * k * math.sin(rot), a * k * math.sin(rot) + b * k * math.cos(rot)) for a, b in c]
    prism(p(1.06), .15, .6, M["steel"], .12, 2, loc=(x, y, 0)); prism(p(1), .55, 3.4, M["steel"], .5, 5, loc=(x, y, 0)); text(txt, FONT5, 1.5, .01, M["plastic"], (x - 3.0 * math.cos(rot) + .5 * math.sin(rot), y - 3.0 * math.sin(rot) - .5 * math.cos(rot), 3.405), (0, 0, rot))

def inductor(M, x, y, s=5, bd=None, txt="4R7", rot=0):
    m = M.setdefault("ferrite", mat("ferrite", (.035, .034, .036), .1, .62, bump=(20, .3, 6))); box((s, s, s * .56), (x, y, s * .28 + .1), m, .55, 4, (0, 0, rot)); text(txt, FONT5, s * .30, .01, M["white"], (x, y - s * .1, s * .56 + .105), (0, 0, rot), align="CENTER")
    if bd: bd.pad(x - s / 2, y, 1.4, s * .7, rot); bd.pad(x + s / 2, y, 1.4, s * .7, rot)

def led(M, x, y, rot, col, power, grp, bd=None):
    box((1.7, .95, .3), (x, y, .2), M["white"], .04, 2, (0, 0, rot)); d = box((1.0, .85, .42), (x, y, .52), mat("led", (1, 1, 1), 0, .15, emit=(col, power)), .12, 3, (0, 0, rot)); d.lightgroup = group(grp)
    if bd: c, sn = math.cos(rot), math.sin(rot); bd.pad(x - c, y - sn, .9, 1.1, rot); bd.pad(x + c, y + sn, .9, 1.1, rot)

def plcc(M, x, y, col, power, grp, bd=None, s=1.0, rot=0):
    """Top-view SMD LED: white cup, clear resin, glowing die."""
    w, l, h = 2.8 * s, 3.4 * s, 1.5 * s; r0, r1 = 1.18 * s, .85 * s; ring = lambda r, n=40: [(r * math.cos(k / n * 2 * math.pi), r * math.sin(k / n * 2 * math.pi)) for k in range(n)]
    prism([(a * math.cos(rot) - b * math.sin(rot), a * math.sin(rot) + b * math.cos(rot)) for a, b in rrect(l, w, .2 * s)], .1, h, M["alumina"], .06 * s, 2, [ring(r0)], (x, y, 0))
    lathe([(r1, h * .45), (r0, h - .02)], M["alumina"], 40, (x, y, 0)); e = cyl(r1, h * .40, h * .46, mat("ledc" + grp, (1, 1, 1), 0, .3, emit=(col, power)), (x, y, 0), n=40); e.lightgroup = group(grp)
    lathe([(0, h * .80), (r0 * .97, h * .80)], M.setdefault("resin", mat("resin", (1, 1, 1), 0, .06, Transmission_Weight=1, IOR=1.41)), 40, (x, y, 0)); c, sn = math.cos(rot), math.sin(rot)
    for k in (-1, 1):
        box((.5 * s, 1.9 * s, .55 * s), (x + k * c * (l / 2 + .05), y + k * sn * (l / 2 + .05), .33 * s), M["tin"], .08, 2, (0, 0, rot))
        if bd: bd.pad(x + k * c * l * .55, y + k * sn * l * .55, 1.5 * s, 2.3 * s, rot)
