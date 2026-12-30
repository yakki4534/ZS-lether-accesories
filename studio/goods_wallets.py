"""Second group: five wallets and cases. Same conventions as products.py: millimetres,
standing on z=0, facing -Y. A piece is cut flat in (u, v, n) and folded along a drawn section."""
from products import *
from scipy.interpolate import splprep, splev

PAPER = "#e6dcc6"
STEEL = "#b5b1a8"


# --------------------------------------------------------------------------
# Shared tools
# --------------------------------------------------------------------------
class Shape(Outline):
    """Like Outline, but corners may turn either way, and a radius of None marks a plain point on a drawn curve."""

    def __init__(self, points, radii, step=0.5):
        k = len(points)
        radii = [radii] * k if radii is None or np.isscalar(radii) else list(radii)
        self.curve = [r is None for r in radii]
        self.P = np.array(points, float)
        self.R = np.array([0.0 if r is None else r for r in radii], float)
        e = np.roll(self.P, -1, 0) - self.P
        self.len = np.linalg.norm(e, axis=1)
        self.dir = e / self.len[:, None]
        self.nrm = np.c_[-self.dir[:, 1], self.dir[:, 0]]
        a, b = np.roll(self.dir, 1, 0), self.dir
        self.turn = np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1))
        self.nc = [1 if c else (max(5, int(abs(t) * r / (step * .45)) + 1) if r > 0 else 3) for t, r, c in zip(self.turn, self.R, self.curve)]
        cut = self.R * np.tan(np.abs(self.turn) / 2)
        self.ne = [max(1 if self.curve[i] and self.curve[(i + 1) % k] else 2, int((self.len[i] - cut[i] - cut[(i + 1) % k]) / step)) for i in range(k)]
        self.pts = self.ring(0.0)

    def ring(self, d):
        k = len(self.P)
        n0 = np.roll(self.nrm, 1, 0); n1 = self.nrm
        V = self.P + (n0 + n1) / (1 + (n0 * n1).sum(1))[:, None] * d
        arcs = []
        for i in range(k):
            if self.curve[i]:
                arcs.append(V[i][None]); continue
            sg = 1.0 if self.turn[i] >= 0 else -1.0
            r = max(self.R[i] - d, .04) if sg > 0 else self.R[i] + d
            p0 = V[i] - self.dir[i - 1] * r * math.tan(abs(self.turn[i]) / 2)
            c = p0 + self.nrm[i - 1] * r * sg
            m = -self.nrm[i - 1] * sg
            a = math.atan2(m[1], m[0]) + self.turn[i] * np.linspace(0, 1, self.nc[i])
            arcs.append(np.c_[c[0] + r * np.cos(a), c[1] + r * np.sin(a)])
        out = []
        for i in range(k):
            out.append(arcs[i])
            a, b = arcs[i][-1], arcs[(i + 1) % k][0]
            out.append(a + (b - a) * np.linspace(0, 1, self.ne[i] + 1)[1:-1, None])
        return np.vstack(out)


def rect(x0, y0, x1, y1, r, step=.5):
    """Rectangle by its corners; radii run bottom-left, bottom-right, top-right, top-left."""
    return Shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r, step)


def seam(shape, d, pitch):
    """Evenly spaced awl holes round the inside of an outline."""
    return Freeform(shape.ring(d), pitch).pts


def split(P, keep, closed=True):
    """The runs of a (closed) row of holes for which `keep` is true."""
    k = np.asarray(keep)
    if closed:
        if k.all():
            return [np.vstack([P, P[:1]])]
        j = int(np.argmin(k))
        P, k = np.roll(P, -j, 0), np.roll(k, -j)
    out, cur = [], []
    for p, q in zip(P, k):
        if q:
            cur.append(p)
        elif cur:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return [np.array(c) for c in out if len(c) > 1]


def spline(ctrl, step=.6, s=0.0, closed=False):
    """Smooth curve through control points, evenly sampled."""
    c = np.asarray(ctrl, float)
    if closed:
        c = np.vstack([c, c[:1]])
    tck, _ = splprep(c.T, s=s, k=3, per=closed)
    p = np.array(splev(np.linspace(0, 1, 1600), tck)).T
    return resample(p, step)


def soften(p, n):
    p = p.copy()
    for _ in range(n):
        p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    return p


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def lathe(name, prof, pos, axis, mat, nt=44):
    """Turned part: prof = [(radius, height)] from the bottom up, along `axis`."""
    n = unit(axis)
    a = unit(np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0))); b = np.cross(n, a)
    th = np.linspace(0, 2 * math.pi, nt, endpoint=False)
    V = np.vstack([np.asarray(pos, float) + np.outer(np.cos(th) * max(r, 1e-3), a) + np.outer(np.sin(th) * max(r, 1e-3), b) + n * h for r, h in prof])
    k = len(prof)
    F = [(i * nt + j, i * nt + (j + 1) % nt, (i + 1) * nt + (j + 1) % nt, (i + 1) * nt + j) for i in range(k - 1) for j in range(nt)]
    return make_mesh(name, V, F, mat)


