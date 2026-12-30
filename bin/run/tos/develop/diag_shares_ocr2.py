"""Test improved per-run OCR (binarize + invert + nearest upscale)."""
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from utils_tos_screenshots import io, shares


def ocr_run(run):
    left, top, w, h, rgb, mask = run
    # Build black-on-white binarized image with padding.
    pad = 3
    canvas = np.full((h + 2 * pad, w + 2 * pad), 255, dtype=np.uint8)
    ink = np.where(mask, 0, 255).astype(np.uint8)
    canvas[pad : pad + h, pad : pad + w] = ink
    pil = Image.fromarray(canvas)
    pil = pil.resize((canvas.shape[1] * 10, canvas.shape[0] * 10), Image.NEAREST)
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = tmp.name
    pil.save(tmp_path)
    try:
        r = subprocess.run(
            ["tesseract", tmp_path, "-", "--psm", "10",
             "-c", "tessedit_char_whitelist=0123456789."],
            capture_output=True, text=True, timeout=30,
        )
        return r.stdout.strip().replace("\n", "")
    finally:
        Path(tmp_path).unlink(missing_ok=True)


import glob

for fn in ["IMG_9450.PNG", "IMG_9451.PNG", "IMG_9454.PNG", "IMG_9459 2.PNG",
           "IMG_9414.PNG", "IMG_9471.PNG", "IMG_9476.PNG"]:
    matches = glob.glob(f"data/screenshots/tos/demo/**/{fn}", recursive=True)
    if not matches:
        print(f"=== {fn}: NOT FOUND ===")
        continue
    img = io.load_image(matches[0])
    print(f"=== {fn} ({matches[0]}) ===")
    for spot_idx, bbox in enumerate(
        [[48, 517, 160, 20], [590, 982, 165, 30], [850, 1132, 123, 30]]
    ):
        runs = shares._segment_fixed_height(img, bbox)
        if not runs:
            print(f"  spot{spot_idx}: no runs")
            continue
        labels = [ocr_run(r) for r in runs]
        widths = [r[2] for r in runs]
        heights = [r[3] for r in runs]
        print(f"  spot{spot_idx}: {labels}  w={widths} h={heights}")