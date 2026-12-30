"""Straps: two belts and two watch straps, each with its models, finishes and shots.

Strap space is (u along, v across, n out of the face). u = 0 is the buckle bar, the strap runs towards +u and
lies between n = 0 (lining) and n = T (face); the end is turned back round the bar and lies under the strap.
A `pose` maps strap space to the studio, so the same strap can be coiled, buckled or laid down."""
from products import *

PI = math.pi


# --------------------------------------------------------------------------
# Small tools
# --------------------------------------------------------------------------
def pane(name, out, t, mats, warp=None, stitch_d=None, holes=None, cuts=(), grid=2.0, re=None, seed=0,
         groove=.20, pucker=.28, awl=.42, gw=.75, crease=None, lip=.35, press=.10):
    """`panel` with a separate lining and holes that are really punched through.
    mats = [face, edge, lining, core]; cuts = closed CCW polygons; crease = (inset, depth, width)."""
    re = min(t * .5, .55) if re is None else re
    D = [0.0, .04, .12, .24, .40, .60, .85, 1.15, 1.5]
    if re > .7:
        D += [1.9]
    if stitch_d:
        D = [d for d in D if d < stitch_d - 1.8 * gw]
        D += [stitch_d + o * gw / .75 for o in (-1.3, -1.0, -.75, -.5, -.3, -.1, .1, .3, .5, .75, 1.0, 1.4, 2.0)]
    if crease:
        D += [crease[0] + o * crease[2] for o in (-2, -1.4, -.9, -.45, 0, .45, .9, 1.4, 2)]
    D = np.array(sorted(D))
    D = D[np.r_[True, np.diff(D) > .035]]
    M, N = len(D), len(out)

    def round_off(d, r):
        dd = np.minimum(d, r)
        return t - r + np.sqrt(np.maximum(r ** 2 - (r - dd) ** 2, 0))
    V, F, MI, off = [], [], [], 0
    loops = []                                                              # innermost ring of every boundary: (points, front ids, back ids)

    def rings(ringfn, dist, r, wall, painted, ccw):
        nonlocal off
        m, k = len(dist), len(ringfn(0.0))
        f = np.stack([np.c_[ringfn(d), np.full(k, round_off(d, r))] for d in dist])
        b = f.copy(); b[..., 2] = t - f[..., 2]
        V.append(f.reshape(-1, 3)); V.append(b.reshape(-1, 3))
        i = np.arange(k); j = np.roll(i, -1); ob = off + m * k
        for q in range(m - 1):
            em = wall if dist[q + 1] <= painted else None
            a, c = off + q * k, off + (q + 1) * k
            a2, c2 = ob + q * k, ob + (q + 1) * k
            fr = np.c_[a + i, a + j, c + j, c + i]; bk = np.c_[c2 + i, c2 + j, a2 + j, a2 + i]
            if not ccw:
                fr, bk = fr[:, ::-1], bk[:, ::-1]
            F.append(fr); F.append(bk)
            MI.extend([0 if em is None else em] * k + [2 if em is None else em] * k)
        w = np.c_[ob + i, ob + j, off + j, off + i]
        F.append(w if ccw else w[:, ::-1]); MI.extend([wall] * k)
        loops.append((f[-1][:, :2], off + (m - 1) * k + i, ob + (m - 1) * k + i))
        off += 2 * m * k

    rings(out.ring, D, re, 1, min(.26, max(.13, re * .30)), True)
    for c in cuts:
        nrm = -inward_normals(c)
        rings(lambda d, c=c, nrm=nrm: c + nrm * d, np.array([0, .05, .13, .24, .38, .60, .9]), lip, 3, .06, False)
    last = loops[0][0]
    lo, hi = last.min(0), last.max(0)
    gx, gy = np.meshgrid(np.arange(lo[0] + grid / 2, hi[0], grid), np.arange(lo[1] + grid / 2, hi[1], grid))
    g = np.c_[gx.ravel(), gy.ravel()]
    g = g[inside(last, g)]
    g = g[cKDTree(last).query(g)[0] > grid * .45]
    for p, _, _ in loops[1:]:
        g = g[~inside(p, g)]
        if len(g):
            g = g[cKDTree(p).query(g)[0] > .5]
    pts, cons, ids = [], [], []
    k = 0
    for p, a, b in loops:
        pts.append(p); ids += list(zip(a, b)); m = len(p)
        cons += [(k + i, k + (i + 1) % m) for i in range(m)]; k += m
    res = delaunay_2d_cdt([Vector(p) for p in np.vstack(pts + ([g] if len(g) else []))], cons, [], 1, 1e-7)
    iv = np.array([tuple(q) for q in res[0]])
    mf, mb, extra = {}, {}, []
    for i, o in enumerate(res[3]):
        o = min(o) if len(o) else -1
        if 0 <= o < k:
            mf[i], mb[i] = ids[o]
        else:
            mf[i], mb[i] = off + len(extra), off + len(extra) + 1
            extra += [(iv[i][0], iv[i][1], t), (iv[i][0], iv[i][1], 0.0)]
    if extra:
        V.append(np.array(extra))
    V = np.vstack(V)
    tri = np.array([tuple(f) for f in res[2]])
    a, b, c = iv[tri[:, 0]], iv[tri[:, 1]], iv[tri[:, 2]]
    flip = (b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0] < 0
    tri[flip] = tri[flip][:, ::-1]
    cen = (a + b + c) / 3
    keep = np.ones(len(tri), bool)
    for p, _, _ in loops[1:]:
        keep &= ~inside(p, cen)
    faces = [tuple(int(x) for x in q) for f in F for q in f]
    for q in tri[keep]:
        faces.append(tuple(int(mf[x]) for x in q)); MI.append(0)
        faces.append(tuple(int(mb[x]) for x in q[::-1])); MI.append(2)

    ed = cKDTree(out.pts).query(V[:, :2])[0]
    sg = np.where(V[:, 2] > t / 2, 1.0, -1.0)
    if crease:
        V[:, 2] -= sg * crease[1] * np.exp(-((ed - crease[0]) / crease[2]) ** 2)
    if stitch_d and holes is not None and len(holes):
        dist = cKDTree(holes).query(V[:, :2])[0]
        V[:, 2] -= sg * groove * np.exp(-((ed - stitch_d) / gw) ** 2) * np.exp(-(dist / 4.5) ** 4)
        V[:, 2] -= sg * pucker * np.exp(-(dist / awl) ** 2)
    for c in cuts:                                                          # the punch presses the leather down around the hole
        r = cKDTree(c).query(V[:, :2])[0]
        V[:, 2] -= sg * press * np.exp(-(r / .9) ** 2)
    rest = V + np.array([seed * 137.0, seed * 71.0, 0.0])
    if warp:
        V = warp(V)
    return make_mesh(name, V, faces, mats, MI, rest, ed)


