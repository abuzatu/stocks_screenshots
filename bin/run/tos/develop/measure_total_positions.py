"""Measure the total value and @ price positions in input vs 5-digit reference."""
import glob

import numpy as np

from utils_tos_screenshots import io, shares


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
    # Input image (3-digit total "200")
    inp = io.load_image("data/screenshots/tos/demo/261229_2/IMG_9488.PNG")
    print("=== INPUT IMG_9488 (total '200') ===")
    for r in column_runs(inp, 820, 1010, 1132, 1150):
        print(f"  x0={r[0]} x1={r[1]} w={r[1]-r[0]+1}")

    # Reference 5-digit image IMG_9417 (-22591)
    matches = glob.glob("data/screenshots/tos/**/IMG_9417.PNG", recursive=True)
    if matches:
        ref = io.load_image(matches[0])
        print(f"\n=== REFERENCE IMG_9417 (total '-22591') ===")
        # Find the total row: scan for the row with the value
        for y0 in range(1100, 1200, 10):
            runs = column_runs(ref, 800, 1010, y0, y0 + 20)
            if len(runs) >= 4:
                print(f"  (y={y0})")
                for r in runs:
                    print(f"    x0={r[0]} x1={r[1]} w={r[1]-r[0]+1}")
                break


if __name__ == "__main__":
    main()
