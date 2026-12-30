"""Generates the leather surface maps (all tile seamlessly) used by every product.
   python hide.py [calf pebble croc cross]
   hide_<kind>_h.png  16-bit height      hide_<kind>_m.png  R valley, G tone, B gloss

   calf    fine full grain: follicle pores in drifts, a faint wrinkle net, a few growth lines
   pebble  tumbled leather: soft pillows of uneven size with broken creases between them
   croc    pressed crocodile pattern: broad belly scales running out to small round flank scales
   cross   fine diagonal cross-press, as used on hard-wearing cases"""
import os
import sys
import numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


class Hide:
    def __init__(self, n, mm):
        self.N, self.MM, self.k = n, mm, n / mm          # pixels, millimetres, pixels per mm

    def fbm(self, beta, lo_mm, hi_mm, seed, stretch=1.0, ang=0.0):
        """Tileable noise with features between lo_mm and hi_mm; stretch > 1 draws them out along `ang`."""
        r = np.random.default_rng(seed)
        f = np.fft.fftfreq(self.N) * self.N
        fx, fy = np.meshgrid(f.astype(np.float32), f.astype(np.float32))
        c, s = np.cos(ang), np.sin(ang)
        k = np.hypot((fx * c + fy * s) * stretch, -fx * s + fy * c); k[0, 0] = 1
        a = np.where((k >= self.MM / hi_mm) & (k <= self.MM / lo_mm), k ** (-beta / 2), 0)
        x = np.fft.ifft2(a * np.exp(2j * np.pi * r.random((self.N, self.N), dtype=np.float32))).real.astype(np.float32)
        return (x - x.mean()) / x.std()

    def voronoi(self, p, warp, k=3):
        """Distance (mm) to the crease between neighbouring cells, the cell id, and distance to its centre."""
        yy, xx = np.mgrid[0:self.N, 0:self.N].astype(np.float32)
        q = np.stack([(xx + warp[0]) % self.N, (yy + warp[1]) % self.N], -1).reshape(-1, 2)
        P = p % self.N
        d, i = cKDTree(P, boxsize=self.N).query(q, k=k, workers=-1)
        best = np.full(len(q), 1e9, np.float32)
        for j in range(1, k):
            ab = (P[i[:, j]] - P[i[:, 0]] + self.N / 2) % self.N - self.N / 2
            e = (d[:, j] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(ab, axis=1) + 1e-6)
            best = np.minimum(best, e)
        sh = (self.N, self.N)
        return best.reshape(sh) / self.k, i[:, 0].reshape(sh), (d[:, 0] / self.k).reshape(sh).astype(np.float32)

    def scatter(self, cell_mm, seed, jitter=.95):
        r = np.random.default_rng(seed)
        n = int(round(self.MM / cell_mm)); s = self.N / n
        gy, gx = np.mgrid[0:n, 0:n]
        return (np.stack([gx, gy], -1).reshape(-1, 2) + .5 + (gy.reshape(-1, 1) % 2) * [.5, 0] + jitter * (r.random((n * n, 2)) - .5)) * s

    def pits(self, per_mm2, rad_mm, seed, where, elong=1.6, ang=.5):
        """Follicle pores: tiny slanting pits, denser where `where` is high."""
        r = np.random.default_rng(seed)
        n = int(per_mm2 * self.MM ** 2)
        x, y = r.integers(0, self.N, n), r.integers(0, self.N, n)
        keep = r.random(n) < where[y, x]
        out = np.zeros((self.N, self.N), np.float32)
        np.add.at(out, (y[keep], x[keep]), r.uniform(.45, 1.0, keep.sum()).astype(np.float32))
        s = rad_mm * self.k
        f = np.fft.fftfreq(self.N).astype(np.float32)
        fx, fy = np.meshgrid(f, f)
        c, q = np.cos(ang), np.sin(ang)
        u, v = fx * c + fy * q, -fx * q + fy * c
        g = np.exp(-2 * np.pi ** 2 * ((u * s * elong) ** 2 + (v * s) ** 2))
        b = np.fft.ifft2(np.fft.fft2(out) * g).real
        return np.clip(b * (2 * np.pi * s * s * elong), 0, 1).astype(np.float32)

    def save(self, kind, h, valley, tone, gloss):
        h = (h - h.min()) / (h.max() - h.min())
        Image.fromarray((h * 65535).astype(np.uint16)).save(os.path.join(HERE, f"hide_{kind}_h.png"))
        m = np.clip(np.stack([valley, tone, gloss], -1), 0, 1)
        Image.fromarray((m * 255).astype(np.uint8)).save(os.path.join(HERE, f"hide_{kind}_m.png"))
        print(kind, "mean", round(float(h.mean()), 3), "std", round(float(h.std()), 3), flush=True)


