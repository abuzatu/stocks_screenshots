"""Find the TOTAL AVG. PRICE header position relative to the total value."""
import glob

import numpy as np

from utils_tos_screenshots import io, ocr

for fn in ["IMG_9476.PNG", "IMG_9488.PNG"]:
    matches = glob.glob(f"data/screenshots/tos/**/{fn}", recursive=True)
    img = io.load_image(matches[0])
    print(f"\n=== {fn} ===")
    # Scan the region around the total (spot2) and the header above it.
    # The total is at y~1132-1166. The header "TOTAL AVG. PRICE" is above.
    for y in range(1080, 1140, 10):
        text = ocr.ocr_text(img, (800, y, 370, 30), psm="7")
        if text.strip():
            print(f"  y={y}: {text!r}")
