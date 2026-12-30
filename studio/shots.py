"""Shot list for the collection. Usage: python shots.py OUT SCALE SPP [id[:finish[:shot]] ...]"""
import os, sys, time

from products import *
from mathutils import Matrix

FINISHES = {
    "fold-cardholder": ["cognac", "espresso", "black"], "classic-bifold": ["espresso", "black", "tan"],
    "zip-pouch": ["oxblood", "cognac", "black"], "loop-keyring": ["tan", "espresso", "black"],
    "reversible-belt": ["cognac", "espresso"], "passport-cover": ["forest", "cognac", "black"],
    "travel-wash-bag": ["espresso", "tan", "black"], "weekender": ["cognac", "espresso", "black"],
}
# view: azimuth (0 = straight on, + = from the right), elevation; fill = share of the frame
SHOTS = {
    "fold-cardholder": dict(size=105, main=dict(turn=16, az=-4, el=15, fill=.72), alt=dict(turn=-34, az=0, el=38, fill=.74, kw=dict(card=7)),
                            detail=dict(turn=16, at=(-44, -4, 44), off=(-46, -118, 44), lens=100, f=.55)),
    "classic-bifold": dict(size=120, main=dict(turn=-40, az=-3, el=17, fill=.72), alt=dict(turn=-160, az=0, el=33, fill=.80, kw=dict(alpha=140)),
                           detail=dict(turn=-40, at=(88, 0, 80), off=(30, -150, 96), lens=100, f=.5)),
    "zip-pouch": dict(size=190, main=dict(turn=-15, az=-3, el=15, fill=.76), alt=dict(turn=0, flat=True, roll=-24, az=0, el=52, fill=.80),
                      detail=dict(turn=-15, at=(-52, -5, 92), off=(-40, -190, 70), lens=100, f=.6)),
    "loop-keyring": dict(size=100, main=dict(turn=26, az=0, el=40, fill=.74), alt=dict(turn=-28, az=0, el=52, fill=.78, kw=dict(keys=True)),
                         detail=dict(turn=26, at=(4, -3, 9), off=(-24, -96, 74), lens=100, f=.55)),
    "reversible-belt": dict(size=150, main=dict(turn=-6, az=-4, el=27, fill=.78), alt=dict(turn=14, az=0, el=40, fill=1.16, cx=.24, kw=dict(pose="turn")),
                            detail=dict(turn=-6, at=(34, -56, 24), off=(26, -170, 74), lens=100, f=.65)),
    "passport-cover": dict(size=150, main=dict(turn=-32, az=-3, el=15, fill=.72), alt=dict(turn=-158, az=0, el=28, fill=.80, kw=dict(alpha=136)),
                           detail=dict(turn=-32, at=(40, -1, 82), off=(-50, -190, 60), lens=100, f=.6)),
    "travel-wash-bag": dict(size=250, main=dict(turn=-30, az=-2, el=19, fill=.74), alt=dict(turn=-62, az=0, el=26, fill=.70),
                            detail=dict(turn=-30, at=(-88, -8, 140), off=(-70, -250, 150), lens=100, f=.9)),
    "weekender": dict(size=520, main=dict(turn=-30, az=-2, el=14, fill=.80), alt=dict(turn=36, az=0, el=22, fill=.80),
                      detail=dict(turn=-30, at=(-104, -112, 176), off=(-90, -520, 170), lens=100, f=1.4)),
}


def meshes():
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name != "floor"]


def pivot(turn=0, flat=False, roll=0):
    e = bpy.data.objects.new("pivot", None)
    bpy.context.scene.collection.objects.link(e)
    for o in meshes():
        if o.parent is None:
            o.parent = e
    e.rotation_euler = (math.radians(-90) if flat else 0, 0, 0)
    if flat:                                                       # lay the piece on its back
        e.rotation_mode = "QUATERNION"
        e.rotation_quaternion = (Matrix.Rotation(math.radians(roll), 4, "Z") @ Matrix.Rotation(math.radians(-90), 4, "X")).to_quaternion()
    else:
        e.rotation_euler[2] = math.radians(turn)
    bpy.context.view_layer.update()
    if flat:
        z = cloud()[:, 2].min()
        e.location.z -= z * S
        bpy.context.view_layer.update()
    return e


