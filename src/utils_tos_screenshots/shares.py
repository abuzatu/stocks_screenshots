"""Shares (quantity) replacement for TOS screenshots.

The shares value appears with a leading ``+`` and, in some spots, a trailing
``.0``. Only the digit string varies.

When the new value has the same number of digits as the original, we keep the
original ``+``, ``.0`` and unchanged digits exactly in place and only swap the
changed digit glyphs in their original cells (preserving the exact font and
spacing). When the length differs, we re-render the full string with measured
advances and left/right alignment.
"""
from __future__ import annotations

import numpy as np

from utils_tos_screenshots import glyphs, io

_DEFAULT_GAP = 4


def _threshold_mask(gray: np.ndarray, bg: float) -> np.ndarray:
    thr = bg + 12.0 if bg < 128.0 else bg - 12.0
    return gray > thr if bg < 128.0 else gray < thr


def _segment_runs(image: np.ndarray, bbox: list[int]) -> list[tuple]:
    """Return one tuple per bright column run: (ink_left, ink_top, w, h, rgb, mask)."""
    x, y, w, h = bbox
    region = image[y : y + h, x : x + w].astype(np.float32)
    gray = region.mean(axis=2)
    bg = float(np.median(gray))
    mask = _threshold_mask(gray, bg)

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


def _segment_cells(image: np.ndarray, bbox: list[int]) -> list[tuple[int, int, int, int]]:
    """Return the full (x, y, w, h) cell of each bright column run."""
    x, y, w, h = bbox
    region = image[y : y + h, x : x + w].astype(np.float32)
    gray = region.mean(axis=2)
    bg = float(np.median(gray))
    mask = _threshold_mask(gray, bg)
    return [(x + c0, y, c1 - c0 + 1, h) for c0, c1 in glyphs._column_runs(mask)]


def _load_glyph(src: dict, cache: dict) -> tuple:
    key = (src["image"], tuple(src["bbox"]), src["run"])
    if key not in cache:
        image = io.load_image(src["image"])
        runs = _segment_runs(image, src["bbox"])
        cache[key] = runs[src["run"]]
    return cache[key]


def _paste_ink(image: np.ndarray, glyph: tuple, x: int, baseline: int) -> None:
    _left, _top, ink_w, ink_h, ink_rgb, ink_mask = glyph
    dest_top = baseline - (ink_h - 1)

    x0 = max(0, x)
    y0 = max(0, dest_top)
    x1 = min(image.shape[1], x + ink_w)
    y1 = min(image.shape[0], dest_top + ink_h)
    if x1 <= x0 or y1 <= y0:
        return

    # Copy the full tight glyph rectangle (its antialiasing and black background
    # included) so it blends seamlessly instead of leaving a hard mask edge.
    image[y0:y1, x0:x1] = ink_rgb[y0 - dest_top : y1 - dest_top, x0 - x : x1 - x]


def _replace_same_length(
    image: np.ndarray,
    spot: dict,
    old_digits: str,
    new_digits: str,
    cache: dict,
) -> None:
    """Replace each changed digit in place, keeping the original positions."""
    cells = _segment_cells(image, spot["erase_bbox"])
    baseline = spot["baseline"]

    ex, ey, ew, eh = spot["erase_bbox"]
    erase_region = image[ey : ey + eh, ex : ex + ew]
    bg = np.median(erase_region.reshape(-1, 3), axis=0).astype(np.uint8)

    for j, new_ch in enumerate(new_digits):
        if new_ch == old_digits[j]:
            continue

        if new_ch not in spot["glyph_sources"]:
            raise KeyError(
                f"No glyph source for character {new_ch!r} in a shares spot. "
                f"Add it to configs/tos/shares.json for this spot's font."
            )

        cell_index = j + 1  # run 0 is the leading '+'
        if cell_index >= len(cells):
            raise ValueError("Not enough column runs for the digit positions.")

        cx, cy, cw, ch = cells[cell_index]

        x0 = max(0, cx - 1)
        x1 = min(image.shape[1], cx + cw + 1)
        image[cy : cy + ch, x0:x1] = bg

        new_glyph = _load_glyph(spot["glyph_sources"][new_ch], cache)
        left = cx
        _paste_ink(image, new_glyph, left, baseline)


def _render_variable(
    image: np.ndarray,
    spot: dict,
    display: str,
    cache: dict,
) -> None:
    ex, ey, ew, eh = spot["erase_bbox"]
    bg = glyphs.estimate_background(image[ey : ey + eh, ex : ex + ew])
    image[ey : ey + eh, ex : ex + ew] = bg

    baseline = spot["baseline"]
    advances = spot.get("advances", {})

    for ch in display:
        if ch not in spot["glyph_sources"]:
            raise KeyError(
                f"No glyph source for character {ch!r} in a shares spot. "
                f"Add it to configs/tos/shares.json for this spot's font."
            )

    run_glyphs = [_load_glyph(spot["glyph_sources"][ch], cache) for ch in display]

    steps = []
    for i, ch in enumerate(display):
        glyph = run_glyphs[i]
        if i == len(display) - 1:
            steps.append(glyph[2])
        else:
            steps.append(advances.get(ch, glyph[2] + _DEFAULT_GAP))

    total = sum(steps)
    if spot.get("align") == "right":
        x = spot["right_edge"] - total + 1
    else:
        x = spot["start_x"]

    for i, glyph in enumerate(run_glyphs):
        _paste_ink(image, glyph, x, baseline)
        x += steps[i]


def replace_shares(image: np.ndarray, config: dict, value: str) -> np.ndarray:
    """Render the shares value into every configured spot."""
    out = image
    cache: dict = {}
    for spot in config["spots"]:
        old_digits = str(spot["old_digits"])
        if len(value) == len(old_digits):
            _replace_same_length(out, spot, old_digits, value, cache)
        else:
            display = spot["format"].replace("{value}", value)
            _render_variable(out, spot, display, cache)
    return out