def stud(name, pos, normal, br, r=6.0, h=2.5):
    """Press-stud cap: a rolled rim seated in the leather and a full dome above it."""
    t = np.linspace(0, math.pi / 2, 16)
    prof = [(r, -.7), (r, .05), (r * .995, .22), (r * .975, .34), (r * .94, .40), (r * .915, .41)]
    prof += list(np.c_[r * .905 * np.cos(t), .42 + (h - .42) * np.sin(t)])
    return lathe(name, prof, pos, normal, br, nt=56)


def socket(name, pos, normal, br, dark, r=5.2):
    """The other half of a press stud, seen from the closing side."""
    lathe(name, [(r, -.4), (r, .5), (r * .95, .8), (r * .86, .9), (r * .74, .82), (r * .66, .5), (r * .62, .2)], pos, normal, br)
    lathe(name + "_in", [(r * .70, .18), (.001, .18)], pos, normal, dark)
    a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    n = unit(normal); u = unit(np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0))); w = np.cross(n, u)
    tube(name + "_sp", np.asarray(pos) + n * .45 + np.outer(np.cos(a) * r * .52, u) + np.outer(np.sin(a) * r * .52, w), .42, br, closed=True, nt=10)


def loft(name, secs, mat, rest=None, closed=False, caps=True, mats_idx=None):
    """Skin a list of closed sections (each K x 3)."""
    n, k = len(secs), len(secs[0])
    V = np.vstack(secs)
    F = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n if closed else n - 1) for j in range(k)]
    if caps and not closed:
        F += [tuple(range(k))[::-1], tuple((n - 1) * k + j for j in range(k))]
    return make_mesh(name, V, F, mat, rest=rest)


def wire(name, path, radius, mat, closed=False, nt=20):
    """Tube whose radius may change along its length."""
    ob = tube(name, path, 1.0, mat, closed=closed, nt=nt)
    r = np.broadcast_to(np.asarray(radius, float), (len(path),)).repeat(nt)
    P = np.asarray(path, float).repeat(nt, 0)
    v = np.empty(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3) / S
    ob.data.vertices.foreach_set("co", ((P + (v - P) * r[:, None]) * S).reshape(-1))
    ob.data.update()
    return ob


def blank(name, hexcol, place, w=CARD_W, h=CARD_H, r=3.2, t=.76):
    """A blank card, pushed through `place`."""
    m = plain(name, hexcol, rough=.35, coat=.35)
    return panel(name, rrect(w, h, r, .8), t, [m, m], warp=place, edge_mat=False, re=.12, grid=7)


# --------------------------------------------------------------------------
# The Long Wallet
# --------------------------------------------------------------------------
def swivel_clip(o, up, lat, br, twist=0.0):
    """Small swivel clip. o = centre of the strap bar, up = towards the hook, lat = along the bar. Returns the hook's bearing point height."""
    up, lat = unit(up), unit(lat); fr = np.cross(up, lat)
    at = lambda a, b, c: np.asarray(o) + np.outer(a, lat) + np.outer(b, fr) + np.outer(c, up)
    # bail the strap passes through
    B = Outline([(-9.4, 0), (9.4, 0), (5.2, 8.2), (-5.2, 8.2)], [2.2, 2.2, 2.6, 2.6], .5).pts
    tube("bail", at(B[:, 0], 0 * B[:, 0], B[:, 1]), 1.2, br, closed=True, nt=18)
    # swivel post
    lathe("post", [(1.5, 6.6), (2.7, 7.0), (3.1, 7.6), (3.1, 9.3), (2.8, 9.9), (2.0, 10.1), (1.9, 10.6), (2.5, 10.8), (2.8, 11.3), (2.8, 12.4), (2.4, 13.4), (1.4, 14.2)], o, up, br, nt=32)
    c, s = math.cos(twist), math.sin(twist)
    hk = lambda q: at(q[:, 0] * c, q[:, 0] * s, q[:, 1])
    H = spline([(0.2, 12.6), (-2.6, 15.0), (-4.5, 19.0), (-4.9, 24.0), (-3.4, 28.6), (0, 30.6), (3.3, 28.9), (4.7, 25.4)], .35)
    q = np.linspace(0, 1, len(H))
    wire("hook", hk(H), 1.95 - .55 * q + .25 * np.sin(q * math.pi), br, nt=22)
    G = spline([(1.0, 13.6), (3.4, 17.0), (4.5, 21.0), (4.55, 25.2)], .35)
    wire("gate", hk(G), 1.05 + .25 * np.linspace(1, 0, len(G)), br, nt=18)
    lathe("thumb", [(.9, -.4), (.9, 1.5), (1.5, 1.9), (1.6, 2.6), (1.2, 3.1), (.001, 3.3)], hk(np.array([[4.0, 19.0]]))[0], lat * c + fr * s, br, nt=24)
    return 30.6 - 1.4


