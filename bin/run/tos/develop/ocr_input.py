"""OCR the input image's shares to see the actual values."""
from utils_tos_screenshots import io, ocr

img = io.load_image("data/screenshots/tos/demo/261229_2/IMG_9488.PNG")

for spot_idx, bbox in enumerate(
    [[48, 517, 160, 32], [590, 982, 165, 34], [850, 1132, 123, 34]]
):
    det = ocr.detect_value(img, tuple(bbox))
    print(f"INPUT spot{spot_idx} {bbox}: OCR = {det!r}")
