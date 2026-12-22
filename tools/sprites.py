"""Small light sprites for the banner: photographic stars, a comet, the projector beam and the hologram itself. numpy + opencv."""
import sys; from lib3d import *
from pathlib import Path
OUT = Path(__file__).resolve().parents[1] / "assets" / "raster"
def noise(h, w, s, seed, o=5):
    r = np.random.default_rng(seed); a = np.zeros((h, w), np.float32); k = 1
    for i in range(o):
        q = r.random((max(2, int(h / s * 2 ** i) + 2), max(2, int(w / s * 2 ** i) + 2)), np.float32); a += cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC) * k; k *= .55
    return (a - a.min()) / (a.max() - a.min())
def out(name, rgb, q=82):
    c, a = glow_rgba(np.clip(rgb, 0, 1)); a[a < .012] = 0; save(OUT / name, c, a, q)

def star(name, tint, n=128, spike=1.0):
    y, x = (np.mgrid[0:n, 0:n] - (n - 1) / 2).astype(np.float32); r = np.hypot(x, y); t = np.array(tint, np.float32)
    core = np.exp(-(r / 2.6) ** 2) * 3; halo = .34 * np.exp(-r / 6.5) + .10 * np.exp(-r / 17); a1 = math.radians(18); u, v = x * math.cos(a1) + y * math.sin(a1), -x * math.sin(a1) + y * math.cos(a1)
    sp = sum(np.exp(-np.abs(p) / .75) * np.exp(-np.abs(q) / 15) * .55 for p, q in ((u, v), (v, u))) * spike; fade = np.clip(1 - r / (n / 2), 0, 1) ** 1.2
    i = (core[..., None] * np.array([1, 1, 1]) + (halo + sp)[..., None] * t) * fade[..., None]; out(name, 1 - np.exp(-i * 1.5), 80)

def comet():
    """Head at right-centre moving left-down: straight blue ion tail, broad curved dust tail with striations."""
    W_, H_ = 660, 260; y, x = np.mgrid[0:H_, 0:W_].astype(np.float32); hx, hy = 40, 200; X, Y = x - hx, hy - y; L = 600
    s = np.clip(X / L, 0, 1.2); on = 1 / (1 + np.exp(-X / 3)); a = math.radians(9); ion = X * math.sin(a) - Y * math.cos(a); st = noise(H_, W_, 60, 3)
    wig = ion + 3.5 * np.sin(X * .028) * s; ionI = sum(np.exp(-((wig - o * (4 + 26 * s)) / (1.6 + 5 * s)) ** 2) * g for o, g in ((0, 1), (.35, .5), (-.4, .42), (.8, .2))) * np.exp(-s * 2.1) * (.7 + .6 * st)
    yc = X * .16 + 150 * s ** 2.0 * .72; wd = 5 + 74 * s ** 1.05; d = (Y - yc) / wd; dust = np.exp(-np.where(d < 0, (d * 1.5) ** 2, (d * .8) ** 2)) * np.exp(-s * 2.5) * (1 - np.exp(-X / 24)); stri = .90 + .15 * np.sin((X * .11 - Y * .30) * .9 + 5 * st); dust *= stri
    r = np.hypot(X, Y); coma = (1.5 * np.exp(-(r / 4.2) ** 2) + .9 * np.exp(-r / 7) + .26 * np.exp(-r / 18)) * np.clip(1 - r / 40, 0, 1) ** .8
    i = (ionI * on * .42)[..., None] * np.array([.30, .62, 1]) + (dust * on * .62)[..., None] * np.array([1, .86, .64]) + coma[..., None] * np.array([.62, 1, .90]); e = np.clip(np.minimum.reduce([x / 14, (W_ - x) / 60, y / 14, (H_ - y) / 14]), 0, 1)
    out("comet.webp", (1 - np.exp(-i * 1.35)) * e[..., None], 80)

