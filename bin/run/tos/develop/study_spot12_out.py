"""Check spot1 and spot2 digit positions in the output."""
import numpy as np

from utils_tos_screenshots import io, shares

out = io.load_image("data/screenshots/tos/results/261229Test02.png")

for spot_idx, bbox in enumerate(
    [[48, 517, 160, 32], [590, 982, 165, 34], [850, 1132, 123, 34]]
):
    runs = shares._segment_fixed_height(out, bbox)
    print(f"\nspot{spot_idx} {bbox}: {len(runs)} runs")
    for i, r in enumerate(runs):
        mask = r[5]
        ys = np.where(mask.any(axis=1))[0]
        abs_top = r[1] + ys.min()
        abs_bot = r[1] + ys.max()
        print(f"  run{i}: x={r[0]} w={r[2]} ink y={abs_top}..{abs_bot} (h={ys.max()-ys.min()+1})")
