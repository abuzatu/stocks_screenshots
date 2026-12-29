"""Test ocr_text with various ticker bboxes."""
from utils_tos_screenshots import io, ocr

img = io.load_image("data/screenshots/tos/demo/261228/IMG_9450.PNG")
for bbox in [(0, 200, 400, 100), (0, 200, 200, 80), (0, 200, 100, 80), (0, 195, 200, 85)]:
    print(f"{bbox}: {ocr.ocr_text(img, bbox)!r}")