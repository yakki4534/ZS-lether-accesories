"""ZS studio: procedural leathergoods kit for Blender (Cycles).

Everything is authored in millimetres and scaled on the way into Blender
(100 mm = 1 Blender unit). Panels are built flat, with true thickness and
rounded painted edges, then pushed through a `warp` function to fold, puff or
wrap them. Stitches are individual twisted-thread meshes.
"""
import math
import os
import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
S = 0.01  # mm -> Blender units

# --------------------------------------------------------------------------
# Finishes. Hex values are the leather's base colour under neutral light.
# The edge paint and the thread never change: they are the ZS signature.
# --------------------------------------------------------------------------
FINISH = {
    "cognac": "#7a4218",
    "espresso": "#351b0f",
    "black": "#141211",
    "tan": "#ab7440",
    "oxblood": "#4c1416",
    "forest": "#1a3024",
    "navy": "#1a2233",
    "chestnut": "#58301c",
    "stone": "#9a8870",
}
EDGE_PAINT = "#a8622a"
THREAD = "#d2b285"
BRASS = "#b8955a"


def srgb_to_linear(h):
    h = h.lstrip("#")
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4))


# --------------------------------------------------------------------------
# Node helper
# --------------------------------------------------------------------------
class Nodes:
    def __init__(self, mat):
        self.t = mat.node_tree
        self.t.nodes.clear()

    def add(self, kind, inputs=None, **props):
        n = self.t.nodes.new("ShaderNode" + kind)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in (inputs or {}).items():
            sock = n.inputs[k]
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, sock)
            else:
                sock.default_value = v
        return n

    def math(self, op, a, b=None, c=None, clamp=False):
        n = self.t.nodes.new("ShaderNodeMath")
        n.operation = op
        n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, n.inputs[i])
            else:
                n.inputs[i].default_value = v
        return n.outputs[0]

    def ramp(self, value, lo, hi, a=0.0, b=1.0, smooth=True):
        n = self.t.nodes.new("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP" if smooth else "LINEAR"
        n.clamp = True
        self.t.links.new(value, n.inputs[0])
        for i, v in zip((1, 2, 3, 4), (lo, hi, a, b)):
            n.inputs[i].default_value = v
        return n.outputs[0]

    def mix(self, fac, a, b, blend="MIX"):
        n = self.t.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        n.blend_type = blend
        for idx, v in ((0, fac), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, n.inputs[idx])
            else:
                n.inputs[idx].default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 else v
        return n.outputs[2]

    def out(self, bsdf):
        o = self.add("OutputMaterial")
        self.t.links.new(bsdf.outputs[0], o.inputs[0])


def new_mat(name):
    old = bpy.data.materials.get(name)
    if old:
        if old.users:
            old.name = name + "_kept"                                 # still worn by another piece in the scene
        else:
            bpy.data.materials.remove(old)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m


def _img(n, vec, fname, interp="Cubic", ext="REPEAT"):
    im = bpy.data.images.load(os.path.join(HERE, fname), check_existing=True)
    im.colorspace_settings.name = "Non-Color"
    return n.add("TexImage", {"Vector": vec}, image=im, extension=ext, interpolation=interp)


HIDES = {  # tile in mm, relief in mm, how strongly the valleys hold colour, polish (coat weight, coat roughness)
    "calf": (64.0, .080, .30, .36, .27),
    "pebble": (64.0, .36, .38, .24, .30),
    "croc": (256.0, .95, .80, .60, .16),
    "cross": (64.0, .13, .45, .35, .30),
}


def leather(name, hexcol, grain=1.0, depth=None, rough=0.46, wave=0.30, gloss=0.34, stamp=None, tone=1.0,
            hide="calf", polish=1.0, burnish=0.55):
    """Leather from the pre-computed hide maps.
    hide = calf | pebble | croc | cross; grain = scale of the pattern; depth = relief in mm;
    polish = strength of the waxed top finish; burnish = how far the colour deepens towards an edge."""
    tile, relief, hold, coat, coat_r = HIDES[hide]
    depth = relief if depth is None else depth
    m = new_mat(name)
    n = Nodes(m)
    base = srgb_to_linear(hexcol)
    rest = n.add("Attribute", attribute_name="rest").outputs["Vector"]
    edge = n.add("Attribute", attribute_name="edge_d").outputs["Fac"]
    uv = n.add("VectorMath", {0: rest, "Scale": 1.0 / (tile * grain)}, operation="SCALE").outputs[0]
    h = _img(n, uv, f"hide_{hide}_h.png").outputs[0]
    mask = n.add("SeparateColor", {"Color": _img(n, uv, f"hide_{hide}_m.png", "Linear").outputs[0]})
    valley, patch, sheen = mask.outputs[0], mask.outputs[1], mask.outputs[2]
    slow = n.add("TexNoise", {"Vector": rest, "Scale": 0.045 / max(grain, .8), "Detail": 1.5}).outputs[0]
    b0 = n.add("Bump", {"Height": slow, "Distance": wave * max(grain, .8) * S * 4, "Strength": 0.5})
    b1 = n.add("Bump", {"Height": h, "Distance": depth * grain * S, "Strength": 1.0, "Normal": b0.outputs[0]})
    b2 = n.add("Bump", {"Height": h, "Distance": depth * grain * S * .55, "Strength": 1.0, "Normal": b0.outputs[0]})   # wax fills the grain a little
    press = None
    if stamp:  # (cx, cy, size_mm, rotation_deg): blind-pressed ZS mark, in rest space
        cx, cy, size, rot = stamp
        mp = n.add("Mapping", {"Vector": rest, "Location": (cx, cy, 0), "Rotation": (0, 0, math.radians(rot)),
                               "Scale": (size, size, 1)}, vector_type="TEXTURE")
        off = n.add("VectorMath", {0: mp.outputs[0], 1: (0.5, 0.5, 0)}, operation="ADD")
        press = _img(n, off.outputs[0], "stamp.png", "Cubic", "CLIP").outputs[0]
        b1, b2 = (n.add("Bump", {"Height": press, "Distance": 0.46 * size / 15 * S, "Strength": 1.0,
                                 "Normal": b.outputs[0]}, invert=True) for b in (b1, b2))
    dark = tuple(c * q for c, q in zip(base, (.46, .40, .36)))          # colour gathers warm in the hollows
    light = tuple(min(1, c * (1 + 0.26 * tone) + 0.002) for c in base)
    low = tuple(c * (1 - 0.22 * tone) for c in base)
    col = n.mix(patch, low, light)
    cloud = n.add("TexNoise", {"Vector": rest, "Scale": 0.016 / max(grain, .8), "Detail": 2.0}).outputs[0]
    col = n.mix(n.ramp(cloud, .35, .75, 0.0, .26 * tone), col, tuple(c * .62 for c in base))   # slow, uneven dye
    col = n.mix(n.math("MULTIPLY", valley, hold), col, dark)
    col = n.mix(n.ramp(edge, 0.15, 5.0, burnish, 0.0), col, dark)     # burnished towards the edge
    if press is not None:
        col = n.mix(n.math("MULTIPLY", press, 0.42), col, dark)
    r = n.math("ADD", n.ramp(sheen, 0.2, 0.8, rough - 0.08, rough + 0.10, smooth=False), n.math("MULTIPLY", valley, 0.20))
    cw = n.math("MULTIPLY", n.ramp(valley, .1, .8, 1.0, .25), coat * polish)
    cr = n.ramp(sheen, .2, .8, coat_r - .05, coat_r + .10, smooth=False)
    n.out(n.add("BsdfPrincipled", {"Base Color": col, "Roughness": r, "Specular IOR Level": gloss, "Normal": b1.outputs[0],
                                   "Coat Weight": cw, "Coat Roughness": cr, "Coat Normal": b2.outputs[0]}))
    return m


def edge_paint(name="edge", hexcol=EDGE_PAINT):
    """A hand-finished edge: layers of leather just visible through the colour, polished on top."""
    m = new_mat(name)
    n = Nodes(m)
    rest = n.add("Attribute", attribute_name="rest").outputs["Vector"]
    c = srgb_to_linear(hexcol)
    flat = n.add("Mapping", {"Vector": rest, "Scale": (.22, .22, 5.5)}).outputs[0]
    ply = n.add("TexNoise", {"Vector": flat, "Scale": 1.0, "Detail": 3.0}).outputs[0]
    nz = n.add("TexNoise", {"Vector": rest, "Scale": 0.35, "Detail": 5.0}).outputs[0]
    col = n.mix(n.ramp(nz, 0.3, 0.7), tuple(x * 0.62 for x in c), tuple(min(1, x * 1.10) for x in c))
    col = n.mix(n.ramp(ply, .52, .66, 0.0, .55), col, tuple(x * .42 for x in c))
    b = n.add("Bump", {"Height": ply, "Distance": 0.10 * S, "Strength": 0.7})
    n.out(n.add("BsdfPrincipled", {"Base Color": col, "Roughness": 0.42, "Coat Weight": 0.45,
                                   "Coat Roughness": 0.20, "Normal": b.outputs[0]}))
    return m


def thread(name="thread", hexcol=THREAD):
    m = new_mat(name)
    n = Nodes(m)
    rest = n.add("Attribute", attribute_name="rest").outputs["Vector"]
    c = srgb_to_linear(hexcol)
    nz = n.add("TexNoise", {"Vector": rest, "Scale": 9.0, "Detail": 3.0}).outputs[0]
    col = n.mix(n.ramp(nz, 0.3, 0.7), tuple(x * 0.70 for x in c), c)
    b = n.add("Bump", {"Height": nz, "Distance": 0.035 * S, "Strength": 0.7})
    n.out(n.add("BsdfPrincipled", {"Base Color": col, "Roughness": 0.62, "Sheen Weight": 0.25,
                                   "Specular IOR Level": 0.35, "Normal": b.outputs[0]}))
    return m


def brass(name="brass", hexcol=BRASS, rough=0.20):
    m = new_mat(name)
    n = Nodes(m)
    geo = n.add("TexCoord").outputs["Object"]
    nz = n.add("TexNoise", {"Vector": geo, "Scale": 60.0, "Detail": 3.0}).outputs[0]
    r = n.ramp(nz, 0.3, 0.7, rough - 0.05, rough + 0.08)
    lay = n.add("Mapping", {"Vector": geo, "Scale": (6, 60, 60)}).outputs[0]                 # the faintest brushing
    hair = n.add("TexNoise", {"Vector": lay, "Scale": 9.0, "Detail": 3.0}).outputs[0]
    b = n.add("Bump", {"Height": hair, "Distance": 0.010 * S, "Strength": 0.5})
    c = srgb_to_linear(hexcol)
    n.out(n.add("BsdfPrincipled", {"Base Color": (*c, 1), "Metallic": 1.0, "Roughness": r, "Normal": b.outputs[0],
                                   "Specular Tint": (1, .93, .80, 1)}))
    return m


def plain(name, hexcol, rough=0.5, spec=0.5, coat=0.0, metallic=0.0, weave=0.0):
    m = new_mat(name)
    n = Nodes(m)
    args = {"Base Color": (*srgb_to_linear(hexcol), 1), "Roughness": rough,
            "Specular IOR Level": spec, "Coat Weight": coat, "Metallic": metallic}
    if weave:
        rest = n.add("Attribute", attribute_name="rest").outputs["Vector"]
        w1 = n.add("TexWave", {"Vector": rest, "Scale": 1.0 / weave}, bands_direction="X").outputs[1]
        w2 = n.add("TexWave", {"Vector": rest, "Scale": 1.0 / weave}, bands_direction="Y").outputs[1]
        b = n.add("Bump", {"Height": n.math("MAXIMUM", w1, w2), "Distance": 0.08 * S, "Strength": 0.7})
        args["Normal"] = b.outputs[0]
    n.out(n.add("BsdfPrincipled", args))
    return m


# --------------------------------------------------------------------------
# Mesh helpers
# --------------------------------------------------------------------------
def make_mesh(name, verts_mm, faces, mats, mat_idx=None, rest=None, edge_d=None, smooth=True, coll=None):
    v = np.asarray(verts_mm, dtype=np.float64) * S
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(x) for x in v], [], [tuple(int(i) for i in f) for f in faces])
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(m)
    if mat_idx is not None:
        me.polygons.foreach_set("material_index", np.asarray(mat_idx, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), smooth))
    r = np.asarray(verts_mm if rest is None else rest, dtype=np.float32)
    a = me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", r.reshape(-1))
    e = np.full(len(v), 99.0, dtype=np.float32) if edge_d is None else np.asarray(edge_d, dtype=np.float32)
    a = me.attributes.new("edge_d", "FLOAT", "POINT")
    a.data.foreach_set("value", e)
    me.update()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


