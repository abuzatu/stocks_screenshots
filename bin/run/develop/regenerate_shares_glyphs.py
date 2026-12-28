 De"""Regenerate shares glyph sources using known share values (not OCR).

The share value is rendered as ``+{value}.0``. We use a hardcoded mapping of
image -> share value (determined from the full-image scan) to find the correct
run index for each digit.
"""
import json

SHARES = "configs/shares.json"

# image -> share value (digits only), from the full-image scan.
KNOWN_VALUES = {
    "IMG_9414.PNG": "200",
    "IMG_9434.PNG": "100",
    "IMG_9125 3.PNG": "19764",
    "IMG_9444.PNG": "197",
    "IMG_9430.PNG": "1175",
    "IMG_9442.PNG": "1702",
    "IMG_9137.PNG": "922",
    "IMG_9130 2.PNG": "2472",
    "IMG_9471.PNG": "8888",
    "IMG_9470.PNG": "1800",
    "IMG_9431.PNG": "1932",
    "IMG_9440.PNG": "2212",
    "IMG_9432.PNG": "200",
    "IMG_9427.PNG": "211",
    "IMG_9417.PNG": "29901",
    "IMG_9415.PNG": "44100",
}


def main():
    raw = json.loads(open(SHARES).read())

    for spot in raw["spots"]:
        bbox = spot["erase_bbox"]
        # For each digit 0-9, find an image whose value contains it, and the
        # run index (the '+' prefix is run 0, then digits, then '.', '0').
        glyph_sources = {}
        # '+' and '.' are always present.
        for ch in "+.":
            for img_name, value in KNOWN_VALUES.items():
                display = "+" + value + ".0"
                if ch in display:
                    glyph_sources[ch] = {
                        "image": f"data/screenshots/demo/{img_name}",
                        "bbox": list(bbox),
                        "run": display.index(ch),
                    }
                    break

        for digit in "0123456789":
            for img_name, value in KNOWN_VALUES.items():
                display = "+" + value + ".0"
                if digit in value:
                    glyph_sources[digit] = {
                        "image": f"data/screenshots/demo/{img_name}",
                        "bbox": list(bbox),
                        "run": display.index(digit),
                    }
                    break

        spot["glyph_sources"] = glyph_sources
        print(f"spot {bbox}: {len(glyph_sources)} glyphs -> {sorted(glyph_sources)}")

    with open(SHARES, "w") as fh:
        json.dump(raw, fh, indent=4)
    print(f"\nWrote {SHARES}")


if __name__ == "__main__":
    main()