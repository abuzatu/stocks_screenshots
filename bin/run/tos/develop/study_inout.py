"""Compare the vertical extent of digits in input vs output images."""
import numpy as np

from utils_tos_screenshots import io

inp = io.load_image("data/screenshots/tos/demo/261229_2/IMG_9488.PNG")
out = io.load_image("data/screenshots/tos/results/261229Test02.png")

for name, img in [("INPUT", inp), ("OUTPUT", out)]:
    x, y, w, h = 48, 515, 170, 35
    region = img[y : y + h, x : x + w].astype(np.float32)
    gray = region.mean(axis=2)
    bg = float(np.median(gray))
    mask = gray > bg + 12
    ys = np.where(mask.any(axis=1))[0]
    print(f"{name}: ink y={y+ys.min()}..{y+ys.max()} (h={ys.max()-ys.min()+1})")
