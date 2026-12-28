"""Trade number replacement for TOS screenshots.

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


def _segment_fixed_height(
    image: np.ndarray,
    bbox: list[int],
    pad: int = 2,
) -> list[tuple]:
    """Segment the number into fixed-height digit cells.

    Each returned tuple is ``(cell_left, cell_top, cell_w, cell_h, rgb, mask)``
    where ``cell_h`` is the SAME for every digit (the full number's height plus
    ``pad`` pixels above and below). This makes every digit share the same top and
    bottom, so re-rendered digits align perfectly with the originals.
    """
    x, y, w, h = bbox
    region = image[y : y + h, x : x + w].astype(np.float32)
    gray = region.mean(axis=2)
    bg = float(np.median(gray))
    thr = bg + 12.0 if bg < 128.0 else bg - 12.0
    mask = gray > thr if bg < 128.0 else gray < thr

    # Full number's vertical extent (with padding above and below).
    ys = np.where(mask.any(axis=1))[0]
    if len(ys) == 0:
        return []
    top = int(ys.min()) - pad
    bottom = int(ys.max()) + pad
    top = max(0, top)
    bottom = min(h - 1, bottom)
    cell_h = bottom - top + 1

    result: list[tuple] = []
    for c0, c1 in glyphs._column_runs(mask):
        cell = mask[:, c0 : c1 + 1]
        xs = np.where(cell.any(axis=0))[0]
        cell_left = x + c0 + int(xs.min())
        cell_w = int(xs.max() - xs.min()) + 1
        cell_rgb = region[top : bottom + 1, c0 + int(xs.min()) : c0 + int(xs.max()) + 1].astype(np.uint8)
        cell_mask = mask[top : bottom + 1, c0 + int(xs.min()) : c0 + int(xs.max()) + 1]
        result.append((cell_left, y + top, cell_w, cell_h, cell_rgb, cell_mask))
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


def learn_glyphs_from_image(image: np.ndarray) -> dict[str, tuple]:
    """Learn digit glyphs (0-9) from a single screenshot's trade number.

    Glyphs are segmented with a fixed height (the full number's height plus
    padding), so every digit shares the same top and bottom.
    """
    from utils_tos_screenshots import ocr

    glyphs_by_digit: dict[str, tuple] = {}
    # The trade number is at y ~692 (WORKING) or y ~642 (FILLED). Scan both.
    for y in (642, 692):
        runs = _segment_fixed_height(image, [45, y, 300, 30])
        if not runs:
            continue
        # runs[0] is '#', the rest are digits. We don't know the digit values
        # without OCR, so we use OCR to label them. Tesseract's whitelist has
        # no '#', so it maps the '#' prefix to '4' (the closest glyph). We
        # therefore drop the leading character (the '#' misread) and keep the
        # remaining digits.
        value = ocr.detect_value(image, [45, y, 300, 30])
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
        for ch, run in learn_glyphs_from_image(img).items():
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
    """Replace the trade number with ``new_number`` (digits only, no '#').

    The first digits are placed at the exact x-positions of the original digit
    runs (so they stay perfectly aligned with the original layout), and any
    extra trailing digits continue with the measured advance.
    """
    out = image.copy()
    glyphs_by_digit = learn_glyphs(live_folder)

    # Find the trade number's y position by detecting the '#' prefix.
    for y in (642, 692):
        runs = _segment_runs(out, [45, y, 300, 30])
        if runs and runs[0][2] >= 18:  # '#' is ~22px wide
            break
    else:
        raise SystemExit("Could not locate the trade number in the image.")

    # runs[0] is '#', runs[1:] are the original digits (exact x-positions).
    digit_runs = runs[1:]

    # Erase the existing number (from after '#' to the right).
    hash_right = runs[0][0] + runs[0][2]
    erase_x = hash_right
    erase_w = 300 - (erase_x - 45)
    bg = glyphs.estimate_background(out[y : y + 30, erase_x : erase_x + erase_w])
    out[y : y + 30, erase_x : erase_x + erase_w] = bg

    # Baseline from the original digits (bottom of the tallest glyph).
    baseline = max(r[1] + r[3] - 1 for r in runs)

    # Measure the advance between consecutive original digits (for the extra
    # trailing digits that have no original position to reuse).
    advance = _ADVANCE_GAP
    if len(digit_runs) >= 2:
        gaps = [
            digit_runs[i + 1][0] - digit_runs[i][0]
            for i in range(len(digit_runs) - 1)
        ]
        advance = int(round(sum(gaps) / len(gaps)))

    # Render each new digit. The first len(digit_runs) digits are centered in the
    # original digit cells (so wide/narrow digits stay aligned); any remaining
    # digits continue with the measured advance.
    for i, ch in enumerate(new_number):
        if ch not in glyphs_by_digit:
            raise KeyError(f"No glyph for digit {ch!r} in live screenshots.")
        g = glyphs_by_digit[ch]
        top = baseline - (g[3] - 1)
        if i < len(digit_runs):
            # Center the new glyph in the original digit's cell.
            cell_left = digit_runs[i][0]
            cell_w = digit_runs[i][2]
            x = cell_left + (cell_w - g[2]) // 2
        else:
            x = digit_runs[-1][0] + (i - len(digit_runs) + 1) * advance
        out[top : top + g[3], x : x + g[2]] = g[4]

    return out


def copy_trade_number(
    image: np.ndarray,
    live_image: np.ndarray,
    new_number: str | None = None,
    glyphs_by_digit: dict[str, tuple] | None = None,
) -> np.ndarray:
    """Copy the trade number from a live screenshot, optionally changing the tail.

    The live screenshot's trade number (the ``#`` prefix and all its digits) is
    transplanted verbatim onto ``image`` at the demo's y position, preserving the
    live image's exact kerning and antialiasing.

    If ``new_number`` is given, only the last two digits are re-rendered (the
    prefix is still copied exactly), so the change is subtle and the prefix stays
    perfectly aligned. ``glyphs_by_digit`` supplies the digit glyphs (learned from
    all live screenshots); if omitted, they are learned from ``live_image`` alone.
    """
    out = image.copy()

    # Locate the live trade number (the '#' + digits) at y 692 (WORKING) or 642.
    for live_y in (692, 642):
        live_runs = _segment_runs(live_image, [45, live_y, 300, 30])
        if len(live_runs) >= 2 and live_runs[0][2] >= 18:
            break
    else:
        raise SystemExit("Could not locate the trade number in the live image.")

    # Locate the demo trade number's y position.
    for demo_y in (642, 692):
        demo_runs = _segment_runs(out, [45, demo_y, 300, 30])
        if len(demo_runs) >= 2 and demo_runs[0][2] >= 18:
            break
    else:
        raise SystemExit("Could not locate the trade number in the demo image.")

    # The live number's full horizontal extent (from '#' to the last digit).
    live_left = live_runs[0][0]
    live_right = max(r[0] + r[2] for r in live_runs)
    live_w = live_right - live_left

    # The demo number's full horizontal extent (to erase the old number).
    demo_left = demo_runs[0][0]
    demo_right = max(r[0] + r[2] for r in demo_runs)
    demo_w = demo_right - demo_left

    # Erase the demo's old number (use the wider of the two extents).
    erase_w = max(demo_w, live_w)
    bg = glyphs.estimate_background(out[demo_y : demo_y + 30, demo_left : demo_left + erase_w])
    out[demo_y : demo_y + 30, demo_left : demo_left + erase_w] = bg

    # Paste the live number's full region (the '#' + digits) at the demo's y.
    out[demo_y : demo_y + 30, live_left : live_left + live_w] = live_image[
        live_y : live_y + 30, live_left : live_left + live_w
    ]

    # If a new number is given, re-render only the last two digits (the prefix
    # stays as the exact copy above).
    if new_number is not None:
        if glyphs_by_digit is None:
            glyphs_by_digit = learn_glyphs_from_image(live_image)

        # Re-segment the demo's number (now the copied live number) with a fixed
        # height, so every digit shares the same top and bottom.
        demo_runs = _segment_fixed_height(out, [45, demo_y, 300, 30])
        digit_runs = demo_runs[1:]  # the copied digits (fixed-height cells)

        # The last two digits of the new number replace the last two copied digits.
        n = len(digit_runs)
        suffix = new_number[-2:]
        for j, ch in enumerate(suffix):
            idx = n - 2 + j
            if idx < 0:
                continue
            if ch not in glyphs_by_digit:
                raise KeyError(f"No glyph for digit {ch!r} in live screenshots.")
            g = glyphs_by_digit[ch]

            # Erase the old digit's full cell (its exact width and the fixed
            # height) with the background, so the new digit doesn't overlap the
            # old one or its neighbours.
            old = digit_runs[idx]
            old_top = old[1]
            old_left = old[0]
            old_w = old[2]
            old_h = old[3]
            bg = glyphs.estimate_background(out[old_top : old_top + old_h, old_left : old_left + old_w])
            out[old_top : old_top + old_h, old_left : old_left + old_w] = bg

            # Paste the new glyph (fixed-height cell) centered in the old cell.
            x = old_left + (old_w - g[2]) // 2
            out[old_top : old_top + g[3], x : x + g[2]] = g[4]

    return out