"""Closing spread and leather swatches. python scenes.py travel_wide|travel_tall|chip:FINISH OUT W H SPP"""
import sys
from shots import *


def travel(cut, path, w, h, spp):
    """The Weekender and the Passport Cover together, at true relative size, in morning window light."""
    reset()
    BUILD["weekender"]("cognac")
    a = pivot(-24)
    BUILD["passport-cover"]("forest", alpha=46)
    b = pivot(-30)
    if cut == "wide":
        b.location = (300 * S, -190 * S, 0)
    else:
        b.location = (150 * S, -330 * S, 0)
    bpy.context.view_layer.update()
    daylight(520)
    asp = w / h
    if cut == "wide":
        frame(-3, 11, 80, .80, asp, cx=0, cy=-.04)
    else:
        frame(-3, 15, 80, .86, asp, cx=0, cy=-.02)
    render(path, w, h, spp)


def chip(finish, path, w, h, spp):
    """A flat leather square, lit low, for the finish swatches."""
    reset()
    lea = leather("chip", FINISH[finish], depth=.12, wave=.2)
    o = outline([(-60, -60), (60, -60), (60, 60), (-60, 60)], [.5] * 4, 2.0)
    panel("chip", o, 1.6, [lea, edge_paint()], grid=1.0, re=.05)
    area("k", (-150, 120, 90), (0, 0, 0), (120, 160), 34, (1, .96, .9))
    world((1, .98, .95), .55)
    camera((0, 0, 400), (0, .01, 0), lens=400)
    render(path, w, h, spp)


if __name__ == "__main__":
    what, path, w, h, spp = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6])
    t = time.time()
    if what.startswith("travel"):
        travel(what.split("_")[1], path, w, h, spp)
    else:
        chip(what.split(":")[1], path, w, h, spp)
    print("RENDER", what, round(time.time() - t, 1), flush=True)
