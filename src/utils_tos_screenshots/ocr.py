"""OCR helpers to read the actual value rendered in a field box."""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

import numpy as np

from utils_tos_screenshots import io


def ocr_box(image: np.ndarray, bbox: tuple[int, int, int, int]) -> str:
    """OCR a region of the image and return the recognized text.

    The region is padded, upscaled, and written to a temporary PNG so tesseract
    can read the small on-screen text reliably.
    """
    x, y, w, h = bbox
    # Add padding so slightly-misaligned boxes still capture the full text.
    pad = 6
    x0 = max(0, x - pad)
    y0 = max(0, y - pad)
    x1 = min(image.shape[1], x + w + pad)
    y1 = min(image.shape[0], y + h + pad)
    region = image[y0:y1, x0:x1]

    # Upscale 6x for better OCR of small text.
    from PIL import Image

    pil = Image.fromarray(region.astype(np.uint8))
    pil = pil.resize(((x1 - x0) * 6, (y1 - y0) * 6), Image.LANCZOS)

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = tmp.name
    pil.save(tmp_path)

    try:
        result = subprocess.run(
            [
                "tesseract",
                tmp_path,
                "-",
                "--psm",
                "7",
                "-c",
                "tessedit_char_whitelist=0123456789./:,-+",
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        text = result.stdout.strip()
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    return text


def detect_value(image: np.ndarray, bbox: tuple[int, int, int, int]) -> str:
    """Detect the value rendered in a box, cleaning up OCR noise."""
    text = ocr_box(image, bbox)
    # Keep only digits, '.', '/', ':', ',', '-', '+'
    cleaned = "".join(ch for ch in text if ch in "0123456789./:,-+")
    return cleaned


def ocr_text(
    image: np.ndarray,
    bbox: tuple[int, int, int, int],
    psm: str = "7",
    pad: int = 6,
) -> str:
    """OCR a region allowing letters and symbols (no whitelist restriction).

    Used for reading ticker symbols and order-row text (e.g. ``SELL @9.28 LMT``).
    """
    x, y, w, h = bbox
    x0 = max(0, x - pad)
    y0 = max(0, y - pad)
    x1 = min(image.shape[1], x + w + pad)
    y1 = min(image.shape[0], y + h + pad)
    region = image[y0:y1, x0:x1]

    from PIL import Image

    pil = Image.fromarray(region.astype(np.uint8))
    pil = pil.resize(((x1 - x0) * 6, (y1 - y0) * 6), Image.LANCZOS)

    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = tmp.name
    pil.save(tmp_path)

    try:
        result = subprocess.run(
            ["tesseract", tmp_path, "-", "--psm", psm],
            capture_output=True,
            text=True,
            timeout=30,
        )
        text = result.stdout.strip()
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    return text