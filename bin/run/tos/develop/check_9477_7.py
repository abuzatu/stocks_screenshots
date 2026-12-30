"""Verify the '7' glyph from IMG_9477 run 2 is actually a '7'."""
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
    matches = glob.glob("data/screenshots/tos/**/IMG_9477.PNG", recursive=True)
    img = io.load_image(matches[0])
    bbox = [820, 1132, 133, 34]
    cells = shares._segment_fixed_height(img, bbox)
    print(f"IMG_9477 spot2 has {len(cells)} runs:")
    for i, c in enumerate(cells):
        print(f"  run{i}: x={c[0]} w={c[2]} h={c[3]}")

    print("\nrun 2 (the '7') content:")
    ascii_glyph(cells[2])


if __name__ == "__main__":
    main()
