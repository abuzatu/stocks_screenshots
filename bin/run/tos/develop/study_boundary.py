"""Find the exact boundary between shares digits and the order row below."""
import numpy as np

from utils_tos_screenshots import io

img = io.load_image("data/screenshots/tos/demo/261228/IMG_9450.PNG")

# Scan x=48..208, y=515..560, print per-row ink x-range to find the gap.
x, y, w, h = 48, 515, 170, 50
region = img[y : y + h, x : x + w].astype(np.float32)
gray = region.mean(axis=2)
bg = float(np.median(gray))
mask = gray > bg + 12

for i in range(h):
    row = mask[i]
    if row.any():
        xs = np.where(row)[0]
        print(f"y={y+i}: x {x+xs.min()}..{x+xs.max()}")
    else:
        print(f"y={y+i}: (blank)")
