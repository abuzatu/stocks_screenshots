"""Find a real '5' digit in spot0 by checking candidate images."""
import glob

from utils_tos_screenshots import io, shares

# Candidate images whose spot0 value might contain a '5'.
# From whole-OCR: IMG_9430 "1175", IMG_9470/9471/9472 "1215", IMG_9449 "500".
candidates = [
    "IMG_9430.PNG",
    "IMG_9470.PNG",
    "IMG_9471.PNG",
    "IMG_9472.PNG",
    "IMG_9449.PNG",
    "IMG_9420.PNG",
    "IMG_9453.PNG",
    "IMG_9457 2.PNG",
]

for fn in candidates:
    matches = glob.glob(f"data/screenshots/tos/**/{fn}", recursive=True)
    if not matches:
        print(f"{fn}: NOT FOUND")
        continue
    img = io.load_image(matches[0])
    runs = shares._segment_fixed_height(img, [48, 515, 170, 35])
    if not runs:
        print(f"{fn}: no runs")
        continue
    print(f"\n### {fn} ({len(runs)} runs)")
    for i, r in enumerate(runs):
        mask = r[5]
        print(f"  run{i} x={r[0]} w={r[2]}:")
        for row in mask:
            print("    " + "".join("#" if v else "." for v in row))
