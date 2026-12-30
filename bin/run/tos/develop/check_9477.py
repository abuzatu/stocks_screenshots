"""Check IMG_9477's actual value in all 3 spots."""
import glob

from utils_tos_screenshots import io, shares

img = io.load_image("data/screenshots/tos/demo/261229/IMG_9477.PNG")

for spot_idx, bbox in enumerate(
    [[48, 515, 170, 35], [590, 978, 170, 40], [850, 1128, 130, 40]]
):
    runs = shares._segment_fixed_height(img, bbox)
    print(f"\nspot{spot_idx} {bbox}: {len(runs)} runs")
    for i, r in enumerate(runs):
        mask = r[5]
        print(f"  run{i} x={r[0]} w={r[2]}:")
        for row in mask:
            print("    " + "".join("#" if v else "." for v in row))
