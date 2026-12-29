"""Verify IMG_9476 and IMG_9478 share values."""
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


for fn in ["IMG_9476.PNG", "IMG_9478.PNG"]:
    img = np.array(Image.open(f"data/screenshots/tos/demo/261229/{fn}")).astype(np.uint8)
    print(f"\n=== {fn} ===")
    # summary shares at y 500-600
    print(f"  summary (y500-600): {ocr_region(img, 0, 500, 500, 100, '6')!r}")
    # fills table Qty at y ~980
    print(f"  fills Qty (y960-1000): {ocr_region(img, 560, 960, 200, 40, '7')!r}")
    # TOTAL at y 1100-1200
    print(f"  TOTAL (y1100-1200): {ocr_region(img, 0, 1100, 500, 100, '6')!r}")