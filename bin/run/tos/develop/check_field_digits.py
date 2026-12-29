"""Report which digits are present/missing for each field across all demo images."""
import glob
import json
import os

from utils_tos_screenshots import io, layout, ocr

LAYOUT = "configs/tos/order_limit.json"
SCREENSHOTS = "data/screenshots/tos/demo/**/*.PNG"

# Characters each field can contain.
FIELD_CHARS = {
    "order_limit": "0123456789.",
    "filled_price": "0123456789.",
    "order_date": "0123456789/,",
    "order_time": "0123456789:",
    "filled_date": "0123456789/.,-",
    "filled_time": "0123456789:",
}


def main():
    fields = layout.load_layout(LAYOUT)
    files = sorted(glob.glob(SCREENSHOTS, recursive=True))

    for name, field in fields.items():
        allowed = FIELD_CHARS.get(name, "0123456789")
        seen = set()
        for f in files:
            img = io.load_image(f)
            for box in field.boxes:
                value = ocr.detect_value(img, box)
                for ch in value:
                    if ch in allowed:
                        seen.add(ch)
        missing = [ch for ch in allowed if ch not in seen]
        print(f"{name}: present={sorted(seen)} missing={missing}")


if __name__ == "__main__":
    main()