"""The neural network as a hand-built machine: LED matrix, optical fibres, glass bulbs, lit keys, bargraphs, nixie tubes. python scene_neural.py [scale]"""
import sys; from parts3d import *; from net import *
OUT = Path(__file__).resolve().parents[1] / "assets" / "raster"; EXR = WORK / "exr"; Q = float(sys.argv[1]) if len(sys.argv) > 1 else 1; WP, HP_, D = 1200, 520, 2600
reset(int(1800 * Q), int(780 * Q), int(os.environ.get("SPP", 128 if Q == 1 else 40)), transparent=False, bounces=10); M = std(); R90 = (math.pi / 2, 0, 0)
P = lambda px, py, y=0: ((px - WP / 2) * (D + y) / D, y, (HP_ / 2 - py) * (D + y) / D)
camera((0, -D, 0), (0, 0, 0), lens=36 * D / WP); AMB, VIO, ICE_ = (1, .33, .035), (.34, .13, 1), (.18, .42, 1); lg = lambda o, g: (setattr(o, "lightgroup", group(g)), o)[1]; em = lambda n, c, p: mat(n, (0, 0, 0), 0, 1, emit=(c, p)); net = train(); print("accuracy", net["acc"])
def disc(r, y0, y1, m, px, py, b=0, n=64): return cyl(r, 0, y1 - y0, m, P(px, py, y1), b, n, R90)
def plate(poly, px, py, y0, y1, m, b=0, holes=()): o = prism(poly, 0, y1 - y0, m, b, 3, holes); o.rotation_euler = R90; c = P(px, py, y1); o.location = (c[0], (y0 + y1) / 2, c[2]); return o
def dome(r, d, m, px, py, y, n=48): return lathe([(r * math.sin(t), d * math.cos(t)) for t in np.linspace(math.pi / 2, .001, 14)], m, n, P(px, py, y), R90)
M["gold"] = rough_var(mat("brass", (.98, .62, .25), 1, .22, bump=(.4, .02, 4)), .15, .30, .04); bk = mat("bake", (.012, .012, .015), 0, .28, bump=(.9, .03, 4), Coat_Weight=.35, Coat_Roughness=.12); M["steel"] = rough_var(mat("st", (.62, .63, .66), 1, .22), .15, .3, .06)
def hot(m, c, p, r0, r1, k):                                                    # emission that peaks in the middle and falls towards the rim
    N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Emission Color"].default_value = W(c); tc = N.new("ShaderNodeTexCoord"); v = N.new("ShaderNodeVectorMath"); v.operation = "LENGTH"; mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = r0; mr.inputs[2].default_value = r1; mr.inputs[3].default_value = p; mr.inputs[4].default_value = p * k; L.new(tc.outputs["Object"], v.inputs[0]); L.new(v.outputs["Value"], mr.inputs[0]); L.new(mr.outputs[0], b.inputs["Emission Strength"]); return m

