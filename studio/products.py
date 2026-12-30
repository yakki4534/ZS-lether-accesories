"""The eight sample pieces. Each builder returns a dict of handles; the piece
stands on z=0 facing -Y, dimensions in millimetres."""
import math
import numpy as np
import bpy
from leather import *


def stand(V):
    """(x, y up, z towards viewer) -> Blender (x, -z, y)."""
    V = np.asarray(V, float)
    return np.c_[V[:, 0], -V[:, 2], V[:, 1]]


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def common():
    return edge_paint(), thread(), brass()


def rrect(w, h, r, step=0.5, cx=0.0, cy=0.0):
    return outline([(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)], r, step)


CARD_W, CARD_H = 85.6, 54.0


def card(name, hexcol, z, y, warp=stand, x=0.0, rough=0.35, stripe=None):
    """A blank bank-size card, no marks."""
    m = plain(name, hexcol, rough=rough, coat=0.35)
    out = rrect(CARD_W, CARD_H, 3.2, 0.8, cx=x, cy=0)
    ob = panel(name, out, 0.76, [m, m], warp=lambda V: stand(V + np.array([0, 0, z])), edge_mat=False, re=0.12, grid=9)
    ob.location.z = (y + CARD_H / 2) * S
    if stripe:
        ms = plain(name + "_s", stripe, rough=.4)
        o = rrect(CARD_W - .02, 1.0, .1, 2.0, cx=x, cy=CARD_H / 2 - 5.2)
        st = panel(name + "_stripe", o, .05, [ms, ms], warp=lambda V: stand(V + np.array([0, 0, z + .74])), edge_mat=False, re=.01, grid=9)
        st.parent = ob
    return ob


CARD_STONE, CARD_IVORY = "#8d6a38", "#d9cbb0"


def cardholder(finish="cognac", quality=1.0):
    e, th, _ = common()
    W, H, t = 102.0, 74.0, 1.15
    G = 2.75
    Ri = G / 2
    y0 = Ri + t
    A = math.pi * (Ri + t / 2)
    fl, fr = 43.0, 31.0       # front flap: left / right height of the diagonal
    al, ar = 60.0, 48.0       # slot A
    lea = leather("lea_" + finish, FINISH[finish],
                  stamp=(-31.0, A + 11.5, 15.0, 0))
    lea2 = leather("lea2_" + finish, FINISH[finish])
    M = [lea, e]
    step = 0.40 / quality
    sx, pitch = W / 2 - 3.3, 3.35

    def bulge(x, y):
        return (1 - np.clip(np.abs(x) / (W / 2 - 4.5), 0, 1) ** 5) * smooth(2, 26, y)

    def fold(V):
        x, s, n = V[:, 0], V[:, 1], V[:, 2]
        phi = np.clip(s / A, 0, 1) * math.pi
        y = np.where(s < 0, y0 - s, np.where(s > A, y0 + (s - A), y0 - (Ri + n) * np.sin(phi)))
        z = np.where(s < 0, -(Ri + n), np.where(s > A, Ri + n, -(Ri + n) * np.cos(phi)))
        z = z + np.where(s > A * .5, 1.35, -0.55) * bulge(x, y)
        return stand(np.c_[x, y, z])

    ys = np.linspace(5.5, H - 4.2, int(round((H - 9.7) / pitch)) + 1)
    holes = np.array([(sgn * sx, y) for sgn in (-1, 1) for y in ys])
    hs = np.vstack([np.c_[holes[:, 0], A + holes[:, 1] - y0], np.c_[holes[:, 0], y0 - holes[:, 1]]])
    diag = lambda x, l, r: l + (r - l) * (x + W / 2) / W
    front = holes[holes[:, 1] < diag(holes[:, 0], fl, fr) - 0.4]
    hs = np.vstack([np.c_[front[:, 0], A + front[:, 1] - y0], np.c_[holes[:, 0], y0 - holes[:, 1]]])
    body = outline([(-W / 2, -(H - y0)), (W / 2, -(H - y0)), (W / 2, A + fr - y0), (-W / 2, A + fl - y0)], [6.5, 6.5, 2.2, 2.2], step)
    panel("body", body, t, M, warp=fold, stitch_d=3.3, holes=hs, grid=1.6)

    def layer(name, top_l, top_r, z, th_mm, k, r, seed, hh):
        out = outline([(-W / 2 + .25, y0 + .3), (W / 2 - .25, y0 + .3), (W / 2 - .25, top_r), (-W / 2 + .25, top_l)], [1, 1, r, r], step)
        def wp(V):
            V = V.copy()
            V[:, 2] += k * bulge(V[:, 0], V[:, 1])
            return stand(V)
        panel(name, out, th_mm, [lea2, e], z0=z, warp=wp, stitch_d=3.05, holes=hh, grid=2.5, seed=seed)

    layer("backpocket", H - 2.0, H - 2.0, -Ri + 0.42, 1.05, 0.25, 5.5, 3, holes[holes[:, 1] > diag(holes[:, 0], al, ar) + .4])
    zA = -Ri + 0.42 + 1.05 + 0.08
    layer("slotA", al, ar, zA, 1.05, 0.85, 2.2, 5, holes[(holes[:, 1] < diag(holes[:, 0], al, ar) - .4) & (holes[:, 1] > diag(holes[:, 0], fl, fr) + .4)])

    def ztop(p):
        x, y = p[:, 0], p[:, 1]
        b = bulge(x, y)
        z = np.where(y < diag(x, fl, fr), Ri + t + 1.35 * b, np.where(y < diag(x, al, ar), zA + 1.05 + .85 * b, -Ri + .42 + 1.05 + .25 * b))
        return z - 0.18
    runs = [np.array([(sgn * sx, y) for y in ys]) for sgn in (-1, 1)]
    stitches("st_front", runs, ztop, th, warp=stand, dia=0.66)
    stitches("st_back", runs, lambda p: np.full(len(p), -(Ri + t) + 0.18), th, warp=stand, dia=0.66, side=-1)
    c1 = card("card_stone", CARD_STONE, -Ri + 0.0 - 0.38, 28.5, x=0.4)
    c1.location.y += 0.0
    # slot card sits between the back pocket panel and slot A
    c2 = card("card_ivory", CARD_IVORY, zA + 0.10, 200.0, x=-0.3)
    return dict(slot_card=c2, back_card=c1, slot_y=10.5, W=W, H=H)


