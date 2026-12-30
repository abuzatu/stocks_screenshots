"""Shares (quantity) replacement for TOS screenshots.

Each spot shows the shares as ``sign + digits + (".0")``. We learn digit glyphs
as fixed-height cells (the full number's height plus a small margin above and
below), exactly like the trade number, so every digit shares the same top and
bottom. When rendering, the old digit's full cell is erased to black and the new
digit is pasted at the same cell top (centred horizontally). The ink colour is
re-tinted to match the live screenshot (green for BUY, red for SELL).
"""
from __future__ import annotations

import numpy as np

from utils_tos_screenshots import glyphs, io

_DEFAULT_GAP = 4
_PAD = 2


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
        result.append(
            (
                x + c0 + int(xs.min()),
                y + int(ys.min()),
                int(xs.max() - xs.min()) + 1,
                int(ys.max() - ys.min()) + 1,
                region[
                    int(ys.min()) : int(ys.max()) + 1,
                    c0 + int(xs.min()) : c0 + int(xs.max()) + 1,
                ].astype(np.uint8),
                cell[int(ys.min()) : int(ys.max()) + 1, int(xs.min()) : int(xs.max()) + 1],
            )
        )
    return result


def _segment_fixed_height(
    image: np.ndarray, bbox: list[int], pad: int = _PAD
) -> list[tuple]:
    """Segment the number into fixed-height cells.

    Each tuple is ``(cell_left, cell_top, cell_w, cell_h, rgb, mask)`` where
    ``cell_h`` is identical for every run (the full number height plus ``pad``
    above and below), so re-rendered digits share one top and bottom.
    """
    x, y, w, h = bbox
    region = image[y : y + h, x : x + w].astype(np.float32)
    gray = region.mean(axis=2)
    bg = float(np.median(gray))
    mask = _threshold_mask(gray, bg)

    ys = np.where(mask.any(axis=1))[0]
    if len(ys) == 0:
        return []
    top = max(0, int(ys.min()) - pad)
    bottom = min(h - 1, int(ys.max()) + pad)
    cell_h = bottom - top + 1

    cells: list[tuple] = []
    for c0, c1 in glyphs._column_runs(mask):
        cell = mask[:, c0 : c1 + 1]
        xs = np.where(cell.any(axis=0))[0]
        cells.append(
            (
                x + c0 + int(xs.min()),
                y + top,
                int(xs.max() - xs.min()) + 1,
                cell_h,
                region[
                    top : bottom + 1,
                    c0 + int(xs.min()) : c0 + int(xs.max()) + 1,
                ].astype(np.uint8),
                mask[top : bottom + 1, c0 + int(xs.min()) : c0 + int(xs.max()) + 1],
            )
        )
    return cells


def _load_glyph(src: dict, cache: dict) -> tuple:
    key = (src["image"], tuple(src["bbox"]), src["run"])
    if key not in cache:
        image = io.load_image(src["image"])
        cells = _segment_fixed_height(image, src["bbox"])
        cache[key] = cells[src["run"]]
    return cache[key]


