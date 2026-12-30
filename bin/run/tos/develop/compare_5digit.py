"""Compare the total value and @ price position for 3, 4, and 5 digit images."""
import glob

import numpy as np

from utils_tos_screenshots import io

# 3-digit, 4-digit, and 5-digit images.
files = [
    "IMG_9488.PNG",  # 900 (3 digits)
    "IMG_9476.PNG",  # 3456 (4 digits)
    "IMG_9417.PNG",  # 22591 (5 digits)
    "IMG_9431.PNG",  # 12000 (5 digits)
    "IMG_9441.PNG",  # 24000 (5 digits)
]

for fn in files:
    matches = glob.glob(f"data/screenshots/tos/**/{fn}", recursive=True)
    if not matches:
        print(f"{fn}: NOT FOUND")
        continue
    img = io.load_image(matches[0])
    # Scan the total row for all column runs.
    x, y, w, h = 850, 1128, 220, 40
    region = img[y:y+h, x:x+w].astype(np.float32)
    gray = region.mean(axis=2)
    bg = float(np.median(gray))
    mask = gray > bg + 12
    col = mask.any(axis=0)
    runs = []
    s = None
    for i, v in enumerate(col):
        if v and s is None:
            s = i
        elif not v and s is not None:
            runs.append((s, i-1))
            s = None
    if s is not None:
        runs.append((s, len(col)-1))
    print(f"\n{fn}: {len(runs)} runs")
    for i, (a, b) in enumerate(runs):
        print(f"  run{i}: x={x+a}..{x+b} w={b-a+1}")
