"""Determine the exact shares digit vertical extent, excluding other elements."""
import numpy as np

from utils_tos_screenshots import io

orig = io.load_image("data/screenshots/tos/demo/261229_2/IMG_9488.PNG")

# The shares value is "+900.0" (or similar). The sign and digits are at x~50..200.
# The order row "SELL @..." is BELOW at y~560. Let's check what's between.
# Scan x=48..208, y=515..560 to see the full picture.
x, y, w, h = 48, 515, 170, 50
region = orig[y : y + h, x : x + w].astype(np.float32)
gray = region.mean(axis=2)
bg = float(np.median(gray))
mask = gray > bg + 12

# Print column-run structure: for each row, show which x columns have ink.
for i in range(h):
    row = mask[i]
    if row.any():
        xs = np.where(row)[0]
        print(f"y={y+i}: x {x+xs.min()}..{x+xs.max()} (w={xs.max()-xs.min()+1})")
