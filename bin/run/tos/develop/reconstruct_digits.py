"""Reconstruct each digit of the total value by OCRing each run individually.

This verifies the ACTUAL total value of each image (not assuming the CSV value).
"""
import csv
import glob

from utils_tos_screenshots import io, ocr, shares


def main():
    # Read CSV
    gt = {}
    with open("configs/tos/ground_truth.csv", newline="") as fh:
        reader = csv.reader(fh)
        for row in reader:
            if not row or not row[0].strip():
                continue
            name = row[0].strip()
            value = row[1].strip() if len(row) > 1 else ""
            if name.lower() in ("image", "filename", "image_filename"):
                continue
            if not value:
                continue
            gt[name] = value

    bbox = [820, 1132, 133, 34]

    for name, csv_val in gt.items():
        matches = glob.glob(f"data/screenshots/tos/**/{name}", recursive=True)
        if not matches:
            continue
        img = io.load_image(matches[0])
        cells = shares._segment_fixed_height(img, bbox)
        if not cells:
            continue

        # OCR each run individually to reconstruct the actual value.
        reconstructed = ""
        for i, c in enumerate(cells):
            # OCR the single run (with padding).
            x, y, w, h = c[0], c[1], c[2], c[3]
            digit = ocr.detect_value(img, (x - 2, y - 2, w + 4, h + 4))
            reconstructed += digit if digit else "?"

        print(f"{name}: CSV={csv_val}  reconstructed={reconstructed}")


if __name__ == "__main__":
    main()