def calf():
    H = Hide(2048, 64.0)
    w = [H.fbm(3.2, .8, 20, 1) * 10 + H.fbm(2.4, .2, 1.6, 3) * 2.4, H.fbm(3.2, .8, 20, 2) * 10 + H.fbm(2.4, .2, 1.6, 4) * 2.4]
    e, i, _ = H.voronoi(H.scatter(.62, 5), w)
    drift = ss(-1.1, 1.1, H.fbm(3.0, 5, 64, 7))                                # tight and open areas of the hide
    broken = ss(-.7, .9, H.fbm(2.2, .5, 6, 8))                                 # creases come and go
    net = np.exp(-(e / .075) ** 1.4) * (.25 + .75 * broken) * (.35 + .65 * drift)
    r = np.random.default_rng(1).random(i.max() + 1)[i]
    pore = np.maximum(H.pits(1.5, .060, 21, .25 + .75 * drift), .7 * H.pits(4.5, .036, 22, np.full_like(drift, .8)))
    grow = np.exp(-(H.fbm(2.8, .6, 26, 9, stretch=4.5, ang=.35) / .030) ** 2) * ss(.1, 1.2, H.fbm(3.0, 6, 40, 10))
    fine = H.fbm(1.4, .07, .5, 11)
    h = -.42 * net - .80 * pore - .30 * grow + .10 * (r - .5) * drift + .05 * fine + .05 * H.fbm(2.6, .8, 5, 12)
    h = ndi.gaussian_filter(h, .55, mode="wrap")
    valley = ndi.gaussian_filter(.55 * net + .95 * pore + .5 * grow, .6, mode="wrap")
    tone = .5 + .17 * H.fbm(2.9, 1.5, 64, 13) + .05 * H.fbm(2.0, .15, 1.2, 14) + .05 * (r - .5)
    H.save("calf", h, valley, tone, .5 + .20 * H.fbm(2.6, .8, 32, 15))


def pebble():
    H = Hide(2048, 64.0)
    w = [H.fbm(3.4, 1.6, 16, 31) * 13 + H.fbm(3.0, .4, 1.6, 33) * .8, H.fbm(3.4, 1.6, 16, 32) * 13 + H.fbm(3.0, .4, 1.6, 34) * .8]
    e1, i1, _ = H.voronoi(H.scatter(2.15, 35, 1.15), w)
    e2, i2, _ = H.voronoi(H.scatter(.95, 36, 1.0), [w[0] * 1.2 + 9, w[1] * 1.2])
    soft = .45 + .55 * ss(-1.0, 1.0, H.fbm(2.6, 1.2, 14, 37))
    dome = np.sqrt(np.clip(1 - (1 - np.clip(e1 / .95, 0, 1)) ** 2, 0, 1))         # a true pillow: steep at the crease, round on top
    small = np.sqrt(np.clip(1 - (1 - np.clip(e2 / .42, 0, 1)) ** 2, 0, 1))
    r = np.random.default_rng(3).random(i1.max() + 1)[i1]
    pore = H.pits(1.6, .055, 38, np.full((H.N, H.N), .6, np.float32))
    h = dome * (.80 + .30 * (r - .5)) * soft + .16 * small * soft - .10 * pore + .018 * H.fbm(1.4, .07, .5, 39)
    h = .55 * ndi.gaussian_filter(h, 1.6, mode="wrap") + .45 * ndi.gaussian_filter(h, 5.0, mode="wrap")   # worn soft, not cracked
    valley = ndi.gaussian_filter((1 - dome) ** 1.3 * soft * .8 + .16 * (1 - small) + .35 * pore, 2.2, mode="wrap")
    tone = .5 + .15 * H.fbm(2.8, 1.5, 64, 40) + .10 * (r - .5)
    H.save("pebble", h, valley, tone, .5 + .16 * H.fbm(2.6, 1, 32, 41) + .12 * (dome - .7))


