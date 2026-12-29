"""Scan each shares spot of every 261229 image (OCR + run counts)."""
import glob
import os

from utils_tos_screenshots import io, ocr, shares

SPOTS = [
    ("summary", [48, 517, 160, 20]),
    ("fills_qty", [590, 982, 165, 30]),
    ("total", [850, 1132, 123, 30]),
]

files = sorted(glob.glob("data/screenshots/tos/demo/261229/*.PNG"))
for f in files:
    img = io.load_image(f)
    name = os.path.basename(f)
    parts = []
    for label, bbox in SPOTS:
        text = ocr.detect_value(img, tuple(bbox))
        runs = shares._segment_runs(img, bbox)
        parts.append(f"{label}=OCR:{text!r}/runs:{len(runs)}")
    print(f"{name}: " + " | ".join(parts))