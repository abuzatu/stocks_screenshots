"""Measure the exact digit positions and advances for spot1 and spot2."""
import glob

from utils_tos_screenshots import io, shares

for fn in ["IMG_9450.PNG", "IMG_9476.PNG", "IMG_9417.PNG"]:
    matches = glob.glob(f"data/screenshots/tos/**/{fn}", recursive=True)
    img = io.load_image(matches[0])
    print(f"\n=== {fn} ===")
    for spot_idx, bbox in enumerate(
        [[590, 978, 170, 40], [850, 1128, 130, 40]]
    ):
        runs = shares._segment_fixed_height(img, bbox)
        if not runs:
            continue
        print(f"  spot{spot_idx+1}: {len(runs)} runs")
        for i, r in enumerate(runs):
            print(f"    run{i}: x={r[0]} w={r[2]} right={r[0]+r[2]}")
        # compute gaps between consecutive runs
        gaps = [runs[i+1][0] - (runs[i][0] + runs[i][2]) for i in range(len(runs)-1)]
        print(f"    gaps: {gaps}")
