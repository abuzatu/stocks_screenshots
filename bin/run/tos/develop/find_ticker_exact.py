"""Test ticker OCR with psm 6 and various bboxes."""
import numpy as np
from PIL import Image
import subprocess
import tempfile
from pathlib import Path


def ocr(img, x, y, w, h, psm):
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


img = np.array(Image.open("data/screenshots/tos/demo/261228/IMG_9450.PNG")).astype(np.uint8)

# ticker "NQ" - find exact location. From full scan, "NQ" is at y 200-300.
# Let me scan y 200-300 in fine bands to find "NQ".
for y in range(190, 300, 10):
    t = ocr(img, 0, y, 200, 30, "7")
    if t.strip():
        print(f"y {y}-{y+30}: {t!r}")