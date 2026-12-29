pwd
"""Check the trade numbers in the output images for duplicates."""
import glob
import os
from utils_tos_screenshots import io, trade_number

folder = "data/screenshots/tos/results/261228_22_batch"
files = sorted(glob.glob(os.path.join(folder, "*.PNG")))
print(f"{len(files)} output images")

numbers = {}
for f in files:
    img = io.load_image(f)
    num = trade_number.read_trade_number(img)
    name = os.path.basename(f)
    numbers[name] = num
    print(f"{name}: {num!r}")

# Check for duplicates
seen = {}
for name, num in numbers.items():
    if num in seen:
        print(f"\nDUPLICATE: {num!r} in {seen[num]} and {name}")
    else:
        seen[num] = name