"""Inspect a demo screenshot to find stock name, buy/sell, price, shares."""
import numpy as np
from PIL import Image
import subprocess
import tempfile
from pathlib import Path


def ocr_region(img, x, y, w, h, whitelist=None):
    region = img[y:y + h, x:x + w]
    pil = Image.fromarray(region.astype(np.uint8))
    pil = pil.resize((w * 6, h * 6), Image.LANCZOS)
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = tmp.name
    pil.save(tmp_path)
    cmd = ["tesseract", tmp_path, "-", "--psm", "7"]
    if whitelist:
        cmd += ["-c", f"tessedit_char_whitelist={whitelist}"]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    Path(tmp_path).unlink(missing_ok=True)
    return result.stdout.strip()


img = np.array(Image.open("data/screenshots/tos/demo/261228/IMG_9450.PNG")).astype(np.uint8)
print("shape", img.shape)

# Scan the top portion of the screen in horizontal bands to find text.
# The order header (stock name, buy/sell, price) is typically near the top.
for y in range(0, 800, 40):
    text = ocr_region(img, 0, y, 1170, 40)
    if text:
        print(f"y {y}-{y+40}: {text!r}")