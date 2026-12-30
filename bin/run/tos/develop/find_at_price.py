"""Find the @ price position relative to the total value."""
import glob

import numpy as np

from utils_tos_screenshots import io, shares

for fn in ["IMG_9476.PNG", "IMG_9488.PNG"]:
    matches = glob.glob(f"data/screenshots/tos/**/{fn}", recursive=True)
    img = io.load_image(matches[0])
    print(f"\n=== {fn} ===")
    # Scan the total row (y~1130-1166) for all ink, to find the @ price position.
    x, y, w, h = 850, 1128, 200, 40
    region = img[y:y+h, x:x+w].astype(np.float32)
    gray = region.mean(axis=2)
    bg = float(np.median(gray))
    mask = gray > bg + 12
    # find column runs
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
    print(f"  column runs (x offset from {x}):")
    for i, (a, b) in enumerate(runs):
        print(f"    run{i}: x={x+a}..{x+b} w={b-a+1}")
