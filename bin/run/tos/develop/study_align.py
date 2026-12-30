"""Precisely compare digit vertical positions between input and output."""
import numpy as np

from utils_tos_screenshots import io, shares

inp = io.load_image("data/screenshots/tos/demo/261229_2/IMG_9488.PNG")
out = io.load_image("data/screenshots/tos/results/261229Test02.png")

bbox = [48, 515, 170, 35]

for name, img in [("INPUT", inp), ("OUTPUT", out)]:
    runs = shares._segment_fixed_height(img, bbox)
    print(f"\n{name}: {len(runs)} runs")
    for i, r in enumerate(runs):
        mask = r[5]
        ys = np.where(mask.any(axis=1))[0]
        # absolute y of ink
        abs_top = r[1] + ys.min()
        abs_bot = r[1] + ys.max()
        print(f"  run{i}: x={r[0]} w={r[2]} ink y={abs_top}..{abs_bot} (h={ys.max()-ys.min()+1})")
