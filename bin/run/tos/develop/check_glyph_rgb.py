"""Check the actual glyph rgb block dimensions and ink position."""
import json

import numpy as np

from utils_tos_screenshots import io, shares

cfg = json.loads(open("configs/tos/shares.json").read())
spot = cfg["spots"][2]

cache = {}
for ch in "17987":
    g = shares._load_glyph(spot["glyph_sources"][ch], cache)
    left, top, w, h, rgb, mask = g
    # ink columns within the rgb block
    xs = np.where(mask.any(axis=0))[0]
    print(f"glyph {ch!r}: w={w} h={h} rgb_shape={rgb.shape} ink_cols={xs.min()}..{xs.max()}")
