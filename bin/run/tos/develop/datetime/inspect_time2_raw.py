"""Inspect raw '2' glyph in 18:52 (IMG_9415) run4."""
import numpy as np
from PIL import Image

img = np.array(Image.open("data/screenshots/tos/demo/IMG_9415.PNG")).astype(np.int32)
# run4 of 18:52 is x 375..394, y 984..1014
g = img[984:1015, 375:395].mean(axis=2)
bg = int(np.median(g))
m = g > bg + 12
for r in m:
    print("".join("#" if v else "." for v in r))