"""Regenerate shares glyph sources from an authoritative CSV of image->shares.

The CSV has two columns: ``image_filename,shares_value`` (no header, or a header
row that is skipped). The shares value is the SAME in all three spots; spot0 and
spot1 have a trailing ".0" suffix (two runs: "." and "0"), spot2 has no suffix.

For each spot, we segment the image into fixed-height column runs and label each
digit run using the CSV value, recording the first image+run where each
character appears. This learns all 10 digits per spot in one pass.
"""
import csv
import glob
import json

from utils_tos_screenshots import io, order_info, shares

SHARES = "configs/tos/shares.json"
GROUND_TRUTH_CSV = "configs/tos/ground_truth.csv"
# spot0 and spot1 have a ".0" suffix (2 runs: "." and "0"); spot2 has none.
SUFFIX_RUNS = (2, 2, 0)


def _find_image(basename):
    """Find an image by basename, tolerating a missing " 2" suffix.

    Some files are named ``IMG_9455 2.PNG`` (with a space and "2"), but the CSV
    may list them as ``IMG_9455.PNG``. We first try the exact name, then fall
    back to matching the numeric prefix (e.g. ``IMG_9455`` -> ``IMG_9455 2.PNG``).
    """
    matches = glob.glob(f"data/screenshots/tos/**/{basename}", recursive=True)
    if matches:
        return matches[0]
    # Fall back: match by the leading "IMG_XXXX" prefix.
    import re
    m = re.match(r"(IMG_\d+)", basename)
    if m:
        prefix = m.group(1)
        matches = glob.glob(f"data/screenshots/tos/**/{prefix}*.PNG", recursive=True)
        if matches:
            return matches[0]
    return None


def _load_ground_truth(csv_path):
    """Return {basename: (sign, digit_string)}.

    The CSV value may include a leading sign (``-1200``) or not (``50``). If no
    sign is present, it defaults to ``+``.
    """
    gt = {}
    with open(csv_path, newline="") as fh:
        reader = csv.reader(fh)
        for row in reader:
            if not row or not row[0].strip():
                continue
            name = row[0].strip()
            value = row[1].strip() if len(row) > 1 else ""
            # Skip a header row.
            if name.lower() in ("image", "filename", "image_filename"):
                continue
            if not value:
                continue
            sign = value[0] if value[0] in "+-" else "+"
            digits = value[1:] if value[0] in "+-" else value
            gt[name] = (sign, digits)
    return gt


def main():
    gt = _load_ground_truth(GROUND_TRUTH_CSV)
    if not gt:
        raise SystemExit(f"No ground truth found in {GROUND_TRUTH_CSV}")

    raw = json.loads(open(SHARES).read())

    for spot_idx, spot in enumerate(raw["spots"]):
        bbox = spot["erase_bbox"]
        n_suffix = SUFFIX_RUNS[spot_idx]

        char_src: dict[str, tuple[str, int]] = {}

        for basename, (sign, digits) in gt.items():
            f = _find_image(basename)
            if f is None:
                continue
            img = io.load_image(f)
            if spot_idx > 0 and order_info.read_order_state(img) != "FILLED":
                continue

            runs = shares._segment_fixed_height(img, bbox)
            if not runs:
                continue

            # The spot may show fewer digits than the CSV value (e.g. the total
            # column is shorter than the summary/fills). Learn only the digits
            # that actually fit in the available runs.
            n_available = len(runs) - 1 - n_suffix
            if n_available < 1:
                continue
            digits_fit = digits[:n_available]

            if sign not in char_src:
                char_src[sign] = (f, 0)
            for i, ch in enumerate(digits_fit):
                if ch not in char_src:
                    char_src[ch] = (f, 1 + i)
            if n_suffix and "." not in char_src:
                char_src["."] = (f, 1 + len(digits_fit))

        glyph_sources = {}
        for ch in "+-.0123456789":
            if ch in char_src:
                img_path, run = char_src[ch]
                glyph_sources[ch] = {"image": img_path, "bbox": list(bbox), "run": run}

        spot["glyph_sources"] = glyph_sources
        print(f"spot {spot_idx} {bbox}: {len(glyph_sources)} glyphs -> {sorted(glyph_sources)}")

    with open(SHARES, "w") as fh:
        json.dump(raw, fh, indent=4)
    print(f"\nWrote {SHARES}")


if __name__ == "__main__":
    main()
