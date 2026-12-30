"""Joins each film's frames into one file, so the homepage makes one request. python pack.py FRAMES_DIR SITE_MEDIA_DIR

FRAMES_DIR holds film/<cut>/<finish>/<number>.webp, from export.py. A pack is, little-endian: a count; then for each
frame its film position, its warp (six numbers, see pace.py) and its size in bytes; then the pictures in the same order,
coarse to fine, so scrolling works after the first few and sharpens as the rest arrive.
"""
import glob, json, os, shutil, struct, sys
import numpy as np
from timing import HERE, positions

STILLS = {"edge": .318, "fold": .6}   # the two views the still edition shows


def pack(folder, media, cut, fin, at):
    table = np.array(json.load(open(f"{HERE}/pace.json"))[cut])
    have = sorted(int(f[:-5]) for f in os.listdir(folder) if f[:-5].isdigit())
    order = []
    for step in (16, 8, 4, 2, 1):
        order += [i for i in have if (i % step == 0 or i == have[-1]) and i not in order]
    data = [open(f"{folder}/{i:03d}.webp", "rb").read() for i in order]
    with open(f"{media}/film/{cut}-{fin}.bin", "wb") as f:
        f.write(struct.pack("<I", len(order)))
        for i, d in zip(order, data):
            f.write(struct.pack("<7fI", at[i], *(np.interp(at[i], table[:, 0], table[:, k]) for k in range(2, 8)), len(d)))
        f.write(b"".join(data))
    for name, p in STILLS.items():
        i = min(have, key=lambda i: abs(at[i] - p))
        shutil.copy(f"{folder}/{i:03d}.webp", f"{media}/film/{cut}/{fin}-{name}.webp")
    print(cut, fin, len(order), "frames", sum(map(len, data)) // 1024, "KB")


if __name__ == "__main__":
    for folder in sorted(glob.glob(f"{sys.argv[1]}/film/*/*/")):
        cut, fin = folder.rstrip("/").split("/")[-2:]
        pack(folder.rstrip("/"), sys.argv[2], cut, fin, positions(cut))
