"""Bags and cases: the laptop briefcase, the slim folio, the hand carry and the embossed duffle.
Same conventions as products.py: millimetres, the piece stands on z=0 and faces -Y."""
from products import *
from scipy.interpolate import RectBivariateSpline


# --------------------------------------------------------------------------
# Shared construction
# --------------------------------------------------------------------------
class Ribbon:
    """Flat strap space (u along, v across, n out) carried by a 3-D centre line P with outward normals N."""

    def __init__(self, P, N, width=None):
        self.P = P = np.asarray(P, float)
        self.L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        self.length = self.L[-1]
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        N = np.asarray(N, float); N = N - T * (N * T).sum(1, keepdims=True)
        self.N = N / np.linalg.norm(N, axis=1, keepdims=True)
        self.T, self.A = T, np.cross(self.N, T)
        self.width = width                                          # optional function of u: scale across

    def at(self, Q, u):
        return np.stack([np.interp(u, self.L, Q[:, j]) for j in range(3)], 1)

    def __call__(self, V):
        u, v, n = np.asarray(V, float).T
        k = self.width(u) if self.width else 1.0
        past = np.minimum(u, 0) + np.maximum(u - self.length, 0)
        return self.at(self.P, u) + self.at(self.T, u) * past[:, None] + self.at(self.A, u) * (v * k)[:, None] + self.at(self.N, u) * n[:, None]


def relax(P, k, closed=False):
    P = np.array(P, float)
    for _ in range(k):
        if closed:
            P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
        else:
            P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    return P


def in_plane(pts, side, y=0.0):
    """Ribbon following a planar curve (x, z) at depth y; side picks which way the grain faces."""
    p = Path(pts, 4)
    return Ribbon(np.c_[p.p[:, 0], np.full(len(p.p), y), p.p[:, 1]], side * np.c_[p.n[:, 0], np.zeros(len(p.n)), p.n[:, 1]])


def across(pts, side, x=0.0):
    """Ribbon following a planar curve (depth, z) at x; depth is positive towards the viewer."""
    p = Path(pts, 4)
    x = np.broadcast_to(x, len(p.p))
    return Ribbon(np.c_[x, -p.p[:, 0], p.p[:, 1]], side * np.c_[np.zeros(len(p.n)), -p.n[:, 0], p.n[:, 1]])


def curve(points, radii, step=.5):
    """Closed CCW polygon with convex or hollow rounded corners, as a panel outline."""
    p = [np.array(q, float) for q in points]
    r = list(radii) if not np.isscalar(radii) else [radii] * len(p)
    m = (p[-1] + p[0]) / 2
    return Freeform(fillet_open([m] + p + [m], r, step * .5)[:-1], step)


def sew(name, f, t, th, runs, dia, z0=0.0, sink=.12, side=1):
    stitches("st_" + name, runs, lambda q: np.full(len(q), z0 + t - sink), th, warp=f, dia=dia, side=side)


def strap(name, f, u0, u1, w, t, M, th, z0=0.0, r=4.0, d=3.2, pitch=4.6, dia=.9, ends=True, grid=3, seed=30, step=.7, out=None):
    """Stitched strap or tab in ribbon space."""
    o = out or outline([(u0, -w / 2), (u1, -w / 2), (u1, w / 2), (u0, w / 2)], r, step)
    if ends:
        g = Freeform(o.ring(d), pitch).pts
        runs = [np.vstack([g, g[:1]])]
    else:
        us = np.linspace(u0 + 3, u1 - 3, max(2, int((u1 - u0 - 6) / pitch)))
        runs = [np.c_[us, np.full(len(us), s * (w / 2 - d))] for s in (-1, 1)]
    panel(name, o, t, M, z0=z0, warp=f, stitch_d=d, holes=np.vstack(runs), grid=grid, seed=seed)
    sew(name, f, t, th, runs, dia, z0)
    return o


def stud(f, u, v, n, br, r=4.0, h=1.9):
    q = f(np.array([[u, v, n], [u, v, n + 1.0]]))
    return rivet("stud", q[0], q[1] - q[0], br, r=r, h=h)


