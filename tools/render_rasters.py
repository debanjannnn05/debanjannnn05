"""Offline art renders (numpy + pillow + scipy). Only needed if you want to change the look.
  python tools/render_rasters.py hole|sky|galaxy"""
import sys, numpy as np
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter as blur, map_coordinates
OUT = Path(__file__).resolve().parents[1] / "assets" / "raster"
rng = np.random.default_rng(24)

def noise(w, h, cx, cy, wrapx=False):
    g = rng.random((cy + 3, cx + (0 if wrapx else 3)))
    y, x = np.mgrid[0:h, 0:w].astype(float)
    return map_coordinates(g, [y / h * cy + 1, x / w * cx], order=3, mode="grid-wrap" if wrapx else "nearest")
def fbm(w, h, cx, cy, octs=6, gain=.55, wrapx=False):
    s = 0; a = 1; n = 0
    for i in range(octs):
        s = s + a * noise(w, h, cx * 2**i, cy * 2**i, wrapx); n += a; a *= gain
    return s / n
def stars(w, h, n, lum=1.0, prob=None, pw=3.2):
    im = np.zeros((h, w, 3))
    xs = rng.integers(0, w, n); ys = rng.integers(0, h, n)
    if prob is not None:
        k = rng.random(n) < prob[ys, xs]; xs, ys = xs[k], ys[k]
    b = rng.power(.35, len(xs)) ** pw * lum
    t = rng.random(len(xs))[:, None]
    col = np.array([1, .82, .62]) * (1 - t) + np.array([.68, .82, 1]) * t
    np.add.at(im, (ys, xs), b[:, None] * col)
    return im
def glow(im, parts):
    return im + sum(k * np.stack([blur(im[..., c], s) for c in range(3)], -1) for s, k in parts)
