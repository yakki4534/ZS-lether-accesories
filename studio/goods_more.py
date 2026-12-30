"""Stud Card Case, Zip Organiser, Money Clip, Hand Carry and Slim Folio. Same conventions as products.py: millimetres, standing on z = 0, facing -Y."""
from goods_wallets import *

PI = math.pi


def box(x0, y0, x1, y1, r, step=.5):
    return outline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r, step)


def strip(pts, r, step=.6):
    """A path in (depth, height); positive offsets lie to the right of the way it runs."""
    return Path(fillet_open(pts, r, step), 4)


def around(path, x0=0.0):
    """Flat (x across, s along, n out) -> a strip that runs up, over or under a piece."""
    def f(V):
        q = path.at(V[:, 1], V[:, 2])
        return np.c_[V[:, 0] + x0, -q[:, 0], q[:, 1]]
    return f


def sewn(name, out, t, mats, warp, d, pitch, dia, th, z0=0.0, keep=None, grid=2.0, seed=0, closed=True, **kw):
    """A panel with one row of stitches round it; `keep` leaves part of the edge unsewn."""
    P = Freeform(out.ring(d), pitch).pts
    runs = split(P, keep(P), closed) if keep else [np.vstack([P, P[:1]])]
    panel(name, out, t, mats, z0=z0, warp=warp, stitch_d=d, holes=np.vstack(runs), grid=grid, seed=seed, **kw)
    stitches("st_" + name, runs, lambda q: np.full(len(q), z0 + t - .15), th, warp=warp, dia=dia)


# --------------------------------------------------------------------------
def stud_card_case(finish="chestnut", pose="closed"):
    e, th, br = common()
    dark = plain("dark", "#1c1512", rough=.6)
    W, H, t, D = 100.0, 78.0, 1.7, 9.0
    lea = leather("sc_" + finish, FINISH[finish])
    lea1 = leather("sc1_" + finish, FINISH[finish], stamp=(-28, 17, 14, 0))
    lea2 = leather("sc2_" + finish, FINISH[finish])
    sewn("front", box(-W / 2, 0, W / 2, 62, [6, 6, 3, 3]), t, [lea1, e], lambda V: stand(V + [0, 0, D / 2]), 3.4, 3.4, .62, th, keep=lambda P: P[:, 1] < 60, seed=1)
    for sg in (-1, 1):                                                       # narrow side walls between front and back
        o = box(-D / 2, 2, D / 2, 61, 1.0)
        panel(f"side{sg}", o, 1.2, [lea2, e], warp=lambda V, sg=sg: np.c_[sg * (W / 2 - 2.6 + V[:, 2]), sg * V[:, 0], V[:, 1]], grid=2, seed=4 + sg)
    for i, (c, x, y) in enumerate((("#e9e2d3", 1.5, 14.5), ("#b98f4e", -1.0, 11.0), ("#e9e2d3", .5, 8.0))):
        card(f"c{i}", c, 2.2 - i * 1.5, y, x=x)
    if pose == "closed":
        P = strip([(D / 2 + 2.9, 14), (D / 2 + 2.9, H + 4.5), (-D / 2, H + 4.5), (-D / 2, 0)], [6, 6])
    else:                                                                    # the flap stands back, so the inside shows
        P = strip([(-42, H + 58), (-D / 2 - 2, H + 5), (-D / 2, 0)], [26])
    L = P.length
    tip = Shape(
        [(-W / 2, L), (-W / 2, 34), (W / 2 - 34, 0), (W / 2, 0), (W / 2, L)], [6, 18, 14, 14, 6], .5)
    f = around(P)
    sewn("flap", tip, t, [lea, e], f, 3.4, 3.4, .62, th, grid=1.8, seed=8)
    for y in (17.0, 34.0):
        q = f(np.array([[W / 2 - 16, y, t], [W / 2 - 16, y, t + 1]]))
        if pose == "closed":
            stud("stud", q[0], q[1] - q[0], br, r=4.6, h=2.1)
        else:
            q = f(np.array([[W / 2 - 16, y, 0], [W / 2 - 16, y, -1]]))
            socket("sock", q[0], q[1] - q[0], br, dark, r=4.2)
            stud("post", np.array([W / 2 - 16, -D / 2 - t, 14 + y]), np.array([0, -1.0, 0]), br, r=3.4, h=2.4)


