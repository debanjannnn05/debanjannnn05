"""Shared Blender (bpy) kit: materials, primitives, lights, light-group EXR rendering, OIDN denoise, film tone-map."""
import bpy, bmesh, math, random, os, ctypes, glob, json
import numpy as np
from mathutils import Vector, Matrix
os.environ.setdefault("OPENCV_IO_ENABLE_OPENEXR", "1")
import cv2
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; WORK = Path(os.environ.get("WORK", ROOT / "work")); [(WORK / d).mkdir(parents=True, exist_ok=True) for d in ("tex", "exr", "r")]      # scratch: textures, raw renders, previews
W = lambda v: (*v, 1.0) if len(v) == 3 else v

def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

# ---------------------------------------------------------------- scene
def reset(w, h, spp=96, transparent=True, bounces=8, view=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"
    c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .012; c.use_denoising = False
    c.max_bounces = bounces; c.diffuse_bounces = 3; c.glossy_bounces = 5; c.transmission_bounces = bounces; c.transparent_max_bounces = 12
    c.sample_clamp_indirect = 6; c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = .6
    s.render.film_transparent = transparent; s.render.resolution_x, s.render.resolution_y = w, h; s.render.resolution_percentage = 100
    s.render.use_persistent_data = True
    wd = bpy.data.worlds.new("w"); s.world = wd; wd.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
    vl = s.view_layers[0]; vl.cycles.denoising_store_passes = True
    return s

def group(name):
    vl = bpy.context.scene.view_layers[0]
    if name and name not in [g.name for g in vl.lightgroups]: vl.lightgroups.add(name=name)
    return name

def camera(loc, target, lens=85, shift=(0, 0), ortho=None, fstop=None, focus=None, roll=0):
    cd = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", cd); bpy.context.collection.objects.link(o)
    o.location = loc; d = Vector(target) - Vector(loc); q = d.to_track_quat("-Z", "Y"); o.rotation_euler = (q.to_matrix() @ Matrix.Rotation(roll, 3, "Z")).to_euler()
    cd.lens = lens; cd.shift_x, cd.shift_y = shift; cd.clip_end = 5000; cd.clip_start = .1
    if ortho: cd.type = "ORTHO"; cd.ortho_scale = ortho
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.dof.focus_distance = (Vector(focus or target) - Vector(loc)).length; cd.dof.aperture_blades = 9
    bpy.context.scene.camera = o; return o

def project(pts, w, h):
    from bpy_extras.object_utils import world_to_camera_view as wv
    s = bpy.context.scene; bpy.context.view_layer.update()
    return [(p.x * w, (1 - p.y) * h) for p in (wv(s, s.camera, Vector(q)) for q in pts)]

def area(loc, target, size, power, col=(1, 1, 1), grp=None, shape="RECTANGLE", spread=math.pi, vis=True):
    l = bpy.data.lights.new("a", "AREA"); l.shape = shape; l.size = size[0]; l.size_y = size[1] if len(size) > 1 else size[0]; l.energy = power; l.color = col; l.spread = spread
    o = bpy.data.objects.new("a", l); bpy.context.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; o.visible_glossy = vis
    if grp: o.lightgroup = group(grp)
    return o

def point(loc, power, col=(1, 1, 1), r=.1, grp=None):
    l = bpy.data.lights.new("p", "POINT"); l.energy = power; l.color = col; l.shadow_soft_size = r
    o = bpy.data.objects.new("p", l); bpy.context.collection.objects.link(o); o.location = loc; o.visible_camera = False
    if grp: o.lightgroup = group(grp)
    return o

def world(strength=0, col=(1, 1, 1), grp=None, grad=None):
    w = bpy.context.scene.world; n = w.node_tree.nodes; b = n["Background"]; b.inputs[1].default_value = strength; b.inputs[0].default_value = W(col)
    if grad:                                                              # vertical gradient: list of (pos, rgb)
        L = w.node_tree.links; tc = n.new("ShaderNodeTexCoord"); sx = n.new("ShaderNodeSeparateXYZ"); mr = n.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1
        cr = n.new("ShaderNodeValToRGB"); L.new(tc.outputs["Generated"], sx.inputs[0]); L.new(sx.outputs["Z"], mr.inputs[0]); L.new(mr.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], b.inputs[0]); ramp(cr, grad)
    if grp: w.lightgroup = group(grp)

