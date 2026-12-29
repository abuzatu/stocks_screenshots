"""Scan all demo images and report their share values (to find available digits)."""
import glob
import os
from utils_tos_screenshots import io, order_info

files = sorted(glob.glob("data/screenshots/tos/demo/**/*.PNG", recursive=True))
print(f"{len(files)} demo images")

digits_seen = set()
for f in files:
    try:
        img = io.load_image(f)
        shares = order_info.read_shares(img)
        if shares:
            for ch in shares:
                digits_seen.add(ch)
            print(f"{os.path.basename(f)}: shares={shares!r}")
    except Exception as e:
        print(f"{os.path.basename(f)}: ERROR {e}")

print(f"\nDigits seen across all demo images: {sorted(digits_seen)}")