class Outline:
    """Closed CCW polygon with filleted corners. ring(d) is the exact inset at
    distance d with matching sample counts, so rings can be bridged safely."""

    def __init__(self, points, radii, step=0.5):
        self.P = np.array(points, float)
        k = len(self.P)
        self.R = np.array([radii] * k if np.isscalar(radii) else radii, float)
        self.step = step
        e = np.roll(self.P, -1, 0) - self.P
        self.len = np.linalg.norm(e, axis=1)
        self.dir = e / self.len[:, None]
        self.nrm = np.c_[-self.dir[:, 1], self.dir[:, 0]]
        turn = [math.acos(np.clip(self.dir[i - 1] @ self.dir[i], -1, 1)) for i in range(k)]
        self.turn = np.array(turn)
        self.nc = [max(5, int(t * r / (step * 0.45)) + 1) if r > 0 else 3 for t, r in zip(turn, self.R)]
        cut = self.R * np.tan(self.turn / 2)
        self.ne = [max(2, int((self.len[i] - cut[i] - cut[(i + 1) % k]) / step)) for i in range(k)]
        self.pts = self.ring(0.0)

    def __len__(self):
        return len(self.pts)

    def ring(self, d):
        k = len(self.P)
        V = []
        for i in range(k):  # vertex = intersection of the two inset edges
            n0, n1 = self.nrm[i - 1], self.nrm[i]
            V.append(self.P[i] + (n0 + n1) / (1 + n0 @ n1) * d)
        arcs = []
        for i in range(k):
            r = max(self.R[i] - d, 0.04)
            cut = r * math.tan(self.turn[i] / 2)
            p0 = V[i] - self.dir[i - 1] * cut
            c = p0 + self.nrm[i - 1] * r
            a0 = math.atan2(*(-self.nrm[i - 1])[::-1])
            a = a0 + self.turn[i] * np.linspace(0, 1, self.nc[i])
            arcs.append(np.c_[c[0] + r * np.cos(a), c[1] + r * np.sin(a)])
        out = []
        for i in range(k):
            out.append(arcs[i])
            a, b = arcs[i][-1], arcs[(i + 1) % k][0]
            u = np.linspace(0, 1, self.ne[i] + 1)[1:-1, None]
            out.append(a + (b - a) * u)
        return np.vstack(out)


