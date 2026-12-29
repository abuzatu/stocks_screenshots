"""Find the exact shares value in the demo screenshot."""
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

# shares ink at x 50..185, y 519..539
print("shares region (50,519,135,20):")
print("  psm7:", repr(ocr_region(img, 50, 519, 135, 20, psm="7")))
print("  psm7 digits:", repr(ocr_region(img, 50, 519, 135, 20, psm="7", whitelist="0123456789.+")))

# Try wider/taller
print("shares region (45,515,160,25):")
print("  psm7:", repr(ocr_region(img, 45, 515, 160, 25, psm="7")))
print("  psm7 digits:", repr(ocr_region(img, 45, 515, 160, 25, psm="7", whitelist="0123456789.+")))

# The order row shows the shares too. Check the full order row region.
print("order row (0,560,400,40):")
print("  psm7:", repr(ocr_region(img, 0, 560, 400, 40, psm="7")))

# Check the summary line at y 1100-1200
print("summary (0,1100,400,100):")
print("  psm7:", repr(ocr_region(img, 0, 1100, 400, 100, psm="7")))