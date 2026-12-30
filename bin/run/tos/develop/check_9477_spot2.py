"""Check IMG_9477 spot2 runs with the new bbox."""
import glob

from utils_tos_screenshots import io, shares

img = io.load_image("data/screenshots/tos/demo/261229/IMG_9477.PNG")
bbox = [850, 1132, 135, 34]
runs = shares._segment_fixed_height(img, bbox)
print(f"IMG_9477 spot2 {bbox}: {len(runs)} runs")
for i, r in enumerate(runs):
    print(f"  run{i}: x={r[0]} w={r[2]}")
