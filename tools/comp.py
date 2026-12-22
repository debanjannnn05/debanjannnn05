"""Develop the EXR renders into the WebP layers the SVG panels use. python comp.py pinout|banner|..."""
import sys; from lib3d import *
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "assets" / "raster"; EXR = WORK / "exr"; INK = np.array([7, 8, 15], np.float32) / 255
def over(base, target, thr=.012):
    """RGBA layer that turns display image `base` into `target` when laid on top (additive light, no blend mode needed)."""
    a = np.clip((target - base) / np.maximum(1 - base, .02), 0, 1).max(-1); a = np.where(a < thr, 0, a); c = np.clip((target - base * (1 - a[..., None])) / np.maximum(a[..., None], 1e-3), 0, 1); return c.astype(np.float32), a.astype(np.float32)
def crop(name, c, a, S, q=78, pad=2, soft=10):
    """Trim to where alpha lives; returns the box in panel units."""
    ys, xs = np.where(a > 0); y0, y1, x0, x1 = max(0, ys.min() - pad), min(a.shape[0], ys.max() + pad + 1), max(0, xs.min() - pad), min(a.shape[1], xs.max() + pad + 1); save(OUT / name, c[y0:y1, x0:x1], a[y0:y1, x0:x1], q); return [round(v / S, 2) for v in (x0, y0, x1 - x0, y1 - y0)]
def grid(h, w): y, x = np.mgrid[0:h, 0:w].astype(np.float32); return x / w, y / h