def save(im, name, q=82):
    im = np.clip(im, 0, 1); Image.fromarray((im * 255 + .5).astype("uint8")).save(OUT / name, quality=q, optimize=True, subsampling=0)
    print(name, (OUT / name).stat().st_size // 1024, "KB")

def hole(W=528, H=352, cols=6, rows=6):
    """Schwarzschild black hole: photon paths integrated backwards from the camera (r_s = 1)."""
    S = 2; w, h = W * S, H * S; inc = np.radians(9.5); D = 22.; fov = 1.06
    y, x = np.mgrid[0:h, 0:w]; u = (x + .5 - w / 2) / w * fov; v = -(y + .5 - h / 2) / w * fov
    roll = np.radians(-13); u, v = u * np.cos(roll) - v * np.sin(roll), u * np.sin(roll) + v * np.cos(roll)
    cam = np.array([0, D * np.sin(inc), -D * np.cos(inc)]); f = -cam / D
    r_ = np.array([1., 0, 0]); up = np.cross(f, r_); up *= np.sign(up[1])
    d = f + u[..., None] * r_ + v[..., None] * up; d /= np.linalg.norm(d, axis=-1, keepdims=True)
    d = d.reshape(-1, 3); p = np.tile(cam, (len(d), 1)); L = np.cross(p, d); h2 = (L**2).sum(-1)
    alive = np.ones(len(p), bool); hits = []
    for i in range(900):
        r = np.linalg.norm(p, axis=1); dt = np.clip(.07 * r, .02, .9) * .6
        acc = lambda q: -1.5 * h2[:, None] * q / (np.linalg.norm(q, axis=1)[:, None] ** 5 + 1e-9)
        dm = d + acc(p) * dt[:, None] / 2; pn = p + dm * dt[:, None]; dn = dm + acc(pn) * dt[:, None] / 2
        pn = np.where(alive[:, None], pn, p); c = alive & (p[:, 1] * pn[:, 1] < 0)
        if c.any():
            ix = np.where(c)[0]; t = p[ix, 1] / (p[ix, 1] - pn[ix, 1]); q = p[ix] + (pn[ix] - p[ix]) * t[:, None]
            R = np.hypot(q[:, 0], q[:, 2]); k = (R > 2.6) & (R < 9.6)
            hits.append((ix[k], R[k], np.arctan2(q[k, 2], q[k, 0]), d[ix[k]] / np.linalg.norm(d[ix[k]], axis=1)[:, None]))
        p, d = pn, np.where(alive[:, None], dn, d); r = np.linalg.norm(p, axis=1)
        alive &= (r > 1.01) & ~((r > 26) & ((p * d).sum(1) > 0))
        if not alive.any(): break
    N = fbm(2048, 256, 7, 9, 6, .62, True); N = (N - N.min()) / (N.max() - N.min())
    n = cols * rows; sheet = np.zeros((H * rows, W * cols, 3))
    for fi in range(n):
        t = fi / n; im = np.zeros((w * h, 3)); trans = np.ones(w * h)
        for ix, R, ph, dirn in hits:
            om = 3.6 * (3.0 / R) ** 1.5; s = 0
            for o in (0, .5):                       # two half-offset flows cross-faded => seamless loop
                q = (t + o) % 1; a = (ph - om * (q - .5) * 1.7 + o * 5) / (2 * np.pi) % 1
                s = s + (1 - abs(2 * q - 1)) * map_coordinates(N, [(R - 2.6) / 7 * 255, a * 2048], order=1, mode="grid-wrap")
            e = np.clip((R - 2.6) / .45, 0, 1) * np.clip((9.6 - R) / 4.6, 0, 1) ** 1.3
            dens = e * np.clip(s * 2.3 - .62, 0, 1.4)
            vel = np.sqrt(.5 / (R - 1)) * .8; vt = np.stack([-np.sin(ph), 0 * ph, np.cos(ph)], 1)
            g = np.sqrt(1 - 1.5 / R) / (1 + vel * (vt * dirn).sum(1)); T = (3.1 / R) ** .62 * g
            I = dens * (3.1 / R) ** 1.25 * g ** 2.4 * 3.0
            col = np.stack([np.clip(1.25 * T + .42, 0, 1.2), np.clip(1.0 * T - .02, 0, 1.1) ** 1.25, np.clip(1.05 * T - .28, 0, 1.2) ** 1.7], 1)
            im[ix] += (trans[ix] * I)[:, None] * col; trans[ix] *= np.clip(1 - dens * .75, 0, 1)
        im = im.reshape(h, w, 3).reshape(H, S, W, S, 3).mean((1, 3))
        im = glow(im, [(3, .22), (11, .16), (34, .16)]); im = 1 - np.exp(-1.35 * im)
        yy, xx = np.mgrid[0:H, 0:W]; edge = np.minimum.reduce([xx, W - 1 - xx, yy, H - 1 - yy]) / 46
        im *= np.clip(edge, 0, 1)[..., None] ** 1.2
        r0, c0 = divmod(fi, cols); sheet[r0 * H:(r0 + 1) * H, c0 * W:(c0 + 1) * W] = im
    save(sheet, "hole-sheet.jpg", 64); save(sheet[:H, :W], "hole-frame.jpg", 88)

def sky(w=1600, h=560):
    y, x = np.mgrid[0:h, 0:w]; a = np.radians(-19); cx, cy = w * .66, h * .47
    wob = (fbm(w, h, 4, 2, 4) - .5) * 120
    X = (x - cx) * np.cos(a) + (y - cy) * np.sin(a); Y = -(x - cx) * np.sin(a) + (y - cy) * np.cos(a) + wob
    core = np.exp(-(X / 430) ** 2); wid = 62 + 62 * core
    band = np.exp(-(abs(Y) / wid) ** 1.6) * (.34 + .9 * core)
    cloud = fbm(w, h, 9, 4, 7, .6); d1 = fbm(w, h, 8, 4, 7, .62); d2 = fbm(w, h, 14, 6, 6, .6)
    dust = np.clip((d1 - .47) * 6.5, 0, 1) * np.exp(-((Y + 6) / (wid * .62)) ** 2) + .6 * np.clip((d2 - .54) * 7, 0, 1) * np.exp(-(Y / wid) ** 2)
    lum = band * np.clip(cloud * 2.3 - .45, .08, 2) * np.exp(-2.3 * dust)
    warm, cool = np.array([1., .70, .42]), np.array([.46, .50, 1.]); m = np.clip(core * 1.15 - .12 + (cloud - .5), 0, 1)[..., None]
    im = lum[..., None] * (warm * m + cool * (1 - m)) * .95 + (dust * band * .10)[..., None] * np.array([.85, .3, .16])
    neb = np.exp(-(Y / 210) ** 2) * fbm(w, h, 5, 3, 5); im += neb[..., None] * np.array([.10, .06, .22]) * .8
    for _ in range(16):
        X0 = rng.normal(0, 360); Y0 = rng.normal(0, 34); s = rng.uniform(4, 13)
        im += (np.exp(-(((X - X0)**2 + (Y - Y0)**2) / s**2)) * .34 * np.clip(d2*2.2-.5,0,1))[..., None] * np.array([1, .26, .42])
    im += stars(w, h, 60000, .55, np.clip(lum * 1.1 + .03, 0, 1)); st = stars(w, h, 2600, 1.0); big = stars(w, h, 150, 7, None, 1)
    im += st + glow(big, [(1, 2.4), (3.5, 3)]) * .5
    im = im + np.array([.018, .02, .042]); im = 1 - np.exp(-1.5 * im)
    save(im, "sky.jpg", 80)

def galaxy(n=1000):
    s = n; im = np.zeros((s, s, 3)); c = s / 2; K = s * .0268          # px per kly-ish
    def splat(x, y, col, b):
        xi = np.round(c + x * K).astype(int); yi = np.round(c + y * K).astype(int); k = (xi >= 0) & (xi < s) & (yi >= 0) & (yi < s)
        np.add.at(im, (yi[k], xi[k]), (b[:, None] * col)[k])
    pitch = np.tan(np.radians(13.5)); N = 900000
    r = rng.gamma(2.2, 3.1, N); r = r[(r > 2.6) & (r < 17)]; N = len(r); arm = rng.integers(0, 4, N); strong = np.where(arm % 2 == 0, 1., .62)
    th = np.log(r / 3) / pitch + arm * np.pi / 2; sc = rng.standard_t(3, N) * (.20 + .012 * r); th += sc
    t = np.clip(abs(sc) * 2.2 + rng.normal(0, .15, N), 0, 1)[:, None]
    col = np.array([.50, .64, 1.]) * (1 - t) + np.array([1, .80, .62]) * t
    splat(r * np.cos(th), r * np.sin(th), col, strong * .13 * rng.exponential(1, N))
    M = 420000; bx, by = rng.normal(0, 2.0, M), rng.normal(0, .72, M); q = np.radians(28)
    splat(bx * np.cos(q) - by * np.sin(q), bx * np.sin(q) + by * np.cos(q), np.tile([1, .74, .46], (M, 1)), np.full(M, .04))
    for _ in range(330):
        r = rng.uniform(3.5, 14); a = rng.integers(0, 4); th = np.log(r / 3) / pitch + a * np.pi / 2 + rng.normal(0, .05); k = rng.integers(30, 260)
        sp = rng.uniform(.04, .16); C = [1, .30, .46] if rng.random() < .6 else [.6, .78, 1]
        splat(r * np.cos(th) + rng.normal(0, sp, k), r * np.sin(th) + rng.normal(0, sp, k), np.tile(C, (k, 1)), np.full(k, .13))
    im = np.stack([blur(im[..., i], .7) for i in range(3)], -1)
    y, x = np.mgrid[0:s, 0:s]; X, Y = (x - c) / K, (y - c) / K; R = np.hypot(X, Y) + 1e-6; T = np.arctan2(Y, X)
    ph = (T - np.log(R / 3) / pitch + .17) * 4; lane = np.exp(3.2 * (np.cos(ph) - 1)) * np.clip((R - 2) / 2, 0, 1) * np.clip((16 - R) / 8, 0, 1)
    im *= np.exp(-1.2 * lane * np.clip(fbm(s, s, 16, 16, 6, .65) * 2.8 - .75, 0, 1.4))[..., None]
    im = glow(im, [(4, .35), (16, .28), (50, .22)]); im = 1 - np.exp(-1.55 * im)
    im *= np.clip((c - np.hypot(x - c, y - c)) / 70, 0, 1)[..., None]
    save(im, "galaxy.jpg", 80)
for k in sys.argv[1:]: globals()[k]()
