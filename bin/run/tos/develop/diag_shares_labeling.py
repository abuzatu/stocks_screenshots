"""Diagnose how to label shares digit runs across all images.

For every demo/live image and every spot, segment into fixed-height column runs
and OCR each run individually (single char). Prints a compact table so we can
see whether per-run OCR is reliable enough to rebuild glyph_sources.
"""
import glob
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from utils_tos_screenshots import io, order_info, shares

SUFFIX_RUNS = (1, 2, 0)


def ocr_one(image, left, top, w, h):
    """OCR a single upscaled run region as one character."""
    region = image[top : top + h, left : left + w]
    pil = Image.fromarray(region.astype(np.uint8))
    # pad and upscale
    pil = pil.resize(((w) * 8, (h) * 8), Image.LANCZOS)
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


files = sorted(glob.glob("data/screenshots/tos/demo/**/*.PNG", recursive=True))
files += sorted(glob.glob("data/screenshots/tos/live/**/*.PNG", recursive=True))

print(f"{len(files)} images total\n")

for spot_idx, (bbox, n_suffix) in enumerate(zip(
    [[48, 517, 160, 20], [590, 982, 165, 30], [850, 1132, 123, 30]],
    SUFFIX_RUNS,
)):
    print(f"=== spot {spot_idx} {bbox} suffix={n_suffix} ===")
    for f in files:
        img = io.load_image(f)
        state = order_info.read_order_state(img)
        if spot_idx > 0 and state != "FILLED":
            continue
        runs = shares._segment_fixed_height(img, bbox)
        if not runs:
            continue
        whole = ocr_one(img, bbox[0], bbox[1], bbox[2], bbox[3]) if False else ""
        labels = []
        for r in runs:
            left, top, w, h = r[0], r[1], r[2], r[3]
            labels.append(ocr_one(img, left, top, w, h))
        name = f.split("/")[-1]
        print(f"  {name:18s} runs={len(runs):2d} labels={labels}")