# --------------------------------------------------------------------------
def zip_organiser(finish="black", pose="closed"):
    e, th, br = common()
    W, H, t, D, r = 205.0, 115.0, 1.7, 23.0, 17.0
    k = dict(hide="pebble", grain=.8)
    lea = leather("zo_" + finish, FINISH[finish], stamp=(W / 2 - 30, 20, 16, 0), **k)
    lea2 = leather("zo2_" + finish, FINISH[finish], **k)
    lin = leather("zo3_" + finish, FINISH[finish], grain=.8)
    tape = plain("tape", "#241d19", rough=.9, spec=.1, weave=1.1)
    d, pitch, dia = 4.0, 3.9, .7
    if pose == "open":                                                       # lying open like a book: papers to the left, cards to the right
        for sg in (-1, 1):
            lay = lambda V, sg=sg: np.c_[V[:, 0] + sg * (W / 2 + 7), V[:, 1] - H / 2, V[:, 2] + 3.2]
            sewn(f"leaf{sg}", box(-W / 2, 0, W / 2, H, r), t, [lin, e], lay, d, pitch, dia, th, seed=10 + sg)
            if sg < 0:
                sewn("pocket", box(-W / 2 + 11, 9, W / 2 - 9, 84, [9, 9, 3, 3]), 1.4, [lin, e], lay, 3.2, 3.6, .6, th, z0=t + .5, keep=lambda P: P[:, 1] < 81, seed=12)
                panel("sheet", box(-74, 14, 74, 97, 1.5), .5, [plain("paper", "#efe8da", rough=.85, spec=.2)] * 2, z0=t, warp=lay, grid=6)
            else:
                for c in range(2):
                    x0 = -W / 2 + 9 + c * 95
                    for i in range(4):
                        top = 98 - i * 13.5
                        sewn(f"slot{c}{i}", box(x0, 9, x0 + 91, top, [5, 5, 3, 3]), 1.2, [lin, e], lay, 3.0, 3.4, .55, th, z0=t + .2 + i * 1.05, keep=lambda P, top=top: (P[:, 1] < top - 2.5) & (P[:, 1] > top - 11.5) if i < 3 else P[:, 1] < top - 2.5, seed=20 + c * 4 + i)
                        if i in (0, 1) and (c, i) != (1, 1):
                            o = box(x0 + 3, 20, x0 + 88, top + 7, 3.2)
                            panel(f"cd{c}{i}", o, .5, [plain("cc" + str(i), ("#e9e2d3", "#b98f4e")[i], rough=.35)] * 2, z0=t + .05 + i * 1.05, warp=lay, grid=6)
            q = fillet_open([(W / 2 - 1, 8), (W / 2 - 1, H - 2), (-W / 2 + 4, H - 2)] if sg > 0 else [(W / 2 - 4, H - 2), (-W / 2 + 1, H - 2), (-W / 2 + 1, 8)], [r], 1.0)
            pth = Path(q, 3)
            zipper(3, pth.length - 3, 0, 0, lambda V, sg=sg: (lambda p: np.c_[p[:, 0] + sg * (W / 2 + 7), p[:, 1] - H / 2, V[:, 2] + 2.4])(pth.at(V[:, 0], V[:, 1] - 3.0)), 14 if sg > 0 else -60, br, tape, tape_w=11)
        spine = box(-13, 0, 13, H, 2.0)
        panel("spine", spine, t, [lin, e], warp=lambda V: np.c_[V[:, 0], V[:, 1] - H / 2, V[:, 2] + .3 + 2.6 * np.clip(np.abs(V[:, 0]) / 13, 0, 1) ** 2], grid=2.5, seed=30)
        return
    bul = lambda x, y: 3.2 * (1 - np.clip(np.abs(x) / (W / 2 - 6), 0, 1) ** 2.4) * smooth(3, 40, y) * smooth(H - 3, H - 44, y)
    front = lambda V: stand(np.c_[V[:, 0], V[:, 1], V[:, 2] + D / 2 - t + bul(V[:, 0], V[:, 1])])
    back = lambda V: stand(np.c_[-V[:, 0], V[:, 1], -(V[:, 2] + D / 2 - t + bul(V[:, 0], V[:, 1]))])
    full = box(-W / 2, 0, W / 2, H, [6, 6, r, r], .55)
    sewn("front", full, t, [lea, e], front, d, pitch, dia, th, seed=1)
    sewn("back", full, t, [lea2, e], back, d, pitch, dia, th, seed=2)
    rim = Path(fillet_open([(W / 2 - 2.6, 3), (W / 2 - 2.6, H - 2.6), (-W / 2 + 2.6, H - 2.6), (-W / 2 + 2.6, 3)], [r - 2.6, r - 2.6], .8), 4)
    side = lambda V: (lambda p: np.c_[p[:, 0], -V[:, 1], p[:, 1]])(rim.at(V[:, 0], V[:, 2]))
    g, wide = 4.6, (D - 2 * t) / 2
    for sg in (-1, 1):
        o = box(0, g, rim.length, wide, .6, .8) if sg > 0 else box(0, -wide, rim.length, -g, .6, .8)
        sewn(f"wall{sg}", o, 1.2, [lea2, e], side, 1.5, 3.4, .52, th, z0=-1.2, keep=lambda P: np.abs(P[:, 1]) < g + 1.8, grid=2, seed=5 + sg)
    loc = zipper(2, rim.length - 2, 0, -1.6, side, 26, br, tape, tape_w=11)
    puller(loc, e, th, lea2, br, length=40, w=11, ang=-90, lift=3.6)
    foot = box(-W / 2 + 4, -D / 2 + t, W / 2 - 4, D / 2 - t, 1.0)
    panel("base", foot, 1.4, [lea2, e], warp=lambda V: np.c_[V[:, 0], V[:, 1], V[:, 2] + 1.0], grid=5, seed=9)


