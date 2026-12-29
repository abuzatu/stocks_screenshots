"""Regenerate shares glyph sources from verified FILLED-order images.

Each glyph source's ``run`` is the character's position in the source image's
segmented value: run 0 is '+', run i+1 is the digit at position i, and the '.0'
suffix is merged into the final run.
"""
import json

from utils_tos_screenshots import io, shares

SHARES = "configs/tos/shares.json"

# Verified FILLED-order share values (digits only), from full-image scans.
# (image_path, value)
FILLED_VALUES = [
    ("data/screenshots/tos/demo/IMG_9414.PNG", "200"),
    ("data/screenshots/tos/demo/IMG_9434.PNG", "100"),
    ("data/screenshots/tos/demo/IMG_9431.PNG", "1932"),
    ("data/screenshots/tos/demo/261229/IMG_9477.PNG", "1678"),
    ("data/screenshots/tos/demo/261229/IMG_9480.PNG", "1986"),
    ("data/screenshots/tos/demo/261229/IMG_9481.PNG", "1554"),
]


def find_run(image, bbox, value, ch):
    """Return the run index of ``ch`` in the segmented value, or -1."""
    runs = shares._segment_runs(image, bbox)
    n = len(value)
    if ch == "+":
        return 0
    if ch == ".":
        # '.' is part of the merged '.0' suffix, the last run.
        return len(runs) - 1
    # digit: its position in the value + 1 (after the '+')
    idx = value.find(ch)
    if idx < 0:
        return -1
    run = idx + 1
    return run if run < len(runs) else -1


def main():
    raw = json.loads(open(SHARES).read())

    # Pre-load all source images (once).
    images = {img_path: io.load_image(img_path) for img_path, _ in FILLED_VALUES}

    for spot_idx, spot in enumerate(raw["spots"]):
        bbox = spot["erase_bbox"]
        glyph_sources = {}

        for ch in "+.0123456789":
            for img_path, value in FILLED_VALUES:
                if ch not in value and ch not in "+.":
                    continue
                img = images[img_path]
                run = find_run(img, bbox, value, ch)
                if run >= 0:
                    glyph_sources[ch] = {
                        "image": img_path,
                        "bbox": list(bbox),
                        "run": run,
                    }
                    break

        spot["glyph_sources"] = glyph_sources
        print(f"spot {spot_idx} {bbox}: {len(glyph_sources)} glyphs -> {sorted(glyph_sources)}")

    with open(SHARES, "w") as fh:
        json.dump(raw, fh, indent=4)
    print(f"\nWrote {SHARES}")


if __name__ == "__main__":
    main()