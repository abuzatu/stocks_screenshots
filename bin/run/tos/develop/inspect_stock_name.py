"""Investigate the stock name region (y 400-500)."""
import numpy as np
from PIL import Image
import subprocess
import tempfile
from pathlib import Path


def ocr_region(img, x, y, w, h, psm="7"):
    region = img[y:y + h, x:x + w]
    pil = Image.fromarray(region.astype(np.uint8))
    pil = pil.resize((w * 6, h * 6), Image.LANCZOS)
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = tmp.name
    pil.save(tmp_path)
    result = subprocess.run(["tesseract", tmp_path, "-", "--psm", psm],
                            capture_output=True, text=True, timeout=30)
    Path(tmp_path).unlink(missing_ok=True)
    return result.stdout.strip()


for fn in ["IMG_9450.PNG", "IMG_9451.PNG", "IMG_9452.PNG", "IMG_9453.PNG"]:
    img = np.array(Image.open(f"data/screenshots/tos/demo/261228/{fn}")).astype(np.uint8)
    # stock name region y 400-500
    t = ocr_region(img, 0, 400, 400, 100, psm="7")
    print(f"{fn}: y400-500 = {t!r}")

# Find exact ink location in y 380-500
img = np.array(Image.open("data/screenshots/tos/demo/261228/IMG_9450.PNG")).astype(np.uint8)
g = img[380:500, 0:400].mean(axis=2)
bg = int(np.median(g))
m = g > bg + 12
ys, xs = np.where(m)
if len(xs):
    print(f"\nstock name ink: x {xs.min()}..{xs.max()} y {380+ys.min()}..{380+ys.max()}")