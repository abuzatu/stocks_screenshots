"""Dump ASCII of each run in IMG_9477 and IMG_9471 total to identify actual digits."""
import glob

import numpy as np

from utils_tos_screenshots import io, shares


def ascii_glyph(glyph):
    left, top, w, h, rgb, mask = glyph
    for yy in range(h):
        line = ""
        for xx in range(w):
            line += "#" if mask[yy, xx] else "."
        print(f"  {line}")


def main():
    bbox = [820, 1132, 133, 34]
    for fn in ["IMG_9477.PNG", "IMG_9471.PNG", "IMG_9476.PNG", "IMG_9450.PNG", "IMG_9452.PNG"]:
        matches = glob.glob(f"data/screenshots/tos/**/{fn}", recursive=True)
        if not matches:
            print(f"{fn}: NOT FOUND")
            continue
        img = io.load_image(matches[0])
        cells = shares._segment_fixed_height(img, bbox)
        print(f"\n=== {fn} -> {len(cells)} runs ===")
        for i, c in enumerate(cells):
            print(f"  run{i}: x={c[0]} w={c[2]}")
            ascii_glyph(c)
            print()


if __name__ == "__main__":
    main()
