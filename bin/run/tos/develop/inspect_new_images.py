"""Inspect the new images IMG_9470-9472 to see their field values."""
from utils_tos_screenshots import io, ocr, order_info

for fn in ["IMG_9470.PNG", "IMG_9471.PNG", "IMG_9472.PNG"]:
    img = io.load_image(f"data/screenshots/tos/demo/{fn}")
    print(f"\n=== {fn} ===")
    # order_limit at y 566
    print(f"  order_limit (y566): {ocr.detect_value(img, (164, 566, 93, 30))!r}")
    # order row
    print(f"  order row: {order_info.read_order_row(img)}")
    # shares
    print(f"  shares: {order_info.read_shares(img)!r}")
    # filled_date (fills table)
    print(f"  filled_date (y~1000): {ocr.detect_value(img, (0, 1000, 400, 40))!r}")