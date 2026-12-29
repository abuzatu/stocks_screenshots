"""Test read_order_state on FILLED and WORKING images."""
from utils_tos_screenshots import io, order_info

for fn in ["data/screenshots/tos/demo/261228/IMG_9450.PNG", "data/screenshots/tos/demo/IMG_9470.PNG"]:
    img = io.load_image(fn)
    state = order_info.read_order_state(img)
    print(f"{fn}: {state}")