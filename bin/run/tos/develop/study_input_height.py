"""Check the test input image's shares digit height."""
import numpy as np

from utils_tos_screenshots import io, shares

img = io.load_image("data/screenshots/tos/demo/261229_2/IMG_9488.PNG")

bbox = [48, 515, 170, 35]
runs = shares._segment_fixed_height(img, bbox)
print(f"test input IMG_9488: {len(runs)} runs")
for i, r in enumerate(runs):
    mask = r[5]
    ys = np.where(mask.any(axis=1))[0]
    print(f"run{i}: x={r[0]} w={r[2]} ink rows {ys.min()}..{ys.max()} (h={ys.max()-ys.min()+1})")
