"""Test order_info extraction on a demo screenshot."""
from utils_tos_screenshots import io, order_info

img = io.load_image("data/screenshots/tos/demo/261228/IMG_9450.PNG")
print("ticker:", repr(order_info.read_ticker(img)))
print("row:", order_info.read_order_row(img))
print("shares:", repr(order_info.read_shares(img)))