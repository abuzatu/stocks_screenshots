"""Inspect specific regions of a demo screenshot for stock name, buy/sell, price, shares."""
import numpy as np
from PIL import Image
import subprocess
import tempfile
from pathlib import Path


def ocr_region(img, x, y, w, h, psm="7", whitelist=None):
    region = img[y:y + h, x:x + w]
    pil = Image.fromarray(region.astype(np.uint8))
    pil = pil.resize((w * 6, h * 6), Image.LANCZOS)
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = tmp.name
    pil.save(tmp_path)
    cmd = ["tesseract", tmp_path, "-", "--psm", psm]
    if whitelist:
        cmd += ["-c", f"tessedit_char_whitelist={whitelist}"]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    Path(tmp_path).unlink(missing_ok=True)
    return result.stdout.strip()


img = np.array(Image.open("data/screenshots/tos/demo/261228/IMG_9450.PNG")).astype(np.uint8)

# Stock name / ticker is usually near the top-left. Try a few regions.
print("=== top-left regions (stock name) ===")
for x, y, w, h in [(0, 150, 400, 60), (0, 180, 400, 60), (0, 200, 400, 60),
                   (0, 230, 400, 60), (0, 260, 400, 60), (0, 100, 500, 80)]:
    text = ocr_region(img, x, y, w, h, psm="6")
    print(f"  ({x},{y},{w},{h}): {text!r}")

# Order row: buy/sell + price
print("=== order row (buy/sell + price) ===")
for x, y, w, h in [(0, 550, 400, 50), (0, 560, 400, 40), (100, 560, 200, 40)]:
    text = ocr_region(img, x, y, w, h, psm="7")
    print(f"  ({x},{y},{w},{h}): {text!r}")

# Shares
print("=== shares ===")
for x, y, w, h in [(0, 520, 300, 40), (0, 520, 300, 50)]:
    text = ocr_region(img, x, y, w, h, psm="7")
    print(f"  ({x},{y},{w},{h}): {text!r}")