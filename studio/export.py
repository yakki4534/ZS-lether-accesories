"""Turns renders into web images. python export.py RENDER_DIR SITE_MEDIA_DIR [film|stills|scene] (only new or changed files)"""
import glob, os, re, sys
from concurrent.futures import ProcessPoolExecutor
from develop import *

COUNT = {"wide": 80, "tall": 68}   # frames in the film being exported


def save(im, path, q=80, size=None, alpha=85):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    p = pil(im)
    if size:
        p = p.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")
    p.save(path, "WEBP", quality=q, alpha_quality=alpha, method=5)


def over_dark(im):
    """These pictures fill their frame, so they need no transparency."""
    return im[..., :3] * im[..., 3:4] + np.array([0x15, 0x14, 0x12]) / 255 * (1 - im[..., 3:4])


def job(a):
    kind, src, dst, x = a
    if kind == "film":
        cut, i, fin = x
        p = .9 * i / (COUNT[cut] - 1)
        save(falloff(grade(clean(load(src), ss(.56, .78, p), foot=True), sat=1 + .1 * ss(.56, .78, p), deep=1 + (DEEP.get(fin, 1.0) - 1) * ss(.56, .78, p)), .50 * (1 - ss(.55, .78, p)), fin == "black"), dst, 76, alpha=100 if p > .55 else 85)   # soft shadows band otherwise
    elif kind == "still":
        im = grade(clean(load(src), vignette=True), deep=DEEP.get(x, 1.0))
        for w in (1600, 1100, 560):
            if w <= im.shape[0]:
                save(im, f"{dst}-{w}.webp", 80 if w == 560 else 82, (w, w))
    elif kind == "scene":
        save(grade(clean(load(src), vignette=True)), dst, 84)
    elif kind == "grain":
        Image.fromarray((np.clip(over_dark(grade(load(src))), 0, 1) * 255 + .5).astype(np.uint8)).save(dst, "WEBP", quality=80, method=5)
    elif kind == "chip":
        Image.open(src).convert("RGB").resize((160, 160), Image.LANCZOS).save(dst, "WEBP", quality=86)
    return dst


def jobs(src, out):
    J = []
    for f in sorted(glob.glob(f"{src}/film/*.png")):
        cut, fin, i = re.match(r"(\w+)_(\w+)_(\d+)\.png", os.path.basename(f)).groups()
        J.append(("film", f, f"{out}/film/{cut}/{fin}/{i}.webp", (cut, int(i), fin)))
    for f in sorted(glob.glob(f"{src}/hires/*.png")):
        cut, fin, i = re.match(r"(\w+)_(\w+)_(\d+)\.png", os.path.basename(f)).groups()
        J.append(("film", f, f"{out}/film/{cut}/{fin}-{'open' if int(i) == 0 else 'close'}.webp", (cut, int(i), fin)))
    for f in sorted(glob.glob(f"{src}/stills/*.png")):
        pid, fin, shot = os.path.basename(f)[:-4].rsplit("_", 2)
        tone = fin
        if pid == "reversible-belt":
            fin = "black-" + fin
        J.append(("still", f, f"{out}/stills/{pid}/{fin}-{shot}", tone))
    for f in glob.glob(f"{src}/scene/*.png"):
        J.append(("scene", f, f"{out}/travel-{os.path.basename(f)[:-4]}.webp", None))
    for f in glob.glob(f"{src}/grain/*.png"):
        J.append(("grain", f, f"{out}/grain/{os.path.basename(f)[:-4].replace('_', '-')}.webp", None))
    for f in glob.glob(f"{src}/chips/*.png"):
        J.append(("chip", f, f"{out}/leather/{os.path.basename(f)[:-4]}.webp", None))
    return J


def stale(j):
    d = j[2] + ("-560.webp" if j[0] == "still" else "")
    return not os.path.exists(d) or os.path.getmtime(d) < os.path.getmtime(j[1])


if __name__ == "__main__":
    src, out = sys.argv[1:3]
    os.makedirs(out + "/leather", exist_ok=True); os.makedirs(out + "/grain", exist_ok=True)
    J = [j for j in jobs(src, out) if stale(j) or "--all" in sys.argv]
    with ProcessPoolExecutor(int(os.environ.get("JOBS", 2))) as ex:
        n = sum(1 for _ in ex.map(job, J))
    print("exported", n)
