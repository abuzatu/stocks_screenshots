"""Full OCR scan of the new images to understand their actual content."""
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
    result = subprocess.run(["tesseract", tmp_path, "-", "--psm", psm],
                            capture_output=True, text=True, timeout=30)
    Path(tmp_path).unlink(missing_ok=True)
    return result.stdout.strip()


for fn in ["IMG_9470.PNG", "IMG_9471.PNG", "IMG_9472.PNG"]:
    img = np.array(Image.open(f"data/screenshots/tos/demo/{fn}")).astype(np.uint8)
    print(f"\n=== {fn} ===")
    for y in range(0, 1200, 100):
        text = ocr_region(img, 0, y, 1170, 100, psm="6")
        text = " | ".join(text.splitlines())
        if text.strip():
            print(f"  y {y}-{y+100}: {text!r}")