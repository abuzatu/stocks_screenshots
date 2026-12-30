"""Compare the '0' digit height in original vs the '9' descender."""
import numpy as np

from utils_tos_screenshots import io, shares

img = io.load_image("data/screenshots/tos/demo/261228/IMG_9450.PNG")

# Use a tall bbox and look at each digit's ink extent individually.
bbox = [48, 515, 170, 35]
runs = shares._segment_fixed_height(img, bbox)
print(f"{len(runs)} runs")
for i, r in enumerate(runs):
    mask = r[5]
    ys = np.where(mask.any(axis=1))[0]
    print(f"run{i}: x={r[0]} w={r[2]} ink rows {ys.min()}..{ys.max()} (h={ys.max()-ys.min()+1})")
