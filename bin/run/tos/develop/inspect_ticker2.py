"""Find the exact ticker symbol location in the demo screenshot header."""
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

# Find bright text rows in the header (y 0..300) to locate the ticker.
g = img[0:300, 0:600].mean(axis=2)
bg = int(np.median(g))
m = g > bg + 12
rowsum = m.sum(axis=1)
# print rows with ink
for y in range(300):
    if rowsum[y] > 0:
        print(f"y={y}: ink={rowsum[y]}")

# The ticker is likely the largest text. Find the row band with most ink.
print("\n=== contiguous ink bands ===")
in_band = False
for y in range(300):
    if rowsum[y] > 0 and not in_band:
        start = y
        in_band = True
    elif rowsum[y] == 0 and in_band:
        print(f"  band y {start}..{y-1} (h={y-start})")
        in_band = False
if in_band:
    print(f"  band y {start}..299")