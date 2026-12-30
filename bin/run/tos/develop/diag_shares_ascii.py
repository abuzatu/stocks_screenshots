"""Render each shares run as ASCII art so digits can be read visually."""
import glob

import numpy as np

from utils_tos_screenshots import io, shares

for fn in ["IMG_9450.PNG", "IMG_9451.PNG", "IMG_9454.PNG", "IMG_9476.PNG"]:
    matches = glob.glob(f"data/screenshots/tos/demo/**/{fn}", recursive=True)
    img = io.load_image(matches[0])
    bbox = [48, 517, 160, 20]
    runs = shares._segment_fixed_height(img, bbox)
    print(f"\n===== {fn} spot0 {bbox} -> {len(runs)} runs =====")
    for i, r in enumerate(runs):
        left, top, w, h, rgb, mask = r
        print(f"  run{i}: x={left} y={top} w={w} h={h}")
        for row in mask:
            print("    " + "".join("#" if v else "." for v in row))
        print()