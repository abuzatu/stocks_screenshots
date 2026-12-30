"""OCR the actual total value of each CSV image to compare with the CSV summary value."""
import csv
import glob

from utils_tos_screenshots import io, ocr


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

    # For each image, OCR the total value (spot2 bbox region).
    bbox = (820, 1132, 133, 34)
    for name, csv_val in gt.items():
        matches = glob.glob(f"data/screenshots/tos/**/{name}", recursive=True)
        if not matches:
            continue
        img = io.load_image(matches[0])
        # OCR the total value region (just the digits, before the @ price).
        # Use a slightly wider bbox to capture the full value.
        text = ocr.ocr_text(img, (820, 1132, 133, 34))
        print(f"{name}: CSV={csv_val}  OCR_total={text!r}")


if __name__ == "__main__":
    main()
