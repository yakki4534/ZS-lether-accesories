"""Generates the leather surface maps (tileable) used by every product.
   hide_h.png  16-bit height      hide_m.png  R valley mask, G tone, B gloss"""
import os
import numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
N, MM = 2048, 64.0            # 64 mm of hide per tile, 32 px per mm
rng = np.random.default_rng(11)


def fbm(beta, lo=1, hi=1e9, seed=0):
    r = np.random.default_rng(seed)
    f = np.fft.fftfreq(N) * N
    k = np.hypot(*np.meshgrid(f, f)); k[0, 0] = 1
    a = np.where((k >= lo) & (k <= hi), k ** (-beta / 2), 0)
    x = np.fft.ifft2(a * np.exp(2j * np.pi * r.random((N, N)))).real
    return (x - x.mean()) / x.std()


def cells(cell_mm, warp, seed, jitter=0.95):
    """distance to the crack between neighbouring pebbles, 0..1"""
    r = np.random.default_rng(seed)
    n = int(round(MM / cell_mm)); s = N / n
    gy, gx = np.mgrid[0:n, 0:n]
    p = (np.stack([gx, gy], -1).reshape(-1, 2) + 0.5 + (gy.reshape(-1, 1) % 2) * [0.5, 0] + jitter * (r.random((n * n, 2)) - 0.5)) * s % N
    yy, xx = np.mgrid[0:N, 0:N].astype(float)
    q = np.stack([(xx + warp[0]) % N, (yy + warp[1]) % N], -1).reshape(-1, 2)
    d, i = cKDTree(p, boxsize=N).query(q, k=3, workers=-1)
    a, b = p[i[:, 0]], p[i[:, 1]]
    ab = (b - a + N / 2) % N - N / 2
    mid = d[:, 1] ** 2 - d[:, 0] ** 2
    e = mid / (2 * np.linalg.norm(ab, axis=1))
    return (e / s).reshape(N, N), r.random(n * n)[i[:, 0]].reshape(N, N)


w = [fbm(3.2, 3, 90, 1), fbm(3.2, 3, 90, 2)]
fw = [fbm(2.4, 40, 400, 3), fbm(2.4, 40, 400, 4)]
warp = [w[0] * 9 + fw[0] * 2.2, w[1] * 9 + fw[1] * 2.2]
e1, id1 = cells(0.86, warp, 5)
e2, id2 = cells(0.36, [warp[0] * 1.1 + 3, warp[1] * 1.1], 6)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
open_ = 0.55 + 0.45 * ss(-0.9, 0.9, fbm(3.0, 1, 14, 7))        # tight and open areas of the hide
pebble = ss(0, 0.30, e1) ** 0.8
small = ss(0, 0.24, e2)
dome = (id1 - 0.5) * 0.22                                       # pebbles sit at slightly different heights
crease = np.exp(-(fbm(2.6, 6, 220, 8) / 0.055) ** 2) * ss(0.2, 1.3, fbm(3.0, 1, 10, 9))
h = open_ * (0.60 * pebble + dome * pebble + 0.24 * small) + 0.055 * fbm(1.6, 200, 1000, 10) - 0.10 * crease
h = ndi.gaussian_filter(h, 0.8, mode="wrap")
h = (h - h.min()) / (h.max() - h.min())
Image.fromarray((h * 65535).astype(np.uint16)).save(os.path.join(HERE, "hide_h.png"))
valley = np.clip((1 - pebble) * open_ + 0.30 * (1 - small) * open_ + 0.6 * crease, 0, 1)
tone = np.clip(0.5 + 0.20 * fbm(2.8, 1, 60, 12) + 0.10 * (id1 - 0.5), 0, 1)
gloss = np.clip(0.5 + 0.22 * fbm(2.6, 2, 80, 13), 0, 1)
m = np.stack([valley, tone, gloss], -1)
Image.fromarray((ndi.gaussian_filter(m, (0.7, 0.7, 0), mode="wrap") * 255).astype(np.uint8)).save(os.path.join(HERE, "hide_m.png"))
print("ok", h.mean(), h.std())
