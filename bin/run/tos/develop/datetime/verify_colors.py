"""Verify the changed date/time glyphs have the correct color in both locations."""
import numpy as np
from PIL import Image

img = np.array(Image.open("data/screenshots/tos/results/261226Test01.png")).astype(np.int32)


def sample_ink(x0, x1, y0, y1, label):
    g = img[y0:y1, x0:x1].mean(axis=2)
    bg = int(np.median(g))
    m = g > bg + 12
    ys, xs = np.where(m)
    if len(xs) == 0:
        print(f"{label}: no ink")
        return
    # sample the brightest pixel
    idx = np.argmax(g[ys, xs])
    x = x0 + xs[idx]
    y = y0 + ys[idx]
    print(f"{label}: brightest RGB = {img[y, x].tolist()}")


# header date '6' (the changed 4->6, first digit x 48..65)
sample_ink(48, 66, 348, 375, "header date '6' (changed)")
# fills date '6' (x 48..67)
sample_ink(48, 68, 984, 1014, "fills date '6' (changed)")
# header time '4' (changed 9->4, x 293..313)
sample_ink(293, 314, 348, 376, "header time '4' (changed)")
# fills time '4' (x 309..331)
sample_ink(309, 332, 984, 1015, "fills time '4' (changed)")
# header time '2' (changed 3->2, x 353..372)
sample_ink(353, 373, 348, 376, "header time '2' (changed)")
# fills time '2' (x 374..394)
sample_ink(374, 395, 984, 1015, "fills time '2' (changed)")