def wrist_strap(place, loop, zb, lea, e, th, w=15.0, t=1.9):
    """Strap in a plane (p, z): `loop` runs from the back strand round to the front one; the bar of the clip is at (1.05, zb)."""
    g = t + .12
    back = [(-g, zb - 5), (-g, zb - 16), (-g, zb - 27)]
    front = [(g, zb - 27), (g, zb - 17), (g + .35, zb - 9), (3.35, zb - 2)]
    a = np.linspace(0, math.pi, 9)
    over = [(1.05 + 2.3 * math.cos(x), zb + 2.3 * math.sin(x)) for x in a]
    tuck = [(-1.0, zb - 3), (-.3, zb - 9), (0, zb - 16), (0, zb - 27)]
    pts = np.vstack([resample(np.array(back), .7)[:-1], spline([back[-1]] + list(loop) + [front[0]], .7)[:-1], soften(resample(np.array(front + over[1:] + tuck[0:]), .7), 5)])
    path = Path(soften(resample(pts, .8), 6), 4)
    L = path.length
    f = lambda V: place(path.at(V[:, 0], V[:, 2]), V[:, 1])
    o = rect(0, -w / 2, L, w / 2, 1.6, .6)
    d = 2.5
    us = np.arange(3.0, L - 34, 3.3)
    rows = [np.c_[us, np.full(len(us), s * (w / 2 - d))] for s in (-1, 1)]
    panel("wrist", o, t, [lea, e], z0=-t / 2, warp=f, stitch_d=d, holes=np.vstack(rows), grid=1.6, seed=11)
    for sd in (1, -1):
        stitches(f"st_wrist{sd}", rows, lambda q: np.full(len(q), sd * (t / 2 - .14)), th, warp=f, dia=.60, side=sd)
    return path


