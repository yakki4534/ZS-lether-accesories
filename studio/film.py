"""Follow the Edge: the scroll film. One continuous camera move, two cuts.
python film.py CUT FINISH OUT W H SPP [all | half | frame list]
A frame written p0.51234 is taken at that film position, for reel.py."""
import os, sys, time, json
from scipy.interpolate import PchipInterpolator
from shots import *
from timing import END, FRAMES, positions

#        p     az   el    D    tx    ty   tz   roll  shx   shy  f     tilt  lift
WIDE = [(0.00, -17, 10,  600,   0,   0,  38,   0, -.170,  .000, 1.6,  -7,  30),
        (0.05, -17, 10,  590,   0,   0,  38,   0, -.170,  .000, 1.6,  -7,  30),
        (0.20, -44, 26,  215, -47,  -3,  62,   0, -.040,  .000, 1.05, -5,  30),
        (0.29, -40, 15,  124, -45,  -4,  52,   0, -.080,  .000, 0.90, -4,  30),
        (0.41, -37, 13,  124, -45,  -4,  32,   0, -.080,  .000, 0.90, -3,  30),
        (0.56,  24, 36,  430,   2,   0,  44,   0, -.120,  .000, 1.30,  4,  27),
        (0.67,  26, 31,  500,   0,   0,  44,   0, -.120,  .000, 1.60,  3,  18),
        (0.81,  -8, 15,  600,   0,   0,  40,   0,  .150, -.010, 2.40,  0,   0),
        (0.90, -13, 14,  600,   0,   0,  40,   0,  .150, -.010, 2.40,  0,   0)]
TALL = [(0.00, -17, 12,  610,   0,   0,  38,   0,  .000, -.150, 1.6,  -7,  30),
        (0.05, -17, 12,  600,   0,   0,  38,   0,  .000, -.150, 1.6,  -7,  30),
        (0.20, -40, 26,  230, -46,  -3,  60, -40,  .000, -.120, 1.05, -5,  30),
        (0.29, -36, 14,  142, -41,  -4,  50, -84,  .000, -.060, 0.90, -4,  30),
        (0.41, -33, 12,  142, -41,  -4,  33, -84,  .000, -.060, 0.90, -3,  30),
        (0.56,  22, 38,  600,   2,   0,  46,   0,  .000, -.130, 1.60,  4,  27),
        (0.67,  24, 33,  640,   0,   0,  46,   0,  .000, -.130, 1.80,  3,  18),
        (0.81,  -8, 17,  640,   0,   0,  42,   0,  .000, -.180, 2.40,  0,   0),
        (0.90, -13, 16,  640,   0,   0,  42,   0,  .000, -.180, 2.40,  0,   0)]


class Film:
    def __init__(self, cut, finish):
        self.K = np.array(WIDE if cut == "wide" else TALL, float)
        self.f = PchipInterpolator(self.K[:, 0], self.K[:, 1:])
        reset()
        self.h = build("fold-cardholder", finish, {})
        self.e = pivot(0)
        k = {"cognac": 1.0, "espresso": 1.5, "black": 1.7}[finish]
        self.studio = [                                            # one low window, one hairline from behind
            area("key", (-190, 40, 205), (-34, 0, 74), (34, 210), 40 * k, (1, .84, .62), 62),
            area("rake", (-170, -70, 120), (-30, 0, 62), (26, 130), 19 * k, (1, .86, .66), 80),
            area("rim", (225, 110, 140), (34, 0, 62), (18, 300), 26 * k, (1, .88, .70), 80),
            area("fill", (120, -560, 260), (0, 0, 50), (420, 420), 1.1 * k, (1, .93, .86))]
        self.glint = area("glint", (0, 60, 200), (0, 0, 70), (26, 26), 0, (1, .86, .66), 80)
        n0 = len(bpy.data.lights)
        before = set(bpy.data.objects)
        daylight(105)
        self.day = [o for o in bpy.data.objects if o not in before and o.type == "LIGHT"]
        for o in self.studio + self.day:
            o["p"] = o.data.energy

    def set(self, p):
        az, el, D, tx, ty, tz, roll, shx, shy, fs, tilt, lift = self.f(min(p, END))
        d = float(smooth(.58, .76, p))
        a, e = math.radians(az), math.radians(el)
        T = np.array([tx, ty, tz + lift])
        v = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
        cam = camera(tuple(T + v * D), tuple(T), lens=90, fstop=fs, focus_mm=tuple(T if D > 300 else T + (0, -.5, 0)), roll=roll)
        cam.data.shift_x, cam.data.shift_y = shx, shy
        self.e.rotation_euler = (0, math.radians(tilt), 0)
        self.e.location.z = (lift) * S
        # the card arrives from above and goes partway into the slot
        c = float(smooth(.47, .69, p))
        self.h["slot_card"].location.z = (self.h["slot_y"] + 27 + 3.0 + 78 * (1 - c)) * S
        for o in bpy.data.objects:
            if o.name.startswith("card_ivory"):
                o.hide_render = p < .45
        for o in self.studio:
            o.data.energy = o["p"] * (1 - d)
        for o in self.day:
            o.data.energy = o["p"] * d
        world((1, .985, .96), .34 * d, mirror=.16 + .84 * d)
        g = float(np.clip(p / .24, 0, 1))                          # a small light runs along the top edge
        self.glint.location = Vector((70 - 170 * g, 46, 74 + 30 + lift)) * S
        aim(self.glint, Vector((40 - 100 * g, 0, 70 + lift)) * S)
        self.glint.data.energy = 5.0 * math.sin(math.pi * min(1, max(0, p / .26))) + .001


if __name__ == "__main__":
    cut, finish, out, w, h, spp = sys.argv[1], sys.argv[2], sys.argv[3], *map(int, sys.argv[4:7])
    os.makedirs(out, exist_ok=True)
    n = FRAMES[cut]
    sel = sys.argv[7] if len(sys.argv) > 7 else "all"
    step = {"all": 1, "half": 2, "coarse": 8}.get(sel)
    idx = sorted({*range(0, n, step), n - 1}) if step else [i if i[0] == "p" else int(i) for i in sel.split(",")]
    if step:
        idx.sort(key=lambda i: (next((k for k, s in enumerate((16, 8, 4, 2)) if i % s == 0), 9), i))   # coarse first, so a part-finished film is usable
    at = positions(cut)
    F = Film(cut, finish)
    for i in idx:
        own = isinstance(i, str)
        path = f"{out}/{cut}_{finish}_{i if own else format(i, '03d')}.png"
        if os.path.exists(path) and "--force" not in sys.argv:
            continue
        t = time.time(); F.set(float(i[1:] if own else at[i])); render(path, w, h, spp); print("RENDER", cut, finish, i, round(time.time() - t, 1), flush=True)
