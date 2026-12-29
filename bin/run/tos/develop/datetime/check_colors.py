"""Check the text color of header vs fills-table date/time."""
import numpy as np
from PIL import Image

img = np.array(Image.open("data/screenshots/tos/demo/IMG_9414.PNG")).astype(np.int32)


def sample_ink(fn, x0, x1, y0, y1, label):
    g = img[y0:y1, x0:x1].mean(axis=2)
    bg = int(np.median(g))
    m = g > bg + 12
    ys, xs = np.where(m)
    if len(xs) == 0:
        print(f"{label}: no ink")
        return
    # sample a few bright pixels
    for i in range(min(3, len(xs))):
        x = x0 + xs[i]
        y = y0 + ys[i]
        print(f"{label}: pixel ({x},{y}) RGB = {img[y, x].tolist()}")


# header date '2' (x 48..65)
sample_ink("data/screenshots/tos/demo/IMG_9414.PNG", 48, 66, 348, 375, "header date '2'")
# fills date '2' (x 48..67)
sample_ink("data/screenshots/tos/demo/IMG_9414.PNG", 48, 68, 984, 1014, "fills date '2'")
# header time '1' (x 275..286)
sample_ink("data/screenshots/tos/demo/IMG_9414.PNG", 275, 287, 348, 375, "header time '1'")
# fills time '1' (x 290..302)
sample_ink("data/screenshots/tos/demo/IMG_9414.PNG", 290, 303, 985, 1014, "fills time '1'")