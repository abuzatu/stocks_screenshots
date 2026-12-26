"""Replace one or more field values in a TOS screenshot."""
from __future__ import annotations

import numpy as np

from utils_tos_screenshots import glyphs
from utils_tos_screenshots.layout import Field

# Approximate horizontal advance used when re-rendering a value whose length
# differs from the original. The font is proportional, so this is a close
# approximation: each character advances by its ink width plus this gap.
_ADVANCE_GAP = 4


def _repaint_cell(
    image: np.ndarray,
    cell_bbox: tuple[int, int, int, int],
    bg_rgb: np.ndarray,
) -> None:
    x, y, w, h = cell_bbox
    pad = 1
    x0 = max(0, x - pad)
    x1 = min(image.shape[1], x + w + pad)
    y0 = max(0, y)
    y1 = min(image.shape[0], y + h)
    image[y0:y1, x0:x1] = bg_rgb


def _paste_glyph(image: np.ndarray, src: glyphs.Glyph, target: glyphs.Glyph) -> None:
    tx, ty, _tw, _th = target.cell_bbox

    # Align the source and target ink boxes by their centers so the replacement
    # sits naturally in the target cell.
    dest_left = tx + target.dx + (target.ink_w - src.ink_w) // 2
    dest_top = ty + target.dy + (target.ink_h - src.ink_h) // 2

    _paste_ink(image, src.ink_rgb, src.ink_mask, dest_left, dest_top)


def _paste_ink(
    image: np.ndarray,
    ink_rgb: np.ndarray,
    ink_mask: np.ndarray,
    left: int,
    top: int,
) -> None:
    x0 = max(0, left)
    y0 = max(0, top)
    x1 = min(image.shape[1], left + ink_mask.shape[1])
    y1 = min(image.shape[0], top + ink_mask.shape[0])
    if x1 <= x0 or y1 <= y0:
        return

    src_region = ink_rgb[y0 - top : y1 - top, x0 - left : x1 - left]
    src_mask = ink_mask[y0 - top : y1 - top, x0 - left : x1 - left]
    dest = image[y0:y1, x0:x1]
    dest[src_mask] = src_region[src_mask]


def _render_variable(
    image: np.ndarray,
    field_: Field,
    new_value: str,
    current_glyphs: list[glyphs.Glyph],
    cache: dict[str, glyphs.Glyph],
) -> np.ndarray:
    """Re-render a value whose length differs from the original.

    The new value is left-aligned with the original value and characters are
    placed using their ink width plus ``_ADVANCE_GAP``. Vertical alignment uses
    the shared baseline of the original value.
    """
    out = image.copy()

    origin_x = current_glyphs[0].ink_left
    band_top = min(g.ink_top for g in current_glyphs)
    baseline = max(g.ink_top + g.ink_h - 1 for g in current_glyphs)

    # Erase the price area, from just after '@' to just before the next label.
    ex = origin_x - 2
    ey = band_top - 1
    ew = 106
    eh = (baseline + 1) - ey
    erase_region = out[ey : ey + eh, ex : ex + ew]
    bg_rgb = glyphs.estimate_background(erase_region)
    out[ey : ey + eh, ex : ex + ew] = bg_rgb

    x = origin_x
    for ch in new_value:
        g = glyphs.get_glyph(ch, field_, current_glyphs, cache)
        top = baseline - (g.ink_h - 1)
        _paste_ink(out, g.ink_rgb, g.ink_mask, x, top)
        x += g.ink_w + _ADVANCE_GAP

    return out


def replace_field(image: np.ndarray, field_: Field, new_value: str) -> np.ndarray:
    """Replace the value of a single field, returning a new image array."""
    new_value = str(new_value)

    out = image.copy()
    current_glyphs = glyphs.segment_field(out, field_, field_.value)
    cache: dict[str, glyphs.Glyph] = {}

    if len(new_value) != len(field_.value):
        return _render_variable(out, field_, new_value, current_glyphs, cache)

    region = out[field_.y : field_.y + field_.h, field_.x : field_.x + field_.w]
    bg_rgb = glyphs.estimate_background(region)

    for i, new_ch in enumerate(new_value):
        old_ch = field_.value[i]
        if new_ch == old_ch:
            continue

        target = current_glyphs[i]
        _repaint_cell(out, target.cell_bbox, bg_rgb)
        source = glyphs.get_glyph(new_ch, field_, current_glyphs, cache)
        _paste_glyph(out, source, target)

    return out


def replace_fields(
    image: np.ndarray,
    fields: dict[str, Field],
    new_values: dict[str, str],
) -> np.ndarray:
    """Replace several field values in one go, returning a new image array."""
    out = image
    for name, new_value in new_values.items():
        out = replace_field(out, fields[name], new_value)
    return out