def outline(points, radii, step=0.5):
    return Outline(points, radii, step)


class Freeform:
    """Any smooth closed CCW curve; inset by normals (keep insets below its radius)."""

    def __init__(self, pts, step=0.5):
        self.pts = resample(np.asarray(pts, float), step, closed=True)
        self.n = inward_normals(self.pts)

    def __len__(self):
        return len(self.pts)

    def ring(self, d):
        return self.pts + self.n * d


def resample(p, step, closed=False):
    q = np.vstack([p, p[:1]]) if closed else p
    seg = np.linalg.norm(np.diff(q, axis=0), axis=1)
    keep = np.r_[True, seg > 1e-9]
    q = q[keep]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    n = max(3, int(round(L[-1] / step)))
    s = np.linspace(0, L[-1], n + 1)
    if closed:
        s = s[:-1]
    return np.stack([np.interp(s, L, q[:, j]) for j in range(q.shape[1])], 1)


def inward_normals(p):
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
    n = np.stack([-t[:, 1], t[:, 0]], 1)
    for _ in range(3):
        n = (np.roll(n, 1, 0) + 2 * n + np.roll(n, -1, 0)) / 4
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def inset(p, d):
    return p + inward_normals(p) * d


def inside(poly, q):
    x, y = q[:, 0], q[:, 1]
    r = np.zeros(len(q), bool)
    a, b = poly, np.roll(poly, -1, 0)
    for (x0, y0), (x1, y1) in zip(a, b):
        c = ((y0 > y) != (y1 > y))
        with np.errstate(divide="ignore", invalid="ignore"):
            r ^= c & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return r