def croc():
    H = Hide(4096, 256.0)
    r = np.random.default_rng(51)
    P, y, row = [], 0.0, 0
    n = 21                                                                      # rows down the belly
    for row in range(n):
        y = (row + .5) / n * H.MM
        x = r.uniform(0, 5)
        X = []
        while x < H.MM - 3.2:
            b = np.exp(-((x - 128) / 56) ** 4)                                  # broad scales on the belly, small ones on the flanks
            wdt = (7.4 + 12.5 * b) * r.uniform(.86, 1.14)
            X.append((x + wdt / 2, b)); x += wdt
        for x0, b in X:
            if b > .35:
                P.append((x0, y + r.uniform(-.7, .7)))
            else:
                P.append((x0 + r.uniform(-1, 1), y - 3.0 + r.uniform(-.9, .9)))
                P.append((x0 + 3.6 + r.uniform(-1, 1), y + 3.0 + r.uniform(-.9, .9)))
    P = np.array(P) * H.k
    w = [H.fbm(3.0, 3, 60, 52) * 11 + H.fbm(2.6, .5, 4, 54) * 1.2, H.fbm(3.0, 3, 60, 53) * 11 + H.fbm(2.6, .5, 4, 55) * 1.2]
    e, i, d = H.voronoi(P, w, 5)
    dome = 1 - np.exp(-(e / .95) ** 1.35)
    crown = 1 - .10 * (d / 9.0) ** 2
    q = r.random(i.max() + 1)[i]
    lines = np.exp(-(H.fbm(2.0, .5, 5, 56, stretch=5, ang=1.45) / .07) ** 2) * ss(.6, 2.2, e)
    fine = np.exp(-(H.fbm(1.8, .3, 2.6, 57) / .06) ** 2) * ss(.3, 1.6, e)
    h = dome * crown * (.92 + .16 * (q - .5)) - .060 * lines - .035 * fine + .006 * H.fbm(1.4, .2, 1, 58)
    h = ndi.gaussian_filter(h, 1.1, mode="wrap")
    valley = ndi.gaussian_filter((1 - dome) ** .8 + .18 * lines + .10 * fine, 1.0, mode="wrap")
    tone = .5 + .13 * H.fbm(2.8, 4, 200, 59) + .16 * (q - .5) + .14 * (np.clip(e / 4, 0, 1) - .5)
    H.save("croc", h, valley, tone, .5 + .14 * H.fbm(2.6, 2, 60, 60))


def cross():
    H = Hide(2048, 64.0)
    yy, xx = np.mgrid[0:H.N, 0:H.N].astype(np.float32) / H.N
    w1, w2 = H.fbm(3.0, 1.2, 10, 71) * .022, H.fbm(3.0, 1.2, 10, 72) * .022
    a = np.abs(((52 * xx + 52 * yy + w1 * 3) % 1) - .5) * 2                    # tight ridges one way
    b = np.abs(((52 * xx - 52 * yy + w2 * 3) % 1) - .5) * 2                    # shallower ones the other
    ra, rb = ss(.18, .80, 1 - a), ss(.10, .66, 1 - b)
    brk = ss(-1.2, .8, H.fbm(2.0, .5, 3, 73))
    h = np.maximum(ra * (.72 + .28 * brk), .82 * rb * brk) + .03 * H.fbm(1.6, .1, .8, 74)
    h = ndi.gaussian_filter(h, 1.2, mode="wrap")
    H.save("cross", h, (1 - np.maximum(ra, rb)) * .75, .5 + .08 * H.fbm(2.8, 2, 64, 75), .5 + .10 * H.fbm(2.6, 1, 32, 76))


if __name__ == "__main__":
    for k in sys.argv[1:] or ["calf", "pebble", "croc", "cross"]:
        {"calf": calf, "pebble": pebble, "croc": croc, "cross": cross}[k]()