def ramp(cr, stops):
    e = cr.color_ramp.elements
    while len(e) > 1: e.remove(e[0])
    e[0].position, e[0].color = stops[0][0], W(stops[0][1])
    for p, c in stops[1:]: x = e.new(p); x.color = W(c)

# ---------------------------------------------------------------- materials
_m = {}
def mat(name, base=(.5, .5, .5), metal=0, rough=.5, bump=None, emit=None, **kw):
    """bump=(scale, strength, detail). Extra Principled sockets by name with _ for spaces, e.g. Coat_Weight=.5"""
    m = bpy.data.materials.new(name); b = m.node_tree.nodes["Principled BSDF"]; i = b.inputs
    i["Base Color"].default_value = W(base); i["Metallic"].default_value = metal; i["Roughness"].default_value = rough
    if emit: i["Emission Color"].default_value = W(emit[0]); i["Emission Strength"].default_value = emit[1]
    for k, v in kw.items(): i[k.replace("_", " ")].default_value = v
    if bump:
        n, L = m.node_tree.nodes, m.node_tree.links; tc = n.new("ShaderNodeTexCoord"); nz = n.new("ShaderNodeTexNoise"); bp = n.new("ShaderNodeBump")
        nz.inputs["Scale"].default_value = bump[0]; nz.inputs["Detail"].default_value = bump[2] if len(bump) > 2 else 4; bp.inputs["Strength"].default_value = bump[1]; bp.inputs["Distance"].default_value = bump[3] if len(bump) > 3 else .05
        L.new(tc.outputs["Object"], nz.inputs["Vector"]); L.new(nz.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], i["Normal"])
    return m

def rough_var(m, lo, hi, scale=3, detail=5):
    """Smudges: noise-driven roughness, what stops metal looking like CG."""
    n, L = m.node_tree.nodes, m.node_tree.links; tc = n.new("ShaderNodeTexCoord"); nz = n.new("ShaderNodeTexNoise"); mr = n.new("ShaderNodeMapRange")
    nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail; mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = lo; mr.inputs[4].default_value = hi
    L.new(tc.outputs["Object"], nz.inputs["Vector"]); L.new(nz.outputs[0], mr.inputs[0]); L.new(mr.outputs[0], n["Principled BSDF"].inputs["Roughness"]); return m

def std():
    """The recurring materials, made once per scene."""
    M = {}
    M["gold"] = rough_var(mat("gold", (1, .68, .29), 1, .22, bump=(9, .03, 5)), .20, .30, .5, 3)
    M["wire"] = mat("wire", (1, .72, .33), 1, .16)
    M["copper"] = rough_var(mat("copper", (.93, .47, .28), 1, .25, bump=(8, .05, 5)), .16, .4, 2)
    M["tin"] = rough_var(mat("tin", (.78, .78, .80), 1, .3, bump=(3.5, .25, 3)), .18, .42, 3)
    M["alu"] = rough_var(mat("alu", (.86, .87, .89), 1, .3, bump=(30, .03, 2)), .22, .4, 1.5)
    M["steel"] = rough_var(mat("steel", (.62, .63, .66), 1, .25), .15, .36, 2)
    M["ceramic"] = mat("ceramic", (.052, .040, .062), 0, .46, bump=(14, .10, 8), Coat_Weight=.12, Coat_Roughness=.35)
    M["epoxy"] = mat("epoxy", (.017, .017, .019), 0, .52, bump=(26, .16, 6))
    M["plastic"] = mat("plastic", (.012, .012, .014), 0, .38, bump=(18, .05, 3))
    M["fr4"] = mat("fr4", (.17, .15, .07), 0, .6, bump=(12, .25, 6))
    M["mlcc"] = mat("mlcc", (.30, .175, .095), 0, .42, bump=(10, .1, 4))
    M["alumina"] = mat("alumina", (.72, .72, .70), 0, .5)
    M["glass"] = mat("glass", (1, 1, 1), 0, 0, Transmission_Weight=1, IOR=1.5)
    M["white"] = mat("white", (.75, .75, .73), 0, .6)
    return M