def panel(name, out, t, mats, z0=0.0, warp=None, stitch_d=None, holes=None, grid=3.0,
          re=None, seed=0, groove=0.22, pucker=0.30, edge_mat=True, wide=None, coll=None):
    """A leather panel: closed outline `out` (CCW, mm), thickness t.

    mats = [leather, edge]; front faces +z. `holes` are awl holes (mm) which
    dimple the surface; `stitch_d` is the inset of the stitch line, pressed
    slightly into the leather. `warp(xyz)->xyz` bends the finished panel.
    """
    re = min(t * 0.5, 0.55) if re is None else re
    D = [0.0, 0.04, 0.12, 0.24, 0.40, 0.60, 0.85, 1.15, 1.5]
    if stitch_d:
        D = [d for d in D if d < stitch_d - 1.3]
        D += [stitch_d + o for o in (-1.3, -1.0, -0.75, -0.5, -0.3, -0.1, 0.1, 0.3, 0.5, 0.75, 1.0, 1.4, 2.0)]
    if wide:
        D += [d for d in wide if d > D[-1] + 0.3]
    D = np.array(D)
    M, N = len(D), len(out)

    def top(d):
        dd = np.minimum(d, re)
        return t - re + np.sqrt(np.maximum(re ** 2 - (re - dd) ** 2, 0))

    ringsF = np.stack([np.c_[out.ring(d), np.full(N, top(d))] for d in D])  # M,N,3
    ringsB = ringsF.copy()
    ringsB[..., 2] = t - ringsF[..., 2]
    last = ringsF[-1][:, :2]
    lo, hi = last.min(0), last.max(0)
    gx, gy = np.meshgrid(np.arange(lo[0] + grid / 2, hi[0], grid), np.arange(lo[1] + grid / 2, hi[1], grid))
    g = np.c_[gx.ravel(), gy.ravel()]
    g = g[inside(last, g)]
    if len(g):
        g = g[cKDTree(last).query(g)[0] > grid * 0.45]
    cv = [Vector(p) for p in np.vstack([last, g])] if len(g) else [Vector(p) for p in last]
    res = delaunay_2d_cdt(cv, [(i, (i + 1) % N) for i in range(N)], [], 1, 1e-7)
    iv = np.array([tuple(v) for v in res[0]])
    tri = [f for f in res[2]]
    # orient CCW
    fixed = []
    for f in tri:
        a, b, c = iv[f[0]], iv[f[1]], iv[f[2]]
        fixed.append(tuple(f) if (b - a)[0] * (c - a)[1] - (b - a)[1] * (c - a)[0] > 0 else tuple(f[::-1]))
    tri = fixed
    orig = [o[0] if len(o) else -1 for o in res[3]]

    V = [ringsF.reshape(-1, 3), ringsB.reshape(-1, 3)]
    offB = M * N
    base = 2 * M * N
    mapF, mapB = {}, {}
    extra, k = [], 0
    for i, (p, o) in enumerate(zip(iv, orig)):
        if 0 <= o < N:
            mapF[i], mapB[i] = (M - 1) * N + o, offB + (M - 1) * N + o
        else:
            mapF[i], mapB[i] = base + 2 * k, base + 2 * k + 1
            extra += [(p[0], p[1], t), (p[0], p[1], 0.0)]
            k += 1
    if extra:
        V.append(np.array(extra))
    V = np.vstack(V)
    F, MI = [], []
    idx = np.arange(N)
    nx = np.roll(idx, -1)
    for r in range(M - 1):
        em = 1 if (edge_mat and D[r + 1] <= min(0.26, max(0.13, re * 0.30))) else 0
        a, b = r * N + idx, r * N + nx
        c, d = (r + 1) * N + nx, (r + 1) * N + idx
        F += list(zip(a, b, c, d))
        F += list(zip(offB + d, offB + c, offB + b, offB + a))
        MI += [em] * (2 * N)
    F += list(zip(offB + idx, offB + nx, nx, idx))
    MI += [1 if edge_mat else 0] * N
    F += [tuple(mapF[i] for i in f) for f in tri]
    F += [tuple(mapB[i] for i in reversed(f)) for f in tri]
    MI += [0] * (2 * len(tri))

    # surface work: stitch groove and awl-hole puckers (front and back)
    ed = cKDTree(out.pts).query(V[:, :2])[0]
    sgn = np.where(V[:, 2] > t / 2, 1.0, -1.0)
    if stitch_d and holes is not None and len(holes):
        tr = cKDTree(holes)
        dist = tr.query(V[:, :2])[0]
        near = np.exp(-(dist / 4.5) ** 4)  # groove only where there is stitching
        V[:, 2] -= sgn * groove * np.exp(-((ed - stitch_d) / 0.75) ** 2) * near
        V[:, 2] -= sgn * pucker * np.exp(-(dist / 0.42) ** 2)
    rest = V.copy()
    rest += np.array([seed * 137.0, seed * 71.0, 0.0])
    V[:, 2] += z0
    if warp:
        V = warp(V)
    return make_mesh(name, V, F, mats, MI, rest, ed, coll=coll)


