"""Check if the total value has a sign by examining raw pixel values."""
import numpy as np

from utils_tos_screenshots import io


def main():
    inp = io.load_image("data/screenshots/tos/demo/261229_2/IMG_9488.PNG")
    # Examine the region left of the "200" (x 840..885) for any sign ink.
    region = inp[1130:1150, 840:885].astype(np.float32)
    gray = region.mean(axis=2)
    print("gray min/max in x 840..885:", gray.min(), gray.max())
    print("median bg:", float(np.median(gray)))

    # Print the max brightness per column to see if there's a faint sign.
    colmax = gray.max(axis=0)
    for x in range(0, 45, 3):
        print(f"  x={840+x}: max_gray={colmax[x]:.1f}")

    # Also check the "200" region for comparison.
    region2 = inp[1130:1150, 880:955].astype(np.float32)
    gray2 = region2.mean(axis=2)
    print("\n'200' region gray max:", gray2.max())


if __name__ == "__main__":
    main()
