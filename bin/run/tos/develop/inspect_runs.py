"""Per-run OCR of each shares spot for given images (run -> character)."""
import sys
from PIL import Image
import numpy as np
import subprocess
import tempfile
from pathlib import Path

from utils_tos_screenshots import io, shares

SPOTS = [
    ("summary", [48, 517, 160, 20]),
    ("fills_qty", [590, 982, 165, 30]),
    ("total", [850, 1132, 123, 30]),
]


def ocr_single(rgb_crop):
    pil = Image.fromarray(rgb_crop.astype(np.uint8))
    w, h = pil.size
    pil = pil.resize((w * 12, h * 12), Image.LANCZOS)
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        t = tmp.name
    pil.save(t)
    try:
        res = subprocess.run(
            ["tesseract", t, "-", "--psm", "10",
             "-c", "tessedit_char_whitelist=+.0123456789"],
            capture_output=True, text=True, timeout=30,
        )
        return res.stdout.strip()
    finally:
        Path(t).unlink(missing_ok=True)


for fn in sys.argv[1:]:
    img = io.load_image(fn)
    print(f"\n=== {fn} ===")
    for label, bbox in SPOTS:
        runs = shares._segment_runs(img, bbox)
        x0, y0, w, h = bbox
        chars = []
        for run in runs:
            il, it, iw, ih, _rgb, _mask = run
            pad = 4
            cx0 = max(0, il - pad)
            cy0 = max(0, it - pad)
            cx1 = min(img.shape[1], il + iw + pad)
            cy1 = min(img.shape[0], it + ih + pad)
            crop = img[cy0:cy1, cx0:cx1]
            ch = ocr_single(crop)
            chars.append(ch.replace("\n", "?"))
        print(f"  {label} runs={len(runs)}: {chars}")