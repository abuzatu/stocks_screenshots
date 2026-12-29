"""Debug the shares segmentation for source images."""
import numpy as np
from PIL import Image
from utils_tos_screenshots import shares

# Check the segmentation of the source images at the shares spot (y 517).
for fn, value in [("IMG_9471.PNG", "8888"), ("IMG_9470.PNG", "1800"), ("IMG_9414.PNG", "200")]:
    img = np.array(Image.open(f"data/screenshots/tos/demo/{fn}")).astype(np.int32)
    bbox = [48, 517, 160, 20]
    runs = shares._segment_runs(img, bbox)
    display = "+" + value + ".0"
    print(f"{fn} value={value} display={display!r} runs={len(runs)}")
    for i, r in enumerate(runs):
        print(f"  run{i}: x={r[0]} w={r[2]} h={r[3]}")