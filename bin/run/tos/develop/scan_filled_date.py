"""Scan filled_date bbox across 261228/261229 images (state + OCR + runs)."""
import glob
import os

from utils_tos_screenshots import io, ocr, order_info, glyphs, layout

BBOX = [48, 984, 225, 36]
LAYOUT = "configs/tos/order_limit.json"

fields = layout.load_layout(LAYOUT)
fd = fields["filled_date"]

files = sorted(glob.glob("data/screenshots/tos/demo/2612*/*.PNG"))
for f in files:
    img = io.load_image(f)
    state = order_info.read_order_state(img)
    text = ocr.detect_value(img, tuple(BBOX))
    try:
        seg = glyphs.segment_field(img, fd, text, bbox=tuple(BBOX))
        nruns = len(seg)
    except ValueError as e:
        nruns = f"ERR:{e}"
    print(f"{os.path.basename(os.path.dirname(f))}/{os.path.basename(f)}: state={state} filled_date={text!r} runs={nruns}")