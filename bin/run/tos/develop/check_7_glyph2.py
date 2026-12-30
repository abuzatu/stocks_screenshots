"""Inspect the '7' glyph source (IMG_9451 run 1) to see if it's a '7' or a '-'."""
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
    # IMG_9451 spot2 bbox [820, 1132, 165, 34]
    matches = glob.glob("data/screenshots/tos/**/IMG_9451.PNG", recursive=True)
    print("IMG_9451:", matches)
    img = io.load_image(matches[0])
    bbox = [820, 1132, 165, 34]
    cells = shares._segment_fixed_height(img, bbox)
    print(f"IMG_9451 spot2 has {len(cells)} runs:")
    for i, c in enumerate(cells):
        print(f"  run{i}: x={c[0]} w={c[2]} h={c[3]}")

    # Show run 1 (the '7' source)
    print("\nrun 1 content:")
    ascii_glyph(cells[1])


if __name__ == "__main__":
    main()
