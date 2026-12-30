"""The leather close-up on the homepage: one surface, lit from several places, so the site can move the light.
python grain.py HIDE FINISH CUT OUT W H SPP     writes OUT/<hide>_<cut>_<0..3>.png"""
import sys
from shots import *

LIGHTS = [(-150, 120, 34), (-60, 170, 70), (70, 150, 70), (165, 80, 34)]   # low on the left, over the top, low on the right
GRAIN = {"calf": 1.0, "pebble": 1.0, "croc": .42, "cross": 1.0}


def surface(hide, finish):
    """A soft fold of leather with a stitched, painted edge running through the lower part of the frame."""
    reset()
    lea = leather("surf", FINISH[finish], hide=hide, grain=GRAIN[hide], wave=.35)
    e, th = edge_paint(), thread()
    W, H = 210.0, 200.0
    roll = lambda x, y: 6.0 * np.sin((x * .5 + y * .9 + 20) / 34) + 3.0 * np.sin((x * .9 - y * .4) / 27 + 1.2)
    under = outline([(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2, H / 2)], 1, 1.4)
    panel("under", under, 1.6, [lea, e], warp=lambda V: np.c_[V[:, 0], V[:, 1], V[:, 2] + roll(V[:, 0], V[:, 1])], grid=1.6, seed=0)
    cut = lambda x: -14 + 9 * np.sin(x / 62 + .6) - x * .12
    xs = np.linspace(-W / 2 + 1, W / 2 - 1, 90)
    top = np.vstack([np.c_[xs, cut(xs)], [(W / 2 - 1, H / 2 - 1), (-W / 2 + 1, H / 2 - 1)]])
    o = Freeform(top, 1.0)
    lift = lambda V: np.c_[V[:, 0], V[:, 1], V[:, 2] + 1.75 + roll(V[:, 0], V[:, 1]) + .8 * np.exp(-((V[:, 1] - cut(V[:, 0])) / 16) ** 2)]
    d = 3.6
    ln = resample(np.c_[xs[2:-2], cut(xs[2:-2])], .5)
    t = np.gradient(ln, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    holes, = [stitch_line(ln + np.c_[-t[:, 1], t[:, 0]] * d, 3.5)]
    panel("over", o, 1.5, [lea, e], warp=lift, stitch_d=d, holes=holes, grid=1.4, seed=3)
    stitches("st", [holes], lambda q: np.full(len(q), 1.5 - .16), th, warp=lift, dia=.68)


if __name__ == "__main__":
    hide, finish, cut, out = sys.argv[1:5]
    w, h, spp = map(int, sys.argv[5:8])
    os.makedirs(out, exist_ok=True)
    surface(hide, finish)
    camera((0, -118, 128), (0, 4, 2), lens=66 if cut == "wide" else 88, fstop=3.2, focus_mm=(0, -10, 6))
    dark = 1.6 if finish in ("black", "espresso", "navy", "oxblood", "forest") else 1.0
    L = [area("l", p, (0, 0, 4), (46, 60), 1, (1, .93, .84)) for p in LIGHTS]
    fill = area("f", (0, -260, 260), (0, 0, 0), (300, 300), 3.0 * dark, (1, .96, .92))
    world((1, .97, .93), .06 * dark, mirror=.30)
    for i, l in enumerate(L):
        path = f"{out}/{hide}_{cut}_{i}.png"
        if os.path.exists(path) and "--force" not in sys.argv:
            continue
        for j, k in enumerate(L):
            k.data.energy = (50, 25, 25, 80)[i] * dark if j == i else 0.0
        t = time.time(); render(path, w, h, spp); print("RENDER", hide, cut, i, round(time.time() - t, 1), flush=True)