# ---------------------------------------------------------------- geometry
def link(name, me, m=None, loc=(0, 0, 0), rot=None, smooth=True):
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc
    if rot: o.rotation_euler = rot
    if m: me.materials.append(m)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return o

def bev(o, w, seg=3, ang=.6):
    b = o.modifiers.new("b", "BEVEL"); b.width = w; b.segments = seg; b.limit_method = "ANGLE"; b.angle_limit = ang; b.harden_normals = True; return o

def box(size, loc=(0, 0, 0), m=None, b=0, seg=3, rot=None):
    x, y, z = (v / 2 for v in size); me = bpy.data.meshes.new("box")
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    me.from_pydata(v, [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    o = link("box", me, m, loc, rot, smooth=b > 0); return bev(o, b, seg) if b else o

def prism(poly, z0, z1, m=None, b=0, seg=3, holes=(), loc=(0, 0, 0)):
    """Extrude a 2-D outline (with optional holes) from z0 to z1."""
    cu = bpy.data.curves.new("p", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = (z1 - z0) / 2
    for ring in [poly, *holes]:
        sp = cu.splines.new("POLY"); sp.points.add(len(ring) - 1); sp.use_cyclic_u = True
        for p, q in zip(sp.points, ring): p.co = (q[0], q[1], 0, 1)
    o = bpy.data.objects.new("p", cu); bpy.context.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.dissolve_limit(bm, angle_limit=.01, verts=bm.verts, edges=bm.edges); bm.normal_update(); bm.to_mesh(me); bm.free()
    o = link("prism", me, m, (loc[0], loc[1], loc[2] + (z0 + z1) / 2), smooth=b > 0); return bev(o, b, seg) if b else o

def rrect(w, h, r, n=8, cut=0):
    """Rounded rectangle outline; cut>0 replaces the top-left corner with a chamfer (pin-1 mark)."""
    o = []
    for k, (cx, cy) in enumerate(((w/2-r, h/2-r), (-w/2+r, h/2-r), (-w/2+r, -h/2+r), (w/2-r, -h/2+r))):
        if cut and k == 1: o += [(-w/2 + cut, h/2), (-w/2, h/2 - cut)]; continue
        o += [(cx + r * math.cos((k + i / n) * math.pi / 2), cy + r * math.sin((k + i / n) * math.pi / 2)) for i in range(n + 1)] if r > 0 else [(cx, cy)]
    return o

def lathe(prof, m=None, n=96, loc=(0, 0, 0), rot=None, smooth=True, ang=None):
    """Revolve [(r, z), ...] around Z. ang=(a0, a1) for a partial sweep."""
    a0, a1 = ang or (0, 2 * math.pi); full = ang is None; N = n if full else n + 1; v = []; f = []; K = len(prof)
    for i in range(N):
        a = a0 + (a1 - a0) * i / n; c, s = math.cos(a), math.sin(a); v += [(r * c, r * s, z) for r, z in prof]
    for i in range(n):
        j = (i + 1) % N
        for k in range(K - 1): f.append((i * K + k, j * K + k, j * K + k + 1, i * K + k + 1))
    me = bpy.data.meshes.new("lathe"); me.from_pydata(v, [], f); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return link("lathe", me, m, loc, rot, smooth)

def cyl(r, z0, z1, m=None, loc=(0, 0, 0), b=0, n=64, rot=None):
    b = min(b, r * .45, (z1 - z0) * .45); P = [(0, z0)]
    if b: P += [(r - b, z0)] + [(r - b + b * math.sin(t * math.pi / 8), z0 + b - b * math.cos(t * math.pi / 8)) for t in range(1, 5)] + [(r - b + b * math.cos(t * math.pi / 8), z1 - b + b * math.sin(t * math.pi / 8)) for t in range(0, 5)]
    else: P += [(r, z0), (r, z1)]
    o = lathe(P + [(0, z1)], m, n, loc, rot)
    if not b: sharp(o)
    return o

def sharp(o, deg=35):
    me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    for e in bm.edges: e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(deg))
    bm.to_mesh(me); bm.free(); return o

def tube(pts, r, m=None, smooth=False, cyc=False, res=4, radii=None):
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True
    if smooth:
        sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1); sp.order_u = min(4, len(pts)); sp.use_endpoint_u = True; sp.resolution_u = 8
    else: sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    sp.use_cyclic_u = cyc
    for i, (p, q) in enumerate(zip(sp.points, pts)): p.co = (*q, 1); p.radius = radii[i] if radii else 1
    o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o)
    if m: cu.materials.append(m)
    return o

