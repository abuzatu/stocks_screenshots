"""Remove the Account value from an IBKR screenshot.

IBKR screenshots are light-mode: the account value (e.g. ``DUQ892233``) is a
dark text label sitting on a white background, shown to the right of the
``Account`` field label. Because screenshots can have different sizes, the
value is located dynamically for every image via OCR, then covered with the
surrounding background color so it looks as if it was never rendered.
"""
from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

_ACCOUNT_LABEL = "account"
_ACCOUNT_VALUE_RE = re.compile(r"^[A-Za-z]{1,6}\d{3,}$")


def _ocr_words(image: np.ndarray) -> list[dict]:
    """Return every word OCR'd in ``image`` with its bounding box.

    Each returned dict has keys ``text``, ``left``, ``top``, ``width`` and
    ``height``, all in pixel coordinates of the original image.
    """
    pil = Image.fromarray(image.astype(np.uint8))
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = tmp.name
    pil.save(tmp_path)
    try:
        result = subprocess.run(
            ["tesseract", tmp_path, "stdout", "tsv"],
            capture_output=True,
            text=True,
            timeout=60,
        )
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    words: list[dict] = []
    for line in result.stdout.splitlines()[1:]:
        fields = line.split("\t")
        if len(fields) < 12:
            continue
        text = fields[11].strip()
        if not text:
            continue
        try:
            left, top, width, height = map(int, fields[6:10])
        except ValueError:
            continue
        words.append(
            {
                "text": text,
                "left": left,
                "top": top,
                "width": width,
                "height": height,
            }
        )
    return words


def _word_bbox(word: dict) -> tuple[int, int, int, int]:
    return (word["left"], word["top"], word["width"], word["height"])


def find_account_value_bbox(image: np.ndarray) -> tuple[int, int, int, int] | None:
    """Locate the account value and return its ``(x, y, w, h)`` bounding box.

    The image is OCR'd on every call, so the location is computed from the
    actual screenshot size rather than hard-coded. Primary strategy: take the
    rightmost word on the same row as the ``Account`` label. Fallback: take a
    rightmost word shaped like an account id (letters then digits). Returns
    ``None`` when it cannot be located.
    """
    words = _ocr_words(image)

    label = next(
        (w for w in words if w["text"].lower() == _ACCOUNT_LABEL), None
    )
    if label is not None:
        label_top = label["top"]
        label_bottom = label["top"] + label["height"]
        label_left = label["left"]

        candidates = []
        for word in words:
            if word is label:
                continue
            word_top = word["top"]
            word_bottom = word["top"] + word["height"]
            vertically_aligned = word_bottom > label_top and word_top < label_bottom
            to_the_right = word["left"] >= label_left
            if vertically_aligned and to_the_right:
                candidates.append(word)

        if candidates:
            value = max(candidates, key=lambda w: w["left"])
            return _word_bbox(value)

    id_matches = [w for w in words if _ACCOUNT_VALUE_RE.match(w["text"])]
    if id_matches:
        value = max(id_matches, key=lambda w: w["left"])
        return _word_bbox(value)

    return None


def _estimate_background(
    image: np.ndarray,
    bbox: tuple[int, int, int, int],
    margin: int = 6,
) -> np.ndarray:
    """Estimate the background color from a thin ring around ``bbox``."""
    x, y, w, h = bbox
    height, width = image.shape[:2]

    def band(x0: int, y0: int, x1: int, y1: int) -> np.ndarray | None:
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(width, x1), min(height, y1)
        if x1 <= x0 or y1 <= y0:
            return None
        return image[y0:y1, x0:x1].reshape(-1, 3)

    regions = [
        band(x - margin, y - margin, x + w + margin, y),         # above
        band(x - margin, y + h, x + w + margin, y + h + margin),  # below
        band(x - margin, y, x, y + h),                           # left
        band(x + w, y, x + w + margin, y + h),                   # right
    ]
    samples = [r for r in regions if r is not None]
    if not samples:
        return np.array([255, 255, 255], dtype=np.uint8)
    return np.median(np.concatenate(samples, axis=0), axis=0).astype(np.uint8)


def erase_account_value(image: np.ndarray, pad: int = 4) -> np.ndarray:
    """Return a copy of ``image`` with the account value removed.

    The value is located dynamically per image and covered with the local
    background color.
    """
    out = image.copy()
    bbox = find_account_value_bbox(out)
    if bbox is None:
        return out

    x, y, w, h = bbox
    bg = _estimate_background(out, bbox)

    x0 = max(0, x - pad)
    y0 = max(0, y - pad)
    x1 = min(out.shape[1], x + w + pad)
    y1 = min(out.shape[0], y + h + pad)
    out[y0:y1, x0:x1] = bg
    return out