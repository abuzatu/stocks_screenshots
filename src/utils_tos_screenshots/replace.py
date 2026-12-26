"""Replace one or more field values in a TOS screenshot."""
from __future__ import annotations

import numpy as np

from utils_tos_screenshots import glyphs
from utils_tos_screenshots.layout import Field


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

    x0 = max(0, dest_left)
    y0 = max(0, dest_top)
    x1 = min(image.shape[1], dest_left + src.ink_w)
    y1 = min(image.shape[0], dest_top + src.ink_h)
    if x1 <= x0 or y1 <= y0:
        return

    src_region = src.ink_rgb[
        y0 - dest_top : y1 - dest_top, x0 - dest_left : x1 - dest_left
    ]
    src_mask = src.ink_mask[
        y0 - dest_top : y1 - dest_top, x0 - dest_left : x1 - dest_left
    ]
    dest = image[y0:y1, x0:x1]
    dest[src_mask] = src_region[src_mask]


def replace_field(image: np.ndarray, field_: Field, new_value: str) -> np.ndarray:
    """Replace the value of a single field, returning a new image array."""
    new_value = str(new_value)
    if len(new_value) != len(field_.value):
        raise ValueError(
            f"Field '{field_.name}': old value '{field_.value}' and new value "
            f"'{new_value}' must have the same length."
        )

    out = image.copy()
    current_glyphs = glyphs.segment_field(out, field_, field_.value)

    region = out[field_.y : field_.y + field_.h, field_.x : field_.x + field_.w]
    bg_rgb = glyphs.estimate_background(region)

    cache: dict[str, glyphs.Glyph] = {}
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