def stitch_line(path, pitch, start=None, end=None):
    """Hole positions along an open polyline: returns (holes, segments)."""
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    a = 0 if start is None else start
    b = L[-1] if end is None else L[-1] - end
    n = max(1, int(round((b - a) / pitch)))
    s = np.linspace(a, b, n + 1)
    return np.stack([np.interp(s, L, path[:, j]) for j in range(path.shape[1])], 1)


def stitches(name, hole_runs, zfun, mat, warp=None, dia=0.62, slant=9.0, gap=0.42, lift=0.10,
             nu=19, nt=15, side=1, coll=None):
    """Saddle stitches between consecutive holes; zfun(x,y)->surface height."""
    dia *= .90
    VV, FF, RR, off = [], [], [], 0
    u = np.linspace(-1, 1, nu)
    th = np.linspace(0, 2 * math.pi, nt, endpoint=False)
    rng = np.random.default_rng(4)
    for H in hole_runs:
        for a, b in zip(H[:-1], H[1:]):
            d = b - a
            L = np.linalg.norm(d)
            T = d / L
            ang = math.radians(slant + rng.normal(0, 1.2)) * side
            T = np.array([T[0] * math.cos(ang) - T[1] * math.sin(ang), T[0] * math.sin(ang) + T[1] * math.cos(ang)])
            B = np.array([-T[1], T[0]])
            c = (a + b) / 2
            half = (L - gap) / 2
            cx = c + np.outer(u * half, T)
            z = zfun(cx)
            if z.std() > 0.02:  # bridge a step between two layers smoothly
                z = np.interp(u, [-1, 0, 1], [z[0], max(z[0], z[-1]) if abs(z[0] - z[-1]) < .3 else (z[0] + z[-1]) / 2 + .2, z[-1]])
            R = dia / 2 * (1 - 0.42 * np.abs(u) ** 5)
            zc = z + side * (lift + dia * 0.24 * (1 - np.abs(u) ** 3) - 0.42 * np.abs(u) ** 6)
            for i in range(nu):
                lobe = 1 + 0.12 * np.cos(3 * th + u[i] * half * 2.3 / dia)
                o = R[i] * lobe * np.cos(th)
                w = R[i] * lobe * np.sin(th) * 0.86
                P = np.c_[cx[i][0] + B[0] * o, cx[i][1] + B[1] * o, zc[i] + w]
                VV.append(P)
            for i in range(nu - 1):
                for j in range(nt):
                    k = (j + 1) % nt
                    FF.append((off + i * nt + j, off + i * nt + k, off + (i + 1) * nt + k, off + (i + 1) * nt + j))
            FF.append(tuple(off + j for j in range(nt))[::-1])
            FF.append(tuple(off + (nu - 1) * nt + j for j in range(nt)))
            off += nu * nt
    V = np.vstack(VV)
    rest = V.copy()
    if warp:
        V = warp(V)
    return make_mesh(name, V, FF, mat, rest=rest, coll=coll)


