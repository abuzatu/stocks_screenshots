"""Measure the total value position in 5-digit reference images vs the output.

The user's guidance: copy the glyph start position from a real 5-digit image
(e.g. IMG_9441 with "-24000") and use that exact position to place the new text.
"""
import glob

import numpy as np

from utils_tos_screenshots import io, shares


def ascii_region(img, x0, x1, y0, y1, step=2):
    region = img[y0:y1, x0:x1].astype(np.float32)
    gray = region.mean(axis=2)
    bg = float(np.median(gray))
    mask = gray > (bg + 12) if bg < 128 else gray < (bg - 12)
    for yy in range(0, y1 - y0, step):
        line = ""
        for xx in range(0, x1 - x0, step):
            line += "#" if mask[yy, xx] else "."
        print(f"{y0+yy:4d} {line}")


def column_runs(img, x0, x1, y0, y1):
    region = img[y0:y1, x0:x1].astype(np.float32)
    gray = region.mean(axis=2)
    bg = float(np.median(gray))
    mask = gray > (bg + 12) if bg < 128 else gray < (bg - 12)
    colsum = mask.sum(axis=0)
    runs = []
    inrun = False
    for x in range(colsum.shape[0]):
        if colsum[x] > 0 and not inrun:
            start = x
            inrun = True
        elif colsum[x] == 0 and inrun:
            runs.append((start + x0, x - 1 + x0))
            inrun = False
    if inrun:
        runs.append((start + x0, colsum.shape[0] - 1 + x0))
    return runs


def main():
    # Find the reference 5-digit image.
    matches = glob.glob("data/screenshots/tos/**/IMG_9441.PNG", recursive=True)
    print("IMG_9441:", matches)
    img = io.load_image(matches[0])

    # The total row text sits above a separator line at y=1150.
    # Scan a wide horizontal band to find the text and the "@ price".
    print("\n=== IMG_9441 total row (y 1128..1150) ===")
    ascii_region(img, 700, 1050, 1128, 1150)

    print("\n=== IMG_9441 column runs (y 1128..1150) ===")
    for r in column_runs(img, 700, 1050, 1128, 1150):
        print(f"  x0={r[0]} x1={r[1]} width={r[1]-r[0]+1}")

    # Also check the output image.
    out = io.load_image("data/screenshots/tos/results/261229Test03.png")
    print("\n=== OUTPUT 261229Test03.png total row (y 1128..1150) ===")
    ascii_region(out, 700, 1050, 1128, 1150)
    print("\n=== OUTPUT column runs (y 1128..1150) ===")
    for r in column_runs(out, 700, 1050, 1128, 1150):
        print(f"  x0={r[0]} x1={r[1]} width={r[1]-r[0]+1}")


if __name__ == "__main__":
    main()