def long_wallet(finish="chestnut", pose="closed"):
    e, th, br = common()
    W, H, t, r, d, pitch = 95.0, 190.0, 1.5, 9.0, 3.4, 3.7
    look = dict(tone=1.45, polish=1.25, wave=.45, rough=.42)
    lea = leather("lw_" + finish, FINISH[finish], stamp=(74.0, 19.0, 15.0, 0), **look)
    lea2 = leather("lw2_" + finish, FINISH[finish], **look)
    dark = plain("dark", "#17110d", rough=.8, spec=.1)
    if pose == "closed":
        hs, hf = 8.3, 5.7                                          # half gap at the spine and at the fore-edge
        pts = fillet_open([(W / 2, hf), (-W / 2 + t, hs), (-W / 2 + t, -hs), (W / 2, -hf)], [7.2, 7.2], .8)
        path = Path(soften(pts, 10), 5)
    else:
        a = np.linspace(-104, 104, 320)
        path = Path(np.c_[a, t + .15 + 5.0 * np.clip((np.abs(a) - 12) / 92, 0, 1) ** 2.0], 3)
    Lc = path.length / 2
    half = Lc
    sl = lambda u, v: .55 * np.sin(u * .045 + v * .021 + .6) * np.sin(v * .031 + 1.1) * np.clip((np.abs(u) - 14) / 20, 0, 1)

    def cover(V):
        u, v, n = np.asarray(V, float).T
        p = path.at(Lc + u, n + sl(u, v))
        return np.c_[p[:, 0], p[:, 1], v] if pose == "closed" else np.c_[-p[:, 0], v - H / 2, p[:, 1]]
    inner = lambda V: cover(np.c_[-V[:, 0], V[:, 1], -V[:, 2]])
    out = rect(-half, 0, half, H, r)
    P = seam(out, d, pitch)
    panel("cover", out, t, [lea, e], warp=cover, stitch_d=d, holes=P, grid=1.8)
    stitches("st_cover", split(P, np.ones(len(P), bool)), lambda q: np.full(len(q), t - .17), th, warp=cover, dia=.68)

    # inside: lining, then six stepped card slots facing one tall note pocket
    P2 = seam(rect(-half + .3, .3, half - .3, H - .3, r - .3), d - .3, pitch)
    tk = .9
    panel("lining", rect(-half + .3, .3, half - .3, H - .3, r - .3), tk, [lea2, e], z0=.04, warp=inner, stitch_d=d - .3, holes=P2, grid=2.2, seed=2)
    x0, x1 = 15.0, half - .3
    tops = [152.0, 137.0, 122.0, 107.0, 92.0, 77.0]
    z, zs = .04 + tk + .05, []
    cards = {1: (CARD_IVORY, 10.5), 3: (CARD_STONE, 9.5)}
    for i, ht in enumerate(tops):
        if i in cards:
            col, up = cards[i]
            c = np.array([-(x0 + x1) / 2 - .4, tops[i] + up - CARD_H / 2, z])
            blank(f"card{i}", col, lambda V, c=c: inner(np.asarray(V) + c), w=CARD_W - 4)
            z += .55
        zs.append(z)
        o = rect(-x1, .3, -x0, ht, [r - .3, 1.2, 1.2, 1.4])
        lip = lambda V, ht=ht: inner(np.c_[V[:, 0], V[:, 1], V[:, 2] + .35 * np.exp(-((V[:, 1] - ht) / 6) ** 2) * (1 - np.clip(np.abs(V[:, 0] + (x0 + x1) / 2) / 36, 0, 1) ** 4)])
        hh = P2[(P2[:, 0] < -x0) & (P2[:, 1] < ht - .8) & (P2[:, 1] > (tops[i + 1] if i < 5 else 0) - 2)]
        side = np.array([(-x0 - 2.6, y) for y in np.arange(7, tops[0] - 3, pitch)])
        hs_ = side[(side[:, 1] < ht - .8) & (side[:, 1] > (tops[i + 1] if i < 5 else 0) - 2)]
        panel(f"slot{i}", o, .78, [lea2, e], z0=z, warp=lip, stitch_d=d - .6, holes=np.vstack([hh, hs_]), grid=2.4, seed=3 + i)
        z += .78 + .05

    def zl(q):
        i = np.array([sum(y < h for h in tops) for y in q[:, 1]])
        return np.where(i > 0, np.array(zs)[np.maximum(i, 1) - 1] + .78, .04 + tk) - .15
    left = split(P2, P2[:, 0] < -8)
    stitches("st_slots", left + [side], zl, th, warp=inner, dia=.6)
    hp = 166.0
    zn = .04 + tk + .35
    notch = 15.0
    xc = (x0 + x1) / 2
    note = Shape([(x0, .3), (x1, .3), (x1, hp), (xc + notch + 5, hp), (xc + notch - 3, hp - 11), (xc - notch + 3, hp - 11), (xc - notch - 5, hp), (x0, hp)],
                 [1.4, r - .3, 1.4, 6, 9, 9, 6, 1.4], .5)
    side = np.array([(x0 + 2.6, y) for y in np.arange(7, hp - 3, pitch)])
    hh = P2[(P2[:, 0] > x0) & (P2[:, 1] < hp - .8)]
    puff = lambda V: inner(np.c_[V[:, 0], V[:, 1], V[:, 2] + 1.1 * (1 - np.clip(np.abs(V[:, 0] - xc) / 40, 0, 1) ** 3) * smooth(20, 110, V[:, 1])])
    panel("notes", note, 1.05, [lea2, e], z0=zn, warp=puff, stitch_d=d - .6, holes=np.vstack([hh, side]), grid=2.0, seed=12)
    right = split(P2, P2[:, 0] > 8)
    stitches("st_notes", right + [side], lambda q: np.where((q[:, 1] < hp) & (q[:, 0] > x0), zn + 1.05, .04 + tk) - .15, th, warp=inner, dia=.6)

    # the tab: sewn to the back, round the fore-edge, closed on the front with one stud
    zt, tt, reach = 112.0, 1.9, 34.0
    if pose == "closed":
        f = lambda x: path.at(np.array([path.length + x]), np.array([t + .12]))[0]
        b = lambda x: path.at(np.array([-x]), np.array([t + .12]))[0]
        X = W / 2 + 2.6
        tp = [f(-reach) + (0, -.9), f(-reach + 14) + (0, -.6), f(-8)]
        q = fillet_open([tp[0], tp[1], tp[2], (X, f(0)[1] - .1), (X, b(0)[1] + .1), b(-8), b(-40)], [60, 40, 5.4, 5.4, 60], .7)
        tpath = Path(soften(q, 8), 5)
        tabw = lambda V: (lambda p: np.c_[p[:, 0], p[:, 1], V[:, 1] + zt])(tpath.at(V[:, 0], V[:, 2]))
    else:
        xe = 104 + reach + 14
        c = [(-xe, 19.0), (-xe + 16, 14.5), (-xe + 34, 9.0), (-106, 5.2), (-90, 2.9), (-66, 1.0)]
        c = [(p, q - 1.55) for p, q in c]
        tpath = Path(spline(c, .8), 3)
        tabw = lambda V: (lambda p: np.c_[-p[:, 0], V[:, 1] + zt - H / 2, p[:, 1]])(tpath.at(V[:, 0], V[:, 2]))
    TL = tpath.length
    tab = Shape([(0, -10.5), (TL, -17.0), (TL, 17.0), (0, 10.5)], [10.2, 3, 3, 10.2], .4)
    su = 12.5
    dimple = lambda V: tabw(np.c_[V[:, 0], V[:, 1], V[:, 2] - .45 * np.exp(-(np.hypot(V[:, 0] - su, V[:, 1]) / 7.4) ** 6)])
    T = seam(tab, 2.7, 3.3)
    panel("tab", tab, tt, [lea2, e], warp=dimple, stitch_d=2.7, holes=T, grid=1.1, seed=5)
    stitches("st_tab", split(T, np.ones(len(T), bool)), lambda q: np.full(len(q), tt - .16), th, warp=dimple, dia=.66)
    p0, p1 = dimple(np.array([[su, 0, tt], [su, 0, tt + 1.0]]))
    stud("stud", p0, p1 - p0, br, r=6.2, h=2.7)
    if pose != "closed":
        q0, q1 = dimple(np.array([[su, 0, 0.0], [su, 0, -1.0]]))
        socket("socket", q0, q1 - q0, br, dark)

    # wrist strap
    if pose == "closed":
        zr = 146.0
        # the leather keeper that holds the ring against the spine
        bow = path.p[np.abs(path.L - Lc) < 27]
        n = path.n[np.abs(path.L - Lc) < 27]; s = path.L[np.abs(path.L - Lc) < 27] - Lc
        kp = Path(soften(resample(bow + n * (t + .10 + 2.7 * np.exp(-(s / 5.5) ** 4))[:, None], .6), 8), 4)
        kw = lambda V: (lambda p: np.c_[p[:, 0], p[:, 1], V[:, 1] + zr])(kp.at(V[:, 0], V[:, 2]))
        ko = rect(0, -6.2, kp.length, 6.2, 2.6, .4)
        K = seam(ko, 2.2, 3.0)
        K = K[np.abs(K[:, 0] - kp.length / 2) > 12.5]
        panel("keeper", ko, 1.5, [lea2, e], warp=kw, stitch_d=2.2, holes=K, grid=1.2, seed=7)
        stitches("st_keep", split(K, np.r_[True, np.linalg.norm(np.diff(K, axis=0), axis=1) < 4.4]), lambda q: np.full(len(q), 1.36), th, warp=kw, dia=.58)
        xb = path.p[:, 0].min() - t - 1.35
        D = Outline([(-13.5, -10.5), (0, -10.5), (0, 10.5), (-13.5, 10.5)], [8.5, 1.8, 1.8, 8.5], .5).pts
        yaw = math.radians(20)
        tube("dring", np.c_[xb + D[:, 0] * math.cos(yaw), D[:, 0] * math.sin(yaw), zr + D[:, 1]], 1.25, br, closed=True, nt=20)
        hx = -4.9                                                  # where the hook bears on the ring
        O = np.array([xb + hx * math.cos(yaw), hx * math.sin(yaw), zr - 10.5 + 1.25 + 1.4 - 30.6])
        di = np.array([-.16, -.987, 0]); wd = np.cross(di, (0, 0, 1))
        swivel_clip(O, (0, 0, 1), wd, br, twist=math.radians(75))
        zb = O[2]
        place = lambda p, v: np.c_[O[0] + (p[:, 0] - 1.05) * di[0] + v * wd[0], O[1] + (p[:, 0] - 1.05) * di[1] + v * wd[1], p[:, 1]]
        loop = [(-2.6, 60), (-1.6, 36), (5, 13), (22, 2.6), (44, .98), (66, 1.4), (80, 6.5), (83, 15.5), (74, 22.5), (56, 21.5), (36, 22.5), (18, 34), (7, 55)]
        wrist_strap(place, loop, zb, lea2, e, th)
    else:
        O = np.array([-126.0, 78.0, 7.6])
        up = unit((.10, 1, 0)); si = np.cross((0, 0, 1), up)        # strap on its edge, clip lying at its head
        swivel_clip(O, up, (0, 0, 1), br, twist=math.radians(84))
        place = lambda p, v: O + np.outer(p[:, 1], up) + np.outer(p[:, 0] - 1.05, si) - np.outer(v, (0, 0, 1))
        loop = [(-3.2, -40), (-9, -70), (-15, -105), (-13, -140), (2, -158), (17, -146), (20, -110), (13, -72), (4.6, -42)]
        wrist_strap(place, loop, 0.0, lea2, e, th)
    return dict(W=W, H=H)


