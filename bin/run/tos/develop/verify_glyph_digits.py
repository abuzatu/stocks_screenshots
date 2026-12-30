"""Verify each glyph source actually contains the correct digit, by ASCII dump."""
import json

from utils_tos_screenshots import io, shares

cfg = json.loads(open("configs/tos/shares.json").read())

for spot_idx, spot in enumerate(cfg["spots"]):
    print(f"\n########## spot{spot_idx} ##########")
    for ch in "0123456789":
        src = spot["glyph_sources"].get(ch)
        if not src:
            print(f"  {ch}: MISSING")
            continue
        img = io.load_image(src["image"])
        cells = shares._segment_fixed_height(img, src["bbox"])
        if src["run"] >= len(cells):
            print(f"  {ch}: {src['image'].split('/')[-1]} run={src['run']} OUT OF RANGE (cells={len(cells)})")
            continue
        g = cells[src["run"]]
        mask = g[5]
        print(f"  {ch}: {src['image'].split('/')[-1]} run={src['run']} w={g[2]}")
        for row in mask:
            print("    " + "".join("#" if v else "." for v in row))
