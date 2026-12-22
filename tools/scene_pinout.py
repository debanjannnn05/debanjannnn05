"""Pinout panel: a macro photo of the DR chip on its board. 1 mm = 9.143 SVG px, chip centre at (600, 290)."""
import sys; from parts3d import *
OUT = Path(__file__).resolve().parents[1] / "assets" / "raster"; EXR = WORK / "exr"; Q = float(sys.argv[1]) if len(sys.argv) > 1 else 1
PX = 9.1428; mm = lambda x, y: ((x - 600) / PX, (290 - y) / PX)
COL = {"copper": (1, .13, .035), "amber": (1, .34, .03), "ice": (.17, .36, 1), "violet": (.30, .12, 1)}
reset(int(1800 * Q), int(750 * Q), int(200 * Q) if Q < 1 else 200); M = std(); bd = Board("pin", 134, 72, ppm=42); H = 14; r = random.Random(4); routes = []
rows = [152, 244, 336, 428]; pins = [2, 5, 9, 12]
def rot(p, s): return tuple(Matrix.Rotation(s * math.pi / 2, 2) @ Vector(p))
for sd in range(4):
    for i in range(15): bd.pad(*rot(((i - 7) * 1.5, H + 1.95), sd), .95, 2.5, sd * math.pi / 2)
order = ["copper", "amber", "ice", "violet"]
for side in (-1, 1):                                                            # the eight labelled nets, straight then one 45-degree jog
    for k in range(4):
        y0 = (7 - pins[k]) * 1.5; x1, y1 = mm(600 + side * 262, rows[k]); x0 = side * (H + 1.95); d = abs(y1 - y0); m = side * (H + 5.2 + (1.2 if k in (0, 3) else 0))
        pts = [(x0, y0), (m, y0), (m + side * d, y1), (x1, y1)]; bd.trace(pts, .62); c = order[k] if side < 0 else order[3 - k]; routes.append(dict(side=side, row=k, col=c, pts=[(600 + x * PX, 290 - y * PX) for x, y in pts])); plcc(M, x1, y1, COL[c], 26, f"L{len(routes)-1}", bd, 1.0)
for side in (-1, 1):                                                            # unlabelled pins: short escapes to vias
    for i in range(15):
        if i in pins: continue
        y = (7 - i) * 1.5; n = {0: 3.4, 1: 2.2, 3: 2.6, 4: 1.5, 6: 1.6, 7: 3.0, 8: 1.6, 10: 1.5, 11: 2.6, 13: 2.2, 14: 3.4}[i]; bd.trace([(side * (H + 1.95), y), (side * (H + 3.4 + n * .42), y)], .34); bd.via(side * (H + 3.4 + n * .42), y, .46, .22)
for sd, up in ((0, 1), (2, -1)):                                                # top and bottom sides fan out off the board
    for i in range(15):
        u = i - 7; lane = abs(u); x = u * 1.5; k = H + 3.4 + (7 - lane) * .62; e = u * 2.35; pts = [(x, H + 1.95), (x, k), (e, k + abs(e - x)), (e, 60 if up > 0 else (H + 7.6 + (i % 2) * 1.5))]
        bd.trace([(p[0], p[1] * up) for p in pts], .34)
        if up < 0: bd.via(pts[-1][0], -pts[-1][1], .5, .24)
smd(M, -19.5, 21.5, math.pi / 2, "C", 1, bd); smd(M, -22.6, 21.5, math.pi / 2, "C", 1, bd); smd(M, 20.4, 21.3, 0, "C", 1.15, bd); smd(M, 20.4, 24.2, 0, "R", 1.1, bd, "472")
crystal(M, 36.5, 24.6, 0); soic(M, 52.5, 24.3, math.pi / 2, 4, 3.9, 1.27, bd, "24C256"); ecap(M, 27.6, 22.8, 2.6, 4.6, bd)
for i, x in enumerate((-21.8, 21.8)): smd(M, x, -18.8, math.pi / 2, "C", 1, bd); smd(M, x + (2.9 if x > 0 else -2.9), -18.8, math.pi / 2, "R" if i else "C", 1, bd, "103")
for x0, y0, x1, y1, st in ((44, -20.6, 62, -20.6, 3), (-60, -20.6, -40, -20.6, 3)):
    for k in range(int((x1 - x0) / st) + 1): bd.via(x0 + k * st, y0, .42, .2)
g = H + 5.0; sg = 2.4                                                         # silkscreen: corner brackets, pin numbers, part name
for a, b in ((-1, 1), (1, 1), (-1, -1), (1, -1)): bd.line([(a * g, b * (g - sg)), (a * g, b * g), (a * (g - sg), b * g)], .2)
bd.label(-12.4, 18.9, "60", 1.15, anchor=1, bold=False); bd.label(12.6, 18.9, "46", 1.15, bold=False); bd.label(-12.4, -19.7, "16", 1.15, anchor=1, bold=False); bd.label(12.6, -19.7, "30", 1.15, bold=False)
bd.label(36.5, 20.0, "Y1", 1.3, anchor=.5, bold=False); bd.label(27.6, 18.2, "C7", 1.3, anchor=.5, bold=False); bd.label(47.6, 20.0, "U2", 1.3, anchor=.5, bold=False)
uvplane(134, 72, bd.material()); drm = mat("dr", (1, .62, .22), 1, .22, emit=((1, .33, .05), .55)); chip(M, dr=drm)
for o in bpy.data.objects:
    if o.data and getattr(o.data, "materials", None) and drm.name in [m.name for m in o.data.materials if m]: o.lightgroup = group("dr")
world(.10, (.45, .5, .8), "key")
area((-62, 34, 58), (0, 0, 0), (50, 30), 40000, (1, .90, .80), "key"); area((0, 95, 42), (0, 0, 0), (120, 14), 30000, (.62, .68, 1), "key"); area((10, -6, 110), (0, 0, 0), (26, 26), 9000, (1, .95, .9), "key"); area((70, -50, 30), (0, 0, 0), (30, 8), 9000, (1, .62, .35), "key")
area((62, 26, 40), (4, 0, 0), (10, 70), 30000, (.72, .70, 1), "sweep"); area((-14, 10, 105), (0, 0, 0), (14, 44), 9000, (.8, .8, 1), "sweep")
cy = 40 / PX; camera((0, cy, 220), (0, cy, 0), lens=36 * 220 / (1200 / PX)); json.dump(routes, open(OUT / "pinout.json", "w")) if Q == 1 else None
render(EXR / "pinout.exr")
