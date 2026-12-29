"""Verify the trade number replacement in the output image."""
import numpy as np
from PIL import Image

img = np.array(Image.open("data/screenshots/tos/results/261228Test01.png")).astype(np.int32)
# demo trade number at y 642 (FILLED)
for y in (642, 692):
    g = img[y:y + 30, 40:360].mean(axis=2)
    bg = int(np.median(g))
    m = g > bg + 12
    ys, xs = np.where(m)
    if len(xs) == 0:
        print(f"y{y}: no ink")
        continue
    print(f"y{y}: ink x {40+xs.min()}..{40+xs.max()} w={xs.max()-xs.min()+1} h={ys.max()-ys.min()+1}")