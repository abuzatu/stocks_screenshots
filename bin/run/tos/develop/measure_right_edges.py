"""Measure the exact right edge and advance for spot1 and spot2 across images."""
import glob

from utils_tos_screenshots import io, shares

# Images with different digit counts.
files = [
    "IMG_9450.PNG",  # 1200 (4 digits)
    "IMG_9451.PNG",  # 700 (3 digits)
    "IMG_9452.PNG",  # 900 (3 digits)
    "IMG_9476.PNG",  # 3456 (4 digits)
    "IMG_9477.PNG",  # 1678 (4 digits)
    "IMG_9417.PNG",  # 22591 (5 digits)
    "IMG_9488.PNG",  # 900 (3 digits)
]

for fn in files:
    matches = glob.glob(f"data/screenshots/tos/**/{fn}", recursive=True)
    if not matches:
        continue
    img = io.load_image(matches[0])
    for spot_idx, bbox in enumerate(
        [[590, 978, 170, 40], [850, 1128, 130, 40]]
    ):
        runs = shares._segment_fixed_height(img, bbox)
        if not runs:
            continue
        # last run's right edge
        last = runs[-1]
        right_edge = last[0] + last[2]
        # first digit run (run1) left edge
        first_digit = runs[1]
        print(f"{fn:16s} spot{spot_idx+1}: {len(runs)} runs, first_digit_x={first_digit[0]}, last_right={right_edge}")