def beam():
    """Light cone from the die up to the hologram, with rays and lit dust. Panel box x 745..1065, y 200..385."""
    k = 1.5; w, h = int(320 * k), int(190 * k); y, x = np.mgrid[0:h, 0:w].astype(np.float32); X, Y = (x / k - 160), 1 - y / h                     # Y 0 at the die, 1 at the top
    half = 34 + 92 * Y; q = X / half; edge = 1 / (1 + np.exp((np.abs(q) - .93) * 14)); ang = q * 9; r = np.random.default_rng(5); ray = np.interp(ang.ravel(), np.linspace(-14, 14, 400), cv2.GaussianBlur(r.random((1, 400), np.float32), (0, 0), 2.2)[0]).reshape(q.shape); ray = (ray - .5) * 3 + .8
    I = edge * np.clip(ray, .15, 1.6) * (np.exp(-Y * 1.9) * .95 + .10) * (.72 + .5 * noise(h, w, 90, 8)) * np.clip((1 - Y) * 5, 0, 1) * np.clip(Y * 16, 0, 1)
    i = I[..., None] * np.array([.36, .64, 1]) * .55; m = np.zeros((h, w), np.float32)
    for _ in range(190):
        yy = r.random() ** 1.4; xx = r.uniform(-1, 1) * (34 + 92 * yy) * .9; cv2.circle(m, (int((xx + 160) * k), int((1 - yy) * h)), 1 if r.random() < .8 else 2, float(r.uniform(.2, 1) * math.exp(-yy)), -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), .8); out("beam.webp", np.clip(i + m[..., None] * np.array([.7, .88, 1]) * .8, 0, 1), 76)

