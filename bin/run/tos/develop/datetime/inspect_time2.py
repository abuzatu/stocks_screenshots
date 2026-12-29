"""Inspect the '2' glyph extracted from 18:52 and the rendered time."""
import sys
import numpy as np
sys.path.insert(0, "src")
from utils_tos_screenshots import io, layout, glyphs

fields = layout.load_layout("configs/tos/order_limit.json")
f = fields["filled_time"]

# source '2' from 18:52
src = f.glyph_sources["2"]
img = io.load_image(src["image"])
gs = glyphs.segment_field(img, f, src["value"], bbox=tuple(src["bbox"]))
g2 = gs[src["value"].index("2")]
print("source '2' ink_w", g2.ink_w, "ink_h", g2.ink_h, "ink_left", g2.ink_left, "ink_top", g2.ink_top)

# render the '2' mask as ascii
m = g2.ink_mask
for r in m:
    print("".join("#" if v else "." for v in r))