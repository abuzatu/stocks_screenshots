"""Diagnose which glyph source fails to load."""
import json

from utils_tos_screenshots import io, shares

cfg = json.loads(open("configs/tos/shares.json").read())

for spot_idx, spot in enumerate(cfg["spots"]):
    bbox = spot["erase_bbox"]
    print(f"\n=== spot {spot_idx} {bbox} ===")
    for ch, src in sorted(spot["glyph_sources"].items()):
        img = io.load_image(src["image"])
        cells = shares._segment_fixed_height(img, src["bbox"])
        run = src["run"]
        ok = run < len(cells)
        print(f"  {ch!r}: {src['image'].split('/')[-1]} run={run} cells={len(cells)} {'OK' if ok else 'FAIL'}")
