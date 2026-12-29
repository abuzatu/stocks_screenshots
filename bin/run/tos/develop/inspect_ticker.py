"""Find the stock ticker symbol in the demo screenshot header."""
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

# The header likely has: ticker (big) + company name + price. Scan top 300px in fine bands.
print("=== fine scan top 300px ===")
for y in range(0, 300, 20):
    text = ocr_region(img, 0, y, 600, 20, psm="7")
    if text.strip():
        print(f"  y {y}-{y+20}: {text!r}")

# Try the whole top-left quadrant with psm 6 (block)
print("=== top-left block ===")
for x, y, w, h in [(0, 0, 600, 300), (0, 0, 400, 200), (0, 40, 400, 120)]:
    text = ocr_region(img, x, y, w, h, psm="6")
    print(f"  ({x},{y},{w},{h}): {text!r}")