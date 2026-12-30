"""Dump the true (unclipped) shares digits for spot0 with a tall bbox."""
import numpy as np

from utils_tos_screenshots import io, shares

img = io.load_image("data/screenshots/tos/demo/261228/IMG_9450.PNG")

# Use a tall bbox to capture the full digit extent.
bbox = [48, 515, 170, 32]
runs = shares._segment_fixed_height(img, bbox)
print(f"{len(runs)} runs with tall bbox {bbox}")
for i, r in enumerate(runs):
    mask = r[5]
    print(f"\nrun{i} x={r[0]} y={r[1]} w={r[2]} h={r[3]}:")
    for row in mask:
        print("  " + "".join("#" if v else "." for v in row))