# --------------------------------------------------------------------------
def money_clip(finish="cognac", pose="front"):
    e, th, br = common()
    W, H, t = 105.0, 75.0, 1.6
    lea = leather("mc_" + finish, FINISH[finish])
    lea1 = leather("mc1_" + finish, FINISH[finish], stamp=(W / 2 - 19, 15, 13, 0))
    lea2 = leather("mc2_" + finish, FINISH[finish])
    turned = -1 if pose == "clip" else 1                                     # the clip is on the back
    st = lambda V: stand(np.c_[turned * V[:, 0], V[:, 1], turned * V[:, 2]])
    full = box(-W / 2, 0, W / 2, H, 7)
    sewn("body", full, t, [lea, e], st, 3.4, 3.4, .62, th, seed=1)
    sewn("rear", full, t, [lea2, e], lambda V: st(np.c_[-V[:, 0], V[:, 1], -V[:, 2] - .2]), 3.4, 3.4, .62, th, seed=2)
    for i, top in enumerate((58.0, 42.0)):
        z = t + .9 + i * 2.1
        P = lambda V, z=z: st(np.c_[V[:, 0], V[:, 1], V[:, 2] + z * (1 - .55 * np.clip(np.abs(V[:, 0]) / (W / 2), 0, 1) ** 10) * 1.0])
        o = Shape([(-W / 2, 0), (W / 2, 0), (W / 2, top + 5), (8, top - 3), (-W / 2, top + 1)], [7, 7, 1.5, 60, 1.5], .5)
        sewn(f"slot{i}", o, 1.3, [(lea, lea1)[i], e], P, 3.4, 3.4, .62, th, keep=lambda Q, top=top: (Q[:, 1] < top - 3.5) & ((Q[:, 1] > 43) if top > 50 else (Q[:, 1] > -1)), seed=4 + i)
        panel(f"cd{i}", box(-42.8, top - 40, 42.8, top + (12 if i == 0 else 8), 3.2), .6, [plain(f"mcc{i}", ("#e9e2d3", "#b98f4e")[i], rough=.35)] * 2, z0=0, warp=lambda V, z=z: st(np.c_[V[:, 0], V[:, 1], V[:, 2] + z - .75]), grid=6)
    # notes, folded once, and the sprung clip that holds them
    rear = lambda V: st(np.c_[-V[:, 0], V[:, 1], -V[:, 2] - .2 - t])
    pap = plain("note", "#e6dcc6", rough=.9, spec=.15)
    for i in range(4):
        dx, dy = (0, .8, -.5, .4)[i], (0, -.6, .5, -.2)[i]
        panel(f"note{i}", box(-34 + dx, 5 + dy, 45 + dx, 71 + dy, 1.0), .34, [pap] * 2, warp=lambda V, i=i: rear(np.c_[V[:, 0], V[:, 1], V[:, 2] + .25 + i * .55 + .9 * smooth(20, 48, V[:, 0])]), grid=3, seed=i)
    c = Path(fillet_open([(26, .35), (-41, .35), (-41, 5.6), (22, 2.75), (33, 5.6)], [2.4, 2.4, 14], .4), 3)
    o = box(0, 27, c.length, 49, [6, 9, 9, 6], .4)
    gold = metalish("clip")

    def cw(V):
        q = c.at(V[:, 0], -V[:, 2])
        return rear(np.c_[q[:, 0], V[:, 1], q[:, 1]])
    panel("clip", o, 1.1, [gold, gold], warp=cw, grid=1.0)


