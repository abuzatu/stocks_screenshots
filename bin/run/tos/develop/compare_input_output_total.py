"""Compare the total value position in the INPUT (3-digit) vs reference (5-digit)."""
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


def main():
    # Input image (3-digit total "200")
    inp = io.load_image("data/screenshots/tos/demo/261229_2/IMG_9488.PNG")
    print("=== INPUT IMG_9488 total row (y 1128..1150) ===")
    ascii_region(inp, 700, 1050, 1128, 1150)
    print("\n=== INPUT column runs (y 1128..1150) ===")
    for r in column_runs(inp, 700, 1050, 1128, 1150):
        print(f"  x0={r[0]} x1={r[1]} width={r[1]-r[0]+1}")

    # Output image (5-digit total "17987")
    out = io.load_image("data/screenshots/tos/results/261229Test03.png")
    print("\n=== OUTPUT total row (y 1128..1150) ===")
    ascii_region(out, 700, 1050, 1128, 1150)
    print("\n=== OUTPUT column runs (y 1128..1150) ===")
    for r in column_runs(out, 700, 1050, 1128, 1150):
        print(f"  x0={r[0]} x1={r[1]} width={r[1]-r[0]+1}")


if __name__ == "__main__":
    main()
