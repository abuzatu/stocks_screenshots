"""Check widths of '4' and '6' in the header date font."""
import numpy as np
from PIL import Image

img = np.array(Image.open("data/screenshots/tos/demo/IMG_9414.PNG")).astype(np.int32)


def runs(x0, x1, y0, y1, label):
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
    print(f"{label}:")
    for k, (a, b) in enumerate(rr):
        print(f"  run{k}: x {x0+a}..{x0+b} w={b-a+1}")


# header date "24/12/2026," in IMG_9414
runs(48, 260, 347, 383, "header date 24/12/2026,")