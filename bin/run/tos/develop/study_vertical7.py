"""Determine exact bbox for each spot by finding the true digit extent."""
import numpy as np

from utils_tos_screenshots import io

img = io.load_image("data/screenshots/tos/demo/261228/IMG_9450.PNG")

# For each spot, scan a generous region and find the exact ink bounding box.
for spot_idx, (x, y, w, h) in enumerate(
    [(48, 510, 180, 45), (590, 975, 180, 45), (850, 1125, 140, 45)]
):
    region = img[y : y + h, x : x + w].astype(np.float32)
    gray = region.mean(axis=2)
    bg = float(np.median(gray))
    mask = gray > bg + 12
    ys, xs = np.where(mask)
    if len(ys):
        top = y + ys.min()
        bottom = y + ys.max()
        left = x + xs.min()
        right = x + xs.max()
        print(f"spot{spot_idx}: ink bbox x={left}..{right} y={top}..{bottom} "
              f"(w={right-left+1} h={bottom-top+1})")
