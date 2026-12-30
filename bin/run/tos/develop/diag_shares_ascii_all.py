"""Dump ASCII art for every image's spot0 digit runs, to decode ground truth.

We already know the sign is run0 and the last run is the merged ".0" suffix.
The middle runs are the digits. Print them compactly so we can read each digit.
"""
import glob

from utils_tos_screenshots import io, shares

files = sorted(glob.glob("data/screenshots/tos/demo/**/*.PNG", recursive=True))
files += sorted(glob.glob("data/screenshots/tos/live/**/*.PNG", recursive=True))

for f in files:
    img = io.load_image(f)
    runs = shares._segment_fixed_height(img, [48, 517, 160, 20])
    if not runs:
        continue
    name = f.split("/")[-1]
    # sign = run0, digits = runs[1:-1], suffix = last run
    digit_runs = runs[1:-1]
    print(f"\n### {name}  ({len(digit_runs)} digits)")
    for i, r in enumerate(digit_runs):
        left, top, w, h, rgb, mask = r
        print(f"  digit{i} x={left} w={w}:")
        for row in mask:
            print("    " + "".join("#" if v else "." for v in row))