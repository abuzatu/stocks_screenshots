"""Verify all 3 shares spots in the output render correctly."""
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
    out = io.load_image("data/screenshots/tos/results/261229Test03.png")

    # spot0: summary [48, 517, 160, 32]
    print("=== spot0 (summary) [48,517,160,32] ===")
    for r in column_runs(out, 48, 208, 517, 549):
        print(f"  x0={r[0]} x1={r[1]} w={r[1]-r[0]+1}")

    # spot1: fills [590, 982, 165, 34]
    print("\n=== spot1 (fills) [590,982,165,34] ===")
    for r in column_runs(out, 590, 755, 982, 1016):
        print(f"  x0={r[0]} x1={r[1]} w={r[1]-r[0]+1}")

    # spot2: total [820, 1132, 133, 34]
    print("\n=== spot2 (total) [820,1132,133,34] ===")
    for r in column_runs(out, 820, 1005, 1132, 1166):
        print(f"  x0={r[0]} x1={r[1]} w={r[1]-r[0]+1}")


if __name__ == "__main__":
    main()