def sew(name, rows, z, mat, warp, dia=.55, slant=8.0, gap=None, side=1, nu=15, nt=11):
    """Saddle stitches scaled to their thread, so 0.4 mm watch-strap thread behaves like 1 mm belt thread."""
    gap = dia * .72 if gap is None else gap
    u = np.linspace(-1, 1, nu)
    th = np.linspace(0, 2 * PI, nt, endpoint=False)
    rng = np.random.default_rng(11)
    VV, FF, off = [], [], 0
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nt), indexing="ij")
    q = np.stack([i * nt + j, i * nt + (j + 1) % nt, (i + 1) * nt + (j + 1) % nt, (i + 1) * nt + j], -1).reshape(-1, 4)
    for H in rows:
        for a, b in zip(H[:-1], H[1:]):
            d = b - a; L = np.linalg.norm(d); T = d / L
            an = math.radians(slant + rng.normal(0, 1.4)) * side
            T = np.array([T[0] * math.cos(an) - T[1] * math.sin(an), T[0] * math.sin(an) + T[1] * math.cos(an)])
            B = np.array([-T[1], T[0]])
            half = (L - gap) / 2
            c = (a + b) / 2 + np.outer(u * half, T)
            R = dia / 2 * (1 - .40 * np.abs(u) ** 5)
            zc = z + side * dia * (.12 + .26 * (1 - np.abs(u) ** 3) - .62 * np.abs(u) ** 6)
            lobe = 1 + .12 * np.cos(3 * th[None] + (u * half * 2.3 / dia)[:, None])
            o, w = R[:, None] * lobe * np.cos(th), R[:, None] * lobe * np.sin(th) * .86
            VV.append(np.stack([c[:, :1] + B[0] * o, c[:, 1:] + B[1] * o, zc[:, None] + w], -1).reshape(-1, 3))
            FF += [tuple(x) for x in q + off]
            FF.append(tuple(off + k for k in range(nt))[::-1]); FF.append(tuple(off + (nu - 1) * nt + k for k in range(nt)))
            off += nu * nt
    V = np.vstack(VV)
    return make_mesh(name, warp(V), FF, mat, rest=V)


def bend(x, a, b):
    """Radius of a rod of radius b whose last a millimetres are rounded over."""
    return b * np.sqrt(np.clip(1 - np.clip(1 - x / a, 0, 1) ** 2, .0004, 1))


def forge(name, P, A, B, W, H, sec, mat, warp, closed=False):
    """Sweep a unit section along P, A = width direction, B = height direction, W and H the sizes at each station."""
    P, A, B = (np.asarray(v, float) for v in (P, A, B))
    n, k = len(P), len(sec)
    W, H = np.broadcast_to(W, n), np.broadcast_to(H, n)
    V = np.vstack([P[i] + np.outer(sec[:, 0] * W[i], A[i]) + np.outer(sec[:, 1] * H[i], B[i]) for i in range(n)])
    F = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n if closed else n - 1) for j in range(k)]
    if not closed:
        F += [tuple(range(k))[::-1], tuple((n - 1) * k + j for j in range(k))]
    return make_mesh(name, warp(V), F, mat, rest=V)


def unit(r=.30, step=.05):
    """Rounded-square section one unit wide."""
    return section(1.0, 1.0, r, step)


def lathe(name, prof, c, ax, mat, warp, k=48):
    """Turned part: prof = [(distance along the axis, radius)], centre c, axis 'v' or 'n'."""
    th = np.linspace(0, 2 * PI, k, endpoint=False)
    R = []
    for x, r in prof:
        if ax == "v":
            R.append(np.c_[c[0] + r * np.cos(th), np.full(k, c[1] + x), c[2] + r * np.sin(th)])
        else:
            R.append(np.c_[c[0] + r * np.cos(th), c[1] + r * np.sin(th), np.full(k, c[2] + x)])
    V = np.vstack(R); m = len(prof)
    F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(m - 1) for j in range(k)]
    F += [tuple(range(k))[::-1], tuple((m - 1) * k + j for j in range(k))]
    return make_mesh(name, warp(V), F, mat, rest=V)


def metal(name, hexcol, rough=.14, brush=0.0, ax=0):
    """Polished metal, or metal with a satin brushed grain running along axis `ax` of its own flat space."""
    m = new_mat(name)
    n = Nodes(m)
    rest = n.add("Attribute", attribute_name="rest").outputs["Vector"]
    nz = n.add("TexNoise", {"Vector": rest, "Scale": .5, "Detail": 3.0}).outputs[0]
    sc = [9.0, 9.0, 9.0]; sc[ax] = .35
    hair = n.add("TexNoise", {"Vector": n.add("Mapping", {"Vector": rest, "Scale": tuple(sc)}).outputs[0], "Scale": 1.0, "Detail": 3.0}).outputs[0]
    b = n.add("Bump", {"Height": hair, "Distance": (.004 + .030 * brush) * S, "Strength": .5})
    c = srgb_to_linear(hexcol)
    r = n.ramp(nz, .3, .7, max(.05, rough - .04), rough + .05)
    if brush:
        r = n.math("ADD", r, n.ramp(hair, .35, .65, -.06, .10))
    n.out(n.add("BsdfPrincipled", {"Base Color": (*c, 1), "Metallic": 1.0, "Roughness": r, "Normal": b.outputs[0]}))
    return m


