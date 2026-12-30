"""Dump spot1 and spot2 digit runs (compact) for all FILLED images to decode values."""
import glob

from utils_tos_screenshots import io, order_info, shares

files = sorted(glob.glob("data/screenshots/tos/demo/**/*.PNG", recursive=True))
files += sorted(glob.glob("data/screenshots/tos/live/**/*.PNG", recursive=True))

for spot_idx, (bbox, n_suffix) in enumerate(
    [([590, 982, 165, 30], 2), ([850, 1132, 123, 30], 0)]
):
    print(f"\n########## spot{spot_idx+1} {bbox} suffix={n_suffix} ##########")
    for f in files:
        img = io.load_image(f)
        if order_info.read_order_state(img) != "FILLED":
            continue
        runs = shares._segment_fixed_height(img, bbox)
        if not runs:
            continue
        name = f.split("/")[-1]
        # sign = run0, digits = runs[1 : 1+n_digits], suffix = rest
        n_digits = len(runs) - 1 - n_suffix
        digit_runs = runs[1 : 1 + n_digits]
        print(f"\n### {name} ({n_digits} digits)")
        for i, r in enumerate(digit_runs):
            mask = r[5]
            print(f"  d{i} w={r[2]}:")
            for row in mask:
                print("    " + "".join("#" if v else "." for v in row))
