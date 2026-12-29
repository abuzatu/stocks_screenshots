"""Find the bottom nav bar region boundary in live and demo screenshots."""
import numpy as np
from PIL import Image


def find_bottom_bar(fn, label):
    img = np.array(Image.open(fn)).astype(np.int32)
    g = img.mean(axis=2)
    # The bottom bar is the region below the content. Find the separator line
    # by scanning rows from bottom up for a transition.
    # Print row means for the bottom 300 rows to find the boundary.
    print(f"=== {label} ===")
    for y in range(2532 - 300, 2532, 20):
        print(f"  y{y}: mean={g[y].mean():.1f}")


find_bottom_bar("data/screenshots/tos/live/IMG_9460 2.PNG", "live")
find_bottom_bar("data/screenshots/tos/demo/261228/IMG_9450.PNG", "demo")