BUILD = {
    "long-wallet": long_wallet,
}
FINISHES = {
    "long-wallet": ["chestnut", "black", "oxblood"],
}
SHOTS = {
    "long-wallet": dict(size=190, main=dict(turn=-28, az=-3, el=14, fill=.80), alt=dict(turn=-8, az=0, el=54, fill=.82, kw=dict(pose="open")),
                        detail=dict(turn=-28, at=(30, -10, 112), off=(-40, -190, 60), lens=100, f=1.7)),
}

# --------------------------------------------------------------------------
# The Coin Bifold
# --------------------------------------------------------------------------
def disc(name, x, y, r, mat, h=1.9, z=0.0, tilt=0.0, dirn=0.0):
    """A plain blank disc with a raised rim; tilt lifts the side facing `dirn`."""
    ax = (-math.sin(tilt) * math.cos(dirn), -math.sin(tilt) * math.sin(dirn), math.cos(tilt))
    prof = [(.001, .25), (r - 1.5, .25), (r - 1.25, .02), (r - .35, 0), (r - .08, .12), (r, .4), (r, h - .4), (r - .08, h - .12), (r - .35, h), (r - 1.25, h - .02), (r - 1.5, h - .25), (r - 1.9, h - .30), (.001, h - .22)]
    return lathe(name, prof, (x, y, z + r * math.sin(tilt)), ax, mat, nt=72)


