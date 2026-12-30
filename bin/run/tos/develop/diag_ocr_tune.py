"""Tune single-character OCR for the TOS shares digits.

Ground truth (decoded from ASCII art):
  IMG_9450 spot0: - 1 9 0 0 0
  IMG_9451 spot0: - 7 0 0 0
  IMG_9454 spot0: - 1 0 0 0
  IMG_9476 spot0: + 2 7 4 8 0
"""
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from utils_tos_screenshots import io, shares

GT = {
    "IMG_9450.PNG": "19000",
    "IMG_9451.PNG": "7000",
    "IMG_9454.PNG": "1000",
    "IMG_9476.PNG": "27480",
}


def ocr_digit(mask, psm, scale, fill):
    h, w = mask.shape
    pad = 2
    canvas = np.full((h + 2 * pad, w + 2 * pad), 255, dtype=np.uint8)
    canvas[pad : pad + h, pad : pad + w] = np.where(mask, 0, 255).astype(np.uint8)
    pil = Image.fromarray(canvas)
    # upscale
    pil = pil.resize(
        (canvas.shape[1] * scale, canvas.shape[0] * scale),
        Image.NEAREST if fill == "nearest" else Image.LANCZOS,
    )
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = tmp.name
    pil.save(tmp_path)
    try:
        r = subprocess.run(
            ["tesseract", tmp_path, "-", "--psm", str(psm),
             "-c", "tessedit_char_whitelist=0123456789"],
            capture_output=True, text=True, timeout=30,
        )
        return r.stdout.strip().replace("\n", "")
    finally:
        Path(tmp_path).unlink(missing_ok=True)


configs = []
for psm in (10, 7, 8, 13):
    for scale in (4, 6, 8):
        for fill in ("nearest", "lanczos"):
            configs.append((psm, scale, fill))

for fn, truth in GT.items():
    import glob
    matches = glob.glob(f"data/screenshots/tos/demo/**/{fn}", recursive=True)
    img = io.load_image(matches[0])
    runs = shares._segment_fixed_height(img, [48, 517, 160, 20])
    digit_runs = runs[1:]  # skip sign
    masks = [r[5] for r in digit_runs]
    print(f"\n=== {fn} truth={truth} ({len(masks)} digits) ===")
    for psm, scale, fill in configs:
        labels = [ocr_digit(m, psm, scale, fill) for m in masks]
        joined = "".join(labels)
        ok = "OK " if joined == truth else "   "
        print(f"  {ok} psm={psm:2d} scale={scale} {fill:7s} -> {labels} {'|'.join(joined)}")