# powder-coated steel panel, with engraved section frames
pc = mat("powder", (.0095, .0100, .0150), .10, .50, bump=(.55, .35, 3, .5), Specular_IOR_Level=.22); box((1500, 14, 800), (0, 7, 0), pc)
def frame(x0, y0, x1, y1): plate(rrect(x1 - x0, y1 - y0, 7), (x0 + x1) / 2, (y0 + y1) / 2, -.35, .2, mat("ink", (.20, .21, .28), 0, .6), 0, [rrect(x1 - x0 - 2.2, y1 - y0 - 2.2, 6)])
frame(812, 118, 1096, 446)
for a, b in ((22, 498), (1178, 498), (1178, 22)): disc(7, -4, .5, M["steel"], a, b, 1.6, 48); disc(3.4, -4.2, -3.6, bk, a, b, 0, 6)
# 5 x 7 LED matrix
w, h = 5 * S + 18, 7 * S + 18; mcx, mcy = GX + 2.5 * S, GY + 3.5 * S; holes = [[(x + 13.4 * math.cos(t), y + 13.4 * math.sin(t)) for t in np.linspace(0, 6.283, 41)[:-1]] for x, y in ((a - mcx, mcy - b) for a, b in POS)]
box((w, 18, h), P(mcx, mcy, -9), bk, 3, 3); plate(rrect(w, h, 4), mcx, mcy, -27, -17, bk, .9, holes)
off = mat("ledoff", (.17, .085, .035), 0, .20, Coat_Weight=1, Coat_Roughness=.05, Subsurface_Weight=.4, Subsurface_Scale=4); on = hot(mat("ledon", (.17, .085, .035), 0, .2, Coat_Weight=1, Coat_Roughness=.05), AMB, 9, 2, 13, .28)
for i, (a, b) in enumerate(POS): o = dome(12.8, 7.5, on if i == 17 else off, a, b, -20); i == 17 and lg(o, "px")
box((9, 22, 7 * S + 6), P(GX + 5 * S + 15, mcy, -11), M["gold"], 1.6, 3)
# fibres
fb = mat("fibre", (.55, .56, .62), 0, .08, Transmission_Weight=.75, IOR=1.46); ends = M["gold"]
def fibre(a, b, k, d, r=.95):
    q = bez(a, b, k); pts = []
    for t in np.linspace(0, 1, 34): u = 1 - t; x, y = (u**3 * q[0][c] + 3 * u * u * t * q[1][c] + 3 * u * t * t * q[2][c] + t**3 * q[3][c] for c in (0, 1)); x >= 234 and pts.append(P(x, y, -8 - d * math.sin(math.pi * t) ** .8))
    tube(pts, r, fb, res=3)
rn = random.Random(4)
for i, j, _ in net["e1"]: fibre(POS[i], HP[j], 150, rn.uniform(8, 40))
for j, k, _ in net["e2"]: fibre(HP[j], OP[k], 110, rn.uniform(8, 40))
# neurons: glass bulbs in brass sockets
tg = mat("bulb", (.97, .97, 1), 0, 0, Transmission_Weight=1, IOR=1.5); tg.node_tree.nodes["Principled BSDF"].inputs["Thin Wall"].default_value = True; milk = mat("milk", (.30, .29, .31), 0, .35, Subsurface_Weight=.5, Subsurface_Scale=3)
for j, (a, b) in enumerate(HP):
    lathe([(12.6, 0), (15.6, 0), (15.6, 13), (14.6, 14.6), (13.2, 14.6), (12.6, 13)], M["gold"], 64, P(a, b, -4), R90); disc(12.7, -9, -3, bk, a, b)
    c = P(a, b, -20); lathe([(12.4 * math.sin(t), 12.4 * math.cos(t)) for t in np.linspace(0, math.pi * .72, 24)], tg, 64, c, R90); m = milk
    if j in (5, 6): m = hot(mat(f"glow{j}", (.30, .29, .31), 0, .35), AMB if j == 5 else VIO, 15, 1, 7.4, .45)
    o = lathe([(7.4 * math.sin(t), 7.4 * math.cos(t)) for t in np.linspace(0, math.pi, 20)], m, 40, c, R90); j in (5, 6) and lg(o, "na" if j == 5 else "nv")
# outputs: translucent lit keys and 20-segment bargraphs
kc = mat("key", (.055, .050, .055), 0, .30, Coat_Weight=.7, Coat_Roughness=.08); kl = hot(mat("keyl", (.055, .050, .055), 0, .3, Coat_Weight=.7, Coat_Roughness=.08), (1, .26, .03), 2.6, 2, 19, .35); so = mat("segoff", (.030, .042, .070), 0, .18, Coat_Weight=.8, Coat_Roughness=.05); sl = mat("segon", (.03, .042, .07), 0, .2, emit=(ICE_, 6.5))
for k, (a, b) in enumerate(OP):
    plate(rrect(33, 33, 4), a, b, -9, 0, M["steel"], 1, [rrect(28.5, 28.5, 3)]); o = box((28, 14, 28), P(a, b, -10), kl if k == 4 else kc, 3, 4); k == 4 and lg(o, "ob")
    box((200, 9, 15), P(977, b, -4.5), bk, 1.6)
    for q in range(20): o = box((7.6, 2.4, 9.4), P(884.6 + q * 9.72, b, -9.2), sl if k == 4 else so, .7, 2); k == 4 and lg(o, "br")