def hologram():
    """His profile picture as light. Tone comes from the photo; strand-level fur is synthesised along the coat's own direction;
    three depth layers (body, head, muzzle) are written separately so they can sway against each other."""
    from scipy import ndimage as nd
    old = cv2.imread(os.environ.get("HOLO", str(WORK / "src-hologram.webp")), -1).astype(np.float32) / 255; h, w = old.shape[:2]; lum = (old[..., :3] * old[..., 3:]).max(-1)
    ph = cv2.imread(os.environ.get("PHOTO", str(WORK / "src-avatar.jpg"))).astype(np.float32) / 255; ph = cv2.bilateralFilter(ph, 5, .05, 2); g = cv2.cvtColor(ph, cv2.COLOR_BGR2GRAY); up = cv2.resize(ph, (w, w), interpolation=cv2.INTER_LANCZOS4)
    M = np.array([[1, 0, 0], [0, .989, 10.8]], np.float32); up = cv2.warpAffine(up, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    sil = nd.binary_fill_holes(cv2.morphologyEx((old[..., 3] > .10).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)) > 0); lab, k = nd.label(sil); sil = lab == (1 + np.argmax(nd.sum(sil, lab, range(1, k + 1)))); sil = nd.binary_erosion(sil, iterations=7); sm = cv2.GaussianBlur(sil.astype(np.float32), (0, 0), 2.2)
    b, gr, rd = up[..., 0], up[..., 1], up[..., 2]; t = .55 * rd + .35 * gr + .10 * b; bg = cv2.GaussianBlur(t, (0, 0), 60); t = t - bg * .55; lo, hi = np.percentile(t[sil], (3, 98.5)); t = np.clip((t - lo) / (hi - lo), 0, 1.15).astype(np.float32)
    t = t.astype(np.float32); f = cv2.GaussianBlur(t, (0, 0), 2.5); gx, gy = cv2.Sobel(f, cv2.CV_32F, 1, 0), cv2.Sobel(f, cv2.CV_32F, 0, 1); q = lambda a: cv2.GaussianBlur(a, (0, 0), 11); A, B, D2 = q(gx * gx), q(gy * gy), q(gx * gy); c2, s2 = -(A - B), -2 * D2; mg = np.sqrt(c2 ** 2 + s2 ** 2) + 1e-9; coh = np.clip(mg / (A + B + 1e-6), 0, 1) ** 1.5
    fx, fy = x - 440, y - 545; bodyw = np.clip((y - 430) / 120, 0, 1) * np.clip((330 - x) / 120, 0, 1); fa = np.arctan2(fy, fx); fa = fa * (1 - bodyw) + bodyw * 2.35; th = .5 * np.arctan2(coh * s2 / mg + .75 * np.sin(2 * fa), coh * c2 / mg + .75 * np.cos(2 * fa)); ux, uy = np.cos(th).astype(np.float32), np.sin(th).astype(np.float32)     # coat grows away from the nose; follow the photo where it has a clear direction
    r = np.random.default_rng(2); nz = r.random((h, w), np.float32); nz = cv2.GaussianBlur(nz, (0, 0), .55); acc = np.zeros((h, w), np.float32); n = 0                     # line integral convolution: noise smeared along the fur
    for sg in (1, -1):
        px, py = x.copy(), y.copy(); dx, dy = ux * sg, uy * sg
        for i in range(13):
            acc += cv2.remap(nz, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) * (1 - i / 15); n += 1 - i / 15; vx, vy = cv2.remap(ux, px, py, cv2.INTER_LINEAR), cv2.remap(uy, px, py, cv2.INTER_LINEAR); s_ = np.sign(vx * dx + vy * dy) + 1e-6; dx, dy = vx * s_, vy * s_; px, py = px + dx, py + dy
    fur = acc / n; fur = np.clip((fur - fur.mean()) / fur.std() * .5, -1.4, 1.6); cig = np.float32(1) * np.clip(1 - np.abs((x - 470) * .70 - (y - 590) * .714) / 34, 0, 1) * (x > 455) * (y > 575); fur *= 1 - np.clip(cig * 3, 0, 1)
    d = np.clip(t, 0, 1.2) ** 1.0; d = d * (1 + .46 * fur * (.35 + .65 * np.clip(t * 1.6, 0, 1))) + .05; edge = np.clip(sm - cv2.GaussianBlur(sil.astype(np.float32), (0, 0), 9), 0, 1); rim = cv2.GaussianBlur(edge, (0, 0), 1.5) * 1.5
    ss = lambda v: v * v * (3 - 2 * v); fade = ss(np.clip((h - 25 - y) / 260, 0, 1)) * ss(np.clip((np.hypot((x + 40) / 1.0, (y - 800) / 1.15) - 130) / 230, 0, 1)); low = np.clip((y - 430) / 90, 0, 1); fade = fade * (1 - low + low * ss(np.clip((x - 30) / 150, 0, 1))); fade = np.maximum(fade, np.clip(cig * 2.2, 0, 1)); I = (d * 1.02 + rim * (.8 + .5 * fur) - cig * .42 * np.clip(.2 + ((x - 470) * .70 - (y - 590) * .714 + 30) / 60, 0, 1)) * sm; I = cv2.GaussianBlur(I, (0, 0), .7); I = np.clip(I, 0, 1.4) * fade
    c = np.stack([np.interp(I, [0, .25, .6, 1, 1.4], v) for v in ([0, .035, .22, .74, 1], [0, .12, .50, .92, 1], [0, .34, .92, 1, 1])], -1).astype(np.float32); halo = cv2.GaussianBlur(sm * fade, (0, 0), 16)[..., None] * np.array([.02, .07, .17], np.float32); c = np.clip(c + halo * (1 - sm[..., None]) + cv2.GaussianBlur(c, (0, 0), 12) * .16, 0, 1)
    blob = lambda cx, cy, rx, ry, p=2: np.clip(1.25 - np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2), 0, 1); S = lambda a: cv2.GaussianBlur(a, (0, 0), 22); front = np.clip(S(np.maximum(blob(420, 590, 150, 120) * 1.6, blob(560, 690, 120, 120) * 1.8)), 0, 1); head = np.clip(S(np.maximum(blob(400, 290, 330, 270) * 2.0, blob(660, 190, 160, 110) * 1.8)), 0, 1) * (1 - front); body = 1 - front - head
    H = 620; cv2.imwrite(str(WORK / "tex" / "holo_emit.png"), (c[..., ::-1] * 255).astype(np.uint8)); full = cv2.resize(c, (round(w * H / h), H), interpolation=cv2.INTER_AREA)
    for nm, m in (("body", body), ("head", head), ("front", front)):
        a = cv2.resize(c * m[..., None], (round(w * H / h), H), interpolation=cv2.INTER_AREA); m2 = a.max(-1) > .01; ys, xs = np.where(m2); save(OUT / f"holo-{nm}.webp", a, None, 86)
    cv2.imwrite(str(WORK / "r" / "holo_new.png"), (np.clip(full + np.array([.03, .03, .055]), 0, 1)[..., ::-1] * 255).astype(np.uint8))