def tube(name, path, radius, mat, closed=False, nt=20, squash=None, coll=None, caps=True):
    """Sweep a circle (or a flat strap with squash=(w,t)) along a 3-D path in mm."""
    P = np.asarray(path, float)
    n = len(P)
    if closed:
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    else:
        T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    up = np.array([0, 0, 1.0]) if abs(T[0][2]) < 0.9 else np.array([1.0, 0, 0])
    A = np.cross(T[0], up); A /= np.linalg.norm(A)
    frames = []
    for i in range(n):
        A = A - T[i] * (A @ T[i]); A /= np.linalg.norm(A)
        frames.append((A.copy(), np.cross(T[i], A)))
    th = np.linspace(0, 2 * math.pi, nt, endpoint=False)
    V = []
    for i in range(n):
        a, b = frames[i]
        V.append(P[i] + np.outer(np.cos(th) * radius, a) + np.outer(np.sin(th) * radius, b))
    V = np.vstack(V)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    fold = np.abs(((th / (2 * math.pi) + .25) % 1) - .5) * 2 * math.pi * radius           # mirrored, so there is no seam
    rest = np.c_[np.repeat(s, nt), np.tile(fold, n), np.zeros(n * nt)]
    F = []
    for i in range(n if closed else n - 1):
        k = (i + 1) % n
        for j in range(nt):
            l = (j + 1) % nt
            F.append((i * nt + j, i * nt + l, k * nt + l, k * nt + j))
    if caps and not closed:
        F.append(tuple(range(nt))[::-1])
        F.append(tuple((n - 1) * nt + j for j in range(nt)))
    return make_mesh(name, V, F, mat, rest=rest, coll=coll)


