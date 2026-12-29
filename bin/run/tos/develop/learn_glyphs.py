"""Learn glyph sources for every field by scanning all screenshots.

For each field's box, OCR every screenshot to find which characters appear in
that row's font, then report which characters are MISSING (not found in any
screenshot) so the user can create more screenshots.
"""
import glob
import os
import subprocess

from utils_tos_screenshots import io, layout, ocr

LAYOUT = "configs/tos/order_limit.json"
SCREENSHOTS = "data/screenshots/tos/demo/*.PNG"

# Characters we want to cover for each field type.
ALL_DIGITS = set("0123456789")
DATE_CHARS = set("0123456789/,")
TIME_CHARS = set("0123456789:")
PRICE_CHARS = set("0123456789.")


def main():
    fields = layout.load_layout(LAYOUT)
    files = sorted(glob.glob(SCREENSHOTS))

    for name, field in fields.items():
        box = field.bbox
        found = set()
        for f in files:
            img = io.load_image(f)
            value = ocr.detect_value(img, box)
            if value:
                found.update(value)

        # Determine the expected character set for this field.
        if "date" in name:
            expected = DATE_CHARS
        elif "time" in name:
            expected = TIME_CHARS
        else:
            expected = PRICE_CHARS

        missing = expected - found
        print(f"{name}: found={sorted(found)} missing={sorted(missing)}")


if __name__ == "__main__":
    main()