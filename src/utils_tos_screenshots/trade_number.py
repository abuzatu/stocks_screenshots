the conf"""Trade number replacement for TOS screenshots.

The trade number is the ``#``-prefixed order ID (e.g. ``#1009129728730``). It is
left-aligned at a fixed x position, but its y position depends on the order
state (FILLED vs WORKING). The font is the same in both cases.

This module learns digit glyphs from live screenshots and re-renders a new
trade number left-to-right.
"""
from __future__ import annotations

import glob
import os

import numpy as np

from utils_tos_screenshots import glyphs, io

# The trade number is left-aligned at x=45. The '#' prefix is ~22px wide.
_START_X = 45
_HASH_W = 22
_ADVANCE_GAP = 4


def _segment_runs(image: np.ndarray, bbox: list[int]) -> list[tuple]:
    """Return one tuple per bright column run: (ink_left, ink_top, w, h, rgb, mask)."""
    x, y, w, h = bbox
    region = image[y : y + h, x : x + w].astype(np.float32)
    gray = region.mean(axis=2)
    bg = float(np.median(gray))
    thr = bg + 12.0 if bg < 128.0 else bg - 12.0
    mask = gray > thr if bg < 128.0 else gray < thr

    result: list[tuple] = []
    for c0, c1 in glyphs._column_runs(mask):
        cell = mask[:, c0 : c1 + 1]
        ys = np.where(cell.any(axis=1))[0]
        xs = np.where(cell.any(axis=0))[0]
        ink_top = y + int(ys.min())
        ink_left = x + c0 + int(xs.min())
        ink_h = int(ys.max() - ys.min()) + 1
        ink_w = int(xs.max() - xs.min()) + 1
        ink_mask = cell[int(ys.min()) : int(ys.max()) + 1, int(xs.min()) : int(xs.max()) + 1]
        ink_rgb = region[
            int(ys.min()) : int(ys.max()) + 1,
            c0 + int(xs.min()) : c0 + int(xs.max()) + 1,
        ].astype(np.uint8)
        result.append((ink_left, ink_top, ink_w, ink_h, ink_rgb, ink_mask))
    return result


def read_trade_number(image: np.ndarray) -> str:
    """Read the trade number (digits only, no '#') from a screenshot.

    The trade number is at y ~692 (WORKING) or y ~642 (FILLED). Tesseract's
    whitelist has no '#', so it maps the '#' prefix to '4'; we drop that leading
    character.
    """
    from utils_tos_screenshots import ocr

    for y in (642, 692):
        runs = _segment_runs(image, [45, y, 300, 30])
        # The '#' prefix is ~22px wide and is followed by several digit runs.
        if len(runs) < 2 or runs[0][2] < 18 or runs[0][2] > 30:
            continue
        value = ocr.detect_value(image, [45, y, 300, 30])
        digits = value.lstrip("#")
        if len(digits) == len(runs):  # OCR included the '#' as a digit
            digits = digits[1:]
        if len(digits) == len(runs) - 1:
            return digits
    return ""


def learn_glyphs(live_folder: str) -> dict[str, tuple]:
    """Learn digit glyphs (0-9) from the live screenshots.

    Scans every live screenshot's trade number and collects one glyph per digit.
    """
    files = sorted(glob.glob(os.path.join(live_folder, "*.PNG")))
    if not files:
        raise SystemExit(f"No screenshots found in {live_folder}")

    glyphs_by_digit: dict[str, tuple] = {}
    for f in files:
        img = io.load_image(f)
        # The trade number is at y ~692 (WORKING) or y ~642 (FILLED). Scan both.
        for y in (642, 692):
            runs = _segment_runs(img, [45, y, 300, 30])
            if not runs:
                continue
            # runs[0] is '#', the rest are digits. We don't know the digit values
            # without OCR, so we use OCR to label them. Tesseract's whitelist has
            # no '#', so it maps the '#' prefix to '4' (the closest glyph). We
            # therefore drop the leading character (the '#' misread) and keep the
            # remaining digits.
            from utils_tos_screenshots import ocr

            value = ocr.detect_value(img, [45, y, 300, 30])
            digits = value.lstrip("#")
            # Drop the leading '#' misread as a digit (usually '4').
            if len(digits) == len(runs):  # OCR included the '#' as a digit
                digits = digits[1:]
            if len(digits) != len(runs) - 1:
                continue
            for ch, run in zip(digits, runs[1:]):
                if ch not in glyphs_by_digit:
                    glyphs_by_digit[ch] = run
    return glyphs_by_digit


def available_digits(live_folder: str) -> set[str]:
    """Return the set of digit characters that have a learned glyph."""
    return set(learn_glyphs(live_folder).keys())


def replace_trade_number(
    image: np.ndarray,
    live_folder: str,
    new_number: str,
) -> np.ndarray:
    """Replace the trade number with ``new_number`` (digits only, no '#')."""
    out = image.copy()
    glyphs_by_digit = learn_glyphs(live_folder)

    # Find the trade number's y position by detecting the '#' prefix.
    for y in (642, 692):
        runs = _segment_runs(out, [45, y, 300, 30])
        if runs and runs[0][2] >= 18:  # '#' is ~22px wide
            break
    else:
        raise SystemExit("Could not locate the trade number in the image.")

    # Erase the existing number (from after '#' to the right).
    hash_right = runs[0][0] + runs[0][2]
    erase_x = hash_right
    erase_w = 300 - (erase_x - 45)
    bg = glyphs.estimate_background(out[y : y + 30, erase_x : erase_x + erase_w])
    out[y : y + 30, erase_x : erase_x + erase_w] = bg

    # Render the new number left-to-right after the '#'.
    baseline = max(r[1] + r[3] - 1 for r in runs)
    x = erase_x + 2
    for ch in new_number:
        if ch not in glyphs_by_digit:
            raise KeyError(f"No glyph for digit {ch!r} in live screenshots.")
        g = glyphs_by_digit[ch]
        top = baseline - (g[3] - 1)
        out[top : top + g[3], x : x + g[2]] = g[4]
        x += g[2] + _ADVANCE_GAP

    return out