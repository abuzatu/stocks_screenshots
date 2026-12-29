"""Verify trade number alignment in the output image."""
import numpy as np
from PIL import Image

img = np.array(Image.open("data/screenshots/tos/results/261228_2_batch/IMG_9450_EDHL_SELL_LMT_9.28_19000shares.PNG")).astype(np.int32)

# trade number at y 642 (FILLED)
for y in (642, 692):
    g = img[y:y+30, 40:360].mean(axis=2)
    bg = int(np.median(g))
    m = g > bg + 12
    col = m.sum(axis=0)
    runs = []
    s = None
    for i, v in enumerate(col):
        if v > 0 and s is None:
            s = i
        elif v == 0 and s is not None:
            runs.append((s, i-1))
            s = None
    if s is not None:
        runs.append((s, len(col)-1))
    if runs:
        print(f"y{y}: {len(runs)} runs")
        for k, (a, b) in enumerate(runs):
            print(f"  run{k}: x {40+a}..{40+b} w={b-a+1}")