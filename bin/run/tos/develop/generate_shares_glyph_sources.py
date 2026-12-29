"""Auto-generate complete glyph_sources for every shares spot.

Scans all demo screenshots (recursively), reads each spot's rendered value
(``+{value}.0``), and records one glyph source per digit (0-9) per spot.
"""
import glob
import json
import os

from utils_tos_screenshots import io, ocr, shares

SHARES = "configs/tos/shares.json"
SCREENSHOTS = "data/screenshots/tos/demo/**/*.PNG"


def main():
    raw = json.loads(open(SHARES).read())
    files = sorted(glob.glob(SCREENSHOTS, recursive=True))

    for spot in raw["spots"]:
        bbox = spot["erase_bbox"]
        # The rendered value is "+{value}.0"; we read the digits via OCR and
        # reconstruct the full display string.
        char_source = {}  # char -> (image, run_index)
        for f in files:
            img = io.load_image(f)
            # Read the digits at this spot (the value without '+' and '.0').
            value = ocr.detect_value(img, tuple(bbox))
            if not value:
                continue
            # Reconstruct the full display string: '+' + digits + '.0'.
            display = "+" + value + ".0"
            # Segment the spot into runs; run 0 is '+', then digits, then '.', '0'.
            runs = shares._segment_runs(img, bbox)
            if len(runs) != len(display):
                continue
            for ch, run_idx in zip(display, range(len(runs))):
                if ch not in char_source:
                    char_source[ch] = (os.path.basename(f), run_idx)

        glyph_sources = {}
        for ch, (img_name, run_idx) in sorted(char_source.items()):
            glyph_sources[ch] = {
                "image": f"data/screenshots/tos/demo/{img_name}",
                "bbox": list(bbox),
                "run": run_idx,
            }

        spot["glyph_sources"] = glyph_sources
        print(f"spot {bbox}: {len(glyph_sources)} glyphs -> {sorted(glyph_sources)}")

    with open(SHARES, "w") as fh:
        json.dump(raw, fh, indent=4)
    print(f"\nWrote {SHARES}")


if __name__ == "__main__":
    main()