"""Study digit heights across all images, grouped by state and stock name."""
import glob

import numpy as np

from utils_tos_screenshots import io, order_info, shares

files = sorted(glob.glob("data/screenshots/tos/demo/**/*.PNG", recursive=True))
files += sorted(glob.glob("data/screenshots/tos/live/**/*.PNG", recursive=True))

print(f"{'image':20s} {'state':8s} {'ticker':8s} spot0_h spot1_h spot2_h")
for f in files:
    img = io.load_image(f)
    state = order_info.read_order_state(img)
    ticker = order_info.read_ticker(img)

    heights = []
    for bbox in [[48, 515, 170, 35], [590, 978, 170, 40], [850, 1128, 130, 40]]:
        runs = shares._segment_fixed_height(img, bbox)
        if not runs:
            heights.append("-")
            continue
        # digit runs (skip sign run0 and suffix)
        hs = set()
        for r in runs[1:]:
            mask = r[5]
            ys = np.where(mask.any(axis=1))[0]
            if len(ys):
                hs.add(ys.max() - ys.min() + 1)
        heights.append("/".join(str(h) for h in sorted(hs)))

    name = f.split("/")[-1]
    print(f"{name:20s} {state:8s} {ticker:8s} {heights[0]:8s} {heights[1]:8s} {heights[2]:8s}")
