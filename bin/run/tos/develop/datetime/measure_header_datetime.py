"""Measure header date/time glyph cells in IMG_9414 (y ~347)."""
import numpy as np
from PIL import Image


def runs(fn, x0, x1, y0, y1, label):
    img = np.array(Image.open(fn)).astype(np.int32)
    g = img[y0:y1, x0:x1].mean(axis=2)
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
    print(f"== {label} ==")
    for k, (a, b) in enumerate(rr):
        ys = np.where(m[:, a:b + 1].any(axis=1))[0]
        print(f"  run{k}: x {x0+a}..{x0+b} w={b-a+1} y {y0+ys.min()}..{y0+ys.max()} h={ys.max()-ys.min()+1}")


# header date "24/12/2026," at left=48 top=347
runs("data/screenshots/tos/demo/IMG_9414.PNG", 40, 280, 340, 385, "header date")
# header time "19:33" at left=276 top=348
runs("data/screenshots/tos/demo/IMG_9414.PNG", 270, 400, 340, 385, "header time")