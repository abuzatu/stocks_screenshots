"""Debug which glyph source fails in _load_glyph."""
import json
from utils_tos_screenshots import io, shares

config = json.loads(open("configs/tos/shares.json").read())
spot = config["spots"][0]
bbox = spot["erase_bbox"]

for ch, src in sorted(spot["glyph_sources"].items()):
    img = io.load_image(src["image"])
    runs = shares._segment_runs(img, bbox)
    ok = src["run"] < len(runs)
    print(f"{ch!r}: image={src['image']} run={src['run']} runs={len(runs)} ok={ok}")