def deepfield():
    """What you would really see from outside the galaxy: few stars, a scatter of globular clusters and far-off galaxies."""
    k = 1.5; w, h = int(1200 * k), int(540 * k); r = np.random.default_rng(12); I = np.zeros((h, w, 3), np.float32) + np.array([.0016, .0018, .0034], np.float32); I += cv2.resize(r.random((5, 9, 1), np.float32), (w, h), interpolation=cv2.INTER_CUBIC)[..., None] * np.array([.0010, .0009, .0022], np.float32)
    def dot(x, y, m, c, sg=.8, R=9):
        x0, y0 = int(x) - R, int(y) - R; yy, xx = np.mgrid[y0:y0+2*R+1, x0:x0+2*R+1]; ok = (xx >= 0) & (yy >= 0) & (xx < w) & (yy < h); d2 = (xx + .5 - x) ** 2 + (yy + .5 - y) ** 2; v = m * (np.exp(-d2 / (2 * sg * sg)) + .016 * np.exp(-np.sqrt(d2) / 2.4)); I[yy[ok], xx[ok]] += v[ok][:, None] * c
    for _ in range(900): t = r.random(); dot(r.uniform(0, w), r.uniform(0, h), min(3.5, .030 * (r.random() + 1e-5) ** (-1 / 1.25)), np.array([1, .78, .5] if t < .5 else [.72, .84, 1] if t > .75 else [1, .95, .88]))
    for _ in range(34):                                                         # distant galaxies: tiny inclined exponentials
        x, y, a, q, s = r.uniform(0, w), r.uniform(0, h), r.uniform(0, 3.14), r.uniform(.18, .9), r.uniform(1.3, 5.2) * (2.0 if r.random() < .12 else 1); R = int(s * 7); yy, xx = np.mgrid[int(y)-R:int(y)+R+1, int(x)-R:int(x)+R+1]; ok = (xx >= 0) & (yy >= 0) & (xx < w) & (yy < h); u, v = (xx - x) * math.cos(a) + (yy - y) * math.sin(a), (-(xx - x) * math.sin(a) + (yy - y) * math.cos(a)) / q; d = np.hypot(u, v) / s; th = np.arctan2(v, u)
        g = r.uniform(.05, .20) * (np.exp(-d) * (1 + .5 * np.cos(2 * th - 3 * np.log(d + .3)) * (d > .7)) + .8 * np.exp(-(d * 2.2) ** 2)); I[yy[ok], xx[ok]] += g[ok][:, None] * np.array([[1, .80, .58], [.70, .82, 1]][int(r.random() < .45)], np.float32)
    save(OUT / "deepfield.webp", film(bloom(I, .7, .08, (3, 9, 24)), .5, 1.15, 1.15), None, 84)

def galaxy():
    N = 1400; x = np.fromfile(str(WORK / "exr" / "gal.f32"), np.float32).reshape(N, N, 3); yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); d = np.hypot(xx - N / 2, yy - N / 2) / (N / 2); y = film(bloom(x, .9, .10, (4, 14, 60)), .95, 1.26, 1.20); y = np.clip((y - .006) / .994, 0, 1) * np.clip((1 - d) * 12, 0, 1)[..., None]; l = cv2.GaussianBlur(y.max(-1), (0, 0), 14); a = np.clip((l - .006) / .075, 0, 1); a = a * a * (3 - 2 * a) * np.clip((1 - d) * 9, 0, 1); a = np.round(cv2.GaussianBlur(a, (0, 0), 8) * 40) / 40; save(OUT / "galaxy.webp", y, a, 78)     # soft-edged disc, so no blend mode is needed
if __name__ == "__main__":
    for n in sys.argv[1:] or ["star", "comet", "beam"]:
        if n == "star": star("star-blue.webp", (.55, .70, 1)); star("star-gold.webp", (1, .66, .34)); 
        else: globals()[n]()