def join(objs):
    """Realise modifiers and curves, then merge into one mesh (keeps material slots)."""
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []; 
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world if o.parent else Matrix.LocRotScale(o.location, o.rotation_euler, o.scale))
        mp = []
        for mm in me.materials:
            if mm not in mats: mats.append(mm)
            mp.append(mats.index(mm))
        idx = [mp[p.material_index] if mp else 0 for p in me.polygons]; me.polygons.foreach_set("material_index", idx); bm.from_mesh(me); bpy.data.objects.remove(o)
    me = bpy.data.meshes.new("j"); bm.to_mesh(me); bm.free()
    for mm in mats: me.materials.append(mm)
    o = bpy.data.objects.new("j", me); bpy.context.collection.objects.link(o); return o

def inst(o, loc, rot=(0, 0, 0), s=1):
    c = bpy.data.objects.new("i", o.data); bpy.context.collection.objects.link(c); c.location = loc; c.rotation_euler = rot; c.scale = (s, s, s) if not hasattr(s, "__len__") else s
    for md in o.modifiers:
        if md.type == "BEVEL": n = c.modifiers.new("b", "BEVEL"); n.width = md.width; n.segments = md.segments; n.limit_method = "ANGLE"; n.angle_limit = md.angle_limit; n.harden_normals = True
    return c

def text(s, font, size, depth, m, loc=(0, 0, 0), rot=None, b=0, align="LEFT", spacing=1.0, seg=2):
    cu = bpy.data.curves.new("txt", "FONT"); cu.body = s; cu.font = bpy.data.fonts.load(str(font), check_existing=True); cu.size = size; cu.extrude = depth / 2; cu.bevel_depth = b; cu.offset = -b * .85; cu.bevel_resolution = seg; cu.align_x = align; cu.space_character = spacing; cu.resolution_u = 6
    o = bpy.data.objects.new("txt", cu); bpy.context.collection.objects.link(o); o.location = loc
    if rot: o.rotation_euler = rot
    if m: cu.materials.append(m)
    return o

def image(path, linear=False):
    im = bpy.data.images.load(str(path), check_existing=True)
    if linear: im.colorspace_settings.name = "Non-Color"
    return im

def uvplane(w, h, m, z=0, loc=(0, 0), rot=0, outline=None):
    """Flat face with 0..1 UVs over w x h, optionally cut to an outline."""
    me = bpy.data.meshes.new("pl"); v = [(p[0], p[1], 0) for p in (outline or [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)])]
    me.from_pydata(v, [], [tuple(range(len(v)))]); uv = me.uv_layers.new(name="uv")
    for l in me.loops: p = v[l.vertex_index]; uv.data[l.index].uv = (p[0] / w + .5, p[1] / h + .5)
    return link("pl", me, m, (loc[0], loc[1], z), (0, 0, rot), smooth=False)

