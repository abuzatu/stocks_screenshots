"""Print whole-region OCR for each shares spot across all images."""
import glob

from utils_tos_screenshots import io, ocr, order_info, shares

files = sorted(glob.glob("data/screenshots/tos/demo/**/*.PNG", recursive=True))
files += sorted(glob.glob("data/screenshots/tos/live/**/*.PNG", recursive=True))

for spot_idx, bbox in enumerate(
    [[48, 517, 160, 20], [590, 982, 165, 30], [850, 1132, 123, 30]]
):
    print(f"\n=== spot {spot_idx} {bbox} ===")
    for f in files:
        img = io.load_image(f)
        if spot_idx > 0 and order_info.read_order_state(img) != "FILLED":
            continue
        runs = shares._segment_fixed_height(img, bbox)
        det = ocr.detect_value(img, tuple(bbox))
        n = len(runs) if runs else 0
        name = f.split("/")[-1]
        print(f"  {name:18s} runs={n:2d} ocr={det!r}")