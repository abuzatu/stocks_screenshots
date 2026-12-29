"""Check the '6' glyph ink width vs '4' cell width."""
import sys
import numpy as np
sys.path.insert(0, "src")
from utils_tos_screenshots import io, layout, glyphs

fields = layout.load_layout("configs/tos/order_limit.json")
f = fields["filled_date"]

img = io.load_image("data/screenshots/tos/demo/IMG_9414.PNG")
gs = glyphs.segment_field(img, f, "24/12/2026", bbox=(48, 347, 196, 36))

for i, g in enumerate(gs):
    print(f"char {g.char!r}: cell x {g.cell_bbox[0]}..{g.cell_bbox[0]+g.cell_bbox[2]} w={g.cell_bbox[2]}, ink_w={g.ink_w}, ink_left={g.ink_left}, dx={g.dx}")