def breadboard(size, z, pitch, r, tex, base=(.013, .013, .018), rough=.33, loc=(0, 0)):
    """Black anodised optical table: tapped holes on a grid."""
    n = 512; y, x = np.mgrid[0:n, 0:n].astype(np.float32); d = np.hypot(x - n / 2 + .5, y - n / 2 + .5) / n * pitch; ho = np.clip((r - d) / (pitch / n * 1.5), 0, 1); ch = np.clip((r * 1.22 - d) / (r * .22), 0, 1)
    f = os.path.join(str(tex), f"hole_{pitch}_{r}.png"); cv2.imwrite(f, (np.dstack([ho, (1 - ch), ch * (1 - ho)]) * 255).astype(np.uint8))
    m = rough_var(mat("table", base, .55, rough, Specular_IOR_Level=.5), rough - .07, rough + .10, 1.2 / pitch, 6); N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / pitch, 1 / pitch, 1); ti = N.new("ShaderNodeTexImage"); ti.image = image(f, True)
    L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], ti.inputs[0]); sp = N.new("ShaderNodeSeparateColor"); L.new(ti.outputs[0], sp.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = W(base); mx.inputs[7].default_value = (.0004, .0004, .0006, 1); L.new(sp.outputs[2], mx.inputs[0]); L.new(mx.outputs[2], b.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .9; bp.inputs["Distance"].default_value = r * .45; L.new(sp.outputs[1], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"]); sl = N.new("ShaderNodeMath"); sl.operation = "MULTIPLY_ADD"; sl.inputs[1].default_value = -.5; sl.inputs[2].default_value = .5; L.new(sp.outputs[2], sl.inputs[0]); L.new(sl.outputs[0], b.inputs["Specular IOR Level"])
    o = uvplane(size[0], size[1], m); o.location = (loc[0], loc[1], z); return o

# ---------------------------------------------------------------- render, denoise, film
def render(path):
    s = bpy.context.scene; i = s.render.image_settings
    try: i.media_type = "MULTI_LAYER_IMAGE"
    except Exception: pass
    i.file_format = "OPEN_EXR_MULTILAYER"; i.color_depth = "16"; i.exr_codec = "ZIP"; s.render.filepath = str(path); s.render.use_file_extension = False
    import time; t = time.time(); bpy.ops.render.render(write_still=True); print(f"RENDER {os.path.basename(str(path))} {time.time()-t:.0f}s", flush=True)

def load(path):
    """{'': combined RGBA, 'A': albedo, 'N': normal, '<group>': RGB}"""
    import OpenEXR
    out = {}
    with OpenEXR.File(str(path)) as f:
        for part in f.parts:
            for k, c in part.channels.items():
                n = k.split(".", 1)[1] if k.count(".") and k.split(".")[0] in ("ViewLayer",) else k; p = np.asarray(c.pixels, np.float32)
                key = n[:-5] if n.endswith(".RGBA") else n[:-4] if n.endswith((".RGB", ".XYZ")) else n
                key = {"Combined": "", "Denoising Albedo": "A", "Denoising Normal": "N"}.get(key, key.replace("Combined_", "")); out[key] = p
    if "Denoising Normal.X" in out: out["N"] = np.stack([out.pop("Denoising Normal." + c) for c in "XYZ"], -1)
    return out

_o = None
def oidn(col, alb=None, nrm=None, hdr=True):
    global _o
    if _o is None:
        d = os.path.join(os.path.dirname(__import__("importlib").util.find_spec("bpy").origin), "lib"); d = d if glob.glob(d + "/libOpenImageDenoise.so*") else "/usr/local/lib/python3.13/dist-packages/bpy/lib"
        L = ctypes.CDLL(sorted(glob.glob(d + "/libOpenImageDenoise.so*"))[0]); V, S, I, C = ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int, ctypes.c_char_p
        L.oidnNewDevice.restype = V; L.oidnNewDevice.argtypes = [I]; L.oidnCommitDevice.argtypes = [V]; L.oidnNewFilter.restype = V; L.oidnNewFilter.argtypes = [V, C]
        L.oidnSetSharedFilterImage.argtypes = [V, C, V, I, S, S, S, S, S]; L.oidnSetFilterBool.argtypes = [V, C, ctypes.c_bool]; L.oidnCommitFilter.argtypes = [V]; L.oidnExecuteFilter.argtypes = [V]; L.oidnReleaseFilter.argtypes = [V]
        L.oidnGetDeviceError.argtypes = [V, ctypes.POINTER(C)]; L.oidnGetDeviceError.restype = I; dev = L.oidnNewDevice(1); L.oidnCommitDevice(dev); _o = (L, dev)
    L, dev = _o; h, w = col.shape[:2]; f = L.oidnNewFilter(dev, b"RT"); keep = []
    def put(n, a): a = np.ascontiguousarray(a[..., :3], np.float32); keep.append(a); L.oidnSetSharedFilterImage(f, n, a.ctypes.data_as(ctypes.c_void_p), 3, w, h, 0, 0, 0); return a
    put(b"color", col)
    if alb is not None: put(b"albedo", np.clip(alb, 0, 1))
    if alb is not None and nrm is not None: put(b"normal", nrm)
    out = put(b"output", np.zeros((h, w, 3), np.float32)); L.oidnSetFilterBool(f, b"hdr", hdr); L.oidnCommitFilter(f); L.oidnExecuteFilter(f)
    e = ctypes.c_char_p(); r = L.oidnGetDeviceError(dev, ctypes.byref(e)); L.oidnReleaseFilter(f)
    if r: raise RuntimeError(e.value)
    return out

def layers(path, names=None):
    """Denoised {'group': RGB}, plus '' (sum) and 'alpha'."""
    d = load(path); a, n = d.get("A"), d.get("N"); out = {"alpha": d[""][..., 3], "": oidn(d[""], a, n)}
    for k in d:
        if k not in ("", "A", "N") and d[k].ndim == 3 and "Denois" not in k and (names is None or k in names): out[k] = oidn(d[k], a, n)
    return out

def bloom(x, th=.9, k=.18, sizes=(4, 12, 40)):
    h, w = x.shape[:2]; b = np.maximum(x - th, 0); b = np.minimum(b, 12); o = np.zeros_like(x)
    for s in sizes:
        q = max(1, int(s // 4)); y = cv2.resize(b, (max(8, w // q), max(8, h // q)), interpolation=cv2.INTER_AREA); y = cv2.GaussianBlur(y, (0, 0), s / q); o += cv2.resize(y, (w, h), interpolation=cv2.INTER_LINEAR)
    return x + o * k / len(sizes) * 3

def film(x, ev=0, contrast=1.12, sat=1.06):
    """AgX-style film response (linear Rec.709 in, display sRGB 0..1 out)."""
    x = np.maximum(x, 0) * 2 ** ev
    M = np.array([[.842479062253094, .0784335999999992, .0792237451477643], [.0423282422610123, .878468636469772, .0791661274605434], [.0423756549057051, .0784336, .879142973793104]], np.float32)
    Mi = np.linalg.inv(M).astype(np.float32)
    v = x.reshape(-1, 3) @ M.T; v = np.clip((np.log2(np.maximum(v, 1e-10)) + 12.47393) / (4.026069 + 12.47393), 0, 1); v2 = v * v; v4 = v2 * v2
    v = 15.5 * v4 * v2 - 40.14 * v4 * v + 31.96 * v4 - 6.868 * v2 * v + .4298 * v2 + .1191 * v - .00232
    v = np.maximum(v, 0) ** (1.0 * contrast * 1.12); l = v @ np.array([.2126, .7152, .0722], np.float32); v = l[:, None] + (v - l[:, None]) * sat * 1.18
    return np.clip(v @ Mi.T, 0, 1).reshape(x.shape).astype(np.float32)

def save(path, rgb, alpha=None, q=84):
    """rgb: display-referred 0..1 RGB. WebP/JPEG/PNG by extension; triangular dither kills banding."""
    r = np.random.default_rng(1); d = (r.random(rgb.shape[:2] + (1,), np.float32) - r.random(rgb.shape[:2] + (1,), np.float32)) * .9
    a = np.clip(rgb * 255 + d + .5, 0, 255).astype(np.uint8)[..., ::-1]
    if alpha is not None: a = np.dstack([a, np.clip(alpha * 255 + .5, 0, 255).astype(np.uint8)])
    p = str(path); cv2.imwrite(p, a, [cv2.IMWRITE_WEBP_QUALITY, q] if p.endswith("webp") else [cv2.IMWRITE_JPEG_QUALITY, q] if p.endswith("jpg") else []); print(f"{os.path.basename(p):28s}{a.shape[1]}x{a.shape[0]} {os.path.getsize(p)//1024} KB", flush=True)

def glow_rgba(rgb):
    """Additive light layer -> straight-alpha RGBA that composites like 'screen' without blend modes."""
    a = rgb.max(-1); c = rgb / np.maximum(a, 1e-4)[..., None]; return np.clip(c, 0, 1), np.clip(a, 0, 1)
