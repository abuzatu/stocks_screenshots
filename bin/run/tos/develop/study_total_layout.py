"""Study the layout of the total (spot2) and the TOTAL AVG. PRICE header."""
import numpy as np

from utils_tos_screenshots import io, shares

# Use an image with 4 digits (IMG_9476 = 3456) and one with 3 digits (IMG_9488 = 900).
for fn in ["IMG_9476.PNG", "IMG_9488.PNG"]:
    import glob
    matches = glob.glob(f"data/screenshots/tos/**/{fn}", recursive=True)
    img = io.load_image(matches[0])
    print(f"\n=== {fn} ===")
    # spot2 (total) region
    bbox = [850, 1128, 130, 40]
    runs = shares._segment_fixed_height(img, bbox)
    print(f"spot2 runs: {len(runs)}")
    for i, r in enumerate(runs):
        print(f"  run{i}: x={r[0]} w={r[2]} (right edge = {r[0]+r[2]})")
