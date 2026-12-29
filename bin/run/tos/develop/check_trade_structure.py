"""Check the trade number structure in demo and live images."""
from utils_tos_screenshots import io, trade_number

demo = io.load_image("data/screenshots/tos/demo/261228/IMG_9450.PNG")
live = io.load_image("data/screenshots/tos/live/261228_2/IMG_9464.PNG")

demo_num = trade_number.read_trade_number(demo)
live_num = trade_number.read_trade_number(live)
print(f"demo trade number: {demo_num!r} (len={len(demo_num)})")
print(f"live trade number: {live_num!r} (len={len(live_num)})")