def cloud():
    P = []
    for o in meshes():
        n = len(o.data.vertices)
        v = np.empty(n * 3); o.data.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)[:: max(1, n // 4000)]
        m = np.array(o.matrix_world)
        P.append(v @ m[:3, :3].T + m[:3, 3])
    return np.vstack(P) / S


def frame(az, el, lens, fill, aspect=1.0, cx=0.0, cy=0.0):
    """Place the camera so the piece fills `fill` of the frame, centred at (cx, cy)."""
    P = cloud()
    a, e = math.radians(az), math.radians(el)
    d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    fw, rt = -d, np.array([math.cos(a), math.sin(a), 0.0])
    up = np.cross(rt, fw)
    k = 36.0 / lens / 2                                            # tan(half fov) on the long side
    kx, ky = (k, k / aspect) if aspect >= 1 else (k * aspect, k)
    T, dist = (P.min(0) + P.max(0)) / 2, np.ptp(P, axis=0).max() * 4
    for _ in range(30):
        q = P - (T + d * dist)
        z = q @ fw
        x, y = q @ rt / z / kx, q @ up / z / ky
        w = max(np.ptp(x), np.ptp(y)) / 2
        T = T + rt * ((x.min() + x.max()) / 2 - cx) * kx * dist + up * ((y.min() + y.max()) / 2 - cy) * ky * dist
        dist *= w / fill
    camera(tuple(T + d * dist), tuple(T), lens=lens)
    return T, dist


def daylight(size, warm=1.0):
    k = size / 100.0
    p = k * k
    area("window", (-300 * k, -230 * k, 430 * k), (0, 0, 25 * k), (240 * k, 280 * k), 360 * p, (1, .965, .91))
    area("edge", (230 * k, 330 * k, 380 * k), (0, 0, 40 * k), (90 * k, 300 * k), 26 * p, (1, .95, .88))
    area("front", (240 * k, -560 * k, 170 * k), (0, 0, 30 * k), (420 * k, 420 * k), 22 * p, (.96, .975, 1))
    world((1, .985, .96), .42)
    return catcher(20000 if size > 300 else 9000)


def build(pid, finish, kw):
    kw = dict(kw)
    up = kw.pop("card", None)
    h = BUILD[pid](finish, **kw)
    if pid == "fold-cardholder":
        h["slot_card"].location.z = (h["slot_y"] + 27 + (up if up is not None else 3.0)) * S
    return h


def shoot(pid, finish, shot, path, px, spp):
    cfg = SHOTS[pid]; s = cfg[shot]
    reset()
    build(pid, finish, s.get("kw", {}))
    pivot(s["turn"], s.get("flat", False), s.get("roll", 0))
    daylight(cfg["size"])
    if shot == "detail":
        r = math.radians(s["turn"]); c, n = math.cos(r), math.sin(r)
        x, y, z = s["at"]
        at = (x * c - y * n, x * n + y * c, z)
        off = s["off"]
        camera((at[0] + off[0], at[1] + off[1], at[2] + off[2]), at, lens=s["lens"], fstop=s["f"], focus_mm=at)
    else:
        frame(s["az"], s["el"], 90, s["fill"], cx=s.get("cx", 0.0))
    render(path, px, px, spp)


if __name__ == "__main__":
    out, px, spp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    os.makedirs(out, exist_ok=True)
    want = [a for a in sys.argv[4:] if a != "--force"] or list(SHOTS)
    for w in want:
        pid, fin, sh = (w.split(":") + ["", ""])[:3]
        for f in ([fin] if fin else FINISHES[pid]):
            for k in ([sh] if sh else ["main", "detail", "alt"]):
                p = f"{out}/{pid}_{f}_{k}.png"
                if os.path.exists(p) and "--force" not in sys.argv:
                    continue
                t = time.time(); shoot(pid, f, k, p, px, spp); print("RENDER", pid, f, k, round(time.time() - t, 1), flush=True)
