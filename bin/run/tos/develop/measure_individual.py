"""Measure the 'Individual' account text region in a live screenshot."""
import numpy as np
from PIL import Image

img = np.array(Image.open("data/screenshots/tos/live/IMG_9460 2.PNG")).astype(np.int32)
# OCR said Individual at left=952, top=324, w=166, h=29
g = img[320:360, 940:1125].mean(axis=2)
bg = int(np.median(g))
m = g > bg + 12
ys, xs = np.where(m)
print("Individual ink bbox: x", 940 + xs.min(), "..", 940 + xs.max(),
      " y", 320 + ys.min(), "..", 320 + ys.max(),
      " w", xs.max() - xs.min() + 1, " h", ys.max() - ys.min() + 1)