"""Auto-generate complete glyph_sources for every field.

Scans all screenshots, finds a screenshot where each character appears in each
field's box, and writes the complete glyph_sources into the layout JSON.
"""
import glob
import json
import os

from utils_tos_screenshots import io, layout, ocr

LAYOUT = "configs/tos/order_limit.json"
SCREENSHOTS = "data/screenshots/tos/demo/*.PNG"


def main():
    fields = layout.load_layout(LAYOUT)
    files = sorted(glob.glob(SCREENSHOTS))

    # Load the raw JSON to preserve structure and update glyph_sources.
    raw = json.loads(open(LAYOUT).read())

    for name, field in fields.items():
        box = field.bbox
        # Find a screenshot + value for each character that appears in this box.
        char_source = {}  # char -> (image, value)
        for f in files:
            img = io.load_image(f)
            value = ocr.detect_value(img, box)
            if not value:
                continue
            for ch in value:
                if ch not in char_source:
                    char_source[ch] = (os.path.basename(f), value)

        # Build glyph_sources entries.
        glyph_sources = {}
        for ch, (img_name, value) in sorted(char_source.items()):
            glyph_sources[ch] = {
                "image": f"data/screenshots/tos/demo/{img_name}",
                "value": value,
                "bbox": list(box),
            }

        # Update the raw config.
        raw["fields"][name]["glyph_sources"] = glyph_sources
        print(f"{name}: {len(glyph_sources)} glyph sources -> {sorted(glyph_sources)}")

    with open(LAYOUT, "w") as fh:
        json.dump(raw, fh, indent=4)
    print(f"\nWrote {LAYOUT}")


if __name__ == "__main__":
    main()