"""Dump the output shares digits as ASCII to confirm the value is correct."""
import json

from utils_tos_screenshots import io, shares

cfg = json.loads(open("configs/tos/shares.json").read())
img = io.load_image("data/screenshots/tos/results/261229Test02.png")

for spot_idx, spot in enumerate(cfg["spots"]):
    bbox = spot["erase_bbox"]
    runs = shares._segment_fixed_height(img, bbox)
    print(f"\n=== spot{spot_idx} ({len(runs)} runs) ===")
    for i, r in enumerate(runs):
        mask = r[5]
        print(f"  run{i} x={r[0]} w={r[2]}:")
        for row in mask:
            print("    " + "".join("#" if v else "." for v in row))
