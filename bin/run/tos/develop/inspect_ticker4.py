"""OCR the top band (y 59-96) which may be the ticker."""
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


for fn in ["IMG_9450.PNG", "IMG_9451.PNG", "IMG_9452.PNG"]:
    img = np.array(Image.open(f"data/screenshots/tos/demo/261228/{fn}")).astype(np.uint8)
    # top band y 55..100
    t7 = ocr_region(img, 0, 55, 600, 45, psm="7")
    t6 = ocr_region(img, 0, 55, 600, 45, psm="6")
    # also try left half only
    tl = ocr_region(img, 0, 55, 300, 45, psm="7")
    print(f"{fn}: psm7={t7!r} psm6={t6!r} left={tl!r}")