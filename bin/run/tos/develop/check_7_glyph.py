"""Check the '7' glyph source for spot2."""
import json

from utils_tos_screenshots import io, shares

cfg = json.loads(open("configs/tos/shares.json").read())
spot = cfg["spots"][2]

for ch in "17987":
    src = spot["glyph_sources"][ch]
    img = io.load_image(src["image"])
    cells = shares._segment_fixed_height(img, src["bbox"])
    g = cells[src["run"]]
    mask = g[5]
    print(f"\n=== glyph {ch!r} ({src['image'].split('/')[-1]} run={src['run']}) w={g[2]} ===")
    for row in mask:
        print("  " + "".join("#" if v else "." for v in row))