def mirror_stamp(mat):
    """The lining is seen from behind, so its mark is pressed the other way round."""
    for n in mat.node_tree.nodes:
        if n.type == "MAPPING" and n.vector_type == "TEXTURE":
            s = n.inputs["Scale"].default_value
            n.inputs["Scale"].default_value = (-s[0], s[1], 1)
    return mat


def circle(u, v, r, r2=None, k=40):
    a = np.linspace(0, 2 * PI, k, endpoint=False)
    return np.c_[u + r * np.cos(a), v + (r2 or r) * np.sin(a)]


def slot(u0, u1, w):
    return Freeform(outline([(u0, -w / 2), (u1, -w / 2), (u1, w / 2), (u0, w / 2)], w / 2 - .02, .3).pts, .3).pts


# --------------------------------------------------------------------------
# Poses: strap space -> studio
# --------------------------------------------------------------------------
def curve(kappa, L, step=1.0, head=0.0):
    """Plan curve from its curvature: a strap can only bend smoothly, so that is what we draw."""
    s = np.linspace(0, L, int(L / step) + 1)
    a = np.r_[0, np.cumsum((kappa(s)[1:] + kappa(s)[:-1]) / 2 * np.diff(s))] + head
    p = np.c_[np.r_[0, np.cumsum(np.cos((a[1:] + a[:-1]) / 2) * np.diff(s))], np.r_[0, np.cumsum(np.sin((a[1:] + a[:-1]) / 2) * np.diff(s))]]
    return p, a


def edgewise(path, w, rise=None, rev=False):
    """Standing on its edge. rise(u) lifts it, rev = the buckle is at the far end of the path."""
    def f(V):
        V = np.asarray(V, float)
        u, v = (path.length - V[:, 0], -V[:, 1]) if rev else (V[:, 0], V[:, 1])
        p = path.at(u, V[:, 2])
        z = v + w / 2
        return np.c_[p, z + (rise(V[:, 0], p) if rise else 0)]
    return f


def lying(z, L, x0=0.0, y0=0.0, yaw=0.0, step=.6, face_down=False):
    """Lying down, face up: z(u) is the height of the lining above the floor."""
    x = np.linspace(0, L, int(L / step) + 1)
    path = Path(resample(np.c_[x, z(x)], step), 2)
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def f(V):
        V = np.asarray(V, float)
        p = path.at(V[:, 0], -V[:, 2])
        y, h = V[:, 1], p[:, 1]
        if face_down:
            y, h = -y, -h
        return np.c_[p[:, 0] * c - y * s + x0, p[:, 0] * s + y * c + y0, h]
    f.path = path
    return f


def oval(a, b, power=2.25, n=1400):
    """Closed CCW loop, a wide and b deep, starting at the front; unrolled three times so it can be over-run."""
    t = np.linspace(0, 2 * PI, n, endpoint=False) - PI / 2
    c, s = np.cos(t), np.sin(t)
    p = np.c_[a / 2 * np.sign(c) * np.abs(c) ** (2 / power), b / 2 * np.sign(s) * np.abs(s) ** (2 / power)]
    p = resample(p, 1.0, closed=True)
    for _ in range(60):
        p = (np.roll(p, 1, 0) + 2 * p + np.roll(p, -1, 0)) / 4
    k = int(np.argmin(np.hypot(p[:, 0], p[:, 1] - p[:, 1].min())))
    p = np.roll(p, -k, 0)
    C = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1).sum()
    q = np.vstack([p, p, p, p[:1]])
    P = Path(q, 6)
    return (lambda u, o=0.0: P.at(np.asarray(u, float) + C, o)), C


# --------------------------------------------------------------------------
# Straps
# --------------------------------------------------------------------------
class Turn:
    """The strap end turned back round the buckle bar. R = inner radius, Tf = thickness there, gap(x) = room under the strap."""

    def __init__(self, R, Tf, flap, gap):
        self.R, self.Tf, self.flap, self.gap = R, Tf, flap, gap
        self.arc = R + Tf / 2
        self.s0 = -PI * self.arc                                            # the flap starts here
        self.end = self.s0 - flap

    def __call__(self, V):
        s, v, n = np.asarray(V, float).T
        ph = np.clip(-s / self.arc, 0, PI)
        x = np.maximum(self.s0 - s, 0)
        u = np.where(s > 0, s, np.where(s > self.s0, -(self.R + n) * np.sin(ph), x))
        m = np.where(s > 0, n, -self.R + (self.R + n) * np.cos(ph))
        return np.c_[u, v, np.where(s <= self.s0, -self.gap(x) - n, m)]


def profile(t, top, bot=None):
    """Give a flat panel of thickness t its real, varying thickness; thread and studs ride on the surface."""
    def g(V):
        u, v, n = np.asarray(V, float).T
        a = top(u, v); b = np.zeros_like(u) if bot is None else bot(u, v)
        return np.c_[u, v, np.where(n < 0, b + n, np.where(n > t, a + n - t, b + (a - b) * n / t))]
    return g


def half_width(out, tip_side=1):
    p = out.pts[out.pts[:, 1] > .02]
    p = p[np.argsort(p[:, 0])]
    return lambda u: np.maximum(np.interp(u, p[:, 0], p[:, 1]), .8)


