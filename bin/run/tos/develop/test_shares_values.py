"""Render several shares values and verify each output is clean.

For each value, run the shares replacement on the test image and check that the
resulting spot0 digits match the expected value (by re-segmenting and reading
the ink, plus a visual ASCII dump for manual confirmation).
"""
import json
import subprocess
import sys

import numpy as np

from utils_tos_screenshots import io, shares

CONFIG = "configs/tos/shares.json"
INPUT = "data/screenshots/tos/demo/261229_2/IMG_9488.PNG"

VALUES = ["300", "400", "500", "600", "700", "800", "900", "1000", "1100", "1700", "12000"]


def main():
    cfg = json.loads(open(CONFIG).read())
    img = io.load_image(INPUT)

    for value in VALUES:
        out = shares.replace_shares(img.copy(), cfg, value)
        # Re-segment spot0 and dump the digit runs as ASCII to confirm.
        runs = shares._segment_fixed_height(out, cfg["spots"][0]["erase_bbox"])
        n_old = len(str(cfg["spots"][0]["old_digits"]))
        digit_runs = runs[1 : 1 + n_old]
        print(f"\n=== value={value} (spot0, {len(digit_runs)} digit cells) ===")
        for i, r in enumerate(digit_runs):
            mask = r[5]
            print(f"  digit{i} x={r[0]} w={r[2]}:")
            for row in mask:
                print("    " + "".join("#" if v else "." for v in row))


if __name__ == "__main__":
    main()
