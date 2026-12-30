"""Dump the spot2 rendering for the 5-digit value to check alignment."""
import json

from utils_tos_screenshots import io, shares

cfg = json.loads(open("configs/tos/shares.json").read())
img = io.load_image("data/screenshots/tos/results/261229Test03.png")

for spot_idx, spot in enumerate(cfg["spots"]):
    bbox = spot["erase_bbox"]
    runs = shares._segment_fixed_height(img, bbox)
    print(f"\n=== spot{spot_idx} ({len(runs)} runs) ===")
    for i, r in enumerate(runs):
        print(f"  run{i}: x={r[0]} w={r[2]} right={r[0]+r[2]}")
