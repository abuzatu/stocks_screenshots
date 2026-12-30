"""Precisely measure IMG_9441 total value and @ price positions (no downsampling)."""
import glob

import numpy as np

from utils_tos_screenshots import io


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
    matches = glob.glob("data/screenshots/tos/**/IMG_9441.PNG", recursive=True)
    img = io.load_image(matches[0])

    # The total value "-24000" is the bold block. Find its exact x range.
    # From earlier: value at y 2317..2371, @ price at y 2385..2409.
    print("=== IMG_9441 total value (y 2317..2371) ===")
    for r in column_runs(img, 700, 1050, 2317, 2371):
        print(f"  x0={r[0]} x1={r[1]} width={r[1]-r[0]+1}")

    print("\n=== IMG_9441 @ price (y 2385..2409) ===")
    for r in column_runs(img, 700, 1050, 2385, 2409):
        print(f"  x0={r[0]} x1={r[1]} width={r[1]-r[0]+1}")

    # Also check the header "TOTAL AVG. PRICE" text position (above the value).
    # The header is likely at y ~2280..2300.
    print("\n=== IMG_9441 header region (y 2280..2300) ===")
    for r in column_runs(img, 700, 1050, 2280, 2300):
        print(f"  x0={r[0]} x1={r[1]} width={r[1]-r[0]+1}")


if __name__ == "__main__":
    main()
