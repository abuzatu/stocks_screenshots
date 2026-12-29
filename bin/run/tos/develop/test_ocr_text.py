"""Test ocr_text directly."""
from utils_tos_screenshots import io, ocr

img = io.load_image("data/screenshots/tos/demo/261228/IMG_9450.PNG")
print("ocr_text ticker:", repr(ocr.ocr_text(img, (0, 200, 400, 100))))
print("ocr_text order row:", repr(ocr.ocr_text(img, (0, 560, 400, 40))))
print("ocr_text shares:", repr(ocr.ocr_text(img, (48, 517, 160, 20))))