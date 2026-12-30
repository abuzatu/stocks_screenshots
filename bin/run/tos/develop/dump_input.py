"""Check the input image IMG_9488's actual shares value."""
import glob

from utils_tos_screenshots import io, shares

img = io.load_image("data/screenshots/tos/demo/261229_2/IMG_9488.PNG")

for spot_idx, bbox in enumerate(
    [[48, 515, 170, 35], [590, 978, 170, 40], [850, 1128, 130, 40]]
):
    runs = shares._segment_fixed_height(img, bbox)
    print(f"\n=== spot{spot_idx} ({len(runs)} runs) ===")
    for i, r in enumerate(runs):
        mask = r[5]
        print(f"  run{i} x={r[0]} w={r[2]}:")
        for row in mask:
            print("    " + "".join("#" if v else "." for v in row))
