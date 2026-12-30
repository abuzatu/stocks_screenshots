"""Check IMG_9451 spot2 runs with the new bbox."""
import glob

from utils_tos_screenshots import io, shares

img = io.load_image("data/screenshots/tos/demo/261228/IMG_9451.PNG")
bbox = [820, 1132, 165, 34]
runs = shares._segment_fixed_height(img, bbox)
print(f"IMG_9451 spot2 {bbox}: {len(runs)} runs")
for i, r in enumerate(runs):
    mask = r[5]
    print(f"\nrun{i}: x={r[0]} w={r[2]}")
    for row in mask:
        print("  " + "".join("#" if v else "." for v in row))
