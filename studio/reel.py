"""The opening film as an Instagram Reel: 1080 x 1920, 30 pictures a second, no sound.
python reel.py FRAMES WORDS OUT.mp4 [seconds to look at, for a contact sheet]
FRAMES holds tall_<finish>_<number>.png from film.py; WORDS holds the sheets from reel_words.cjs.
It also needs the card's own frames: python film.py tall cognac FRAMES 750 1334 12 $(python reel.py card)"""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator
from develop import *
from timing import HERE, positions

W, H, FPS, LENGTH = 1080, 1920, 30, 12.6
FIN = os.environ.get("FIN", "cognac")
# when (seconds), where in the film: close to the edge quickly, along it slowly, then up and away to rest
CAMERA = PchipInterpolator(*zip((0, .055), (1.1, .093), (2.6, .20), (3.7, .285), (5.6, .41), (7.1, .54), (8.4, .665), (9.7, .81), (10.9, .90), (LENGTH, .90)))
# where in the film, how far down the picture sits: up in close views, to leave the words their place
DOWN = PchipInterpolator(*zip((0, 40), (.055, 30), (.093, -40), (.12, -120), (.24, -230), (.43, -230), (.54, -60), (.66, -10), (.81, 100), (.90, 110)))
# name: comes in, is all there, starts to leave, gone (seconds)
WORDS = {"open": (-1, -.5, 1.2, 1.65), "edge": (3.2, 3.9, 5.4, 6.0), "fold": (6.6, 7.2, 8.05, 8.5), "rest": (9.9, 10.6, 98, 99), "logo": (10.3, 11.0, 98, 99)}
GROUND = [(0, (0x15, 0x14, 0x12)), (.34, (0x3a, 0x28, 0x1f)), (.68, (0xb9, 0x9c, 0x7c)), (1, (0xf6, 0xf3, 0xed))]   # as in src/lib/film.ts
SHOT = positions("tall")
# The card drops in faster than the leather moves, so between two of the film's frames it would be seen twice. While it does, the Reel has a frame of its own for every picture.
CARD = [round(p, 5) for p in (float(CAMERA(n / FPS)) for n in range(round(LENGTH * FPS))) if .48 < p < .70]
FILES = sorted([(float(p), f"{i:03d}") for i, p in enumerate(SHOT) if not CARD[0] - .004 < p < CARD[-1] + .004] + [(p, f"p{p:.5f}") for p in CARD])
AT = np.array([p for p, _ in FILES])
TABLE = np.array(json.load(open(f"{HERE}/pace.json"))["tall"])
WARP = np.stack([np.interp(AT, TABLE[:, 0], TABLE[:, k]) for k in range(2, 8)], 1)
cv2.setNumThreads(1)


def ground(p):
    d = float(ss(.55, .78, p))
    return np.array([np.interp(d, [g[0] for g in GROUND], [g[1][c] for g in GROUND]) for c in range(3)], np.float32) / 255


@lru_cache(10)
def picture(i):
    """One frame of the film, graded as on the site, colour already multiplied by how solid it is."""
    p = AT[i]
    im = falloff(grade(clean(load(f"{sys.argv[1]}/tall_{FIN}_{FILES[i][1]}.png"), ss(.56, .78, p), foot=True), sat=1 + .1 * ss(.56, .78, p), deep=1 + (DEEP.get(FIN, 1.0) - 1) * ss(.56, .78, p)), .50 * (1 - ss(.55, .78, p)), FIN == "black")
    im = np.clip(im, 0, 1).astype(np.float32)
    im[..., :3] *= im[..., 3:]
    return im


@lru_cache(8)
def sheet(name):
    im = cv2.cvtColor(cv2.imread(f"{sys.argv[2]}/{name}.png", cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255
    im[..., :3] *= im[..., 3:]
    return im


def square(w):
    a, b, c, d, e, f = w
    return np.array([[a, c, e], [b, d, f], [0, 0, 1]])


def film(t):
    """The two frames around this moment, each carried to where the camera is now, dissolved into one another."""
    p = float(np.clip(CAMERA(np.clip(t, 0, LENGTH)), 0, .9))
    k = int(np.clip(np.searchsorted(AT, p, "right") - 1, 0, len(AT) - 2))
    share = float(np.clip((p - AT[k]) / (AT[k + 1] - AT[k]), 0, 1))
    now = square(WARP[k] + (WARP[k + 1] - WARP[k]) * share)
    near = 1 + .035 * float(ss(9.8, LENGTH + 1.5, t))             # never quite still while the logo is up
    place = np.array([[W * near, 0, W * (1 - near) / 2], [0, W * near * 1334 / 750, float(DOWN(p)) + 700 * (1 - near)], [0, 0, 1]])
    out = 0
    if CARD[0] < p < CARD[-1]:
        share = round(share)                                       # one frame at a time here, or the card's edge has a halo
    for i, s in ((k, 1 - share), (k + 1, share)):
        if s > .001:
            im = picture(i)
            h, w = im.shape[:2]
            m = place @ now @ np.linalg.inv(square(WARP[i])) @ np.diag([1 / w, 1 / h, 1])
            out = out + s * cv2.warpAffine(im, m[:2], (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    out = np.clip(out, 0, 1)
    return out[..., :3] + (1 - out[..., 3:]) * ground(p)


def moment(n):
    t = n / FPS
    im = sum(film(t + s / FPS) for s in (-.2, -.1, 0, .1, .2)) / 5       # half-open shutter: quick moves blur as a camera's would
    for name, (a, b, c, d) in WORDS.items():
        seen = float(ss(a, b, t) * (1 - ss(c, d, t)))
        if seen > .002:
            rise = 34 * (1 - float(ss(a, b + .3, t))) ** 2 - 22 * float(ss(c, d, t))
            s = cv2.warpAffine(sheet(name), np.float32([[1, 0, 0], [0, 1, rise]]), (W, H), flags=cv2.INTER_LINEAR) * seen
            im = im * (1 - s[..., 3:]) + s[..., :3]
    im = im * 255 + np.random.default_rng(n).normal(0, .55, (H, W, 1))   # a breath of grain, so dark tones do not band
    return np.clip(im + .5, 0, 255).astype(np.uint8)


def save(a):
    n, path = a
    cv2.imwrite(path, moment(n)[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1])


if __name__ == "__main__":
    if sys.argv[1] == "card":                                     
        sys.exit(print(",".join(f"p{p:.5f}" for p in CARD)))
    out = sys.argv[3]
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 4))) as ex:
        if len(sys.argv) > 4:
            list(ex.map(save, [(round(float(x) * FPS), f"{out}_{float(x):05.2f}.png") for x in sys.argv[4].split(",")]))
            sys.exit()
        with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(out))) as d:
            list(ex.map(save, [(n, f"{d}/{n:04d}.png") for n in range(round(LENGTH * FPS))], chunksize=12))
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{d}/%04d.png", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "15",
                            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", out], check=True)
