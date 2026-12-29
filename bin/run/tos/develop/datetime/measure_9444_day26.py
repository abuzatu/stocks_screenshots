"""Measure the '6' in the day position of IMG_9444 (26/12/2026)."""
import numpy as np
from PIL import Image

img = np.array(Image.open("data/screenshots/tos/demo/IMG_9444.PNG")).astype(np.int32)
g = img[348:385, 48:260].mean(axis=2)
bg = int(np.median(g))
m = g > bg + 12
col = m.sum(axis=0)
rr = []
s = None
for i, v in enumerate(col):
    if v > 0 and s is None:
        s = i
    elif v == 0 and s is not None:
        rr.append((s, i - 1))
        s = None
if s is not None:
    rr.append((s, len(col) - 1))
print("IMG_9444 header date 26/12/2026, runs:")
for k, (a, b) in enumerate(rr):
    ys = np.where(m[:, a:b + 1].any(axis=1))[0]
    print(f"  run{k}: x {48+a}..{48+b} w={b-a+1} y {348+ys.min()}..{348+ys.max()}")