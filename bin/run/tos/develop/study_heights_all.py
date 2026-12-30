"""Compare digit heights across source images and the test input."""
import numpy as np

from utils_tos_screenshots import io, shares

files = [
    "data/screenshots/tos/demo/261228/IMG_9450.PNG",
    "data/screenshots/tos/demo/261228/IMG_9451.PNG",
    "data/screenshots/tos/demo/261229/IMG_9476.PNG",
    "data/screenshots/tos/demo/261229_2/IMG_9488.PNG",
]

for f in files:
    img = io.load_image(f)
    bbox = [48, 515, 170, 35]
    runs = shares._segment_fixed_height(img, bbox)
    if not runs:
        print(f"{f.split('/')[-1]}: no runs")
        continue
    # digit runs (skip sign run0 and suffix)
    heights = set()
    for r in runs[1:]:
        mask = r[5]
        ys = np.where(mask.any(axis=1))[0]
        heights.add(ys.max() - ys.min() + 1)
    print(f"{f.split('/')[-1]}: {len(runs)} runs, digit heights={sorted(heights)}")