def metalish(name):
    return brass(name, rough=.13)


# --------------------------------------------------------------------------
def hand_carry(finish="chestnut"):
    W, H, D = 420.0, 214.0, 214.0
    pts = [(-13, H), (-D / 2, H - 16), (-D / 2, 0), (D / 2, 0), (D / 2, H - 16), (13, H)]
    rad = [92, 86, 86, 92]
    b = bag(finish, W, pts, rad, 2.4, 1.0, 5.0, 26, 6.2, 1.25, zip_tooth=1.8, seed=11)
    e, th, br, L = b["e"], b["th"], b["br"], b["L"]
    sx, sw, yt = 88.0, 30.0, 158.0
    s1, s0 = b["path"].s_at_y(yt, True), b["path"].s_at_y(yt, False)
    for sg in (-1, 1):                                                       # two bands, right the way under
        overlay(b, f"band{sg}", sg * sx - sw / 2, sg * sx + sw / 2, s0, s1, 6, .1, 2.6, 5.6, 1.2, d=4.6, seed=24 + sg)
    top = H + 118
    for side in (1, -1):
        st = s1 if side > 0 else s0
        for sg in (-1, 1):
            for back in (12, 62):
                q = b["wrap"](np.array([[sg * sx, st - side * back, 2.6], [sg * sx, st - side * back, 3.6]]))
                rivet("rv", q[0], q[1] - q[0], br, r=5.0, h=2.4)
            c = b["wrap"](np.array([[sg * sx, st + side * 4, 6.0]]))[0]
            r = Outline([(-18, -8), (18, -8), (18, 8), (-18, 8)], 5, 1.2).pts
            tube("ring", np.c_[c[0] + r[:, 0], np.full(len(r), c[1]), c[2] + 3 + r[:, 1]], 2.3, br, closed=True)
        a = b["wrap"](np.array([[0, st, 7.0]]))[0]
        u = np.linspace(0, PI, 140)
        hx = -sx * np.sign(np.cos(u)) * np.abs(np.cos(u)) ** .60
        hz = yt + 16 + (top - yt - 16) * np.sin(u) ** .70
        k = (hz - yt) / (top - yt)
        hy = a[1] * (1 - k) ** .8 + np.sign(a[1]) * 7.4 * k                  # both handles lean in and meet
        P = resample(np.c_[hx, hy, hz], 3)
        for _ in range(12): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        tube(f"handle{side}", P, 6.6, b["lea2"], nt=28)
        for q in (P[:10], P[-10:]):
            tube("cuff", q, 8.8, b["lea2"], nt=28)
    # the wrapped grip: a sleeve closed underneath with two studs
    g = Path(Outline([(-15.6, -8.6), (15.6, -8.6), (15.6, 8.6), (-15.6, 8.6)], 8.2, .5).pts, 2)
    gl = g.length
    o = box(0, -46, gl, 46, 3.0, .8)
    gw = lambda V: (lambda p: np.c_[V[:, 1], p[:, 0], p[:, 1] + top + 6 - .0009 * V[:, 1] ** 2 - 6])(g.at(np.clip(V[:, 0], .01, gl - .01), V[:, 2]))
    P = Freeform(o.ring(4), 5.0).pts
    ob = panel("grip", o, 2.0, [b["lea2"], e], warp=gw, stitch_d=4, holes=P, grid=2.0, seed=41)
    stitches("st_grip", [np.vstack([P, P[:1]])], lambda q: np.full(len(q), 1.88), th, warp=gw, dia=1.1)
    return b


