"""Measure the trade number region in live and demo screenshots."""
import numpy as np
from PIL import Image


def measure(fn, label):
    img = np.array(Image.open(fn)).astype(np.int32)
    # Trade number is at x ~46, y varies. Scan for the '#' + digits.
    # From OCR: live #1009129728730 at y 692, demo #5440786613 at y 642.
    for y0 in (642, 692):
        g = img[y0:y0 + 30, 40:360].mean(axis=2)
        bg = int(np.median(g))
        m = g > bg + 12
        ys, xs = np.where(m)
        if len(xs) == 0:
            continue
        print(f"{label} y{y0}: ink x {40+xs.min()}..{40+xs.max()} w={xs.max()-xs.min()+1} h={ys.max()-ys.min()+1}")


measure("data/screenshots/tos/live/261228/IMG_9460 2.PNG", "live")
measure("data/screenshots/tos/demo/261228/IMG_9450.PNG", "demo")