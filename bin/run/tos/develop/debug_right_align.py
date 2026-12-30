"""Debug the right-alignment rendering for a 5-digit value."""
import json

from utils_tos_screenshots import io, shares

cfg = json.loads(open("configs/tos/shares.json").read())
img = io.load_image("data/screenshots/tos/demo/261229_2/IMG_9488.PNG")

spot = cfg["spots"][2]
bbox = spot["erase_bbox"]
cells = shares._segment_fixed_height(img, bbox)
n_old = len(str(spot["old_digits"]))
digit_cells = cells[1 : 1 + n_old]

print(f"spot2 bbox={bbox}, old_digits={spot['old_digits']!r}")
print(f"digit_cells (original '900'):")
for i, c in enumerate(digit_cells):
    print(f"  digit{i}: x={c[0]} w={c[2]} right={c[0]+c[2]}")

gap = digit_cells[1][0] - (digit_cells[0][0] + digit_cells[0][2])
print(f"gap = {gap}")

# Load the glyphs for "17987" and print their widths.
cache = {}
for ch in "17987":
    g = shares._load_glyph(spot["glyph_sources"][ch], cache)
    print(f"  glyph {ch!r}: w={g[2]} h={g[3]}")