def runs_round(out, d, u0, pitch, u1=1e9):
    """Stitch run up one edge, round the tip and back down the other, between u0 and u1."""
    p = out.ring(d)
    k = int(np.argmin(p[:, 0] + .01 * p[:, 1])); p = np.roll(p, -k, 0)
    p = resample(p, .3, closed=True)
    ok = (p[:, 0] >= u0) & (p[:, 0] <= u1)
    e = np.flatnonzero(np.diff(ok.astype(int)))
    segs = np.split(np.arange(len(p)), e + 1)
    return [stitch_line(p[q], pitch) for q in segs if ok[q[0]] and len(q) * .3 > pitch]


def across(u, h, pitch):
    n = max(2, int(round(2 * h / pitch)))
    return np.c_[np.full(n + 1, u), np.linspace(-h, h, n + 1)]


def keeper(name, f, u0, wide, hv, lo, hi, t, mats, r=2.6, bow=.35, crease=None, thr=None, dia=.5, pitch=3, d=1.8, lift=0.0, seed=9):
    """A leather loop round the strap: hv, lo and hi are its inside."""
    p = fillet_open([(0, lo), (hv, lo), (hv, hi), (-hv, hi), (-hv, lo), (0, lo)], [r] * 4, .35)
    p[:, 1] += np.where(p[:, 1] > (lo + hi) / 2, bow * (1 - np.clip(np.abs(p[:, 0]) / hv, 0, 1) ** 2), 0)
    P = Path(p, 3)

    def wp(V):
        q = P.at(V[:, 0], V[:, 2])
        return f(np.c_[u0 + V[:, 1], q[:, 0], q[:, 1] + lift])
    o = outline([(-.3, 0), (P.length + .3, 0), (P.length + .3, wide), (-.3, wide)], .2, .35)
    kw = {}
    if thr:
        us = np.arange(1.0, P.length - .8, pitch)
        rows = [np.c_[us, np.full(len(us), y)] for y in (d, wide - d)]
        kw = dict(stitch_d=d, holes=np.vstack(rows), gw=dia * 1.1, awl=dia * .65, groove=dia * .3, pucker=dia * .4)
        sew("st_" + name, rows, t - dia * .3, thr, wp, dia=dia)
    return pane(name, o, t, mats, warp=wp, grid=max(.8, wide / 9), crease=crease, seed=seed, **kw)


