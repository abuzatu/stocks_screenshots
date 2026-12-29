"""Debug all 3 shares spots' glyph sources."""
import json
from utils_tos_screenshots import io, shares

config = json.loads(open("configs/tos/shares.json").read())

for i, spot in enumerate(config["spots"]):
    bbox = spot["erase_bbox"]
    print(f"\n=== spot {i} bbox={bbox} ===")
    for ch, src in sorted(spot["glyph_sources"].items()):
        img = io.load_image(src["image"])
        runs = shares._segment_runs(img, bbox)
        ok = src["run"] < len(runs)
        if not ok:
            print(f"  {ch!r}: image={src['image']} run={src['run']} runs={len(runs)} FAIL")