# --------------------------------------------------------------------------
# Shared details
# --------------------------------------------------------------------------
CUBE_F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def cube(cx, cy, cz, sx, sy, sz):
    v = np.array([(x, y, z) for z in (-.5, .5) for x, y in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))])
    return v * (sx, sy, sz) + (cx, cy, cz), CUBE_F


def bevel(cx, cy, cz, sx, sy, sz, b):
    """Block with chamfered edges, so every tooth catches a line of light."""
    V, F = [], []
    lv = [(-sz / 2, b), (-sz / 2 + b, 0), (sz / 2 - b, 0), (sz / 2, b)]
    for z, i in lv:
        x, y = sx / 2 - i, sy / 2 - i
        c = b * .8
        V += [(-x + c, -y, z), (x - c, -y, z), (x, -y + c, z), (x, y - c, z), (x - c, y, z), (-x + c, y, z), (-x, y - c, z), (-x, -y + c, z)]
    for r in range(3):
        F += [(r * 8 + j, r * 8 + (j + 1) % 8, (r + 1) * 8 + (j + 1) % 8, (r + 1) * 8 + j) for j in range(8)]
    F += [tuple(range(7, -1, -1)), tuple(range(24, 32))]
    return np.array(V) + (cx, cy, cz), F


def zipper(x0, x1, y, z, warp, slider_x, br, tape_mat, tape_w=13.0, pull=None, tooth=1.0):
    """Closed zip running along x at height y; lies in the local x/y plane."""
    o = outline([(x0, y - tape_w / 2), (x1, y - tape_w / 2), (x1, y + tape_w / 2), (x0, y + tape_w / 2)], 0.5, 2.0)
    panel("tape", o, 0.7, [tape_mat, tape_mat], z0=z, warp=warp, edge_mat=False, grid=4)
    parts, p = [], 1.22 * tooth
    for i, x in enumerate(np.arange(x0 + 1, x1 - 1, p)):
        sg = 1 if i % 2 else -1
        for v, f in (bevel(x, y + sg * 1.95 * tooth, z + 1.05, 1.62 * tooth, 1.7 * tooth, 1.9 * tooth, .30 * tooth),
                     bevel(x, y + sg * .55 * tooth, z + 1.05, .98 * tooth, 2.6 * tooth, 1.62 * tooth, .24 * tooth)):
            parts.append((warp(v), f))
    for sg in (-1, 1):                                                  # corded edge of the tape
        c = np.arange(x0 + 1, x1 - 1, 1.6)
        tube("cord", warp(np.c_[c, np.full(len(c), y + sg * 2.95 * tooth), np.full(len(c), z + .75)]), .62 * tooth, tape_mat, nt=10)
    merge("teeth", parts, br)

    def loc(V):  # slider-local -> panel space
        return warp(np.asarray(V) * tooth + (slider_x, y, z + 1.6))
    o = outline([(-4.4, -3.6), (4.4, -4.6), (4.4, 4.6), (-4.4, 3.6)], 1.8, .4)
    panel("slider", o, 3.4, [br, br], z0=-0.6, warp=loc, edge_mat=False, re=1.1, grid=2)
    b = np.linspace(0, math.pi, 24)
    tube("bridge", loc(np.c_[-3.4 * np.cos(b), 0 * b, 2.6 + 2.1 * np.sin(b)]), 0.85 * tooth, br)
    return loc


