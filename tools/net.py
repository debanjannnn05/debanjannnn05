"""The 35-12-9 network that reads his name: training, activations and the wiring drawn in the panel (numpy)."""
import numpy as np
G = {"D": "11110 10001 10001 10001 10001 10001 11110", "E": "11111 10000 10000 11110 10000 10000 11111", "B": "11110 10001 10001 11110 10001 10001 11110", "A": "01110 10001 10001 11111 10001 10001 10001", "N": "10001 11001 10101 10101 10011 10001 10001",
     "J": "00111 00010 00010 00010 00010 10010 01100", "R": "11110 10001 10001 11110 10100 10010 10001", "O": "01110 10001 10001 10001 10001 10001 01110", "Y": "10001 10001 01010 00100 00100 00100 00100"}
WORD, K, NH = "DEBANJANROY", list(G), 12
GX, GY, S = 60, 160, 32; POS = [(GX + (i % 5) * S + S / 2, GY + (i // 5) * S + S / 2) for i in range(35)]; HP = [(520 + (34 if i % 2 else -34), 142 + i * 25.5) for i in range(NH)]; OP = [(850, 142 + i * 35) for i in range(9)]
NX = [76 + (i + (i > 7) * .75) * 31.5 for i in range(11)]
def train():
    r = np.random.default_rng(1); X0 = np.array([[int(c) for c in G[k].replace(" ", "")] for k in K], float); W1 = r.normal(0, .3, (35, NH)); b1 = np.zeros(NH); W2 = r.normal(0, .3, (NH, 9)); b2 = np.zeros(9)
    def fw(x): h = np.tanh(x @ W1 + b1); z = h @ W2 + b2; e = np.exp(z - z.max(1, keepdims=True)); return h, e / e.sum(1, keepdims=True)
    for _ in range(5000):
        y = r.integers(0, 9, 64); x = X0[y] + r.normal(0, .35, (64, 35)); h, p = fw(x); g = p.copy(); g[np.arange(64), y] -= 1; g /= 64; gh = g @ W2.T * (1 - h * h)
        W2 -= .25 * (h.T @ g + 1e-4 * W2); b2 -= .25 * g.sum(0); W1 -= .25 * (x.T @ gh + 1e-4 * W1); b1 -= .25 * gh.sum(0)
    y = r.integers(0, 9, 20000); acc = (fw(X0[y] + r.normal(0, .35, (20000, 35)))[1].argmax(1) == y).mean(); ids = [K.index(c) for c in WORD]; x = np.clip(X0[ids] + r.normal(0, .2, (11, 35)), 0, 1); h, p = fw(x); assert (p.argmax(1) == ids).all()
    e1 = [(int(i), j, W1[i, j]) for j in range(NH) for i in np.argsort(-abs(W1[:, j]))[:9]]; q = np.quantile(abs(W2), .42); e2 = [(j, k, W2[j, k]) for j in range(NH) for k in range(9) if abs(W2[j, k]) >= q]
    return dict(acc=float(acc), x=x, h=h, p=p, e1=e1, e2=e2)
def bez(a, b, k): return a, (a[0] + k, a[1]), (b[0] - k, b[1]), b                 # same curve in the render and in the SVG
