"""Verify the final output image's shares region is clean (no overlap/ghost)."""
import json

from utils_tos_screenshots import io, shares

cfg = json.loads(open("configs/tos/shares.json").read())
img = io.load_image("data/screenshots/tos/results/261229Test02.png")

for spot_idx, spot in enumerate(cfg["spots"]):
    bbox = spot["erase_bbox"]
    runs = shares._segment_fixed_height(img, bbox)
    n_old = len(str(spot["old_digits"]))
    print(f"\n=== spot{spot_idx} {bbox} ({len(runs)} runs) ===")
    for i, r in enumerate(runs):
        mask = r[5]
        print(f"  run{i} x={r[0]} w={r[2]}:")
        for row in mask:
            print("    " + "".join("#" if v else "." for v in row))