def tilt(f, R, deg):
    """Buckle space (a along, v across, h up; origin on the bar) -> studio, hinged on the bar."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return lambda V: f(np.c_[V[:, 0] * c + V[:, 2] * s, V[:, 1], -R - V[:, 0] * s + V[:, 2] * c])


def frame_loop(name, g, reach, hv, rf, rb, W, H, bar, mat, sec, bow=0.0):
    """One closed buckle frame: far rail at a = -reach, bar at a = 0, side rails at v = +-hv."""
    p = resample(Outline([(-reach, -hv), (0, -hv), (0, hv), (-reach, hv)], [rf, rb, rb, rf], .3).pts, .45, closed=True)
    n = -inward_normals(p)
    a = p[:, 0]
    q = smooth(-rb * .9 - .6, -.15, a)                                     # the frame draws down to a round bar
    P = np.c_[p, bow * (1 - ((a + reach / 2) / (reach / 2)) ** 2)]
    return forge(name, P, np.c_[n, 0 * a], np.tile([0, 0, 1.0], (len(p), 1)), W + (bar * 2 - W) * q, H + (bar * 2 - H) * q, sec, mat, g, closed=True)


def prong(name, g, bar, reach, top, W, H, mat, arch=1.0, over=1.4, dip=.5, base=None):
    """The tongue: wrapped round the bar, out over the far rail, resting on it. W, H = (at the bar, middle, tip)."""
    rw = bar + H[0] / 2 + .06
    a = np.linspace(math.radians(205), math.radians(446), 40)
    x = np.linspace(.4, reach + over, 70)
    k = np.clip(x / reach, 0, 1)
    hr = top + H[2] / 2 + .03
    h = rw + (hr - rw) * smooth(0, 1, k) + arch * np.sin(PI * k ** .85) - dip * np.clip((x - reach) / over, 0, 1) ** 2
    p = resample(np.vstack([np.c_[rw * np.cos(a), rw * np.sin(a)], np.c_[-x, h]]), .25)
    for _ in range(6):
        p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s0 = s[-1] - reach - over
    u = np.clip((s - s0) / (s[-1] - s0), 0, 1)
    end = np.minimum(np.sqrt(np.clip(1 - np.clip(1 - (s[-1] - s) / (W[2] * .55), 0, 1) ** 2, .002, 1)), 1)
    w = np.interp(u, [0, .35, 1], W) * end; hh = np.interp(u, [0, .35, 1], H) * (.35 + .65 * end)
    B = np.c_[T[:, 1], 0 * s, -T[:, 0]]
    return forge(name, np.c_[p[:, 0], 0 * s, p[:, 1]], np.tile([0, 1.0, 0], (len(p), 1)), B, w, hh, unit(.36), mat, g)


# --------------------------------------------------------------------------
# The Dress Belt
# --------------------------------------------------------------------------
DRESS = {  # lining, thread: a shade off the face, never a contrast
    "black": ("#2b2320", "#3b3532"), "espresso": ("#5a3420", "#6b4630"), "oxblood": ("#5c2a22", "#7d3a38"),
}


def dress_belt(finish="black", pose="coil", casual=False):
    lin, tcol = ("#a9794c", "#e3d3b4") if casual else DRESS[finish]
    w, t = (38.0, 3.9) if casual else (30.0, 2.8)
    hw = w / 2
    e, th, sil = edge_paint(), thread("tone", tcol), metal("brass_", "#b98f4e", .17) if casual else metal("silver", "#cfcdc8", .11)
    L = 985.0 if pose == "coil" else 440.0
    mark = (62.0, 0.0, 12.0, 180)
    face = leather("db_" + finish, FINISH[finish], grain=1.15 if casual else .8, stamp=mark, polish=.95 if casual else 1.35, wave=.24 if casual else .18, burnish=1.0 if casual else .7)
    small = leather("db2_" + finish, FINISH[finish], grain=.8, polish=1.35, wave=.15, burnish=.5)
    back = leather("db3_" + finish, lin, grain=1.0, polish=.5, rough=.55, burnish=.3)
    core = plain("core", "#4a2d1b", rough=.85, spec=.2)
    M = [face, e, back, core]
    bar = 1.25
    turn = Turn(1.5, 1.8, 50.0, lambda x: .1 + 1.4 * smooth(9, 0, x) + 1.5 * smooth(42, 33, x))

    out = outline([(turn.end, -hw), *([(L - 20, -hw), (L, -9), (L, 9), (L - 20, hw)] if casual else [(L - 27, -hw), (L, -3.6), (L, 3.6), (L - 27, hw)]), (turn.end, hw)], [2.5, 13, 9 if casual else 5, 9 if casual else 5, 13, 2.5], .55)
    hwf = half_width(out)

    def top(u, v):
        k = np.clip(np.abs(v) / hwf(u), 0, 1)
        T = (3.55 + .35 * (1 - k ** 6)) if casual else 2.25 + 1.05 * (1 - k ** 2.6) * smooth(L, L - 14, u)
        T = turn.Tf + (T - turn.Tf) * smooth(0, 16, u)
        return np.where(u < turn.s0, turn.Tf - .8 * smooth(turn.s0 - 28, turn.end, u), T)
    skin = profile(t, top)

    if pose == "coil":
        r0, gap = (36.0, 5.0) if casual else (31.0, 4.1)
        tail = 118.0
        kap = lambda s: 1 / np.sqrt(r0 ** 2 + gap * s / PI) * (1 - 1.10 * smooth(L - tail - 70, L - tail + 40, s))
        p, a = curve(kap, L)
        rot = math.radians(-24) - a[-1]
        c, s = math.cos(rot), math.sin(rot)
        p = p @ np.array([[c, s], [-s, c]])
        p -= p[:400].mean(0)
        f = edgewise(Path(p, 4), w, rise=lambda u, q: 4.2 * smooth(170, 14, u), rev=True)
    else:                                                                   # both ends side by side; the rest of the belt lies outside the picture
        fa = lying(lambda x: 3.9 * smooth(76, 30, x) + (.95 if casual else .05), L)

        def f(V):
            V = np.asarray(V, float)
            q, far = fa(V), V[:, 0] > L / 2
            q[far] = np.c_[L - V[far, 0] - 14.0, 46.0 - V[far, 1], V[far, 2] + .05 + 1.6 * np.exp(-((L - V[far, 0] - 95) / 45) ** 2)]
            return q
    body = lambda V: f(turn(skin(V)))

    d, pitch, dia = (3.6, 4.4, .92) if casual else (2.7, 3.1, .52)
    rows = runs_round(out, d, 14.0, pitch)
    rows.append(across(14.0, hw - d, pitch))
    first = L - 64.0
    cuts = [circle(first - 25.0 * i, 0, 1.75) for i in range(5)] + [slot(turn.s0 - 1.5, 3.6, 3.9)]
    pane("strap", out, t, M, warp=body, stitch_d=d, holes=np.vstack(rows), cuts=cuts, grid=1.7, re=.95, gw=.55, awl=.32, groove=.16, pucker=.2)
    sew("st", rows, t - .16, th, body, dia=dia)
    flap = turn.s0 - np.array([14.0, 44.0])
    fr = [across(x, hw - d, pitch) for x in flap]
    sew("st_flap", fr, t - .05, th, body, dia=dia)
    low = [r for r in runs_round(out, d, 52.0, pitch)]
    sew("st_back", low, .16, th, body, dia=dia, side=-1)
    keeper("keeper", f, 24.0, 12.0 if casual else 7.5, hw + .55, 0.0, (7.4 if casual else 5.9) if pose == "coil" else (7.0 if casual else 5.6), 1.5, [small, e, back, core], r=1.7, bow=.5, crease=(1.35, .16, .28))
    g = tilt(f, 1.5, 0 if pose == "coil" else 3)
    frame_loop("buckle", g, 25.0, hw + 2.55, 6.0, 3.4, 3.1, 2.5, bar, sil, unit(.34), bow=1.1)
    if casual:                                                              # the far rail turns under the strap
        lathe("roller", [(-hw - .6, 2.5), (-hw, 2.95), (hw, 2.95), (hw + .6, 2.5)], (-25.0, 0, .2), "v", sil, g, 40)
    prong("prong", g, bar, 25.0, 1.25, (3.0, 2.5, 1.7), (1.0, 1.7, 1.25), sil, arch=1.1, over=1.5, dip=.45)
    return dict(L=L, f=f)


# --------------------------------------------------------------------------
# Watch straps
# --------------------------------------------------------------------------
def settle(obs, yaw):
    """Let one laid piece rest on the floor at the two places where it would really touch."""
    from scipy.spatial import ConvexHull
    d = np.array([math.cos(math.radians(yaw)), math.sin(math.radians(yaw))])
    vs = []
    for o in obs:
        v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); vs.append(v.reshape(-1, 3))
    P = np.vstack(vs); q = np.c_[P[:, :2] @ d, P[:, 2]]
    h = q[ConvexHull(q).vertices]; c = q[:, 0].mean()
    best = None
    for a, b in zip(h, np.roll(h, -1, 0)):                                   # CCW hull: lower edges run left to right
        if a[0] <= c < b[0]:
            best = (a, b)
    (x0, z0), (x1, z1) = best
    for o, v in zip(obs, vs):
        v[:, 2] -= z0 + (z1 - z0) * ((v[:, :2] @ d) - x0) / (x1 - x0)
        o.data.vertices.foreach_set("co", v.reshape(-1)); o.data.update()


def regrain(ob, cx=None, y0=0.0, edge=1.0):
    """Run the crocodile belly along the strap (cx = middle of the belly), and scale the burnishing to small goods."""
    me = ob.data; n = len(me.vertices)
    if cx is not None:
        r = np.empty(n * 3, np.float32); me.attributes["rest"].data.foreach_get("vector", r); r = r.reshape(-1, 3)
        me.attributes["rest"].data.foreach_set("vector", np.c_[cx - r[:, 1], r[:, 0] + y0, r[:, 2]].astype(np.float32).reshape(-1))
    if edge != 1:
        e = np.empty(n, np.float32); me.attributes["edge_d"].data.foreach_get("value", e)
        me.attributes["edge_d"].data.foreach_set("value", e * edge)
    return ob


def bore(ob, f, u, n, r, hv, mat):
    """Drill the spring-bar hole clean through the rolled end."""
    c = lathe("drill", [(-hv, r), (hv, r)], (u, 0, n), "v", mat, f, 32)
    m = ob.modifiers.new("bore", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = c; m.solver = "EXACT"; m.material_mode = "TRANSFER"
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    ob.modifiers.clear(); ob.data = me
    bpy.data.objects.remove(c)
    return ob


def pin_buckle(f, R, deg, hw, reach, mat, bar=.75, rail=(2.5, 2.0), arm=(1.5, 2.3), rf=2.6, bow=.5, sec=None):
    """Watch buckle: a U of metal hinged on the bar inside the turned-back end, with its tongue."""
    g = tilt(f, R, deg); hv = hw + .35 + arm[0] / 2
    p = fillet_open([(1.45, -hv), (-reach, -hv), (-reach, hv), (1.45, hv)], [rf, rf], .22)
    t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.c_[-t[:, 1], t[:, 0]]
    q = smooth(-reach + 3.4, -reach + .3, p[:, 0])
    W, H = arm[0] + (rail[0] - arm[0]) * q, arm[1] + (rail[1] - arm[1]) * q
    e = np.arange(len(p)) * .22; e = np.minimum(e, e[-1] - e)
    H = H * np.sqrt(np.clip(1 - np.clip(1 - e / (arm[1] / 2), 0, 1) ** 2, .05, 1))
    k = np.clip(-p[:, 0] / reach, 0, 1)
    forge("buckle", np.c_[p, bow * np.sin(PI * k)], np.c_[n, 0 * W], np.tile([0, 0, 1.0], (len(p), 1)), W, H, sec if sec is not None else unit(.34), mat, g)
    x = hv + arm[0] / 2
    lathe("bar", [(-x - .22, .30), (-x - .16, .55), (-x, .72), (-x + .1, bar), (x - .1, bar), (x, .72), (x + .16, .55), (x + .22, .30)], (0, 0, 0), "v", mat, g, 28)
    prong("prong", g, bar, reach, rail[1] / 2, (2.1, 1.8, 1.35), (.65, 1.05, .85), mat, arch=.45, over=.9, dip=.25)
    return g


def worn(at, C, knots, u0, u1, step=.5):
    """The free end of a fastened strap: its lining follows knots (u, n) measured from the buckle, under the far rail and over the bar."""
    from scipy.interpolate import PchipInterpolator
    p0 = at(0.0); t0 = at(.5) - at(-.5); t0 /= np.linalg.norm(t0); n0 = np.array([t0[1], -t0[0]])
    k = np.array(knots, float)
    off = np.array([n - min(0.0, float((at(u) - p0) @ n0)) * (u < 0 and n != 0) for u, n in k])
    o = PchipInterpolator(k[:, 0], off, extrapolate=False)
    u = np.arange(u0, u1, step)
    d = np.where(u < k[0, 0], off[0], np.where(u > k[-1, 0], off[-1], np.nan_to_num(o(np.clip(u, k[0, 0], k[-1, 0])))))
    p = at(u + (C if u0 < -C * .9 else 0) * 0, d)
    for _ in range(6):
        p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return p, u, s


def crossing(p, u, s, at, R, deg, reach, T, rise):
    """Arc length at which the tongue comes up through the strap."""
    p0 = at(0.0); t0 = at(.5) - at(-.5); t0 /= np.linalg.norm(t0); n0 = np.array([t0[1], -t0[0]])
    c, q = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    a, b = (p - p0) @ t0, (p - p0) @ n0
    ok = (a < -.1 * reach) & (a > -reach) & (np.abs(u) < 3 * reach)
    x = -a[ok]                                                              # tongue centre line, straight from the bar to the top of the rail
    tongue = -R + x * q / c + (rise * x / reach) / c
    i = int(np.argmin(np.abs(tongue - (b[ok] + T * .62))))
    return s[ok][i]


WATCH = {
    "classic": dict(reach=8.4, T=2.4, Tf=1.05),
    "contrast": dict(reach=9.4, T=2.5, Tf=1.25),
}


def watch_strap(kind, finish, pose):
    """20 mm at the lugs, 16 mm at the buckle: A carries the buckle (75 mm), B the seven holes (120 mm)."""
    K = WATCH[kind]
    pad = kind == "classic"
    La, Lb, T, Tf, reach = 75.0, 120.0, K["T"], K["Tf"], K["reach"]
    e = edge_paint()
    core = plain("core", "#3a2417", rough=.9, spec=.15)
    if pad:
        tone = {"black": "#3a3430", "espresso": "#6a452e", "cognac": "#8a5226"}[finish]
        th, dia, pitch, d = thread("tone", tone), .44, 2.35, 1.55
        met = metal("silver", "#cfcdc8", .11)
        face = leather("ws_" + finish, FINISH[finish], grain=.55, stamp=(Lb - 11.5, 0, 6.6, 0), polish=1.25, wave=.10, burnish=.6)
        small = leather("ws2_" + finish, FINISH[finish], grain=.55, polish=1.25, wave=.08, burnish=.45)
        back = leather("ws3_" + finish, "#8d6440", grain=.5, polish=.35, rough=.6, burnish=.2)
    else:
        g_ = .34
        th, dia, pitch, d = thread(), .66, 3.3, 2.0
        met = metal("brushed", BRASS, .25, brush=1.0, ax=1)
        face = leather("ws_" + finish, FINISH[finish], hide="croc", grain=g_, polish=.9, wave=.12, burnish=.45)
        small = leather("ws2_" + finish, FINISH[finish], hide="croc", grain=g_ * .8, polish=.9, wave=.1, burnish=.4)
        back = mirror_stamp(leather("ws3_" + finish, "#9a6c43", grain=.55, polish=.35, rough=.6, burnish=.2, stamp=(26, 0, 9.0, 0)))
    M, Ms = [face, e, back, core], [small, e, back, core]
    R = .95
    turn = Turn(R, Tf, 14.0, lambda x: .05 + 1.7 * smooth(5, 0, x) + (.8 * smooth(15, 12, x) if True else 0))
    wA = lambda u: 8.0 + 2.0 * u / La
    oA = outline([(turn.end, -wA(turn.end)), (La, -10), (La, 10), (turn.end, wA(turn.end))], [1.5, .7, .7, 1.5], .28)
    oB = outline([(0, -10), (Lb - 9.5, -8), (Lb, -2.4), (Lb, 2.4), (Lb - 9.5, 8), (0, 10)], [.7, 7.5, 3, 3, 7.5, .7], .28)
    hA, hB = half_width(oA), half_width(oB)
    lug = 3.5 if pad else 3.3                                                # the rolled end that holds the spring bar

    def height(x, u_thin, hw, v):
        """x = distance from the lug; the strap thins towards u_thin."""
        thin = smooth(8, u_thin, x)
        if pad:
            edge = 2.75 - .95 * thin
            crown = 5.1 * (1 - thin) + 2.35 * thin
            crown = lug + (crown - lug) * smooth(2.5, 11, x)
            k = np.clip(np.abs(v) / np.maximum(hw - d - .1, .5), 0, 1)
            h = edge + (crown - edge) * (1 - k ** 2.3) ** .85
            h = lug + (h - lug) * smooth(1.8, 5.5, x)
        else:
            h = lug + (T - lug) * smooth(2.0, 8, x) + 0 * v
        r = lug / 2
        nose = np.sqrt(np.clip(1 - np.clip(1 - x / r, 0, 1) ** 2, .03, 1))
        return r + (h - r) * nose, r - r * nose

    def topA(u, v):
        t_, _ = height(La - u, 62.0, hA(u), v)
        t_ = Tf + (t_ - Tf) * smooth(0, 7, u)
        return np.where(u < turn.s0, Tf - .55 * smooth(turn.s0 - 6, turn.end, u), t_)
    skA = profile(T, topA, lambda u, v: height(La - u, 62.0, hA(u), v)[1])
    skB = profile(T, lambda u, v: height(u, 92.0, hB(u), v)[0], lambda u, v: height(u, 92.0, hB(u), v)[1])
    hole0, gap = Lb - 24.0, 6.5
    deg = 0.0
    zk = 0.0
    if pose == "loop":
        deg = 24.0
        at, C = oval(66, 58, 2.15)
        rail = -R + reach * math.sin(math.radians(deg)) - 1.05 - .15 - T
        p, u, s = worn(at, C, [(-34, 0), (-24, .2), (-reach - .5, rail), (0.5, Tf + .15), (7.5, T + .12), (30, T + .12)], -150, 70)
        sc = crossing(p, u, s, at, R, deg, reach, T, 2.0)
        hole = hole0 - 3 * gap
        i0 = int(np.searchsorted(s, sc - hole + 1.0))
        base = Path(at(np.arange(0, La + 3, .5)), 3)
        wrap = Path(p[i0:], 3)
        lean = lambda _, q: 1.35 * (q[:, 1].max() * 0 + 30 - q[:, 1]) / 60      # the buckle is wider than the strap, so the loop leans back a hair
        fA, fB = edgewise(base, 20.0, lean), edgewise(wrap, 20.0, lean)
    else:
        P = pose
        arch = P["arch"]
        fA = lying(lambda x: arch * np.sin(PI * np.clip(x / La, 0, 1)) + 3, La, P["a"][0], P["a"][1], P["a"][2], step=.5)
        fB = lying(lambda x: arch * 1.5 * np.sin(PI * np.clip(x / Lb, 0, 1)) + 3, Lb, P["b"][0], P["b"][1], P["b"][2], step=.5, face_down=P.get("under", False))
    have = set(bpy.context.scene.objects)

    # A: the buckle piece
    f = fA
    bA = lambda V: f(turn(skA(V)))
    u1 = La - (4.6 if pad else 5.6)
    rows = [r for r in runs_round(oA, d, 4.6, pitch, u1)]
    if not pad:
        rows += [across(u1, hA(u1) - d, 2.6), across(u1 - 11.0, hA(u1 - 11) - d, 2.6)]
    else:
        rows += [across(4.6, hA(4.6) - d, pitch)]
    kw = dict(stitch_d=d, gw=dia * 1.0, awl=dia * .62, groove=dia * .32, pucker=dia * .40)
    ob = pane("A", oA, T, M, warp=bA, holes=np.vstack(rows), cuts=[slot(turn.s0 - .9, 2.6, 2.7)], grid=.8, re=.75, lip=.2, press=.05, **kw)
    regrain(ob, None if pad else 131 * g_, 40, 1.8)
    bore(ob, lambda V: f(V), La - lug / 2, lug / 2, .85, 13, core)
    sew("st_A", rows, T - dia * .32, th, bA, dia=dia)
    kt = 1.0 if pad else 1.45
    kws = ((8.2, 4.6), (19.5 if pose != "loop" else 22.5, 4.4)) if pad else ((8.4, 6.4), (24.0, 6.4))
    for i, (ku, kwide) in enumerate(kws):
        tp = float(topA(np.array([ku + 2]), np.array([0.0]))[0])
        kd = {} if pad else dict(thr=th, dia=.5, pitch=2.5, d=1.45)
        k = keeper(f"keeper{i}", f, ku, kwide, wA(ku) + (.35 if pad else .45), 0.0 if i == 0 else -.15, tp + T + .55, kt, Ms, r=1.2, bow=.35,
                   crease=(.85, .10, .18) if pad else None, seed=5 + i, **kd)
        regrain(k, None if pad else 131 * g_ * .8, 20 + 30 * i, 1.8)
    if pad:
        pin_buckle(f, R, deg, 8.0, reach, met)
    else:
        pin_buckle(f, R, deg, 8.0, reach, met, rail=(3.3, 2.5), arm=(1.9, 2.8), rf=2.2, bow=.3, sec=unit(.24))
    A = [o for o in bpy.context.scene.objects if o not in have]

    # B: the piece with the holes
    f = fB
    bB = lambda V: f(skB(V))
    u0 = 4.6 if pad else 5.6
    rows = runs_round(oB, d, u0, pitch)
    if not pad:
        rows += [across(u0, hB(u0) - d, 2.6), across(u0 + 11.0, hB(u0 + 11) - d, 2.6)]
    cuts = [circle(hole0 - gap * i, 0, .95 if pad else 1.15, k=30) for i in range(7)]
    ob = pane("B", oB, T, M, warp=bB, holes=np.vstack(rows), cuts=cuts, grid=.8, re=.75, lip=.22, press=.06, **kw)
    regrain(ob, None if pad else 131 * g_, 0, 1.8)
    bore(ob, lambda V: f(V), lug / 2, lug / 2, .85, 13, core)
    sew("st_B", rows, T - dia * .32, th, bB, dia=dia)
    B = [o for o in bpy.context.scene.objects if o not in have and o not in A]
    if pose == "loop":
        settle_flat(A + B)
    else:
        settle(A, pose["a"][2]); settle(B, pose["b"][2])
    return dict(f=fA, fB=fB)


def settle_flat(obs):
    z = min(min(v.co.z for v in o.data.vertices) for o in obs)
    for o in obs:
        o.location.z -= z


PAIR = dict(arch=5.0, a=(-13.5, -17.0, 90.0), b=(13.5, 58.0, -90.0))
ABOVE = dict(arch=.6, a=(-15.0, -17.0, 90.0), b=(15.0, 58.0, -90.0))
VEE = dict(arch=.8, a=(-17.0, -20.0, 97.0), b=(15.0, 56.0, -83.0), under=True)
POSES = {"pair": PAIR, "above": ABOVE, "vee": VEE, "loop": "loop"}


def classic_strap(finish="black", pose="pair"):
    return watch_strap("classic", finish, POSES[pose])


def contrast_strap(finish="navy", pose="loop"):
    return watch_strap("contrast", finish, POSES[pose])


BUILD = {"dress-belt": dress_belt}
FINISHES = {"dress-belt": ["black", "espresso", "oxblood"]}
SHOTS = {
    "dress-belt": dict(size=150, main=dict(turn=0, az=-4, el=27, fill=.80),
                       alt=dict(turn=20, az=0, el=52, fill=1.45, cx=.60, kw=dict(pose="ends")),
                       detail=dict(turn=20, at=(6, 0, 5), off=(-40, -160, 110), lens=100, f=2.4, kw=dict(pose="ends"))),
}
BUILD["casual-belt"] = lambda finish="tan", pose="coil": dress_belt(finish, pose, casual=True)
FINISHES["casual-belt"] = ["tan", "chestnut", "black"]
SHOTS["casual-belt"] = dict(size=160, main=dict(turn=-14, az=-4, el=33, fill=.80),
                            alt=dict(turn=-160, az=0, el=54, fill=1.40, cx=-.50, kw=dict(pose="ends")),
                            detail=dict(turn=20, at=(6, 0, 5), off=(-40, -170, 120), lens=100, f=2.4, kw=dict(pose="ends")))
BUILD.update({"classic-watch-strap": classic_strap, "contrast-strap": contrast_strap})
FINISHES.update({"classic-watch-strap": ["black", "espresso", "cognac"], "contrast-strap": ["navy", "tan", "forest"]})
SHOTS.update({
    "classic-watch-strap": dict(size=130, main=dict(turn=-34, az=0, el=40, fill=.82, kw=dict(pose="pair")),
                                alt=dict(turn=0, az=0, el=86, fill=.80, kw=dict(pose="above")),
                                detail=dict(turn=-34, at=(-13.5, -12, 6), off=(-30, -95, 62), lens=100, f=2.6, kw=dict(pose="pair"))),
    "contrast-strap": dict(size=80, main=dict(turn=24, az=0, el=26, fill=.76),
                           alt=dict(turn=-20, az=0, el=62, fill=.82, kw=dict(pose="vee")),
                           detail=dict(turn=-20, at=(-17, 40, 3), off=(-20, -70, 70), lens=100, f=3.0, kw=dict(pose="vee"))),
})
