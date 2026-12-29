"""Scan the 261229 demo images for order state and share values."""
import glob
import os
from utils_tos_screenshots import io, order_info

files = sorted(glob.glob("data/screenshots/tos/demo/261229/*.PNG"))
print(f"{len(files)} images")

for f in files:
    img = io.load_image(f)
    state = order_info.read_order_state(img)
    shares = order_info.read_shares(img)
    row = order_info.read_order_row(img)
    print(f"{os.path.basename(f)}: state={state} shares={shares!r} row={row}")