def pinout():
    L = layers(EXR / "pinout.exr"); h, w = L[""].shape[:2]; S = w / 1200; x, y = grid(h, w); px, py = x * 1200, y * 500; R = json.load(open(OUT / "pinout.json")); R = R["routes"] if isinstance(R, dict) else R
    v = 1 - .50 * np.clip((np.abs(px - 600) - 250) / 350, 0, 1) ** .8 - .42 * np.exp(-((px - 170) / 260) ** 2 - ((py - 60) / 110) ** 2); v = np.clip(v, .25, 1)[..., None]      # keep the lettering zones quiet
    ex = lambda k, g: L[k] * g * v; EV = -.05; f = lambda z: film(bloom(z, 1.0, .10, (3, 10, 34)), EV, 1.16, 1.10)
    base = ex("key", 1.0) + ex("dr", .55); b = f(base); save(OUT / "pinout.webp", b, None, 90); meta = {}
    sw = f(base + ex("sweep", 1.35)); s = np.clip((sw - b) / np.maximum(1 - b, .05), 0, 1); s = cv2.GaussianBlur(s, (0, 0), .6); save(OUT / "pinout-sweep.webp", cv2.resize(s, (w * 2 // 3, h * 2 // 3), interpolation=cv2.INTER_AREA), None, 62)
    c, a = over(b, f(base + ex("dr", 1.6))); win = np.clip(1.6 - np.hypot(px - 600, py - 290) / 95, 0, 1); meta["dr"] = crop("pinout-dr.webp", c, a * win, S, 80)
    for i, r in enumerate(R):
        cx, cy = r["pts"][-1]; c, a = over(b, f(base + ex(f"L{i}", 1.15))); win = np.clip(1.5 - np.hypot(px - cx, (py - cy) * 1.1) / 78, 0, 1) ** 1.2; a = a * win; a[a < .012] = 0; meta[f"L{i}"] = crop(f"pinout-led{i}.webp", c, a, S, 78)
    meta["routes"] = R; json.dump(meta, open(OUT / "pinout.json", "w")); full = f(base + ex("dr", 1.0) + ex("sweep", .5) + sum(ex(f"L{i}", 1.1) for i in (0, 2, 5, 7))); cv2.imwrite(str(WORK / "r" / "pinout_full.png"), (full * 255)[..., ::-1])

def banner():
    L = layers(EXR / "banner.exr"); al = L["alpha"]; h, w = al.shape; S = w / 1200; f = lambda z: film(bloom(z, 1.0, .10, (3, 10, 34)), .15, 1.14, 1.10); K = L["key"] * 1.12; b = f(K + L["dr"] * .8 + L["holo"] * .6); x, y = grid(h, w)
    keep = al > .004; save(OUT / "banner-board.webp", np.where(keep[..., None], b, 0), al, 90)
    t = f(K + L["dr"] * .8 + L["holo"] * 9.0); s = np.clip((t - b) / np.maximum(1 - b, .05), 0, 1) * al[..., None]; meta = json.load(open(OUT / "banner.json"))
    ys, xs = np.where(s.max(-1) > .02); bx = [xs.min(), ys.min(), xs.max() + 1, ys.max() + 1]; bx = [int(v) for v in bx]; c = s[bx[1]:bx[3], bx[0]:bx[2]]; save(OUT / "banner-holo.webp", c, None, 70); meta["holo"] = [round(v / S, 2) for v in (bx[0], bx[1], bx[2] - bx[0], bx[3] - bx[1])]
    c, a = over(b, f(K + L["dr"] * 3.0 + L["holo"] * .6)); a *= al; a[a < .012] = 0; meta["dr"] = crop("banner-dr.webp", c, a, S, 78)
    T = layers(EXR / "title.exr"); ta = T["alpha"]; tt = film(bloom(T[""], 1.5, .05, (2, 6)), -.62, 1.10, 1.08); save(OUT / "banner-title.webp", tt, ta, 88); json.dump(meta, open(OUT / "banner.json", "w"))
    k = 1.5; W_, H_ = int(1270 * k), int(530 * k); import subprocess; subprocess.run([str(WORK / "sky"), str(W_), str(H_), str(k), str(EXR / "sky.f32")], check=True); q = np.fromfile(EXR / "sky.f32", np.float32).reshape(H_, W_, 3); q = film(bloom(q, .8, .10, (3, 9, 26)), -.55, 1.42, 1.18)
    x, y = grid(H_, W_); px, py = x * 1270 - 35, y * 530 - 15; dark = np.clip((px - 250) / 420, .0, 1) ** 1.1 * .80 + .20; dark *= 1 - .45 * np.exp(-((px - 930) / 210) ** 2 - ((py - 170) / 210) ** 2); q = q * dark[..., None] + INK * (1 - dark[..., None]) * .9; save(OUT / "banner-sky.webp", q, None, 90)
    # preview
    P = cv2.resize(q, None, fx=1, fy=1)[int(15 * k):int(515 * k), int(35 * k):int(1235 * k)].copy(); P = P * (1 - al[..., None]) + b * al[..., None]; P[bx[1]:bx[3], bx[0]:bx[2]] = 1 - (1 - P[bx[1]:bx[3], bx[0]:bx[2]]) * (1 - s[bx[1]:bx[3], bx[0]:bx[2]] * .9)
    t2 = cv2.resize(np.dstack([tt * ta[..., None], ta]), (int(625 * S), int(300 * S)), interpolation=cv2.INTER_AREA); y0, x0 = int(90 * S), int(20 * S); P[y0:y0+t2.shape[0], x0:x0+t2.shape[1]] = P[y0:y0+t2.shape[0], x0:x0+t2.shape[1]] * (1 - t2[..., 3:]) + t2[..., :3]
    cv2.imwrite(str(WORK / "r" / "banner_full.png"), (np.clip(P, 0, 1) * 255)[..., ::-1])
def hole():
    """Sky and hole as one still, plus the animated crop (24 frames, cross-faded in the SVG)."""
    g = lambda z: film(bloom(z, 1.0, .12, (4, 14, 50)), .22, 1.22, 1.10); x = np.fromfile(EXR / "hbg_00.f32", np.float32).reshape(840, 1800, 4)[..., :3]; b = g(x); px, py = grid(840, 1800); px, py = px * 1200, py * 560
    d = 1 - .55 * np.exp(-((px - 200) / 330) ** 2 - ((py - 50) / 110) ** 2) - .35 * np.exp(-((px - 200) / 330) ** 2 - ((py - 510) / 90) ** 2); save(OUT / "hole.webp", b * d[..., None], None, 86); tot = 0
    for i in range(24):                                                         # bloom needs the full picture around the crop, so paste the frame into the still first
        y = np.fromfile(EXR / f"hf_{i:02d}.f32", np.float32).reshape(488, 825, 4)[..., :3]; S = 1.25; full = cv2.resize(x, (1500, 700), interpolation=cv2.INTER_AREA); full[125:613, 675:1500] = y; o = g(full)[125:613, 675:1500]; save(OUT / f"hole-{i:02d}.webp", o, None, 66); tot += os.path.getsize(OUT / f"hole-{i:02d}.webp")
    print("frames KB", tot // 1024)
def silicon():
    f = lambda z, ev=.10: film(bloom(z, 1.0, .10, (3, 10, 36)), ev, 1.16, 1.10); L = layers(EXR / "sil_base.exr"); h, w = L[""].shape[:2]; S = w / 1200; x, y = grid(h, w); px, py = x * 1200, y * 520; m = json.load(open(OUT / "silicon.json"))
    v = 1 - .62 * np.clip((150 - py) / 150, 0, 1) ** .7 - .35 * np.clip((py - 455) / 65, 0, 1) - .24 * np.exp(-((py - 185) / 62) ** 2) * np.clip((px - 330) / 60, 0, 1); v = v[..., None]; KY = .80; k0 = L["key"] * KY * v; B = k0 + L["melt"] * .85; b = f(B); save(OUT / "sil-base.webp", b, None, 88)
    t = f(k0 + L["melt"] * 1.35); s = np.clip((t - b) / np.maximum(1 - b, .05), 0, 1); r = np.s_[int(90*S):int(520*S), 0:int(420*S)]; s = s * np.clip((420 - px) / 80, 0, 1)[..., None]; save(OUT / "sil-melt.webp", cv2.resize(s[r], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), None, 60); m["melt_box"] = [0, 90, 420, 430]
    for q in "ABC":
        P = layers(EXR / f"sil_print{q}.exr"); r = np.s_[int(188*S):int(424*S), int(332*S):int(712*S)]; z = (P["key"] * KY + P[""] - P["key"]); o = f(z[r] * 1.0); save(OUT / f"sil-print{q}.webp", o, None, 84)
    m["print_box"] = [332, 188, 380, 236]; C = layers(EXR / "sil_chip.exr"); r = np.s_[int(190*S):int(440*S), int(790*S):int(1150*S)]; ck = C["key"] * KY * v; c0 = f(ck + C["dr"] * .7); X, Y = (px - 970) / 172, (py - 316) / 118; al = np.clip((1.02 - np.hypot(X, Y)) * 7, 0, 1); save(OUT / "sil-chip.webp", c0[r], al[r], 86); m["chip_box"] = [790, 190, 360, 250]
    c, a = over(c0, f(ck + C["dr"] * 2.6)); a = a * al; tmp = np.zeros_like(a); tmp[r] = a[r]; m["dr_box"] = crop("sil-dr.webp", c, tmp, S, 76)
    for n, e in (("boule", .15), ("head", .25), ("die", .1)):
        D = layers(EXR / f"sil_{n}.exr"); z = D["key"] * (1.1 if n != "die" else 1); z = z + (D.get("uv", 0) if n == "head" else (D[""] - D["key"]) if n == "die" else 0); o = f(z, e); al = D["alpha"]; ys, xs = np.where(al > .01); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; save(OUT / f"sil-{n}.webp", o[y0:y1, x0:x1], al[y0:y1, x0:x1], 88); m[n + "_box"] = [round(float(q) / S, 2) for q in (x0, y0, x1 - x0, y1 - y0)]
    json.dump(m, open(OUT / "silicon.json", "w"))

def lit(L, base, b, f, g, gain, cx, cy, r, S, name, q=80, asp=1.0, pw=1.2):
    """One lamp switched on, cut out as a sprite centred on the lamp. Returns its box relative to the lamp."""
    h, w = b.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); c, a = over(b, f(base + L[g] * gain)); a = a * np.clip(1.45 - np.hypot(x / S - cx, (y / S - cy) * asp) / r, 0, 1) ** pw; a[a < .010] = 0; B = crop(name, c, a, S, q); return [round(B[0] - cx, 2), round(B[1] - cy, 2), B[2], B[3]]

def qubits():
    L = layers(EXR / "qubits.exr"); h, w = L[""].shape[:2]; S = w / 1200; f = lambda z: film(bloom(z, 1.0, .10, (3, 10, 36)), -.05, 1.18, 1.10); m = json.load(open(OUT / "qubits.json")); x, y = grid(h, w); px, py = x * 1200, y * 690
    v = 1 - .72 * np.clip((128 - py) / 60, 0, 1) - .25 * np.exp(-((px - 590) / 260) ** 2 - ((py - 415) / 40) ** 2); q = np.clip((py - 108) / 58, 0, 1); q = q * q * (3 - 2 * q); e = np.clip((px - 280) / 90, 0, 1); e = e * e * (3 - 2 * e); v = (np.clip(v, .1, 1) * ((.05 + .95 * q) * (1 - e) + e))[..., None]; k = L["key"] * v; B = k + L["dr"] * .8; b = f(B); save(OUT / "qubits.webp", b, None, 90); mm = {}
    for g, cx, cy, gain in (("gH", 566, 204, 1.0), ("gC0", 668, 240, 1.0), ("gC1", 770, 310, 1.0)): mm[g] = [cx, cy] + lit(L, B, b, f, g, gain, cx, cy, 92, S, f"qb-{g}.webp")
    c, a = over(b, f(B + L["mt"] * 1.0)); a = a * np.clip(1.4 - np.abs(px - 852) / 70, 0, 1) * np.clip((420 - py) / 40, 0, 1); a[a < .01] = 0; mm["mt"] = crop("qb-mt.webp", c, a, S, 82); c, a = over(b, f(B + L["bars"] * 1.0)); a = a * np.clip((px - 885) / 30, 0, 1) * np.clip((430 - py) / 40, 0, 1); a[a < .01] = 0; mm["bars"] = crop("qb-bars.webp", c, a, S, 82)
    mm["dr_"] = lit(L, B, b, f, "dr", 3.0, 192, 578, 62, S, "qb-dr.webp"); m.update(mm); json.dump(m, open(OUT / "qubits.json", "w"))

def neural():
    from net import HP, NX, OP, POS
    L = layers(EXR / "neural.exr"); h, w = L[""].shape[:2]; S = w / 1200; f = lambda z: film(bloom(z, 1.0, .10, (3, 10, 36)), -.05, 1.18, 1.10); x, y = grid(h, w); px, py = x * 1200, y * 520; v = np.clip(1 - .55 * np.clip((132 - py) / 90, 0, 1) - .30 * np.clip((py - 455) / 60, 0, 1) * np.clip((px - 440) / 40, 0, 1), .1, 1)[..., None]
    ss = lambda q: (lambda t: t * t * (3 - 2 * t))(np.clip(q, 0, 1)); v = v * (1 - .50 * ss((px - 232) / 80) * ss((838 - px) / 46) * ss((py - 92) / 80) * ss((476 - py) / 66))[..., None]; B = L["key"] * v; b = f(B); save(OUT / "neural.webp", b, None, 90); m = {}; m["px"] = lit(L, B, b, f, "px", 1.0, *POS[17], 44, S, "nn-px.webp"); m["na"] = lit(L, B, b, f, "na", 1.0, *HP[5], 29, S, "nn-na.webp"); m["nv"] = lit(L, B, b, f, "nv", 1.0, *HP[6], 29, S, "nn-nv.webp"); m["ob"] = lit(L, B, b, f, "ob", 1.0, *OP[4], 42, S, "nn-ob.webp")
    c, a = over(b, f(B + L["br"])); a = a * np.clip(3.4 - np.abs(py - OP[4][1]) / 2.4, 0, 1) * (px > 876); a[a < .02] = 0; q = crop("nn-br.webp", c, a, S, 80); m["br"] = [round(q[0] - OP[4][0], 2), round(q[1] - OP[4][1], 2), q[2], q[3]]
    for i in range(11): m[f"x{i}"] = [NX[i], 474] + lit(L, B, b, f, f"x{i:02d}", 1.0, NX[i], 474, 46, S, f"nn-x{i:02d}.webp", 78)
    json.dump(m, open(OUT / "neural.json", "w"))

def tunnel():
    """Still of the calm tank, then for each frame only the pixels the wave changes."""
    f = lambda z: film(bloom(z, .9, .12, (3, 9, 30)), .28, 1.16, 1.12); L = layers(EXR / "tun_base.exr"); h, w = L[""].shape[:2]; x, y = grid(h, w); px, py = x * 1200, y * 550; V = lambda px, py: np.clip(1 - .62 * np.clip((140 - py) / 110, 0, 1) - .40 * np.clip((py - 478) / 55, 0, 1), .1, 1)[..., None]
    save(OUT / "tunnel.webp", f(L[""] * V(px, py)), None, 90); x, y = grid(550, 1200); v = V(x * 1200, y * 550); b0 = f(cv2.resize(L[""], (1200, 550), interpolation=cv2.INTER_AREA) * v); m = json.load(open(OUT / "tunnel.json")); fr = []; tot = 0; N = len([1 for i in range(96) if (EXR / f"tun_{i:03d}.exr").exists()])
    for i in range(N):
        d = load(EXR / f"tun_{i:03d}.exr"); r = np.s_[166:469]; z = np.zeros((550, 1200, 3), np.float32) + cv2.resize(L[""], (1200, 550), interpolation=cv2.INTER_AREA); z[r] = oidn(d[""][r], d["A"][r], d["N"][r]); g = f(z * v); df = cv2.GaussianBlur(np.abs(g - b0).max(-1), (0, 0), 1.6); df[:172] = 0; df[463:] = 0
        k = cv2.dilate((df > .030).astype(np.uint8), np.ones((9, 9), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(k); 
        for q in range(1, n):
            if st[q, 4] < 900: k[lab == q] = 0
        al = np.clip(cv2.GaussianBlur(k.astype(np.float32), (0, 0), 5) * 1.5 - .25, 0, 1); al[al < .02] = 0
        if al.max() == 0: fr.append(None); continue
        nm = f"tun-{i:02d}.webp"; fr.append(crop(nm, g, np.round(al * 24) / 24, 1.0, 72, 0)); tot += os.path.getsize(OUT / nm)
    m["frames"] = fr; json.dump(m, open(OUT / "tunnel.json", "w")); print("frames", N, "KB", tot // 1024)

if __name__ == "__main__":
    for n in sys.argv[1:]: globals()[n]()