def _spot_ink_color(image: np.ndarray, spot: dict):
    """Return the pure ink colour of the shares text in ``spot``, or ``None``."""
    x, y, w, h = spot["erase_bbox"]
    region = image[y : y + h, x : x + w].astype(np.float32)
    gray = region.mean(axis=2)
    bg = float(np.median(gray))
    mask = _threshold_mask(gray, bg)
    if not mask.any():
        return None
    pixels = region[mask]
    intensity = pixels.max(axis=1)
    order = np.argsort(intensity)[::-1]
    top = pixels[order[: max(1, len(pixels) // 4)]]
    return top.mean(axis=0)


def _recolor_glyph(glyph: tuple, target_color) -> tuple:
    """Tint ``glyph`` so its ink uses ``target_color`` (keeping shape + AA)."""
    left, top, w, h, rgb, mask = glyph
    f = rgb.astype(np.float32)
    value = f.max(axis=2)
    src_max = float(value[mask].max()) if mask.any() else float(value.max())
    if src_max <= 0:
        return glyph
    alpha = np.clip(value / src_max, 0.0, 1.0)[..., None]
    new_rgb = (alpha * np.asarray(target_color, dtype=np.float32)).astype(np.uint8)
    return (left, top, w, h, new_rgb, mask)


def _paste_rgb(image: np.ndarray, rgb: np.ndarray, left: int, top: int) -> None:
    """Paste an ``(h, w, 3)`` RGB block at (left, top)."""
    h, w = rgb.shape[:2]
    x0 = max(0, left)
    y0 = max(0, top)
    x1 = min(image.shape[1], left + w)
    y1 = min(image.shape[0], top + h)
    if x1 <= x0 or y1 <= y0:
        return
    image[y0:y1, x0:x1] = rgb[y0 - top : y1 - top, x0 - left : x1 - left]


def _paste_glyph_bottom(
    image: np.ndarray, glyph: tuple, left: int, bottom: int
) -> None:
    """Paste a glyph's ink so its bottom aligns with ``bottom`` (baseline).

    The glyph is ``(cell_left, cell_top, w, h, rgb, mask)``. We find the ink's
    bottom row within the cell and paste the full cell so that row lands on
    ``bottom``. This makes glyphs from different source images (with slightly
    different cell heights) align on a common baseline.
    """
    _left, _top, w, h, rgb, mask = glyph
    ys = np.where(mask.any(axis=1))[0]
    if len(ys) == 0:
        return
    ink_bottom = int(ys.max())
    top = bottom - ink_bottom
    _paste_rgb(image, rgb, left, top)


def _redraw_spot(image: np.ndarray, spot: dict, value: str, cache: dict) -> None:
    """Render the shares digits using fixed-height glyph cells.

    Each digit is erased to black within its full cell and the new glyph is
    pasted at the same cell top, centered horizontally, exactly like the trade
    number rendering.
    """
    bbox = spot["erase_bbox"]
    cells = _segment_fixed_height(image, bbox)
    if not cells:
        return

    n_old = len(str(spot["old_digits"]))
    sign = cells[0]
    digit_cells = cells[1 : 1 + n_old]
    suffix = cells[1 + n_old :] if len(cells) > 1 + n_old else []

    target_color = _spot_ink_color(image, spot)

    def tint(glyph):
        return _recolor_glyph(glyph, target_color) if target_color is not None else glyph

    def load(ch):
        if ch not in spot["glyph_sources"]:
            raise KeyError(
                f"No glyph source for character {ch!r} in a shares spot. "
                f"Add it to configs/tos/shares.json for this spot's font."
            )
        return _load_glyph(spot["glyph_sources"][ch], cache)

    if len(value) == n_old:
        # In-place: erase each digit's cell with a large vertical margin (to remove
        # the '9' descender and faint antialiased edges) but a small horizontal
        # margin (so we never scrape the neighbouring digit), then paste the new
        # glyph bottom-aligned to the old cell's baseline, centered horizontally.
        vy = 6
        hx = 2
        for i, ch in enumerate(value):
            old = digit_cells[i]
            g = tint(load(ch))

            old_left, old_top, old_w, old_h = old[0], old[1], old[2], old[3]
            image[
                max(0, old_top - vy) : old_top + old_h + vy,
                max(0, old_left - hx) : old_left + old_w + hx,
            ] = 0

            x = old_left + (old_w - g[2]) // 2
            baseline = old_top + old_h - 1
            _paste_glyph_bottom(image, g, x, baseline)
        return

    # Different length: erase the whole number region (sign + digits + suffix)
    # with a small margin, then re-render.
    x0, y0, w0, h0 = bbox
    m = 6
    image[max(0, y0 - m) : y0 + h0 + m, max(0, x0 - m) : x0 + w0 + m] = 0

    gap = (
        digit_cells[1][0] - (digit_cells[0][0] + digit_cells[0][2])
        if len(digit_cells) >= 2
        else _DEFAULT_GAP
    )

    baseline = digit_cells[0][1] + digit_cells[0][3] - 1
    new_glyphs = [tint(load(ch)) for ch in value]

    if spot.get("align") == "right":
        # Right-aligned (the total): the value ends at the original value's right
        # edge and extends LEFT for extra digits, so it never cuts into the
        # "@ price" that follows.
        right_edge = digit_cells[-1][0] + digit_cells[-1][2]
        cx = right_edge
        for g in reversed(new_glyphs):
            _paste_glyph_bottom(image, g, cx - g[2], baseline)
            cx -= g[2] + gap
        # Paste the sign to the left of the first digit.
        sign_x = cx - sign[2]
        _paste_rgb(image, sign[4], sign_x, sign[1])
        # The suffix (".0") stays at its original position (right after the
        # value's fixed right edge).
        for s in suffix:
            _paste_rgb(image, s[4], s[0], s[1])
    else:
        # Left-aligned (summary/fills): render left-to-right from the first
        # digit's position, then shift the suffix by the width change.
        _paste_rgb(image, sign[4], sign[0], sign[1])
        cx = digit_cells[0][0]
        for g in new_glyphs:
            _paste_glyph_bottom(image, g, cx, baseline)
            cx += g[2] + gap
        old_width = (digit_cells[-1][0] + digit_cells[-1][2]) - digit_cells[0][0]
        new_width = (cx - gap) - digit_cells[0][0]
        dx = new_width - old_width
        for s in suffix:
            _paste_rgb(image, s[4], s[0] + dx, s[1])


def replace_shares(image: np.ndarray, config: dict, value: str) -> np.ndarray:
    """Render the shares value into every configured spot."""
    out = image
    cache: dict = {}
    for spot in config["spots"]:
        _redraw_spot(out, spot, str(value), cache)
    return out