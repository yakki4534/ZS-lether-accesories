"""Darkroom: cleans Cycles output and writes web images.
 - alpha noise in out-of-focus edges is smoothed, crisp edges are left alone
 - catcher shadows are warmed, and faded where the set is still dark"""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

INK, IVORY = (0x15, 0x14, 0x12), (0xF6, 0xF3, 0xED)
STOPS = [(0, INK), (.34, (0x3a, 0x28, 0x1f)), (.68, (0xb9, 0x9c, 0x7c)), (1, IVORY)]   # studio -> leather -> daylight


def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def ground(p):
    """Page colour behind the film at stage position p."""
    d = ss(.55, .78, p)
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if d <= b:
            t = (d - a) / (b - a)
            return tuple(round(x + (y - x) * t) for x, y in zip(ca, cb))
    return IVORY


def load(path):
    return np.asarray(Image.open(path).convert("RGBA")).astype(np.float32) / 255


def clean(im, shadow=1.0, tint=(0x3a, 0x26, 0x1a), strength=.80, vignette=False, foot=False):
    a = im[..., 3:4]
    q = max(1.0, max(im.shape[:2]) / 1100) if vignette else 1.0        # filter widths were set on 1100 px pictures
    pm = np.concatenate([im[..., :3] * a, a], -1)
    gy, gx = np.gradient(ndi.gaussian_filter(a[..., 0], 2.0 * q))
    step = ndi.maximum_filter(a[..., 0], round(13 * q)) - ndi.minimum_filter(a[..., 0], round(13 * q))   # an edge against its own shadow is a smaller step
    peak = ndi.maximum_filter(np.hypot(gx, gy) * q / np.maximum(step, .06), round(13 * q))         # how sharp is the nearest outline?
    edge = ndi.gaussian_filter(a[..., 0], 2.6 * q)
    edge = (edge > .012) & (edge < .988)
    for sigma, lo, hi in ((1.3, .150, .180), (2.8, .085, .125)):    # light touch on nearly sharp edges, more on soft ones
        w = np.clip((hi - peak) / (hi - lo), 0, 1) * edge
        w = ndi.gaussian_filter(w.astype(np.float32), 1.5)[..., None]
        pm = pm * (1 - w) + ndi.gaussian_filter(pm, (sigma * q, sigma * q, 0)) * w
    a = pm[..., 3:4]
    rgb = pm[..., :3] / np.maximum(a, 1e-4)
    lum = rgb.max(-1, keepdims=True)
    sh = np.clip(1 - lum / .10, 0, 1) * np.clip((.992 - a) / .06, 0, 1)   # catcher shadow: black and not solid
    t = np.array(tint, np.float32) / 255
    rgb = rgb * (1 - sh) + np.maximum(rgb, t) * sh
    k = shadow * strength
    if vignette:                                                   # shadows must die before the frame does
        h, wd = a.shape[:2]
        y, x = np.mgrid[0:h, 0:wd]
        e = np.minimum(np.minimum(x, wd - 1 - x) / wd, np.minimum(y, h - 1 - y) / h)
        f = np.clip(e / .22, 0, 1)[..., None]
        k = k * f * f * (3 - 2 * f)
    if foot:                                                       # film frames can be shown smaller than the stage
        h = a.shape[0]
        f = np.clip((h - 1 - np.arange(h)) / h / .24, 0, 1)[:, None, None]
        k = k * f * f * (3 - 2 * f)
    a2 = np.where(sh > 0, a * (1 - sh * (1 - k)), a)
    a2 = a2 * (1 - sh) + np.maximum(a2 - .030, 0) / .970 * sh          # let the wide ambient veil go, keep the contact shadow
    a2 = np.where(a2 < .008, 0, a2)
    return np.concatenate([np.clip(rgb, 0, 1), np.clip(a2, 0, 1)], -1)


DEEP = {"espresso": 1.17, "black": 1.13, "chestnut": 1.08, "navy": 1.08, "forest": 1.06, "oxblood": 1.06}   # dark leathers print a little deeper


def grade(im, contrast=.16, sat=1.10, deep=1.0):
    """A gentle print curve on the object only; shadows on the page are left alone."""
    rgb, a = im[..., :3], im[..., 3:4]
    if deep != 1.0:
        rgb = np.maximum(rgb, 1e-5) ** (1 + (deep - 1) * np.clip((a - .90) / .10, 0, 1))
    y = rgb @ np.array([.2126, .7152, .0722], np.float32)
    y2 = y + contrast * np.sin(2 * np.pi * np.clip(y, 0, 1)) * -.30
    k = (y2 / np.maximum(y, 1e-4))[..., None]
    out = np.clip(rgb * k, 0, 1)
    m = (out @ np.array([.2126, .7152, .0722], np.float32))[..., None]
    out = np.clip(m + (out - m) * sat, 0, 1)
    solid = np.clip((a - .90) / .10, 0, 1)
    return np.concatenate([rgb * (1 - solid) + out * solid, a], -1)


def pil(im):
    return Image.fromarray((im * 255 + .5).astype(np.uint8), "RGBA")


def over(im, bg):
    b = Image.new("RGBA", (im.shape[1], im.shape[0]), tuple(bg) + (255,))
    b.alpha_composite(pil(im))
    return b.convert("RGB")


def falloff(im, amount, black=False):
    """The studio light dies away towards the lower right, as a single low window would."""
    if amount <= 0:
        return im
    h, w = im.shape[:2]
    y, x = np.mgrid[0:h, 0:w]
    t = np.clip((x / w + .30 * y / h - .42) / .72, 0, 1)
    k = 1 - amount * (t * t * (3 - 2 * t))
    out = im.copy()
    gold = (1 - np.array([0, .05, .24], np.float32) * amount)                           # keep highlights golden, not pink
    if black:                                                                           # warm light turns black leather olive
        rgb = out[..., :3]
        lum = rgb.max(-1, keepdims=True)
        sat = 1 - rgb.min(-1, keepdims=True) / np.maximum(lum, 1e-4)
        leather = np.clip((.62 - lum) / .20, 0, 1) * np.clip((.62 - sat) / .15, 0, 1) * min(1, amount * 2.5)   # not thread, edge or card
        mean = rgb @ np.array([.3, .59, .11], np.float32)
        neutral = mean[..., None] * np.array([1.04, 1.0, .95], np.float32)
        out[..., :3] = (rgb * gold) * (1 - leather) + (rgb * .15 + neutral * .85) * leather
        gold = 1
    out[..., :3] *= k[..., None] * gold
    return out
