"""Verify spot1/spot2 whole-region OCR reliability against run counts."""
import glob

from utils_tos_screenshots import io, ocr, order_info, shares

files = sorted(glob.glob("data/screenshots/tos/demo/**/*.PNG", recursive=True))
files += sorted(glob.glob("data/screenshots/tos/live/**/*.PNG", recursive=True))

for spot_idx, (bbox, n_suffix) in enumerate(
    [([590, 982, 165, 30], 2), ([850, 1132, 123, 30], 0)]
):
    print(f"\n=== spot{spot_idx+1} {bbox} suffix={n_suffix} ===")
    for f in files:
        img = io.load_image(f)
        if order_info.read_order_state(img) != "FILLED":
            continue
        runs = shares._segment_fixed_height(img, bbox)
        if not runs:
            continue
        det = ocr.detect_value(img, tuple(bbox))
        # strip sign, keep digits
        sign = det[0] if det and det[0] in "+-" else "+"
        digits = "".join(ch for ch in det if ch.isdigit())
        # expected runs = 1 + len(digits) + n_suffix
        expected = 1 + len(digits) + n_suffix
        ok = "OK " if len(runs) == expected else "BAD"
        name = f.split("/")[-1]
        print(f"  {ok} {name:18s} runs={len(runs):2d} expected={expected:2d} ocr={det!r}")
