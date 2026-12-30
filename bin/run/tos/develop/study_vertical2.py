"""Compare original vs output vertical extent of shares digits."""
import numpy as np

from utils_tos_screenshots import io

orig = io.load_image("data/screenshots/tos/demo/261229_2/IMG_9488.PNG")
out = io.load_image("data/screenshots/tos/results/261229Test02.png")

for name, img in [("ORIG", orig), ("OUT", out)]:
    # Scan a wider region to find the true vertical extent of the shares ink.
    x, y, w, h = 48, 510, 160, 40
    region = img[y : y + h, x : x + w].astype(np.float32)
    gray = region.mean(axis=2)
    bg = float(np.median(gray))
    mask = gray > bg + 12
    ys = np.where(mask.any(axis=1))[0]
    print(f"{name}: ink rows absolute y={y+ys.min()}..{y+ys.max()} (relative {ys.min()}..{ys.max()})")
