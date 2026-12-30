 bu"""Find a correct '7' glyph for spot2 (total) by scanning CSV images with a '7'."""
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
    # Images in the CSV that contain a '7' in their value.
    # IMG_9477 = 1678 (has '7' at position 2)
    # IMG_9471 = 8888 (no 7)
    # IMG_9470 = 1800 (no 7)
    candidates = [
        ("IMG_9477.PNG", "1678"),
        ("IMG_9476.PNG", "3456"),
        ("IMG_9478.PNG", "1300"),
        ("IMG_9480.PNG", "1986"),
        ("IMG_9481.PNG", "1554"),
    ]
    bbox = [820, 1132, 133, 34]

    for fn, val in candidates:
        matches = glob.glob(f"data/screenshots/tos/**/{fn}", recursive=True)
        if not matches:
            print(f"{fn}: NOT FOUND")
            continue
        img = io.load_image(matches[0])
        cells = shares._segment_fixed_height(img, bbox)
        print(f"\n=== {fn} (value={val}) -> {len(cells)} runs ===")
        for i, c in enumerate(cells):
            print(f"  run{i}: x={c[0]} w={c[2]} h={c[3]}")


if __name__ == "__main__":
    main()