def loft(name, P, N, secs, mat, coll=None):
    """Sweep with a section that changes along the way: secs (n, k, 2) in (across, out)."""
    f = Ribbon(P, N)
    n, k = secs.shape[:2]
    V = (f.P[:, None] + secs[..., :1] * f.A[:, None] + secs[..., 1:] * f.N[:, None]).reshape(-1, 3)
    j = np.arange(k)
    F = [(i * k + a, (i + 1) * k + a, (i + 1) * k + (a + 1) % k, i * k + (a + 1) % k) for i in range(n - 1) for a in j]
    F += [tuple(j), tuple((n - 1) * k + a for a in j[::-1])]
    per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(secs[n // 2], axis=0), axis=1))]
    tot = per[-1] + np.linalg.norm(secs[n // 2][0] - secs[n // 2][-1])
    fold = np.abs(((per / tot + .25) % 1) - .5) * 2 * tot                  # mirrored, so the grain has no seam
    return make_mesh(name, V, F, mat, rest=np.c_[np.repeat(f.L, k), np.tile(fold, n), np.zeros(n * k)], coll=coll)


def urow(w, y1, r, d, pitch):
    """Stitch holes down one side, along the bottom and up the other, d inside a panel's edge."""
    return stitch_line(fillet_open([(-w / 2 + d, y1), (-w / 2 + d, d), (w / 2 - d, d), (w / 2 - d, y1)], [r - d, r - d], 1.0), pitch)


def hermite(p0, d0, p1, d1, n=160):
    q = np.linspace(0, 1, n)[:, None]
    p0, d0, p1, d1 = (np.asarray(v, float) for v in (p0, d0, p1, d1))
    return (2 * q**3 - 3 * q**2 + 1) * p0 + (q**3 - 2 * q**2 + q) * d0 + (-2 * q**3 + 3 * q**2) * p1 + (q**3 - q**2) * d1


# --------------------------------------------------------------------------
# The Laptop Briefcase
# --------------------------------------------------------------------------
def briefcase(finish="cognac"):
    e, th, br = common()
    W, H, D, t, r = 400.0, 300.0, 95.0, 2.6, 38.0
    lea = leather("bc_" + finish, FINISH[finish], grain=1.3, stamp=(W / 2 - 50, 40, 26, 0))
    lea2 = leather("bc2_" + finish, FINISH[finish], grain=1.3)
    M = [lea2, e]
    pitch, dia, d = 6.2, 1.3, 5.5

    def hd(y):                                                       # half depth: upright at the foot, narrowing to the top
        return D / 2 - t - 10.0 * np.logaddexp(0, (np.asarray(y, float) - 80) / 14) * 14 / (H - 80)

    def still(x, y, k=1.0, seed=2):
        return slack(x * 1.3, y * 1.3, .7 * k, seed)

    front = lambda V: np.c_[V[:, 0], -(hd(V[:, 1]) + V[:, 2] + still(V[:, 0], V[:, 1])), V[:, 1]]
    back = lambda V: np.c_[-V[:, 0], hd(V[:, 1]) + V[:, 2] + still(V[:, 0], V[:, 1], 1, 5), V[:, 1]]
    top = H - 15
    body = lambda: outline([(-W / 2 + 1, 0), (W / 2 - 1, 0), (W / 2 - 1, top), (-W / 2 + 1, top)], [r, r, 4, 4], .9)
    u = urow(W - 2, top - 6, r, d, pitch)
    panel("front", body(), t, [lea, e], warp=front, stitch_d=d, holes=u, grid=5)
    sew("front", front, t, th, [u], dia)
    panel("back", body(), t, M, warp=back, stitch_d=d, holes=u, grid=5, seed=2)
    # slip pocket across the back, its mouth standing a little open
    pt = 196.0
    mouth = lambda x, y: 4.5 * np.exp(-np.maximum(pt - y, 0) / 26) * (1 - np.clip(np.abs(x) / (W / 2 - 14), 0, 1) ** 4)
    pback = lambda V: back(V + np.c_[0 * V[:, 0], 0 * V[:, 0], t + .1 + mouth(V[:, 0], V[:, 1])])
    po = outline([(-W / 2 + 1.4, .3), (W / 2 - 1.4, .3), (W / 2 - 1.4, pt), (-W / 2 + 1.4, pt)], [r, r, 3, 3], .9)
    pu = u[u[:, 1] < pt - 5]
    xs = np.linspace(-W / 2 + 14, W / 2 - 14, int((W - 28) / pitch) + 1)
    pr = [np.c_[xs, np.full(len(xs), pt - d)]]
    panel("pocket", po, 2.2, M, warp=pback, stitch_d=d, holes=np.vstack([pu] + pr), grid=5, seed=3)
    sew("pocket", pback, 2.2, th, [pu] + pr, dia)
    hi = u[:, 1] > pt + 4
    sew("backL", back, t, th, [u[hi & (u[:, 0] < 0)], u[hi & (u[:, 0] > 0)]], dia)
    # one gusset strip runs down, under and up, its flanges sewn between the two faces
    gt = 2.0
    U = Path(fillet_open([(-W / 2 + 1.5, top - 3), (-W / 2 + 1.5, .5), (W / 2 - 1.5, .5), (W / 2 - 1.5, top - 3)], [r - 1, r - 1], 1.0), 4)
    h0 = D / 2 - t
    sec = Path(fillet_open([(-h0, 0), (-h0, -9.5), (h0, -9.5), (h0, 0)], [4.5, 4.5], .4), 2)

    def gus(V):
        s, w, n = np.asarray(V, float).T
        base = U.at(s, 0 * s)
        q = sec.at(w, -n)
        v, o = q[:, 0], q[:, 1]
        y = base[:, 1]
        a = np.clip(np.abs(v) / (h0 - 7), 0, 1)
        fold = 19 * smooth(70, top, y) * (1 - (a ** 2 + .004) ** .5) + 1.6 * np.exp(-(v / 5) ** 2) * smooth(40, 150, y)   # pressed centre pleat
        p = U.at(s, o - fold + .3 * still(s, v * 3, 1, 8))
        return np.c_[p[:, 0], -v * hd(p[:, 1]) / h0, p[:, 1]]
    go = outline([(0, 0), (U.length, 0), (U.length, sec.length), (0, sec.length)], 1.5, 1.2)
    panel("gusset", go, gt, M, warp=gus, grid=3.2, seed=4)
    # the flap: fixed low on the back, over the top and down the front to a shallow point
    ft, tip, fall = 2.9, 116.0, 30.0
    o = lambda y: hd(y) + t + .35
    F = Path(fillet_open([(o(tip), tip), (o(200.), 200.), (o(H - 3), H - 3), (-o(H - 3), H - 3), (-o(H - 66.), H - 66.)], [900, 15, 15], .6), 6)

    def flap(V):
        x, s, n = np.asarray(V, float).T
        p0 = F.at(s, 0 * s)
        on = (p0[:, 0] > 0) * smooth(H - 6, H - 60, p0[:, 1])
        lift = 1.1 * np.exp(-np.maximum(s - fall * np.abs(x) / (W / 2), 0) / 16) * np.clip(np.abs(x) / 60, 0, 1)      # the lower edge springs a hair
        p = F.at(s, n + on * (lift + still(x, p0[:, 1])))
        crown = 1.2 * np.cos(np.clip(x / W, -.5, .5) * math.pi) * smooth(H - 14, H, p[:, 1])
        return np.c_[x, -p[:, 0], p[:, 1] - crown]
    fw = W + 1.0
    fo = outline([(0, 0), (fw / 2, fall), (fw / 2, F.length), (-fw / 2, F.length), (-fw / 2, fall)], [110, 26, 7, 7, 26], .8)
    ring = Freeform(fo.ring(d), pitch).pts
    panel("flap", fo, ft, M, warp=flap, stitch_d=d, holes=ring, grid=4, seed=6)
    sew("flap", flap, ft, th, [np.vstack([ring, ring[:1]])], dia)
    # tuck lock: plate on the flap, tongue, and the catch on the body
    lk = lambda y0, n0, tilt=0.0: (lambda V: front(np.asarray(V) * (1, 1, 1) + (0, y0, n0 + 0 * tilt)))
    base = t + .02
    def plate(name, w, h, y, z, tk, rr, re, y0=0, warp=None):
        ob = panel(name, outline([(-w / 2, y - h / 2), (w / 2, y - h / 2), (w / 2, y + h / 2), (-w / 2, y + h / 2)], rr, .35), tk, [br, br], z0=z, warp=warp or front, edge_mat=False, re=re, grid=1.6)
        return ob
    dark = plain("slot", "#120d08", rough=.7, spec=.2)
    fz = t + .35 + ft                                                # flap face, measured from the front panel's inner side
    plate("lockbase", 52, 40, tip - 24, base, 1.8, 11, .8)
    plate("lockbody", 38, 27, tip - 22, base + 1.6, 6.9, 8, 1.9)
    plate("mouth", 23, 3.4, tip - 9.6, base + 3.2, 4.0, 1.2, .3).data.materials[0] = dark
    plate("tongue", 19, 26, tip - 2, fz + .1, 1.9, 2.0, .6)
    plate("flapplate", 42, 27, tip + 20, fz - .05, 2.3, 9, 1.0)
    plate("flapridge", 24, 15, tip + 18, fz + 2.0, 1.5, 6, 1.1)
    c = np.linspace(0, 2 * math.pi, 72, endpoint=False)
    btn = Freeform(np.c_[7.2 * np.cos(c), tip - 23 + 7.2 * np.sin(c)], .4)
    rim = np.c_[8.4 * np.cos(c), tip - 23 + 8.4 * np.sin(c), np.full(72, base + 8.4)]
    tube("catchrim", front(rim), .75, br, closed=True, nt=12)
    dome = lambda V: front(V + np.c_[0 * V[:, 0], 0 * V[:, 0], 1.1 * (1 - ((V[:, 0] ** 2 + (V[:, 1] - tip + 23) ** 2) / 7.2 ** 2).clip(0, 1)) * (V[:, 2] > base + 8)])
    panel("catch", btn, 3.4, [br, br], z0=base + 6.9, warp=dome, edge_mat=False, re=1.0, grid=1.2)
    for sx in (-1, 1):
        stud(front, sx * 16, tip + 20, fz + 2.2, br, r=1.9, h=.9)
        stud(front, sx * 21.8, tip - 24, base + 1.75, br, r=1.7, h=.8)
    # top handle: two layers closed over a filled core, turned round the brass loops
    xb, zb = 73.0, H + 29.0
    K = Path(resample(hermite((-xb, zb), (118, 112), (xb, zb), (118, -112)), .8), 3)
    g, ht, tuck = 5.6, 2.3, 34.0
    un = np.arange(tuck, 0, -.8); ov = np.arange(0, K.length, .8)
    a = np.linspace(0, math.pi, 14)[1:-1]
    def turn(s, sg):
        c0, n0 = K.at(np.array([s]))[0], K.at(np.array([s]), np.array([1.0]))[0] - K.at(np.array([s]))[0]
        tt = np.array([-n0[1], n0[0]])                               # along the path
        return c0 + g / 2 * (np.outer(np.cos(a) * sg, n0) - sg * np.outer(np.sin(a), tt))
    S_ = np.vstack([K.at(un, np.full(len(un), g / 2)), turn(0.0, 1), K.at(ov, np.full(len(ov), -g / 2)), turn(K.length, -1), K.at(K.length - un[::-1], np.full(len(un), g / 2))])
    S_ = resample(S_, .7)
    hr = in_plane(S_, -1)
    s0 = tuck + math.pi * g / 2
    along = lambda uu: uu - s0
    filled = lambda s: smooth(9, 40, s) * smooth(9, 40, K.length - s)
    wide = 33.0
    hr.width = lambda uu: (21 + 12 * smooth(5, 62, along(uu)) * smooth(5, 62, K.length - along(uu))) / wide
    dm = lambda v, k: np.clip(1 - (np.abs(v) / (wide / 2 - 4.6)) ** 2.2, 0, 1) ** .75

    def htop(V):
        V = np.array(V, float)
        c_ = filled(along(V[:, 0]))
        V[:, 2] += c_ * (-(g / 2 - .1) + (g / 2 + 6.2) * dm(V[:, 1], 1))
        return hr(V)
    Lh = hr.length
    strap("handle", htop, 0, Lh, wide, ht, M, th, r=6, d=3.6, pitch=5.0, dia=1.05, grid=2.4, seed=9)
    kb = in_plane(K.p, 1)
    kb.width = lambda uu: (21 + 12 * smooth(5, 62, uu) * smooth(5, 62, K.length - uu)) / wide

    def hbot(V):
        V = np.array(V, float)
        V[:, 2] += filled(V[:, 0]) * 4.6 * dm(V[:, 1], 1)
        return kb(V)
    strap("under", hbot, 13, K.length - 13, wide, 2.0, M, th, r=5, d=3.6, pitch=5.0, dia=1.0, grid=2.4, seed=10)
    # brass loops held to the flap by folded leather tabs
    for sg in (-1, 1):
        lo = np.array([sg * 84.0, 0, H + 4.6]); up = np.array([sg * xb, 0, zb])
        ax = up - lo; hh = np.linalg.norm(ax); ax /= hh
        rc = Outline([(-15.5, 0), (15.5, 0), (15.5, hh), (-15.5, hh)], 5.0, .8).pts
        tube("loop", lo + rc[:, :1] * np.array([0, 1.0, 0]) + rc[:, 1:] * ax, 2.3, br, closed=True, nt=18)
        z1 = lo[2]
        b = np.linspace(-math.pi / 2, math.pi / 2, 14)
        p = np.vstack([[(50, z1 - 2.6)], [(8, z1 - 2.6)], np.c_[-2.6 * np.cos(b), z1 + 2.6 * np.sin(b)], [(4, z1 + 2.5)], [(17, z1 - 1.8)], [(24, z1 - 2.2)], [(49, z1 - 2.2)]])
        p = relax(resample(p, .7), 5)
        tr = in_plane(np.c_[lo[0] + sg * p[:, 0], p[:, 1]], sg * -1)
        L1 = tr.length
        half = L1 / 2
        strap("tab", tr, half + 5, L1, 25, 2.2, M, th, r=[2, 9, 9, 2], d=3.4, pitch=4.8, dia=1.05, grid=2.4, seed=12 + sg)
        panel("tabin", outline([(2, -12.5), (half + 8, -12.5), (half + 8, 12.5), (2, 12.5)], 2, .8), 2.2, M, warp=tr, grid=3, seed=15)
        stud(tr, L1 - 24, 0, 2.15, br, r=4.2, h=2.0)
    # key bell on a thin strap
    xk = -49.0
    zk = K.at(np.array([K.length * .165]))[0][1]
    pts = [(-8, zk - 5.0), (-16.5, zk - 3.5), (-15, zk + 10.5), (15, zk + 10.5), (17.5, zk - 8), (o(H) + ft + 2.0, H + 3.0), (o(H - 30.) + ft + 1.4, H - 30.0), (o(H - 70.) + ft + 1.6, H - 70.0)]
    kp = resample(fillet_open(pts, [5, 6, 8, 26, 9, 400], .5), .8)
    kr = across(kp, -1, xk + 5 * np.linspace(0, 1, len(kp)) ** 2)
    panel("keystrap", outline([(0, -3.2), (kr.length, -3.2), (kr.length, 3.2), (0, 3.2)], 1.2, .5), 1.7, M, warp=kr, grid=1.6, seed=17)
    bx, by = xk + 5, H - 60.0
    bell = curve([(-7, 0), (-20.5, -58), (20.5, -58), (7, 0)], [6, 14, 14, 6], .5)
    ang = math.radians(2.5)
    def bw(V):
        x, y, n = np.asarray(V, float).T
        xr, yr = x * math.cos(ang) - y * math.sin(ang), x * math.sin(ang) + y * math.cos(ang)
        return front(np.c_[bx + xr, by + yr, fz + n])
    edge_of = cKDTree(bell.pts)
    puff = lambda V: V + np.c_[0 * V[:, 0], 0 * V[:, 0], 5.2 * smooth(3.5, 15, edge_of.query(V[:, :2])[0])]
    bg = Freeform(bell.ring(3.0), 4.4).pts
    panel("bellback", bell, 1.7, M, z0=.5, warp=bw, grid=3, seed=18)
    bf = lambda V: bw(puff(np.asarray(V, float)))
    panel("bell", bell, 1.7, M, z0=2.4, warp=bf, stitch_d=3.0, holes=bg, grid=2, seed=19)
    sew("bell", bf, 1.7, th, [np.vstack([bg, bg[:1]])], 1.0, 2.4)
    return dict(W=W, H=H)


# --------------------------------------------------------------------------
# Soft bags: the hide is relaxed under its own weight before it is sewn up
# --------------------------------------------------------------------------
def drape(P, slack_x, slack_s, pin, push, weight=.05, steps=420, bend=(.45, .25), closed=False, floor=0.0, seed=1, fuss=1.0):
    """Hang a grid of leather P (nx, ns, 3): stretch-resisting links, stiff in bending, pinned where pin is true.
    slack_* lengthen the links, push(P) is the soft filling that holds the bag open."""
    nx, ns = P.shape[:2]
    X = P.reshape(-1, 3).copy()
    rng = np.random.default_rng(seed)
    w = np.where(pin.ravel(), 0.0, 1.0)
    idx = np.arange(nx * ns).reshape(nx, ns)
    links = []

    def link(a, b, L, k):
        links.append((a.ravel(), b.ravel(), L.ravel(), k))
    d3 = lambda a, b: np.linalg.norm(X[a] - X[b], axis=-1)
    for g, k in ((1, 1.0), (2, bend[0]), (4, bend[1])):
        for c in range(2):
            i = np.array([q for q in range(nx - g) if (q // g) % 2 == c])
            a, b = idx[i], idx[i + g]
            link(a, b, d3(a, b) * (1 + slack_x), k)
            j = np.array([q for q in range(ns if closed else ns - g) if (q // g) % 2 == c])
            a, b = idx[:, j], idx[:, (j + g) % ns]
            link(a, b, d3(a, b) * (1 + slack_s), k)
    for sg in (0, 1):
        for c in range(2):
            i = np.arange(c, nx - 1, 2)
            a = idx[i + sg][:, :-1]; b = idx[i + 1 - sg][:, 1:]
            link(a, b, d3(a, b) * (1 + (slack_x + slack_s) / 2), .25)
    X[:, 1] += w * fuss * rng.normal(0, .8, len(X))
    V = np.zeros_like(X)
    for it in range(steps):
        G = X.reshape(nx, ns, 3)
        du = np.gradient(G, axis=0)
        dv = (np.roll(G, -1, 1) - np.roll(G, 1, 1)) if closed else np.gradient(G, axis=1)
        N = np.cross(du, dv).reshape(-1, 3); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
        V = V * .93
        V[:, 2] -= weight
        V += N * push(X)[:, None]
        old = X.copy()
        X = X + V * w[:, None]
        for _ in range(3):
            for a, b, L, k in links:
                D_ = X[b] - X[a]; l = np.sqrt((D_ * D_).sum(1)) + 1e-9
                wa, wb = w[a], w[b]
                c = (k * (l - L) / (l * (wa + wb + 1e-9)))[:, None] * D_
                X[a] += c * wa[:, None]; X[b] -= c * wb[:, None]
            X[:, 2] = np.maximum(X[:, 2], floor)
        V = X - old
    return X.reshape(nx, ns, 3)


class Hide:
    """Smooth surface through a draped grid: (x, s, n) -> space, with true normals."""

    def __init__(self, xs, ss, G, closed=False):
        self.xs, self.ss = np.asarray(xs, float), np.asarray(ss, float)
        if closed:                                                   # ss covers [0, C); repeat a few rows either side
            C, m = closed, 6
            ss = np.r_[ss[-m:] - C, ss, ss[:m] + C]
            G = np.concatenate([G[:, -m:], G, G[:, :m]], 1)
        self.lo, self.hi, self.a, self.b = xs[0], xs[-1], ss[0], ss[-1]
        self.f = [RectBivariateSpline(xs, ss, G[..., j], s=0) for j in range(3)]

    def frame(self, x, s):
        xc, sc = np.clip(x, self.lo, self.hi), np.clip(s, self.a, self.b)
        P = np.stack([f.ev(xc, sc) for f in self.f], 1)
        X = np.stack([f.ev(xc, sc, dx=1) for f in self.f], 1)
        Y = np.stack([f.ev(xc, sc, dy=1) for f in self.f], 1)
        N = np.cross(X, Y); N /= np.linalg.norm(N, axis=1, keepdims=True)
        return P + X * (x - xc)[:, None] + Y * (s - sc)[:, None], N, Y

    def __call__(self, V):
        x, s, n = np.asarray(V, float).T
        P, N, _ = self.frame(x, s)
        return P + N * n[:, None]


def ring3(name, centre, ax, bx, pts, r, br):
    """Closed brass ring from plane coordinates pts (k, 2) on axes ax, bx."""
    return tube(name, np.asarray(centre, float) + pts[:, :1] * np.asarray(ax, float) + pts[:, 1:] * np.asarray(bx, float), r, br, closed=True, nt=18)


def end_panel(sg, rim, x0, t, mats, bulge, seed, grid=6):
    """Bag end sewn inside the rim: rim is a closed (depth, z) outline, bulge(dist, depth, z) moves it outwards."""
    tree = cKDTree(rim.pts)

    def f(V):
        V = np.asarray(V, float)
        q = tree.query(V[:, :2])[0]
        return np.c_[sg * (x0 + V[:, 2] + bulge(q, V[:, 0], V[:, 1])), -V[:, 0], V[:, 1]]
    ob = panel(f"end{sg}", rim, t, mats, warp=f, grid=grid, edge_mat=False, seed=seed)
    if sg < 0:
        ob.data.flip_normals()
    return f


# --------------------------------------------------------------------------
# The Embossed Duffle
# --------------------------------------------------------------------------
def duffle(finish="oxblood"):
    e, th, br = common()
    W, H, D, t, gr = 478.0, 310.0, 230.0, 2.4, 1.3
    zf = 287.0                                                       # where the hide goes into the frame
    croc = leather("du_" + finish, FINISH[finish], grain=gr, hide="croc", polish=.62, rough=.50, gloss=.30)
    croc2 = leather("du2_" + finish, FINISH[finish], grain=gr, hide="croc", polish=.62, rough=.50, gloss=.30)
    calf = leather("dus_" + finish, FINISH[finish], grain=1.3)
    mark = leather("dum_" + finish, FINISH[finish], grain=1.3, stamp=(W / 2 + 5, 0.0, 17, 0))
    S_ = [calf, e]
    prof = [(-14, zf), (-31, 236), (-D / 2 + 3, 74), (-D / 2 + 12, 0), (D / 2 - 12, 0), (D / 2 - 3, 74), (31, 236), (14, zf)]
    path = Path(fillet_open(prof, [150, 80, 24, 24, 80, 150], 1.0), 5)
    L = path.length
    nx, ns = 65, 121
    xs, ss = np.linspace(-W / 2, W / 2, nx), np.linspace(0, L, ns)
    p = path.at(ss, 0 * ss)
    G = np.zeros((nx, ns, 3))
    G[..., 0] = xs[:, None]; G[..., 1] = -p[:, 0]; G[..., 2] = p[:, 1]
    q = np.abs(xs) / (W / 2)
    start = 5 * (1 - q[:, None] ** 4) * np.sin(np.pi * np.clip((zf - p[:, 1]) / zf, 0, 1)) * np.sign(p[:, 0])
    G[..., 1] -= start                                               # the filling presses the middle out first
    pin = np.zeros((nx, ns), bool)
    pin[[0, -1]] = True; pin[:, :2] = True; pin[:, -2:] = True
    pin |= (p[:, 1] < .6)[None] & (np.abs(p[:, 0]) < D / 2 - 40)[None]            # a stiff board in the base
    fill = lambda X: .034 * np.clip(1.0 - X[:, 2] / 235.0, -.12, 1) ** 1.0
    G = drape(G, .028, .020, pin, fill, weight=.042, steps=460, bend=(.30, .16), seed=5)
    f = Hide(xs, ss, G)
    # body, croc belly on the middle of the front
    body = outline([(-W / 2, 0), (W / 2, 0), (W / 2, L), (-W / 2, L)], 1.0, 1.6)
    d, pitch, dia = 7.5, 6.4, 1.3
    sr = np.linspace(26, L - 26, int((L - 52) / pitch) + 1)
    er = [np.c_[np.full(len(sr), sg * (W / 2 - d)), sr] for sg in (-1, 1)]
    panel("body", body, t, [croc, e], warp=f, stitch_d=d, holes=np.vstack(er), grid=4.5, wide=[14, 20], seed=1.3)
    sew("ends", f, t, th, er, dia)
    # ends: small flank scales, drawn in under the frame, with the painted seam standing proud
    rim = Freeform(np.vstack([path.p, [(0, zf)]]), 2.0)
    def pull(q_, dp, z):
        soft = 1 - np.exp(-q_ / 34)
        return soft * (7 * smooth(200, 30, z) - 21 * np.exp(-(dp / 15) ** 2) * smooth(70, 215, z) - 5 * smooth(90, 200, z)) + 1.2 * slack(dp * 2.2, z * 2.2, 1.0, 9) * soft
    for sg in (-1, 1):
        cf = end_panel(sg, rim, W / 2 - 1.5, t, [croc2, e], pull, .05 + .02 * sg, grid=4)
        k = resample(path.p, 2.0); pk = Path(k, 5)
        sec = section(5.6, 6.6, 1.7)
        P3 = np.c_[np.full(len(k), sg * (W / 2 - .6)), -(k[:, 0] + pk.n[:, 0] * 1.6), k[:, 1] + pk.n[:, 1] * 1.6]
        P3[:, 2] = np.maximum(P3[:, 2], 2.9)
        sweep(f"seam{sg}", P3, np.tile([1.0, 0, 0], (len(k), 1)), np.c_[0 * k[:, 0], -pk.n[:, 0], pk.n[:, 1]], sec, e)
    # straight bar frame: two jaws wrapped in smooth leather, brass at the four ends
    fl, fh, fd = W + 10.0, 25.0, 13.6
    zc = H - fh / 2
    sec = section(fd, fh, 4.2, .5)
    seam = lambda s: s
    for sg in (-1, 1):
        xx = np.arange(0, fl + .1, 2.0)
        P3 = np.c_[xx - fl / 2, np.full(len(xx), sg * (fd / 2 + .35)), np.full(len(xx), zc)]
        # rest is (along, height, depth), so the pressed mark reads straight on the front jaw
        sweep(f"jaw{sg}", P3, np.tile([0, -1.0, 0], (len(xx), 1)), np.tile([0, 0, 1.0], (len(xx), 1)), sec, mark if sg < 0 else calf)
        us = np.linspace(-fl / 2 + 22, fl / 2 - 22, int((fl - 44) / 5.6) + 1)
        face = (lambda V: np.c_[V[:, 0], -(fd + .35 + V[:, 2]), zc + V[:, 1]]) if sg < 0 else (lambda V: np.c_[-V[:, 0], fd + .35 + V[:, 2], zc + V[:, 1]])
        sew("jaw", face, 0, th, [np.c_[us, np.full(len(us), -fh / 2 + 5.2)]], 1.15, sink=.05)
        for ex in (-1, 1):
            cap = panel("cap", outline([(-10, -fh / 2 - 1.0), (10, -fh / 2 - 1.0), (10, fh / 2 + 1.0), (-10, fh / 2 + 1.0)], 3.2, .4), fd + 1.6, [br, br],
                        z0=-(fd + 1.6) / 2, edge_mat=False, re=2.6, grid=2,
                        warp=lambda V, ex=ex, sg=sg: np.c_[ex * (fl / 2 - 7.0) + V[:, 0], sg * (fd / 2 + .75) - V[:, 2], zc + V[:, 1]])
            stud(lambda V, ex=ex, sg=sg: np.c_[ex * (fl / 2 - 7.0) + V[:, 0], sg * (fd + 1.5 + V[:, 2]), zc + V[:, 1]], 0, 0, 0, br, r=2.1, h=1.0)
    # hinge plate and D-ring on a folded tab at each end
    for ex in (-1, 1):
        xo = fl / 2 + 3.2
        panel("hinge", outline([(-9, -6), (9, -6), (9, 6), (-9, 6)], 5.5, .4), 2.4, [br, br], edge_mat=False, re=.9, grid=2,
              warp=lambda V, ex=ex: np.c_[ex * (xo - .4 + V[:, 2]), ex * V[:, 0], zc + V[:, 1]])
        zt, xr = 279.0, W / 2 + 2.6
        zb = 246.0                                                   # ring bar
        R_ = 2.9
        b = np.linspace(-math.pi / 2, math.pi / 2, 16)
        pts = np.vstack([[(xr, zt)], [(xr, zb + 10)], np.c_[xr + 3.6 + R_ * np.sin(b), zb - R_ * np.cos(b)], [(xr + 5.4, zb + 9)], [(xr + 3.4, zb + 18)], [(xr + 3.4, zt - 3)]])
        pts = relax(resample(pts, .7), 6)
        tr = in_plane(np.c_[ex * pts[:, 0], pts[:, 1]], ex * 1)
        strap("dtab", tr, 1, tr.length, 25, 2.2, S_, th, r=[2, 7, 7, 2], d=3.4, pitch=4.8, dia=1.1, grid=2.4, seed=40 + ex)
        stud(tr, tr.length - 11, 0, 2.1, br, r=4.0, h=1.9)
        a = np.linspace(math.pi, 2 * math.pi, 40)
        dp = np.vstack([np.c_[15.5 * np.cos(a), -7 + 19 * np.sin(a)], [(15.5, -2)], [(13.5, 0)], [(-13.5, 0)], [(-15.5, -2)]])
        ring3("dring", (ex * (xr + 3.6), 0, zb), (0, 1.0, 0), (ex * .10, 0, 1.0), relax(resample(np.vstack([dp, dp[:1]]), 1.0)[:-1], 4, True), 2.5, br)
    # rolled handles running down under stitched paddles
    hx, r0 = 93.0, 7.6
    for side in (1, -1):                                             # 1 = front
        at = lambda z: np.interp(z, np.linspace(120, 285, 200), [_s for _s in np.interp(np.linspace(120, 285, 200), *_mono(f, side, L))])
        s_t, s_b = float(at(238.0)), float(at(160.0))
        out_ = lambda sg: f.frame(np.array([sg * hx]), np.array([s_t]))[0][0]
        for sg in (-1, 1):
            lo, hi = min(s_t, s_b), max(s_t, s_b)
            up = 1 if side > 0 else -1                               # +s climbs on the front, falls on the back
            pd = lambda V, up=up, sg=sg: _paddle(f, V, up, sg * hx, s_b, s_t, t, r0)
            ln = hi - lo
            o = curve([(-9.5, ln), (-19, ln - 30), (-19, 0), (19, 0), (19, ln - 30), (9.5, ln)], [3, 26, 15, 15, 26, 3], .7)
            g = Freeform(o.ring(4.2), 5.2).pts
            panel("paddle", o, 2.4, S_, warp=pd, stitch_d=4.2, holes=g, grid=2.2, seed=50 + sg + side)
            sew("paddle", pd, 2.4, th, [np.vstack([g, g[:1]])], 1.15)
            for yy in (13.0, 35.0):
                stud(pd, 0, yy, 2.35, br, r=4.8, h=2.3)
        A0 = pd(np.array([[0, ln - 34, 0.0]]))[0]
        pA = [_paddle(f, np.array([[0, y, -r0 - 1.1]]), up, -hx, s_b, s_t, t, r0)[0] for y in np.linspace(ln - 44, ln + 3, 24)]
        pB = [_paddle(f, np.array([[0, y, -r0 - 1.1]]), up, hx, s_b, s_t, t, r0)[0] for y in np.linspace(ln - 44, ln + 3, 24)]
        top = 446.0 if side > 0 else 452.0
        a0, b0 = pA[-1], pB[-1]
        yy = lambda z: np.interp(z, np.linspace(a0[2], top, 60), hermite([a0[1]], [-side * 6.0], [-side * 27.0], [side * 26.0], 60)[:, 0])
        u_ = np.linspace(0, math.pi, 200)[1:-1]
        cx = (a0[0] + b0[0]) / 2; ww = (b0[0] - a0[0]) / 2
        z_ = a0[2] + (top - a0[2]) * np.sin(u_) ** .74
        arc = np.c_[cx - ww * np.sign(np.cos(u_)) * np.abs(np.cos(u_)) ** .74, yy(z_), z_]
        arc[:, 2] -= 2.5 * np.exp(-((arc[:, 0] - 8) / 40) ** 2)        # its own weight, just visible at the crown
        P3 = relax(resample(np.vstack([pA, arc, pB[::-1]]), 2.5), 14)
        n = len(P3); s = np.linspace(0, 1, n)
        rad = r0 * (1 + .13 * np.sin(math.pi * s) ** 2)
        c = np.linspace(0, 2 * math.pi, 28, endpoint=False)
        secs = np.stack([np.c_[np.cos(c), np.sin(c)]] * n) * rad[:, None, None]
        loft(f"handle{side}", P3, np.tile([0, -side * 1.0, 0], (n, 1)), secs, calf)
        h_ = Ribbon(P3, np.tile([0, -side * 1.0, 0], (n, 1)))          # hand-sewn seam on the inside of the roll
        us = np.arange(64, h_.length - 64, 5.2)
        inner = lambda V: h_(np.c_[V[:, 0], (r0 + .75) * np.sin(V[:, 1]) , -(r0 + .75) * np.cos(V[:, 1])] ) + 0
        run = np.c_[us, 0 * us]
        sew("roll", lambda V: h_(np.c_[V[:, 0], V[:, 1], -(np.interp(V[:, 0], np.linspace(0, h_.length, n), rad) + V[:, 2])]), 0, th, [run], 1.0, sink=.05)
        for q_ in (pA, pB):                                          # painted collar where the roll meets the paddle
            tube("collar", np.array([q_[-3], q_[-1]]) , r0 + 1.5, e, nt=28)
    # two closing straps over the frame, studded back and front
    for sx in (-168.0, 168.0):
        zs = 262.0
        yf = -f.frame(np.array([sx]), np.array([_mono_s(f, 1, L, 262.0)]))[0][0][1] + t + .4
        yb = f.frame(np.array([sx]), np.array([_mono_s(f, -1, L, 262.0)]))[0][0][1] + t + .4
        y2f, y2b = yf + (yf - 14) * .62, yb + (yb - 14) * .62
        j = fd + .9
        pts = [(-y2b - .5, 246.0), (-max(yb, j) - .4, 264.0), (-j - .5, H - 22), (-j - .5, H + .5), (j + .5, H + .5), (j + .5, H - 22), (max(yf, j) + .4, 264.0), (y2f + .5, 246.0)]
        pts = fillet_open(pts, [40, 40, 5.5, 5.5, 40, 40], .5)
        cr = across(relax(pts, 8), -1, sx)
        strap("closer", cr, 0, cr.length, 25, 2.5, S_, th, z0=.1, r=[11, 11, 11, 11], d=3.6, pitch=5.0, dia=1.1, grid=2.2, seed=60 + sx / 100)
        for u in (12.5, cr.length - 12.5):
            stud(cr, u, 0, 2.5, br, r=5.2, h=2.5)
    return dict(W=W, H=H)


def _mono(f, side, L):
    """Height -> strip position on the front (side 1) or back (-1), above the bulge of the bag."""
    s = np.linspace(L * .62, L, 300) if side > 0 else np.linspace(0, L * .38, 300)[::-1]
    z = f.frame(0 * s + 93.0, s)[0][:, 2]
    z = np.maximum.accumulate(z + np.arange(300) * 1e-6)
    return z, s


def _mono_s(f, side, L, z):
    return float(np.interp(z, *_mono(f, side, L)))


def _paddle(f, V, up, x0, s_b, s_t, t, r0):
    """Paddle space (x across, y climbing towards the frame): the leather swells over the core of the handle."""
    x, y, n = np.asarray(V, float).T
    ln = abs(s_t - s_b)
    grow = smooth(ln - 46, ln - 2, y)
    core = np.sqrt(np.maximum((r0 + .6) ** 2 - np.minimum(np.abs(x), r0 + .6) ** 2, 0))
    lift = grow * ((r0 + .3) * smooth(0, 1, core / (r0 + .6)) * 1.9 + 1.0)
    return f(np.c_[x0 + up * x, s_b + up * y, t + .1 + lift + n])



BUILD = {"laptop-briefcase": briefcase, "embossed-duffle": duffle}
FINISHES = {"laptop-briefcase": ["cognac", "espresso", "black"], "embossed-duffle": ["oxblood", "black", "espresso"]}
SHOTS = {
    "laptop-briefcase": dict(size=420, main=dict(turn=-28, az=-2, el=13, fill=.80), alt=dict(turn=146, az=0, el=17, fill=.80),
                             detail=dict(turn=-28, at=(6, -50, 112), off=(-30, -430, 120), lens=100, f=2.2)),
    "embossed-duffle": dict(size=500, main=dict(turn=-30, az=-2, el=13, fill=.80), alt=dict(turn=24, az=0, el=24, fill=.80),
                            detail=dict(turn=-30, at=(-150, -44, 262), off=(-150, -520, 150), lens=100, f=2.6)),
}
