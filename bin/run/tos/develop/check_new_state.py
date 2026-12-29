"""Check the order state of the new images IMG_9470-9472."""
from utils_tos_screenshots import io, order_info

for fn in ["IMG_9470.PNG", "IMG_9471.PNG", "IMG_9472.PNG"]:
    img = io.load_image(f"data/screenshots/tos/demo/{fn}")
    state = order_info.read_order_state(img)
    shares = order_info.read_shares(img)
    print(f"{fn}: state={state} shares={shares!r}")