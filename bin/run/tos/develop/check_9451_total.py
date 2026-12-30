"""Show IMG_9451 total row ASCII to determine its actual value."""
import glob

import numpy as np

from utils_tos_screenshots import io


def ascii_region(img, x0, x1, y0, y1, step=1):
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
    matches = glob.glob("data/screenshots/tos/**/IMG_9451.PNG", recursive=True)
    img = io.load_image(matches[0])
    print("=== IMG_9451 total row (x 810..1010, y 1130..1150) ===")
    ascii_region(img, 810, 1010, 1130, 1150)


if __name__ == "__main__":
    main()
