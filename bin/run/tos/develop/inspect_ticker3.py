"""OCR the ticker band precisely."""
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


for fn in ["IMG_9450.PNG", "IMG_9451.PNG", "IMG_9452.PNG", "IMG_9453.PNG"]:
    img = np.array(Image.open(f"data/screenshots/tos/demo/261228/{fn}")).astype(np.uint8)
    # ticker band y 178..234, left side
    text = ocr_region(img, 0, 178, 500, 60, psm="7")
    text6 = ocr_region(img, 0, 178, 500, 60, psm="6")
    print(f"{fn}: psm7={text!r}  psm6={text6!r}")