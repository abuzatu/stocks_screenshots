"""Simulate _render_variable for each spot to find the exact failure."""
import json
from utils_tos_screenshots import io, shares

config = json.loads(open("configs/tos/shares.json").read())
value = "1700"

for i, spot in enumerate(config["spots"]):
    bbox = spot["erase_bbox"]
    display = spot["format"].replace("{value}", value)
    print(f"\n=== spot {i} bbox={bbox} display={display!r} ===")
    for ch in display:
        src = spot["glyph_sources"][ch]
        img = io.load_image(src["image"])
        runs = shares._segment_runs(img, bbox)
        if src["run"] >= len(runs):
            print(f"  {ch!r}: image={src['image']} run={src['run']} runs={len(runs)} FAIL")
        else:
            print(f"  {ch!r}: run={src['run']} ok")