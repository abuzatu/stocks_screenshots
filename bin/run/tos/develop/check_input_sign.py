Al """Definitively check if the input image's total value has a sign."""
import numpy as np

from utils_tos_screenshots import io


def main():
    inp = io.load_image("data/screenshots/tos/demo/261229_2/IMG_9488.PNG")
    # Check the full bbox region x=820..953 for any sign before the "200".
    region = inp[1130:1150, 820:960].astype(np.float32)
    gray = region.mean(axis=2)
    bg = float(np.median(gray))
    mask = gray > (bg + 12) if bg < 128 else gray < (bg - 12)
    colsum = mask.sum(axis=0)
    # Print columns with ink
    runs = []
    inrun = False
    for x in range(colsum.shape[0]):
        if colsum[x] > 0 and not inrun:
            start = x
            inrun = True
        elif colsum[x] == 0 and inrun:
            runs.append((start + 820, x - 1 + 820))
            inrun = False
    if inrun:
        runs.append((start + 820, colsum.shape[0] - 1 + 820))
    print("Input total row column runs (x 820..960):")
    for r in runs:
        print(f"  x0={r[0]} x1={r[1]} w={r[1]-r[0]+1}")


if __name__ == "__main__":
    main()
