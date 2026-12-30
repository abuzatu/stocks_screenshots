"""Find the true bottom of the shares digits in the original image."""
import numpy as np

from utils_tos_screenshots import io

orig = io.load_image("data/screenshots/tos/demo/261229_2/IMG_9488.PNG")

# The shares are at x~48..208. Scan a tall region to find the exact ink extent.
x, y, w, h = 48, 515, 170, 30
region = orig[y : y + h, x : x + w].astype(np.float32)
gray = region.mean(axis=2)
bg = float(np.median(gray))
mask = gray > bg + 12

# Print per-row ink presence to see exactly where the digits start/end.
col = mask.any(axis=1)
for i, v in enumerate(col):
    if v:
        print(f"  y={y+i}: ink present")
