"""Debug read_trade_number on live screenshots."""
import glob
import os
from utils_tos_screenshots import io, trade_number

live_folder = "data/screenshots/tos/live/261228"
files = sorted(glob.glob(os.path.join(live_folder, "*.PNG")))
print(f"Found {len(files)} files")
for f in files:
    img = io.load_image(f)
    num = trade_number.read_trade_number(img)
    print(f"{os.path.basename(f)}: {num!r}")