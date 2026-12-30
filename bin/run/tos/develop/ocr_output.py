"""Read the actual output image's shares using OCR (same as the user sees)."""
from utils_tos_screenshots import io, ocr

img = io.load_image("data/screenshots/tos/results/261229Test03.png")

for spot_idx, bbox in enumerate(
    [[48, 517, 160, 32], [590, 982, 165, 34], [850, 1132, 123, 34]]
):
    det = ocr.detect_value(img, tuple(bbox))
    print(f"spot{spot_idx} {bbox}: OCR = {det!r}")