def fillet_open(points, radii, step=1.0):
    """Open polyline with filleted interior corners."""
    pts = [np.array(p, float) for p in points]
    out = [pts[0][None]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        u, w = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        ang = math.acos(np.clip(u @ w, -1, 1))
        r = radii[i - 1]
        cut = r / math.tan(ang / 2)
        cen = b + (u + w) / np.linalg.norm(u + w) * (r / math.sin(ang / 2))
        p0, p1 = b + u * cut, b + w * cut
        a0, a1 = math.atan2(*(p0 - cen)[::-1]), math.atan2(*(p1 - cen)[::-1])
        d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        th = a0 + d * np.linspace(0, 1, 24)
        out.append(np.c_[cen[0] + r * np.cos(th), cen[1] + r * np.sin(th)])
    out.append(pts[-1][None])
    return resample(np.vstack(out), step)


class Path:
    """Arc-length parametrised planar curve with right-hand (outward) normals."""

    def __init__(self, pts, blur=3):
        self.p = np.asarray(pts, float)
        self.L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))]
        t = np.gradient(self.p, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        n = np.c_[t[:, 1], -t[:, 0]]
        for _ in range(blur):
            n[1:-1] = (n[:-2] + 2 * n[1:-1] + n[2:]) / 4
        self.n = n / np.linalg.norm(n, axis=1, keepdims=True)
        self.length = self.L[-1]

    def at(self, s, off=0.0):
        s = np.asarray(s, float)
        o = np.asarray(off, float)
        p = np.stack([np.interp(s, self.L, self.p[:, j]) for j in (0, 1)], -1)
        n = np.stack([np.interp(s, self.L, self.n[:, j]) for j in (0, 1)], -1)
        lo, hi = np.minimum(s, 0), np.maximum(s - self.length, 0)  # extend straight past the ends
        t0 = np.array([-self.n[0][1], self.n[0][0]]); t1 = np.array([-self.n[-1][1], self.n[-1][0]])
        return p + n * o[..., None] + lo[..., None] * t0 + hi[..., None] * t1

    def s_at_y(self, y, last=True):
        i = np.where(np.diff(np.sign(self.p[:, 1] - y)))[0]
        i = i[-1] if last else i[0]
        f = (y - self.p[i, 1]) / (self.p[i + 1, 1] - self.p[i, 1])
        return self.L[i] + f * (self.L[i + 1] - self.L[i])


def sweep(name, P, A, B, sec, mat, closed=False, coll=None):
    """Sweep a section polygon (K,2) along P with explicit frame vectors A, B."""
    P, A, B = (np.asarray(v, float) for v in (P, A, B))
    n, k = len(P), len(sec)
    V = np.vstack([P[i] + np.outer(sec[:, 0], A[i]) + np.outer(sec[:, 1], B[i]) for i in range(n)])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    rest = np.c_[np.repeat(s, k), np.tile(sec[:, 1], n), np.tile(sec[:, 0], n)]
    F = []
    for i in range(n if closed else n - 1):
        q = (i + 1) % n
        for j in range(k):
            l = (j + 1) % k
            F.append((i * k + j, i * k + l, q * k + l, q * k + j))
    if not closed:
        F.append(tuple(range(k))[::-1])
        F.append(tuple((n - 1) * k + j for j in range(k)))
    return make_mesh(name, V, F, mat, rest=rest, coll=coll)


def section(w, h, r, step=0.4):
    return Outline([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r, step).pts


def box(name, w, h, d, r, mat, coll=None):
    """Softly rounded block centred on the origin (x=w, y=h, z=d)."""
    o = outline([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r, 0.4)
    return panel(name, o, d, [mat, mat], z0=-d / 2, edge_mat=False, re=min(d * .45, r), grid=2, coll=coll)


def merge(name, parts, mat, coll=None):
    """Many small numpy parts [(verts, faces)] as one mesh."""
    V, F, o = [], [], 0
    for v, f in parts:
        V.append(v); F += [tuple(i + o for i in q) for q in f]; o += len(v)
    return make_mesh(name, np.vstack(V), F, mat, smooth=False, coll=coll)


# --------------------------------------------------------------------------
# Studio
# --------------------------------------------------------------------------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    sc.cycles.denoising_prefilter = "ACCURATE"
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 0
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 4.0
    sc.render.film_transparent = True
    sc.render.use_persistent_data = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    sc.world = w
    return sc


def world(color=(0, 0, 0), strength=0.0, mirror=None):
    """Even fill light, plus what shiny surfaces see: `mirror` scales a set of soft panels against dark flags."""
    w = bpy.context.scene.world
    t = w.node_tree
    bg = next(n for n in t.nodes if n.type == "BACKGROUND")
    if mirror is None:
        bg.inputs[0].default_value = (*color, 1)
        bg.inputs[1].default_value = strength
        return
    if "mirror" not in t.nodes:
        w.cycles.sampling_method = "NONE"                              # the two looks differ by ray, so no light sampling here
        n = Nodes(type("T", (), {"node_tree": t}))
        d = n.add("TexCoord").outputs["Generated"]
        sp = n.add("SeparateXYZ", {0: d})
        x, y, z = sp.outputs[0], sp.outputs[1], sp.outputs[2]

        def panel_light(ax, w0, w1, bx, h0, h1, gate, power):
            a_ = n.math("MULTIPLY", n.ramp(ax, w0 - .10, w0), n.ramp(ax, w1, w1 + .10, 1.0, 0.0))
            b_ = n.math("MULTIPLY", n.ramp(bx, h0 - .10, h0), n.ramp(bx, h1, h1 + .10, 1.0, 0.0))
            return n.math("MULTIPLY", n.math("MULTIPLY", a_, b_), n.math("MULTIPLY", gate, power))
        up = n.ramp(z, .02, .10)
        front = n.ramp(y, .10, .0)
        back = n.ramp(y, 0.0, .10)
        g = n.ramp(z, -.05, .9, .10, .34)                               # dim room, lighter overhead
        for L in (panel_light(x, -.62, .10, z, .62, .95, up, 1.5),       # overhead window
                  panel_light(x, -.95, -.55, z, .10, .60, front, 1.15),  # tall panel to the left
                  panel_light(x, .62, .80, z, .05, .75, front, .75),     # narrow strip to the right
                  panel_light(x, -.35, .45, z, .16, .42, back, .55)):    # low glow behind
            g = n.math("ADD", g, L)
        floor = n.ramp(z, .0, -.06, 0.0, .42)
        g = n.math("ADD", g, floor)
        tint = n.mix(n.ramp(x, -.6, .7), (1, .95, .86), (.93, .96, 1))
        col = n.add("VectorMath", {0: tint, "Scale": g}, operation="SCALE")
        m1 = n.add("Background", {"Color": col.outputs[0], "Strength": 1.0}); m1.name = "mirror"
        flat = n.add("Background", {"Color": (*color, 1), "Strength": strength}); flat.name = "flat"
        lp = n.add("LightPath")
        mx = n.add("MixShader", {0: lp.outputs["Is Glossy Ray"]})
        t.links.new(flat.outputs[0], mx.inputs[1]); t.links.new(m1.outputs[0], mx.inputs[2])
        o = n.add("OutputWorld"); t.links.new(mx.outputs[0], o.inputs[0])
    t.nodes["flat"].inputs[0].default_value = (*color, 1)
    t.nodes["flat"].inputs[1].default_value = strength
    t.nodes["mirror"].inputs[1].default_value = mirror


def aim(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("-Z", "Y")


def area(name, loc_mm, target_mm, size_mm, power, color=(1, 1, 1), spread=180):
    l = bpy.data.lights.new(name, "AREA")
    l.shape = "RECTANGLE"
    l.size, l.size_y = size_mm[0] * S, size_mm[1] * S
    l.energy = power
    l.color = color
    l.spread = math.radians(spread)
    ob = bpy.data.objects.new(name, l)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = Vector(loc_mm) * S
    aim(ob, Vector(target_mm) * S)
    ob.visible_camera = False
    return ob


def camera(loc_mm, target_mm, lens=85, fstop=None, focus_mm=None, roll=0):
    sc = bpy.context.scene
    cam = sc.camera
    if cam is None:
        c = bpy.data.cameras.new("cam")
        cam = bpy.data.objects.new("cam", c)
        sc.collection.objects.link(cam)
        sc.camera = cam
    cam.location = Vector(loc_mm) * S
    aim(cam, Vector(target_mm) * S)
    if roll:
        from mathutils import Quaternion
        cam.rotation_quaternion = cam.rotation_quaternion @ Quaternion((0, 0, 1), math.radians(roll))
    cam.data.lens = lens
    cam.data.clip_start = 0.01
    cam.data.dof.use_dof = fstop is not None
    if fstop:
        f = Vector(focus_mm if focus_mm is not None else target_mm) * S
        cam.data.dof.focus_distance = (f - cam.location).length
        cam.data.dof.aperture_fstop = fstop
    return cam


def catcher(size_mm=4000, z=0.0):
    s = size_mm / 2 * S
    me = bpy.data.meshes.new("floor")
    me.from_pydata([(-s, -s, z * S), (s, -s, z * S), (s, s, z * S), (-s, s, z * S)], [], [(0, 1, 2, 3)])
    m = plain("floor", "#ece6dc", rough=0.9, spec=0.1)
    me.materials.append(m)
    ob = bpy.data.objects.new("floor", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.is_shadow_catcher = True
    return ob


def render(path, w, h, samples=48):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.cycles.samples = samples
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
