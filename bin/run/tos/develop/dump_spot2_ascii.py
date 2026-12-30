"""Dump spot2 ASCII for the 5-digit value."""
import json

from utils_tos_screenshots import io, shares

cfg = json.loads(open("configs/tos/shares.json").read())
img = io.load_image("data/screenshots/tos/results/261229Test03.png")

spot = cfg["spots"][2]
bbox = spot["erase_bbox"]
runs = shares._segment_fixed_height(img, bbox)
print(f"spot2 ({len(runs)} runs)")
for i, r in enumerate(runs):
    mask = r[5]
    print(f"\nrun{i} x={r[0]} w={r[2]}:")
    for row in mask:
        print("  " + "".join("#" if v else "." for v in row))
