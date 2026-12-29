"""Debug ticker and shares OCR regions."""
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

print("=== ticker region (0,200,400,100) ===")
print("psm7:", repr(ocr_region(img, 0, 200, 400, 100, psm="7")))
print("psm6:", repr(ocr_region(img, 0, 200, 400, 100, psm="6")))

# Find exact ticker ink location
g = img[200:300, 0:400].mean(axis=2)
bg = int(np.median(g))
m = g > bg + 12
ys, xs = np.where(m)
if len(xs):
    print(f"ticker ink: x {xs.min()}..{xs.max()} y {200+ys.min()}..{200+ys.max()}")

print("\n=== shares region (48,517,160,20) ===")
print("psm7:", repr(ocr_region(img, 48, 517, 160, 20, psm="7")))
print("psm7 digits:", repr(ocr_region(img, 48, 517, 160, 20, psm="7", whitelist="0123456789.+")))

# Find exact shares ink location
g2 = img[510:540, 0:300].mean(axis=2)
bg2 = int(np.median(g2))
m2 = g2 > bg2 + 12
ys2, xs2 = np.where(m2)
if len(xs2):
    print(f"shares ink: x {xs2.min()}..{xs2.max()} y {510+ys2.min()}..{510+ys2.max()}")