# nixie tubes spelling the name
STK = {"D": [[(0, 0), (0, 1), (.55, 1), (1, .72), (1, .28), (.55, 0), (0, 0)]], "E": [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, .52), (.8, .52)]], "B": [[(0, 0), (0, 1), (.7, 1), (.95, .85), (.95, .65), (.7, .52), (0, .52)], [(.7, .52), (1, .36), (1, .16), (.7, 0), (0, 0)]], "A": [[(0, 0), (.5, 1), (1, 0)], [(.2, .38), (.8, .38)]], "N": [[(0, 0), (0, 1), (1, 0), (1, 1)]],
       "J": [[(1, 1), (1, .25), (.72, 0), (.28, 0), (0, .25)]], "R": [[(0, 0), (0, 1), (.7, 1), (1, .85), (1, .65), (.7, .5), (0, .5)], [(.55, .5), (1, 0)]], "O": [[(.3, 0), (0, .25), (0, .75), (.3, 1), (.7, 1), (1, .75), (1, .25), (.7, 0), (.3, 0)]], "Y": [[(0, 1), (.5, .5), (1, 1)], [(.5, .5), (.5, 0)]]}
box((31.5 * 11.75 + 22, 34, 15), P((NX[0] + NX[-1]) / 2, 506, -17), bk, 2.4, 3); box((31.5 * 11.75 + 12, 1, 1.6), P((NX[0] + NX[-1]) / 2, 502, -34.4), M["gold"], .2)
ms = mat("mesh", (.42, .43, .47), 1, .35); wo = mat("wire", (.20, .19, .20), 1, .4)
for i, ch in enumerate(WORD):
    x = NX[i]; y = -18; b = 499; prof = [(12.6, 0), (12.6, 40)] + [(12.6 * math.cos(t), 40 + 10 * math.sin(t)) for t in np.linspace(.12, 1.5, 9)] + [(1.6, 51), (.01, 54)]; lathe(prof, tg, 64, P(x, b, y)); cyl(13.6, -1, 5, M["gold"], P(x, b, y), .8, 64); cyl(11.4, 4.8, 6, bk, P(x, b, y), 0, 48)
    for q in np.linspace(-9, 9, 8): tube([P(x + q, b - 9, y + 5), P(x + q, b - 42, y + 5)], .16, ms, res=1)
    for q in np.linspace(9, 42, 13): tube([P(x - 9, b - q, y + 5), P(x + 9, b - q, y + 5)], .16, ms, res=1)
    gm = em(f"nx{i}", (1, .20, .035), 26)
    for s in STK[ch]:
        pt = [P(x - 6.6 + u * 13.2, b - 12.5 - v * 26, y - 2) for u, v in s]; tube([(p[0], p[1] + .5, p[2]) for p in pt], .75, wo, res=3); lg(tube(pt, .95, gm, res=3), f"x{i:02d}")
world(1, grad=[(0, (.004, .004, .010)), (.42, (.012, .012, .024)), (.56, (.070, .062, .085)), (.75, (.02, .02, .045)), (1, (.008, .008, .02))], grp="key")
area((-500, -800, 760), (0, 0, 0), (900, 300), 3.0e7, (1, .94, .87), "key"); area((900, -500, 420), (200, 0, 0), (160, 700), 1.5e7, (.58, .62, 1), "key"); area((-900, -300, -200), (-300, 0, 0), (120, 700), .45e7, (1, .72, .46), "key"); area((100, -500, -700), (100, 0, 0), (1200, 90), .55e7, (.62, .5, 1), "key")
render(EXR / "neural.exr")
