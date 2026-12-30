"""Check if there's a '7' in the gap between the '-' sign and the '0's in IMG_9451."""
import glob

import numpy as np

from utils_tos_screenshots import io


def main():
    matches = glob.glob("data/screenshots/tos/**/IMG_9451.PNG", recursive=True)
    img = io.load_image(matches[0])

    # The '-' sign is at x=816..835, the '0's at x=888..951. Check the gap 835..888.
    region = img[1130:1150, 835:890].astype(np.float32)
    gray = region.mean(axis=2)
    print("gap x=835..890 gray max:", gray.max(), "median:", float(np.median(gray)))

    # Print max brightness per column in the gap.
    colmax = gray.max(axis=0)
    for x in range(0, 55, 3):
        print(f"  x={835+x}: max_gray={colmax[x]:.1f}")


if __name__ == "__main__":
    main()