# --------------------------------------------------------------------------
def slim_folio(finish="black", pose="closed"):
    e, th, br = common()
    W, H, t, D = 355.0, 255.0, 2.2, 13.0
    k = dict(hide="cross", grain=1.0)
    lea = leather("sf_" + finish, FINISH[finish], **k)
    lea1 = leather("sf1_" + finish, FINISH[finish], stamp=(W / 2 - 42, 30, 22, 0), **k)
    lea2 = leather("sf2_" + finish, FINISH[finish], **k)
    lin = leather("sf3_" + finish, FINISH[finish])
    d, pitch, dia = 5.0, 5.0, .95
    if pose == "closed":
        W_ = stand
        P = strip([(D / 2 + 3.2, 92), (D / 2 + 3.2, H + 3), (-D / 2, H + 3), (-D / 2, 0)], [7.5, 7.5], 1.0)
    else:                                                                    # lying down, flap thrown back
        W_ = lambda V: np.c_[V[:, 0], V[:, 1] - H / 2, V[:, 2] + D / 2 + 2.4]
        P = None
    front = box(-W / 2, 0, W / 2, 214, [12, 12, 4, 4], 1.0)
    sewn("front", front, t, [lea1, e], lambda V: W_(V + [0, 0, D / 2 - t]), d, pitch, dia, th, keep=lambda Q: Q[:, 1] < 210, grid=4, seed=1)
    for sg in (-1, 1):
        o = box(-D / 2 + .8, 8, D / 2 - .8, 212, 1.0, 1.0)
        panel(f"side{sg}", o, 1.4, [lea2, e], warp=lambda V, sg=sg: W_(np.c_[sg * (W / 2 - 3.4 + V[:, 2]), V[:, 1], -sg * V[:, 0]]), grid=4, seed=4 + sg)
    pap = plain("paper", "#efe8da", rough=.85, spec=.2)
    panel("sheet", box(-W / 2 + 26, 12, W / 2 - 34, 232 if pose == "open" else 220, 2.0, 1.0), .8, [pap] * 2, z0=1.0, warp=W_, grid=12)
    fold = 6.0 + D
    Lf = P.length if P else H + 8 + 163
    # flat flap: tongue at s = 0, back at s = Lf
    tw = 27.0
    o = Shape([(-W / 2, Lf), (-W / 2, 66), (-tw, 44), (-tw, 0), (tw, 0), (tw, 44), (W / 2, 66), (W / 2, Lf)], [12, 26, 16, 13, 13, 16, 26, 12], 1.0)
    if P:
        f = around(P)
    else:
        def f(V):                                                            # outside of the flap faces down, its inside faces up
            s = V[:, 1]
            y = H / 2 + 8 + (Lf - H - 8 - s)
            up = np.where(s > Lf - H - 8, .2, .2 + 2.2 * np.sin(np.clip((Lf - H - 8 - s) / 163, 0, 1) * PI))
            return np.c_[V[:, 0], y - 8 * 0, up + t - V[:, 2]]
    sewn("flap", o, t, [lea if P else lea, e], f, d, pitch, dia, th, grid=4, seed=8)
    if not P:
        inner = Shape([(-W / 2 + 2, Lf - H - 2), (-W / 2 + 2, 68), (-tw + 1, 46), (-tw + 1, 2), (tw - 1, 2), (tw - 1, 46), (W / 2 - 2, 68), (W / 2 - 2, Lf - H - 2)], [2, 25, 16, 12, 12, 16, 25, 2], 1.0)
        panel("lining", inner, .5, [lin, e], warp=lambda V: f(np.c_[-V[:, 0], V[:, 1], -V[:, 2] - .1]), grid=5, seed=9)
    # the strap the tongue tucks under
    zf = D / 2 + 3.2 if P else D / 2
    u = Path(fillet_open([(-46, 0), (-34, 0), (-31, 3.6), (31, 3.6), (34, 0), (46, 0)], [5, 4, 4, 5], .5), 3)
    s = box(0, 0, u.length, 21, 4.0, .6)
    base = 112.0 if P else 112.0

    def sw(V):
        q = u.at(V[:, 0], -V[:, 2])
        return W_(np.c_[q[:, 0], V[:, 1] + base, q[:, 1] + D / 2 + .1])
    sewn("strap", s, 1.9, [lea2, e], sw, 3.2, 4.4, .85, th, grid=1.6, seed=12)


