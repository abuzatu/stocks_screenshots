"""Measure individual digit glyphs in the live trade number."""
import numpy as np
from PIL import Image

img = np.array(Image.open("data/screenshots/tos/live/261228/IMG_9460 2.PNG")).astype(np.int32)
# trade number #1009129728730 at x 45..341, y 692..719
g = img[692:719, 45:341].mean(axis=2)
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
print("live trade number runs (x 45..341):")
for k, (a, b) in enumerate(rr):
    ys = np.where(m[:, a:b + 1].any(axis=1))[0]
    print(f"  run{k}: x {45+a}..{45+b} w={b-a+1} y {692+ys.min()}..{692+ys.max()} h={ys.max()-ys.min()+1}")