def puller(loc, e, th, lea, br, length=30, w=10.0, ang=-90, lift=3.6):
    """Leather zip pull hanging from the slider bridge."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)

    def place(V):  # local: x along the pull, y across, z out
        V = np.asarray(V, float)
        drop = V[:, 0] / length
        return loc(np.c_[V[:, 0] * ca - V[:, 1] * sa, V[:, 0] * sa + V[:, 1] * ca, V[:, 2] + lift * (1 - 0.72 * np.clip(drop, 0, 1) ** 0.8)])
    r = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    tube("pullring", place(np.c_[3.6 + 4.2 * np.cos(r), 3.3 * np.sin(r), 0 * r + .4]), 0.75, br, closed=True)
    o = outline([(5.2, -w * .32), (length, -w / 2), (length, w / 2), (5.2, w * .32)], [1.6, 2.4, 2.4, 1.6], .4)
    hl = [np.array([(x, s * (w / 2 - 1.9)) for x in np.linspace(11, length - 2.6, max(3, int((length - 13) / 3.0)))]) for s in (-1, 1)]
    panel("pull", o, 2.0, [lea, e], z0=-1.0, warp=place, stitch_d=1.9, holes=np.vstack(hl), grid=2, groove=.12, pucker=.18)
    stitches("st_pull", hl, lambda q: np.full(len(q), 0.86), th, warp=place, dia=.52)


def rivet(name, pos, normal, br, r=3.4, h=1.7):
    """Domed stud at pos facing normal (both Blender-space, mm)."""
    n = np.array(normal, float); n /= np.linalg.norm(n)
    a = np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a)
    b = np.cross(n, a)
    prof = [(1.0, 0), (1.0, .35), (.93, .62), (.75, .84), (.45, .97), (.0001, 1.0)]
    th = np.linspace(0, 2 * math.pi, 32, endpoint=False)
    V = np.vstack([np.array(pos) + np.outer(np.cos(th) * q * r, a) + np.outer(np.sin(th) * q * r, b) + n * (k * h) for q, k in prof])
    F = [(i * 32 + j, i * 32 + (j + 1) % 32, (i + 1) * 32 + (j + 1) % 32, (i + 1) * 32 + j) for i in range(5) for j in range(32)]
    return make_mesh(name, V, F, br)


# --------------------------------------------------------------------------
# Bifold and passport cover share one "book" construction
# --------------------------------------------------------------------------
def book(finish, W, H, t, alpha, slots, stamp, front_pocket=None, passport=False, cards=(), pitch=3.4, r=8.0, spine=5.0):
    """W x H is the closed size. alpha = opening angle in degrees."""
    e, th, _ = common()
    lea = leather("bk_" + finish, FINISH[finish], stamp=stamp)
    lin = leather("bk2_" + finish, FINISH[finish])
    Phi = math.pi - math.radians(alpha)
    a = spine
    R = 2 * a / Phi

    def bend(V):
        u, v, n = np.asarray(V, float).T
        phi = np.clip((a - u) / R, 0, Phi)
        x = a - (R + n) * np.sin(phi); y = R - (R + n) * np.cos(phi)
        o1, o2 = np.maximum(u - a, 0), np.maximum(-a - u, 0)
        return np.c_[x + o1 - math.cos(Phi) * o2, y + math.sin(Phi) * o2, v]

    flip = lambda V: bend(np.c_[-V[:, 0], V[:, 1], -V[:, 2]])       # interior faces the other way
    half = W - 0.0
    d = 3.3
    out = outline([(-half, 0), (half, 0), (half, H), (-half, H)], r, .5)
    n1 = int(round((2 * half - 2 * r) / pitch))
    xs = np.linspace(-half + r, half - r, n1 + 1)
    ys = np.linspace(r, H - r, int(round((H - 2 * r) / pitch)) + 1)
    arc = np.linspace(0, math.pi / 2, 4)[1:-1]
    rr = r - d
    ring = [np.c_[xs, np.full(len(xs), d)],
            np.c_[half - r + rr * np.sin(arc), r - rr * np.cos(arc)],
            np.c_[np.full(len(ys), half - d), ys],
            np.c_[half - r + rr * np.cos(arc), H - r + rr * np.sin(arc)],
            np.c_[xs[::-1], np.full(len(xs), H - d)],
            np.c_[-half + r - rr * np.sin(arc), H - r + rr * np.cos(arc)],
            np.c_[np.full(len(ys), -half + d), ys[::-1]],
            np.c_[-half + r - rr * np.cos(arc), r - rr * np.sin(arc)]]
    loop = np.vstack(ring + [ring[0][:1]])
    fp = 0.0
    panel("cover", out, t, [lea, e], warp=bend, stitch_d=d, holes=loop, grid=1.4)
    zt = lambda q: np.full(len(q), t - .18)
    if front_pocket:
        l, rgt = front_pocket                                       # diagonal pocket on the front, edge to edge
        o = outline([(a + 9, .3), (half - .2, .3), (half - .2, rgt), (a + 9, l)], [1.5, r - .2, 2.2, 2.2], .5)
        g = lambda q: l + (rgt - l) * (q[:, 0] - a - 9) / (half - a - 9)
        hh = loop[(loop[:, 0] > a + 9) & (loop[:, 1] < g(loop) - .5)]
        sy = np.arange(r, l - 3, pitch)
        side = np.c_[np.full(len(sy), a + 9 + 2.6), sy]
        panel("fpocket", o, 1.15, [lin, e], z0=t + .04, warp=bend, stitch_d=3.1, holes=np.vstack([hh, side]), grid=2, seed=3)
        base = zt
        zt = lambda q: np.where((q[:, 0] > a + 9) & (q[:, 1] < g(q)), t + 1.15 - .16, t - .18)
        stitches("st_side", [side], lambda q: np.full(len(q), t + 1.0), th, warp=bend, dia=.64)
    stitches("st_cover", [loop], zt, th, warp=bend, dia=.64)
    # interior: lining plus stepped card slots on both halves
    for sgn in (1, -1):
        x0, x1 = a + 4.5, half - .3
        hts = [H - .3] + list(slots)
        z = 0.05
        for i, ht in enumerate(hts):
            pts = [(x0, .3), (x1, .3), (x1, ht), (x0, ht)]
            rad = [1.5, r - .3, r - .3 if i == 0 else 1.6, 1.5]
            if sgn < 0:
                pts = [(-x, y) for x, y in pts][::-1]; rad = rad[::-1]
            tk = .95
            inner = loop.copy(); inner[:, 0] *= -1
            nxt = hts[i + 1] if i + 1 < len(hts) else 0
            hh = inner[(np.sign(inner[:, 0]) == sgn) & (np.abs(inner[:, 0]) > x0) & (inner[:, 1] < ht - .5) & (inner[:, 1] > nxt - 2)]
            panel(f"in{sgn}{i}", outline(pts, rad, .6), tk, [lin, e], z0=z, warp=flip, stitch_d=3.0, holes=hh, grid=2.5, seed=5 + i + sgn)
            if i < len(cards) and cards[i] and sgn > 0:
                col, up = cards[i]
                m = plain(f"cd{i}", col, rough=.35, coat=.3)
                cw = min(CARD_W, x1 - x0 - 7)
                c = rrect(cw, CARD_H, 3.2, .8, cx=(x0 + x1) / 2, cy=hts[i + 1] + up - CARD_H / 2)
                panel(f"cd{i}", c, .7, [m, m], z0=z + tk + .03, warp=flip, edge_mat=False, re=.12, grid=9)
                z += .75
            z += tk + .06
        q = lambda p, hts=hts: np.array([.05 + sum(.95 + .06 for h in hts if y < h) - .06 - .16 for y in p[:, 1]])
        il = loop.copy(); il[:, 0] *= -1; il = il[::-1]
        keep = (np.sign(il[:, 0]) == sgn) & (np.abs(il[:, 0]) > x0)
        run = il[keep]
        brk = np.where(np.linalg.norm(np.diff(run, axis=0), axis=1) > pitch * 1.6)[0] + 1
        stitches(f"st_in{sgn}", [s for s in np.split(run, brk) if len(s) > 1], q, th, warp=flip, dia=.6)
        if passport and sgn > 0:
            m = plain("pass", "#2a2630", rough=.55, spec=.3); pg = plain("pages", "#e7dfcf", rough=.8)
            for nm, mm, zz, tk2, gr in (("pcov1", m, z + .1, .6, 0), ("ppages", pg, z + .75, 2.2, 1.2), ("pcov2", m, z + 3.0, .6, 0)):
                o = outline([(a + 7 + gr * 0, 8 + gr), (a + 7 + 88 - gr, 8 + gr), (a + 7 + 88 - gr, 8 + 125 - gr), (a + 7, 8 + 125 - gr)], [.5, 4, 4, .5], 1)
                panel(nm, o, tk2, [mm, mm], z0=zz, warp=flip, edge_mat=False, re=.2, grid=12)
    return dict(W=W, H=H)


def bifold(finish="espresso", alpha=50, cards=True):
    return book(finish, 112.0, 92.0, 1.35, alpha, [66.0, 50.0, 34.0], (90.0, 15.5, 14.0, 0),
                cards=[(CARD_IVORY, 9), (CARD_STONE, 8)] if cards else ())


def passport_cover(finish="forest", alpha=42):
    return book(finish, 103.0, 142.0, 1.35, alpha, [118.0], (82.0, 18.0, 16.0, 0) if False else None,
                front_pocket=(96.0, 74.0), passport=True, pitch=3.6)


# --------------------------------------------------------------------------
# Zip pouch
# --------------------------------------------------------------------------
def zip_pouch(finish="oxblood"):
    e, th, br = common()
    W, H, t, r = 188.0, 128.0, 1.5, 13.0
    lea = leather("zp_" + finish, FINISH[finish], stamp=(W / 2 - 26, 20, 17, 0))
    lea2 = leather("zp2_" + finish, FINISH[finish])
    tape = plain("tape", "#2b211b", rough=.9, spec=.1, weave=1.1)
    zy, gap, P = 98.0, 9.0, 9.5

    def bulge(x, y):
        return (1 - np.clip(np.abs(x) / (W / 2 - 7), 0, 1) ** 2.6) * smooth(4, 48, y) * (1 - .82 * smooth(70, H - 5, y))

    front = lambda V: stand(np.c_[V[:, 0], V[:, 1], V[:, 2] + P * bulge(V[:, 0], V[:, 1])])
    back = lambda V: stand(np.c_[V[:, 0], V[:, 1], V[:, 2] - P * .7 * bulge(V[:, 0], V[:, 1])])
    d, pitch = 3.6, 3.6
    full = outline([(-W / 2, 0), (W / 2, 0), (W / 2, H), (-W / 2, H)], r, .55)
    perim = Freeform(full.ring(d), pitch).pts
    panel("back", full, t, [lea2, e], z0=-t - .05, warp=back, stitch_d=d, holes=perim, grid=2.5, seed=2)
    lo = outline([(-W / 2, 0), (W / 2, 0), (W / 2, zy - gap / 2), (-W / 2, zy - gap / 2)], [r, r, 1.5, 1.5], .55)
    hi = outline([(-W / 2, zy + gap / 2), (W / 2, zy + gap / 2), (W / 2, H), (-W / 2, H)], [1.5, 1.5, r, r], .55)
    xs = np.linspace(-W / 2 + 7, W / 2 - 7, int((W - 14) / pitch) + 1)
    zl, zh = np.c_[xs, np.full(len(xs), zy - gap / 2 - 2.0)], np.c_[xs, np.full(len(xs), zy + gap / 2 + 2.0)]
    inl, inh = perim[perim[:, 1] < zy - gap / 2 - .6], perim[perim[:, 1] > zy + gap / 2 + .6]
    panel("front", lo, t, [lea, e], z0=.75, warp=front, stitch_d=d, holes=inl, grid=1.8, seed=0)
    panel("frontTop", hi, t, [lea2, e], z0=.75, warp=front, stitch_d=d, holes=inh, grid=2.5, seed=4)
    zt = lambda q: np.full(len(q), .75 + t - .16)
    P2 = np.vstack([perim, perim[:1]])
    j = int(np.argmin(np.abs(P2[:-1, 0]) + P2[:-1, 1]))            # start at bottom centre
    P2 = np.vstack([P2[:-1][j:], P2[:-1][:j + 1]])
    gapmask = np.abs(P2[:, 1] - zy) < gap / 2 + .6
    runs, cur = [], []
    for q, g in zip(P2, gapmask):
        if g:
            if len(cur) > 1: runs.append(np.array(cur))
            cur = []
        else: cur.append(q)
    runs.append(np.array(cur))
    stitches("st_perim", runs, zt, th, warp=front, dia=.66)
    stitches("st_zip", [zl, zh], lambda q: np.full(len(q), .75 + t - .02), th, warp=front, dia=.58)
    loc = zipper(-W / 2 + 4, W / 2 - 4, zy, .02, front, -W / 2 + 34, br, tape)
    puller(loc, e, th, lea2, br, length=36, w=11)
    return dict(W=W, H=H)


# --------------------------------------------------------------------------
# Straps on edge: keyring and belt
# --------------------------------------------------------------------------
def on_edge(path, w, lift=None):
    """Flat strap space (u along, v across, n out) standing on its edge along a plan path."""
    def f(V):
        V = np.asarray(V, float)
        p = path.at(V[:, 0], V[:, 2])
        z = V[:, 1] + w / 2
        if lift:
            z = z + lift[0] * smooth(path.length - lift[1], path.length - 10, V[:, 0])
        return np.c_[p[:, 0], p[:, 1], z]
    return f


def split_ring(centre, r, wire, br, tilt=0.0, yaw=0.0, turns=2.0):
    a = np.linspace(0, 2 * math.pi * turns, int(150 * turns))
    z = (a / (2 * math.pi) - turns / 2) * wire * 2.02
    P = np.c_[r * np.cos(a), r * np.sin(a), z]
    c, s = math.cos(tilt), math.sin(tilt)
    P = P @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    c, s = math.cos(yaw), math.sin(yaw)
    P = P @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    return tube("ring", P + centre, wire, br, nt=18)


def key(pos, yaw, mat, L=52):
    """Plain, unbranded key lying flat."""
    a = np.linspace(math.radians(24), math.radians(336), 60)
    head = np.c_[11.5 * np.cos(a), 11.5 * np.sin(a)]
    top = [(L - 10, 4.2), (L - 4, 1.2), (L, -.6)]
    cuts = [(L - 6, -4.2), (L - 10, -1.6), (L - 14, -4.0), (L - 18, -1.2), (L - 22, -4.2), (L - 27, -4.4), (13, -4.4)]
    poly = np.vstack([[(12.5, 4.4)], head[0:0], top[::1]])
    pts = np.vstack([head, [(13, -4.4)], cuts[::-1][1:], [(L, -.6), (L - 4, 1.8), (L - 9, 4.4), (13, 4.4)]])
    o = Freeform(pts, .5)
    c, s = math.cos(yaw), math.sin(yaw)

    def wp(V):
        return np.c_[V[:, 0] * c - V[:, 1] * s + pos[0], V[:, 0] * s + V[:, 1] * c + pos[1], V[:, 2] + pos[2]]
    panel("key", o, 2.0, [mat, mat], warp=wp, edge_mat=False, re=.3, grid=3)


def keyring(finish="tan", keys=False):
    e, th, br = common()
    w, t = 17.0, 1.7
    lea = leather("kr_" + finish, FINISH[finish], stamp=(150.0, 0.0, 12.0, 0))
    lea2 = leather("kr2_" + finish, FINISH[finish])
    # plan path of the strap: neck -> teardrop loop -> neck, traversed so that n points outwards
    neck, L, B = 26.0, 92.0, 25.0
    a = np.linspace(0, 1, 160)
    ang = -math.pi + 2 * math.pi * a
    X = neck + (L - neck) * (0.5 + 0.5 * np.cos(ang)) ** 0.86
    Y = B * np.sin(ang) * (0.5 + 0.5 * np.cos(ang)) ** 0.42 * 1.12
    lp = np.c_[X, Y + np.sign(ang) * 1.0]
    pts = np.vstack([[(0, -1.0)], [(neck * .6, -1.0)], lp[4:-4], [(neck * .6, 1.0)], [(0, 1.0)]])
    pts = resample(pts, 1.2)
    for _ in range(14):
        pts[1:-1] = (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4
    path = Path(pts)
    f = on_edge(path, w)
    LL = path.length
    d, pitch = 2.7, 3.2
    out = outline([(-8, -w / 2), (LL + 8, -w / 2), (LL + 8, w / 2), (-8, w / 2)], 4.0, .5)
    us = np.arange(2, LL - 1, pitch)
    rows = [np.c_[us, np.full(len(us), s * (w / 2 - d))] for s in (-1, 1)]
    panel("strap", out, t, [lea, e], z0=-t / 2, warp=f, stitch_d=d, holes=np.vstack(rows), grid=1.4)
    stitches("st_strap", rows, lambda q: np.full(len(q), t / 2 - .16), th, warp=f, dia=.62)
    # stud through the neck, eyelet for the ring
    pn = path.at(np.array([14.0]), np.array([t / 2]))[0]
    for s, nm in ((14.0, "studA"), (LL - 14.0, "studB")):
        p = path.at(np.array([s]), np.array([t / 2]))[0]; q = path.at(np.array([s]), np.array([t / 2 + 1]))[0]
        rivet(nm, (p[0], p[1], w / 2), (q[0] - p[0], q[1] - p[1], 0), br, r=3.9, h=1.7)
    for s in (-1, 1):
        th_ = np.linspace(0, 2 * math.pi, 40, endpoint=False)
        tube(f"eye{s}", np.c_[-1.0 + 3.0 * np.cos(th_), np.full(40, s * (1.0 + t / 2 + .1)), w / 2 + 3.0 * np.sin(th_)], .95, br, closed=True)
    split_ring(np.array([-15.6, 0.0, 5.6]), 14.6, .95, br, tilt=math.radians(-11))
    if keys:
        st = brass("steel", "#b9b2a6", .28)
        key((-34, -6, 1.2), math.radians(196), br)
        key((-30, 9, 3.4), math.radians(158), st, L=48)
    return dict(W=110, H=w)


def buckle(f, u, t, w, br, e, th, lea):
    """Brass D-frame, prong, turned-back leather and keeper, built in strap space at u."""
    hw = w / 2 + 4.6
    o = Outline([(0, -hw), (30, -hw), (30, hw), (0, hw)], [2.5, 12, 12, 2.5], .8).pts + (u, 0)
    P = np.c_[o, np.full(len(o), 0.9)]
    n = inward_normals(o)
    sec = section(4.7, 3.9, 1.75)
    A = np.c_[-n, np.zeros(len(n))]; Bv = np.tile([0, 0, 1.0], (len(n), 1))
    V = [P[i] + np.outer(sec[:, 0], A[i]) + np.outer(sec[:, 1], Bv[i]) for i in range(len(P))]
    k = len(sec); m = len(P)
    F = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % m) * k + (j + 1) % k, ((i + 1) % m) * k + j) for i in range(m) for j in range(k)]
    make_mesh("buckle", f(np.vstack(V)), F, br)
    q = np.linspace(0, 1, 30)
    tube("prong", f(np.c_[u - 2 + 34.0 * q, 0 * q, 3.4 + 1.5 * np.sin(q * math.pi) - 0.3 * q]), 1.65, br, nt=18)
    s = np.linspace(-hw + 5, hw - 5, 8)
    # leather turned over the bar
    ow = w - .2
    o2 = outline([(u - 34, -ow / 2), (u + .5, -ow / 2), (u + .5, ow / 2), (u - 34, ow / 2)], [1.2, 3, 3, 1.2], .5)
    xs = np.arange(-w / 2 + 3.0, w / 2 - 2.6, 3.2)
    cols = [np.c_[np.full(len(xs), u - 34 + 2.8), xs], np.c_[np.full(len(xs), u - 11), xs]]
    panel("turn", o2, 1.7, [lea, e], z0=t + .05, warp=f, stitch_d=2.8, holes=np.vstack(cols), grid=2, seed=8)
    stitches("st_turn", cols, lambda p: np.full(len(p), t + 1.7 - .12), th, warp=f, dia=.7)
    # keeper loop
    kw = 13.0
    o3 = outline([(u - 55, -w / 2 - 3.4), (u - 55 + kw, -w / 2 - 3.4), (u - 55 + kw, w / 2 + 3.4), (u - 55, w / 2 + 3.4)], 1.6, .5)
    ys = np.arange(-w / 2, w / 2 + .1, 3.3)
    kc = [np.c_[np.full(len(ys), u - 55 + g), ys] for g in (2.4, kw - 2.4)]
    crown = lambda V: f(np.c_[V[:, 0], V[:, 1], V[:, 2] - 4.0 * smooth(w / 2 - 1.5, w / 2 + 3.4, np.abs(V[:, 1])) + 1.0])
    panel("keeper", o3, 1.7, [lea, e], z0=t + 2.2, warp=crown, stitch_d=2.4, holes=np.vstack(kc), grid=1.5, seed=9)
    stitches("st_keep", kc, lambda p: np.full(len(p), t + 2.2 + 1.7 - .12), th, warp=crown, dia=.7)


BELT = {"cognac": ("black", "cognac"), "espresso": ("black", "espresso")}


def belt(finish="cognac", pose="coil"):
    """Reversible: outer face one leather, inner face the other."""
    e, th, br = common()
    outer, inner = BELT[finish]
    w, t = 34.0, 1.9
    A = leather("bA", FINISH[outer], grain=1.2); B = leather("bB", FINISH[inner], grain=1.2)
    if pose == "coil":
        turns, r0, pitch_r = 2.35, 37.0, 6.6
        a1 = math.radians(-90 + 6)
        a = np.linspace(a1 - 2 * math.pi * turns, a1, 700)
        r = r0 + pitch_r * (a - a[0]) / (2 * math.pi) + 3.0 * np.exp(-(a - a[0]) / 1.1) * -1
        pts = np.c_[r * np.cos(a), r * np.sin(a)]
        tdir = np.array([-math.sin(a1), math.cos(a1)])
        tail = pts[-1] + np.outer(np.linspace(1, 46, 40), tdir)
        pts = resample(np.vstack([pts, tail]), 1.2)
    else:                                                          # a loose S: both faces at once
        q = np.linspace(0, 1, 500)
        pts = np.c_[-118 + 236 * q, 34 * np.sin(q * 2 * math.pi * 1.25 + .3) * (0.65 + .5 * q)]
        pts = resample(pts, 1.2)
    path = Path(pts, 6)
    if pose == "turn":
        path = Path(np.c_[np.linspace(0, 460, 380), np.zeros(380)], 0)
    f = on_edge(path, w, (7.6, 150.0) if pose == 'coil' else None)
    L = path.length
    if pose == "turn":                                             # flat, then half a turn, then flat again
        def f(V):
            u, v, n = np.asarray(V, float).T
            ph = math.pi * smooth(130, 330, u)
            y, z = v * np.cos(ph) + n * np.sin(ph), -v * np.sin(ph) + n * np.cos(ph)
            return np.c_[u - 230, y + 26 * np.sin((u - 60) / 150), z + t + .1 + (w / 2 + 1) * np.sin(ph) ** 1.0]
    d, pitch = 3.4, 3.9
    tip = outline([(-13, 0), (4, -w / 2), (L, -w / 2), (L, w / 2), (4, w / 2)], [5, 14, .8, .8, 14], .6)
    us = np.arange(12, L - 36, pitch)
    rows = [np.c_[us, np.full(len(us), s * (w / 2 - d))] for s in (-1, 1)]
    panel("outer", tip, t, [A, e], z0=.03, warp=f, stitch_d=d, holes=np.vstack(rows), grid=2.2)
    g = lambda V: f(np.c_[V[:, 0], -V[:, 1], -V[:, 2]])
    panel("inner", tip, t, [B, e], z0=.03, warp=g, stitch_d=d, holes=np.vstack(rows), grid=2.2, seed=4)
    stitches("st_out", rows, lambda q: np.full(len(q), t - .14), th, warp=f, dia=.78)
    stitches("st_in", rows, lambda q: np.full(len(q), t - .14), th, warp=g, dia=.78)
    hole = plain("hole", "#0b0908", rough=.9, spec=.1)
    for i in range(5):
        u = 34 + 24 * i
        c = np.linspace(0, 2 * math.pi, 28, endpoint=False)
        for wp in (f, g):
            V = np.vstack([np.c_[u + 2.1 * np.cos(c), 2.1 * np.sin(c), np.full(28, t + .05)], [[u, 0, t + .05]]])
            make_mesh("hole", wp(V), [(28, j, (j + 1) % 28) for j in range(28)], hole)
    if pose == "coil":
        buckle(f, L, t, w, br, e, th, A)
    return dict(W=150, H=w)


# --------------------------------------------------------------------------
# Bags: one body strip wrapped round a profile, two gusseted ends
# --------------------------------------------------------------------------
def slack(x, s, amp, seed):
    r = np.random.default_rng(seed)
    z = 0
    for k in range(5):
        fx, fs, p = r.uniform(.010, .026), r.uniform(.010, .030), r.uniform(0, 6.3)
        z = z + np.sin(x * fx + s * fs * r.choice([-1, 1]) + p)
    return amp * z / 5


def bag(finish, W, prof_pts, prof_r, t, grain, sl_amp, zgap, pitch, dia, base_h=None, straps=None, seed=1, zip_tooth=1.25, stamp=None, hide="pebble"):
    e, th, br = common()
    top = prof_pts[0][1]
    path = Path(fillet_open(prof_pts, prof_r, 1.5), 5)
    L = path.length
    lea = leather("bag_" + finish, FINISH[finish], grain=grain, hide=hide, stamp=stamp)
    lea2 = leather("bag2_" + finish, FINISH[finish], grain=grain, hide=hide)
    tape = plain("tape", "#2b211b", rough=.9, spec=.1, weave=1.3)
    yc = top * .45

    def wrap(V, k=1.0):
        x, s, n = np.asarray(V, float).T
        q = np.clip(np.abs(x) / (W / 2), 0, 1.2)
        p = path.at(s, n)
        fade = (1 - q ** 6).clip(0, 1)
        up = smooth(12, top * .5, p[:, 1])
        sl = slack(x, s, sl_amp, seed) * fade * up
        nn = path.at(s, n + sl)
        f = 1 - .035 * q ** 5
        sag = -.028 * top * np.cos(np.clip(x / W, -.5, .5) * math.pi) * smooth(top * .72, top, nn[:, 1])   # the top dips between the ends
        return np.c_[x, -(nn[:, 0] * f), yc + (nn[:, 1] - yc) * f + sag - (yc - yc * f) * 0]
    d = 4.2 if W < 300 else 6.0
    body = outline([(-W / 2, 0), (W / 2, 0), (W / 2, L), (-W / 2, L)], 1.0, 1.0 if W < 300 else 1.6)
    xs = np.linspace(-W / 2 + 10, W / 2 - 10, int((W - 20) / pitch) + 1)
    ss = np.linspace(8, L - 8, int((L - 16) / pitch) + 1)
    zr = [np.c_[xs, np.full(len(xs), 3.4)], np.c_[xs, np.full(len(xs), L - 3.4)]]
    er = [np.c_[np.full(len(ss), sg * (W / 2 - d)), ss] for sg in (-1, 1)]
    panel("body", body, t, [lea, e], warp=wrap, stitch_d=d, holes=np.vstack(er), grid=4 if W < 300 else 6, wide=[14, 24])
    zt = lambda q: np.full(len(q), t - .12)
    stitches("st_zip", zr, zt, th, warp=wrap, dia=dia)
    stitches("st_end", er, zt, th, warp=wrap, dia=dia)
    # gusset ends with the warm raw edge standing proud of the seam
    closed = np.vstack([path.p])
    cap = Freeform(closed, 1.2 if W < 300 else 2.0)
    f_end = 1 - .035
    for sg in (-1, 1):
        def capw(V, sg=sg):
            dd = cKDTree(cap.pts).query(V[:, :2])[0]
            puff = (4.5 if W < 300 else 10) * (1 - np.exp(-dd / (16 if W < 300 else 40)))
            dep, y = V[:, 0] * f_end, yc + (V[:, 1] - yc) * f_end
            # cap plane: (depth, height) seen from outside; keep faces outward
            return np.c_[sg * (W / 2 - 1.5 + V[:, 2] + puff), -dep, y]
        ob = panel(f"cap{sg}", cap, t, [lea2, e], warp=capw, grid=5 if W < 300 else 8, edge_mat=False, seed=6 + sg)
        if sg > 0:
            pass
        else:
            ob.data.flip_normals()
        n = len(cap.pts)
        nn = -cap.n
        ctr = np.c_[np.full(n, sg * (W / 2 - 1.2)), -(cap.pts[:, 0] + nn[:, 0] * 2.0) * f_end, yc + (cap.pts[:, 1] + nn[:, 1] * 2.0 - yc) * f_end]
        sec = section(3.6 if W < 300 else 5.2, 5.0 if W < 300 else 7.4, 1.5)
        sweep(f"ridge{sg}", ctr, np.tile([1.0, 0, 0], (n, 1)), np.c_[np.zeros(n), -nn[:, 0], nn[:, 1]], sec, e, closed=True)
    # zip in the top opening
    zy = top + .2

    def zw(V):
        x, y, z = np.asarray(V, float).T
        sag = -.028 * top * np.cos(np.clip(x / W, -.5, .5) * math.pi)
        f = 1 - .035 * np.clip(np.abs(x) / (W / 2), 0, 1.2) ** 5
        return np.c_[x, -y, yc + (zy + z - 1.6 - yc) * f + sag]
    zipper(-W / 2 + 6, W / 2 - 6, 0, 0, zw, -W / 2 + (30 if W < 300 else 74), br, tape, tape_w=zgap + 7, tooth=zip_tooth)
    zloc = lambda V: zw(np.asarray(V) * zip_tooth + (-W / 2 + (30 if W < 300 else 74), 0, 1.6))
    puller(zloc, e, th, lea2, br, length=34, w=11, ang=-62 if W < 300 else -74, lift=3.0)
    return dict(path=path, wrap=wrap, L=L, e=e, th=th, br=br, lea=lea, lea2=lea2, W=W, H=top, t=t, zw=zw)


def overlay(b, name, x0, x1, s0, s1, r, lift, tk, pitch, dia, d=4.0, seed=20, mats=None, step=1.0):
    out = outline([(x0, s0), (x1, s0), (x1, s1), (x0, s1)], r, step)
    ring = Freeform(out.ring(d), pitch).pts
    panel(name, out, tk, mats or [b["lea2"], b["e"]], z0=b["t"] + lift, warp=b["wrap"], stitch_d=d, holes=ring, grid=5, seed=seed)
    stitches("st_" + name, [np.vstack([ring, ring[:1]])], lambda q: np.full(len(q), b["t"] + lift + tk - .12), b["th"], warp=b["wrap"], dia=dia)


def wash_bag(finish="espresso"):
    W, H, D = 246.0, 138.0, 112.0
    pts = [(-7.5, H), (-D / 2 + 9, H - 20), (-D / 2, 0), (D / 2, 0), (D / 2 - 9, H - 20), (7.5, H)]
    path = Path(fillet_open(pts, [30, 15, 15, 30], 1.5), 5)
    b = bag(finish, W, pts, [30, 15, 15, 30], 1.9, 0.9, 2.2, 15, 4.4, .85, stamp=(W / 2 - 40, path.length - 126, 22, 0))
    e, th, br = b["e"], b["th"], b["br"]
    # carry strap on the end, from gusset top to mid-gusset
    w, t = 20.0, 2.6
    u = np.linspace(0, math.pi, 90)
    y0, y1 = 96.0, 40.0
    c = np.c_[W / 2 + 4 + 26 * np.sin(u) ** .8, (y0 + y1) / 2 + (y0 - y1) / 2 * np.cos(u)]
    c = np.vstack([[(W / 2 + 3.6, y0 + 16)], [(W / 2 + 3.8, y0 + 5)], c[4:-4], [(W / 2 + 3.8, y1 - 5)], [(W / 2 + 3.6, y1 - 16)]])
    c = resample(c, 1.5)
    for _ in range(10): c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
    p = Path(c[::-1], 5)

    def sw(V):
        q = p.at(V[:, 0], V[:, 2])
        return np.c_[q[:, 0], V[:, 1], q[:, 1]]
    o = outline([(0, -w / 2), (p.length, -w / 2), (p.length, w / 2), (0, w / 2)], 4, .7)
    us = np.arange(5, p.length - 4, 4.2)
    rows = [np.c_[us, np.full(len(us), s * (w / 2 - 3.2))] for s in (-1, 1)]
    panel("grab", o, t, [b["lea2"], e], warp=sw, stitch_d=3.2, holes=np.vstack(rows), grid=3, seed=31)
    stitches("st_grab", rows, lambda q: np.full(len(q), t - .12), th, warp=sw, dia=.8)
    for s in (9.0, p.length - 9.0):
        a0, a1 = p.at(np.array([s]), np.array([t]))[0], p.at(np.array([s]), np.array([t + 1]))[0]
        rivet("riv", (a0[0], 0, a0[1]), (a1[0] - a0[0], 0, a1[1] - a0[1]), br, r=4.0, h=1.9)
    return b


def weekender(finish="cognac"):
    W, H, D = 500.0, 268.0, 228.0
    pts = [(-13, H), (-D / 2 + 26, H - 34), (-D / 2, 0), (D / 2, 0), (D / 2 - 26, H - 34), (13, H)]
    path = Path(fillet_open(pts, [74, 26, 26, 74], 1.5), 5)
    b = bag(finish, W, pts, [74, 26, 26, 74], 2.6, 1.25, 7.0, 26, 6.6, 1.35, zip_tooth=1.9, seed=3)
    e, th, br, L = b["e"], b["th"], b["br"], b["L"]
    hf, hb = b["path"].s_at_y(86, True), b["path"].s_at_y(86, False)
    overlay(b, "base", -W / 2 + 7, W / 2 - 7, hb, hf, 4, .1, 2.4, 6.6, 1.35, d=5.5, seed=20, step=1.6)
    sx, sw = 104.0, 34.0
    yt = 176.0
    s1, s0 = b["path"].s_at_y(yt, True), b["path"].s_at_y(yt, False)
    for sg in (-1, 1):
        overlay(b, f"strap{sg}", sg * sx - sw / 2, sg * sx + sw / 2, s0, s1, 5, 2.7, 2.6, 6.0, 1.3, d=5.0, seed=24 + sg)
    for side in (1, -1):
        s_t = s1 if side > 0 else s0
        for sg in (-1, 1):
            q = b["wrap"](np.array([[sg * sx, s_t - side * 11, 7.9], [sg * sx, s_t - side * 11, 8.9]]))
            rivet("rv", q[0], q[1] - q[0], br, r=5.2, h=2.6)
            q = b["wrap"](np.array([[sg * sx, s_t - side * 88, 7.9], [sg * sx, s_t - side * 88, 8.9]]))
            rivet("rv", q[0], q[1] - q[0], br, r=5.2, h=2.6)
            # brass rectangle ring at the strap head
            c = b["wrap"](np.array([[sg * sx, s_t + side * 5, 10.0]]))[0]
            r = Outline([(-20, -9), (20, -9), (20, 9), (-20, 9)], 5, 1.2).pts
            tube("dee", np.c_[c[0] + r[:, 0], np.full(len(r), c[1]), c[2] + 4 + r[:, 1]], 2.5, br, closed=True)
        # rolled handle
        base = b["wrap"](np.array([[0, s_t, 10.0]]))[0]
        u = np.linspace(0, math.pi, 120)
        hx = -sx * np.sign(np.cos(u)) * np.abs(np.cos(u)) ** .62
        hz = yt + 18 + 172 * np.sin(u) ** .74
        lean = (hz - yt) / 190
        hy = base[1] + side * -1 * (-4 + 18 * np.sin(lean * math.pi) ** 1 - 20 * lean) if side > 0 else base[1] + (4 - 34 * lean)
        P = resample(np.c_[hx, hy, hz], 3)
        for _ in range(12): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        ob = tube(f"handle{side}", P, 7.2, b["lea2"], nt=28)
        for idx in (0, len(P) - 1):                               # leather cuffs over the ring
            q = P[:10] if idx == 0 else P[-10:]
            tube("cuff", q, 9.6, b["lea2"], nt=28)
            tube("cuffe", (q[-2:] if idx == 0 else q[:2]) , 9.9, e, nt=28)
    # end tab with brass ring
    for sg in (-1, 1):
        x = sg * (W / 2 + 10)
        a = np.linspace(0, 2 * math.pi, 48, endpoint=False)
        tube("side", np.c_[np.full(48, x + sg * 4), 15 * np.cos(a), 176 + 15 * np.sin(a)], 2.4, br, closed=True)
        o = outline([(-13, 178), (13, 178), (13, 226), (-13, 226)], 4, .8)
        rg = Freeform(o.ring(4), 5.6).pts
        cw = lambda V, sg=sg: np.c_[sg * (W / 2 + 4.6 + V[:, 2] + 4.4 * smooth(222, 188, V[:, 1]) * 1.0), sg * V[:, 0], V[:, 1]]
        panel("tab", o, 2.6, [b["lea2"], e], warp=cw, stitch_d=4, holes=rg, grid=3, seed=40)
        stitches("st_tab", [np.vstack([rg, rg[:1]])], lambda q: np.full(len(q), 2.45), th, warp=cw, dia=1.2)
    return b


BUILD = {
    "fold-cardholder": cardholder, "classic-bifold": bifold, "zip-pouch": zip_pouch, "loop-keyring": keyring,
    "reversible-belt": belt, "passport-cover": passport_cover, "travel-wash-bag": wash_bag, "weekender": weekender,
}