BUILD = {"stud-card-case": stud_card_case, "zip-organiser": zip_organiser, "money-clip": money_clip, "hand-carry": hand_carry, "slim-folio": slim_folio}
FINISHES = {"stud-card-case": ["chestnut", "forest", "black"], "zip-organiser": ["black", "oxblood", "stone"], "money-clip": ["cognac", "black", "navy"],
            "hand-carry": ["chestnut", "black", "forest"], "slim-folio": ["black", "navy", "stone"]}
SHOTS = {
    "stud-card-case": dict(size=110, main=dict(turn=-26, az=-3, el=17, fill=.72), alt=dict(turn=-18, az=0, el=26, fill=.76, kw=dict(pose="open")),
                           detail=dict(turn=-26, at=(33, -8, 44), off=(-34, -200, 62), lens=100, f=1.9)),
    "zip-organiser": dict(size=210, main=dict(turn=-28, az=-3, el=20, fill=.80), alt=dict(turn=-42, az=0, el=50, fill=.86, kw=dict(pose="open")),
                          detail=dict(turn=-28, at=(82, 0, 104), off=(60, -210, 150), lens=100, f=1.9)),
    "money-clip": dict(size=115, main=dict(turn=-26, az=-3, el=15, fill=.72), alt=dict(turn=26, az=0, el=17, fill=.74, kw=dict(pose="clip")),
                       detail=dict(turn=26, at=(-14, -5, 40), off=(-60, -190, 60), lens=100, f=1.9, kw=dict(pose="clip"))),
    "hand-carry": dict(size=430, main=dict(turn=-34, az=-2, el=15, fill=.80), alt=dict(turn=-66, az=0, el=18, fill=.78),
                       detail=dict(turn=-34, at=(0, 0, 326), off=(-120, -470, 150), lens=100, f=2.4)),
    "slim-folio": dict(size=360, main=dict(turn=-26, az=-3, el=13, fill=.80), alt=dict(turn=-14, az=0, el=50, fill=.84, kw=dict(pose="open")),
                       detail=dict(turn=-26, at=(0, -10, 118), off=(-120, -400, 110), lens=100, f=2.2)),
}