def scoop(x0, x1, y0, y1, dip, r, step=.5):
    """Panel whose top edge is a shallow hollow curve."""
    q = np.linspace(1, 0, 25)[1:-1]
    top = [(x0 + (x1 - x0) * a, y1 - dip * math.sin(math.pi * a) ** 1.5) for a in q]
    return Shape([(x0, y0), (x1, y0), (x1, y1)] + top + [(x0, y1)], [r[0], r[1], r[2]] + [None] * len(top) + [r[3]], step)


def coin_bifold(finish="espresso", pose="open", alpha=118):
    e, th, br = common()
    W, H, t, r, d, pitch = 112.0, 92.0, 1.4, 9.0, 3.3, 3.45
    lea = leather("cb_" + finish, FINISH[finish], stamp=(98.0, 15.0, 13.5, 0))
    lea2 = leather("cb2_" + finish, FINISH[finish])
    hs, hf = 8.8, 6.2
    path = Path(soften(fillet_open([(W / 2, hf), (-W / 2 + t, hs), (-W / 2 + t, -hs), (W / 2, -hf)], [8.4, 8.4], .8), 8), 5)
    half = path.length / 2
    D = 5.0                                                        # how far the coin pocket stands open
    if pose == "open":
        D = 9.0
        a = math.radians(alpha / 2); c, s = math.cos(a), math.sin(a)
        path = Path(soften(fillet_open([(s * 122, -c * 122), (0, 0), (-s * 122, -c * 122)], [11], .8), 10), 5)
    Lc = path.length / 2

    def cover(V):
        u, v, n = np.asarray(V, float).T
        far = np.clip((np.abs(u) - 16) / 90, 0, 1)
        n = n + (1.5 * np.sin(far * math.pi) if pose == "open" else 1.1 * np.sin(far * math.pi)) * (.6 + .4 * np.sin(v / H * math.pi))   # covers bow a little
        p = path.at(Lc + u, n)
        return np.c_[p[:, 0], p[:, 1], v]
    inner = lambda V: cover(np.c_[-V[:, 0], V[:, 1], -V[:, 2]])
    out = rect(-half, 0, half, H, r)
    P = seam(out, d, pitch)
    panel("cover", out, t, [lea, e], warp=cover, stitch_d=d, holes=P, grid=1.6)
    # outside: a slip pocket cut in the same curve as the slots
    ox0, ox1, oh = 24.0, half - .25, 64.0
    op = scoop(ox0, ox1, .25, oh, 9.0, [1.6, r - .25, 1.6, 1.6])
    side = np.array([(ox0 + 2.8, y) for y in np.arange(6, oh - 3, pitch)])
    hh = P[(P[:, 0] > ox0) & (P[:, 1] < oh - .8)]
    lea3 = leather("cb3_" + finish, FINISH[finish], stamp=(98.0 + 137 * 3, 15.0 + 71 * 3, 13.5, 0))
    panel("outer", op, 1.1, [lea3, e], z0=t + .04, warp=cover, stitch_d=d - .25, holes=np.vstack([hh, side]), grid=2, seed=3)
    stitches("st_cover", split(P, np.ones(len(P), bool)) + [side], lambda q: np.where((q[:, 0] > ox0) & (q[:, 1] < oh), t + 1.14, t) - .16, th, warp=cover, dia=.64)

    # lining on both halves
    tk = .9
    P2 = seam(rect(-half + .3, .3, half - .3, H - .3, r - .3), d - .3, pitch)
    panel("lining", rect(-half + .3, .3, half - .3, H - .3, r - .3), tk, [lea2, e], z0=.04, warp=inner, stitch_d=d - .3, holes=P2, grid=2.2, seed=2)
    # left: three card slots
    x0, x1 = 17.0, half - .3
    tops, dip = [70.0, 54.0, 38.0], 4.5
    z, zs = .04 + tk + .05, []
    cards = {0: (CARD_IVORY, 10.0), 1: (CARD_STONE, 8.0)}
    mid = -(x0 + x1) / 2
    for i, ht in enumerate(tops):
        if i in cards:
            col, up = cards[i]
            c = np.array([mid, ht + up - CARD_H / 2, z])
            blank(f"card{i}", col, lambda V, c=c: inner(np.asarray(V) + c), w=CARD_W)
            z += .80
        zs.append(z)
        nxt = tops[i + 1] if i < 2 else 0
        o = scoop(-x1, -x0, .3, ht, dip, [r - .3, 1.4, 1.4, 1.4])
        hh = P2[(P2[:, 0] < -x0) & (P2[:, 1] < ht - .8) & (P2[:, 1] > nxt - 2)]
        sd = np.array([(-x0 - 2.6, y) for y in np.arange(6, tops[0] - 3, pitch)])
        sh = sd[(sd[:, 1] < ht - .8) & (sd[:, 1] > nxt - 2)]
        panel(f"slot{i}", o, .85, [lea2, e], z0=z, warp=inner, stitch_d=d - .6, holes=np.vstack([hh, sh]), grid=2.2, seed=4 + i)
        z += .85 + .05

    def zl(q):
        k = np.array([sum(y < h for h in tops) for y in q[:, 1]])
        return np.where((k > 0) & (q[:, 0] < -x0), np.array(zs)[np.maximum(k, 1) - 1] + .85, .04 + tk) - .15
    stitches("st_slots", split(P2, P2[:, 0] < -9) + [sd], zl, th, warp=inner, dia=.6)

    # right: a slip pocket, and on it the coin pocket
    bh = 82.0
    zb = .04 + tk + .05
    sd = np.array([(x0 + 2.4, y) for y in np.arange(6, bh - 3, pitch)])
    hh = P2[(P2[:, 0] > x0) & (P2[:, 1] < bh - .8)]
    panel("slip", scoop(x0, x1, .3, bh, 3.0, [1.4, r - .3, 1.4, 1.4]), .85, [lea2, e], z0=zb, warp=inner, stitch_d=d - .6, holes=np.vstack([hh, sd]), grid=2.2, seed=8)
    stitches("st_slip", split(P2, P2[:, 0] > 9) + [sd], lambda q: np.where((q[:, 1] < bh) & (q[:, 0] > x0), zb + .85, .04 + tk) - .15, th, warp=inner, dia=.6)
    hb = zb + .85 + .04
    xc, hw, y0, ym, cr, B, tp = (x0 + x1) / 2 + .4, 40.5, 9.0, 62.0, 12.0, 2.6, 1.15
    depth = lambda y: D * smooth(y0, 50, y) ** .8
    belly = lambda x, y: B * (1 - np.clip(np.abs(x - xc) / hw, 0, 1) ** 2.6) * smooth(y0 + 1, 40, y)
    face = lambda x, y: hb + depth(y) + belly(x, y)
    front = rect(xc - hw, y0, xc + hw, ym, [cr, cr, 1.6, 1.6], .45)
    F = seam(front, 2.8, 3.3)
    F = F[F[:, 1] < ym - 4]
    pw = lambda V: inner(np.c_[V[:, 0], V[:, 1], V[:, 2] + face(V[:, 0], V[:, 1])])
    panel("coinfront", front, tp, [lea2, e], warp=pw, stitch_d=2.8, holes=F, grid=1.6, seed=9)
    stitches("st_coin", split(F, np.r_[True, np.linalg.norm(np.diff(F, axis=0), axis=1) < 5]), lambda q: np.full(len(q), tp - .15), th, warp=pw, dia=.6)
    # gussets: one soft fold down each side, sewn to the base through a narrow flange
    q = np.linspace(0, 1, 23)
    for sg in (-1, 1):
        def sec(y, grow=0.0):
            xe = hw - .7 - (cr - math.sqrt(max(cr ** 2 - max(y0 + cr - y, 0) ** 2, 0)))
            hf_ = float(face(xc + sg * xe, y) - hb)
            c = np.c_[xe - (.62 * hf_ + .2) * np.sin(math.pi * q) ** .8, .30 + (hf_ - .15) * q]
            tt = np.gradient(c, axis=0); tt /= np.linalg.norm(tt, axis=1, keepdims=True)
            nn = np.c_[tt[:, 1], -tt[:, 0]] * .42
            pl = np.vstack([c + nn, (c - nn)[::-1]])
            X = np.c_[xc + sg * pl[:, 0], np.full(len(pl), y), hb + pl[:, 1]]
            return X if sg > 0 else X[::-1]
        ys = np.linspace(y0 + 1.2, ym - .5, 40)
        S_ = [sec(y) for y in ys]
        rst = np.vstack([np.c_[np.tile(np.r_[np.arange(23), np.arange(23)[::-1]], 1) * .8, np.full(46, y), np.zeros(46)] for y in ys])
        loft(f"gusset{sg}", [inner(s_) for s_ in S_], lea2, rest=rst)
        loft(f"gusset_e{sg}", [inner(sec(y)) for y in (ym - .5, ym - .1, ym + .12)], e)
        fx = sorted((xc + sg * (hw - 1.4), xc + sg * (hw + 4.0)))
        fl = rect(fx[0], y0 + 7, fx[1], ym + .2, 1.2, .5)
        fh = np.array([(xc + sg * (hw + 1.9), y) for y in np.arange(y0 + 9.5, ym - 1.5, 3.3)])
        panel(f"flange{sg}", fl, .75, [lea2, e], z0=hb, warp=inner, stitch_d=2.1, holes=fh, grid=2, seed=10)
        stitches(f"st_flange{sg}", [fh], lambda p: np.full(len(p), hb + .62), th, warp=inner, dia=.55)
    # flap: up from behind the pocket, over the mouth and down the front
    tf = 1.3
    cy = 71.0
    fr = lambda y: float(face(xc, y)) + tp + .22
    pr = [(fr(y), y) for y in (27, 34, 41, 48, 55, 61)]
    prof = fillet_open([pr[0], pr[3], (fr(62) + .1, cy), (hb + tf + .1, cy), (hb + tf + .1, 50)], [90, 6.0, 4.6], .5)
    body = resample(np.vstack([np.array(pr), [(fr(62) + .1, cy)], [(hb + tf + .1, cy)], [(hb + tf + .1, 50)]]), .5)
    k = np.argmin(np.abs(prof[:, 1] - 61) + (prof[:, 0] < fr(50)) * 99)
    prof = np.vstack([spline(pr, .5)[:-1], prof[k + 1:]])
    fp = Path(soften(resample(prof, .5), 8), 5)
    TL = fp.length
    sc = float(np.interp(66, fp.p[:len(fp.p) // 2, 1], fp.L[:len(fp.p) // 2]))

    def fw(V):
        x, s_, n = np.asarray(V, float).T
        n = n - .40 * np.exp(-(np.hypot(x - xc, s_ - 11.5) / 7.0) ** 6)
        p = fp.at(s_, n)
        dh = (belly(x, np.minimum(p[:, 1], 60)) - belly(np.full(len(x), xc), np.minimum(p[:, 1], 60))) * smooth(sc + 14, sc - 6, s_)
        return inner(np.c_[x, p[:, 1] - .8 * np.abs((x - xc) / hw) ** 3 * smooth(sc - 8, sc + 5, s_), p[:, 0] + dh])
    fa, vs = hw - .4, 27.0
    A = np.linspace(math.pi, 2 * math.pi, 61)
    flap = Shape([(xc + fa * math.cos(x), vs + vs * math.sin(x)) for x in A] + [(xc + fa, TL), (xc - fa, TL)], [None] * 61 + [1, 1], .45)
    Q = seam(flap, 2.9, 3.35)
    run = split(Q, Q[:, 1] < sc - 3)
    panel("flap", flap, tf, [lea2, e], warp=fw, stitch_d=2.9, holes=np.vstack(run), grid=1.2, seed=12)
    stitches("st_flap", run, lambda q_: np.full(len(q_), tf - .16), th, warp=fw, dia=.64)
    p0, p1 = fw(np.array([[xc, 11.5, tf], [xc, 11.5, tf + 1]]))
    if pose == "open":
        stud("stud", p0, p1 - p0, br, r=5.7, h=2.5)
        steel = brass("steel", "#d3d0c8", .40)
        coin = brass("coin", "#cfa75f", .38)
        disc("coin1", 6, -64, 12.0, coin)
        disc("coin2", 25.5, -71.5, 11.2, steel, tilt=math.asin(1.95 / 19.5), dirn=math.atan2(7.5, -19.5))
        disc("coin3", -22, -78, 9.6, coin, h=1.7)
    return dict(W=W, H=H)


BUILD.update({"coin-bifold": coin_bifold})
FINISHES.update({"coin-bifold": ["espresso", "tan", "forest"]})
SHOTS.update({
    "coin-bifold": dict(size=130, main=dict(turn=12, az=-2, el=19, fill=.82), alt=dict(turn=34, az=0, el=20, fill=.70, kw=dict(pose="closed")),
                        detail=dict(turn=12, at=(72, -60, 44), off=(96, -142, 66), lens=100, f=1.9)),
})
