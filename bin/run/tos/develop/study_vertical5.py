"""Find the true vertical extent of digits in all 3 spots (source images)."""
import numpy as np

from utils_tos_screenshots import io

# Use a source image with a '9' (descender) to find the true bottom.
# IMG_9450 has "1900" in spot0 (has '9'), "1200" in spot1/spot2.
img = io.load_image("data/screenshots/tos/demo/261228/IMG_9450.PNG")

for spot_idx, (x, y, w, h) in enumerate(
    [(48, 515, 170, 30), (590, 980, 170, 40), (850, 1130, 130, 40)]
):
    region = img[y : y + h, x : x + w].astype(np.float32)
    gray = region.mean(axis=2)
    bg = float(np.median(gray))
    mask = gray > bg + 12
    ys = np.where(mask.any(axis=1))[0]
    if len(ys):
        print(f"spot{spot_idx}: ink y={y+ys.min()}..{y+ys.max()} (height={ys.max()-ys.min()+1})")
    else:
        print(f"spot{spot_idx}: no ink")
