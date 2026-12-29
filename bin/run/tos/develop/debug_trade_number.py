"""Debug the trade number glyph learning."""
from __future__ import annotations

import glob
import os

from utils_tos_screenshots import io, ocr, trade_number

live_folder = "data/screenshots/tos/live/261228"
files = sorted(glob.glob(os.path.join(live_folder, "*.PNG")))
print(f"Found {len(files)} files")

for f in files:
    img = io.load_image(f)
    for y in (642, 692):
        runs = trade_number._segment_runs(img, [45, y, 300, 30])
        if not runs:
            continue
        value = ocr.detect_value(img, [45, y, 300, 30])
        digits = value.lstrip("#")
        print(f"{os.path.basename(f)} y={y}: runs={len(runs)} ocr={value!r} digits={digits!r} match={len(digits) == len(runs) - 1}")
        # print run widths
        widths = [r[2] for r in runs]
        print(f"   widths={widths}")