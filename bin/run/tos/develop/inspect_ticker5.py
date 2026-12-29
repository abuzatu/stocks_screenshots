"""Find ticker by scanning full width in y 150-260 with column info."""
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
    cmd = ["tesseract", tmp_path, "-", "--psm", psm]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    Path(tmp_path).unlink(missing_ok=True)
    return result.stdout.strip()


img = np.array(Image.open("data/screenshots/tos/demo/261228/IMG_9450.PNG")).astype(np.uint8)

# Find ink columns in y 150..260 to locate text blocks horizontally.
g = img[150:260, 0:1170].mean(axis=2)
bg = int(np.median(g))
m = g > bg + 12
colsum = m.sum(axis=0)
# print contiguous column bands
in_band = False
for x in range(1170):
    if colsum[x] > 0 and not in_band:
        start = x
        in_band = True
    elif colsum[x] == 0 and in_band:
        print(f"  col band x {start}..{x-1} (w={x-start})")
        in_band = False
if in_band:
    print(f"  col band x {start}..1169")

# OCR each column band
print("\n=== OCR each band ===")
in_band = False
bands = []
for x in range(1170):
    if colsum[x] > 0 and not in_band:
        start = x
        in_band = True
    elif colsum[x] == 0 and in_band:
        bands.append((start, x - 1))
        in_band = False
if in_band:
    bands.append((start, 1169))

for (a, b) in bands:
    text = ocr_region(img, a, 150, b - a + 1, 110, psm="7")
    print(f"  x {a}..{b}: {text!r}")