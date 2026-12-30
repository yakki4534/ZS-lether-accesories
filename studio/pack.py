"""Joins each film's frames into one file, so the homepage makes one request. python pack.py SITE_MEDIA_DIR

A pack is a little-endian count, then (frame, bytes) pairs, then the pictures in the same order: coarse to fine, so
scrolling works after the first few and sharpens as the rest arrive. Only the two frames the still edition shows stay loose.
"""
import glob, os, struct, sys

KEEP = {"wide": (22, 42), "tall": (18, 34)}   # stillFrames in src/data/media.ts

for folder in sorted(glob.glob(f"{sys.argv[1]}/film/*/*/")):
    cut, fin = folder.rstrip("/").split("/")[-2:]
    have = {int(f[:-5]): folder + f for f in os.listdir(folder)}
    if len(have) <= len(KEEP[cut]):
        continue   # packed already
    order = []
    for step in (16, 8, 4, 2, 1):
        order += [i for i in sorted(have) if (i % step == 0 or i == max(have)) and i not in order]
    data = [open(have[i], "rb").read() for i in order]
    with open(f"{sys.argv[1]}/film/{cut}-{fin}.bin", "wb") as out:
        out.write(struct.pack("<I", len(order)))
        out.write(b"".join(struct.pack("<II", i, len(d)) for i, d in zip(order, data)))
        out.write(b"".join(data))
    for i, path in have.items():
        if i not in KEEP[cut]:
            os.remove(path)
    print(cut, fin, len(order), "frames", sum(map(len, data)) // 1024, "KB")
