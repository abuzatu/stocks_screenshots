"""Full-image OCR scan to find the ticker symbol anywhere."""
import numpy as np
from PIL import Image
import subprocess
import tempfile
from pathlib import Path


def ocr_region(img, x, y, w, h, psm="6"):
    region = img[y:y + h, x:x + w]
    pil = Image.fromarray(region.astype(np.uint8))
    pil = pil.resize((w * 6, h * 6), Image.LANCZOS)
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = tmp.name
    pil.save(tmp_path)
    cmd = ["tesseract", tmp_path, "-", "--psm", psm]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    Path(tmp_path).unlink(missing_ok=True)
    return result.stdout.strip()


img = np.array(Image.open("data/screenshots/tos/demo/261228/IMG_9450.PNG")).astype(np.uint8)

# Scan the whole image in 100px vertical bands, full width, psm 6 (block).
print("=== full image scan (100px bands) ===")
for y in range(0, 2532, 100):
    text = ocr_region(img, 0, y, 1170, 100, psm="6")
    text = " | ".join(text.splitlines())
    if text.strip():
        print(f"  y {y}-{y+100}: {text!r}")