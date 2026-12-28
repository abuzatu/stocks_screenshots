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

    # The source glyph is a fixed-height cell (same height as the target cell),
    # so paste it at the target's cell top. Center horizontally in the cell.
    dest_left = tx + (target.cell_bbox[2] - src.ink_w) // 2
    dest_top = ty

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

    # Copy the full tight glyph rectangle (antialiasing + background included)
    # so it blends seamlessly instead of leaving a hard mask edge.
    image[y0:y1, x0:x1] = ink_rgb[y0 - top : y1 - top, x0 - left : x1 - left]


def _render_variable(
    image: np.ndarray,
    field_: Field,
    box: tuple[int, int, int, int],
    new_value: str,
    box_glyphs: list[glyphs.Glyph],
    cache: dict[str, glyphs.Glyph],
) -> np.ndarray:
    """Re-render a value whose length differs from the original, into one box."""
    out = image.copy()

    origin_x = box_glyphs[0].ink_left
    # Fixed-height glyphs share the same cell top (the full field's top).
    cell_top = box_glyphs[0].ink_top

    bx, by, bw, bh = box
    bg_rgb = glyphs.estimate_background(out[by : by + bh, bx : bx + bw])
    out[by : by + bh, bx : bx + bw] = bg_rgb

    x = origin_x
    for ch in new_value:
        g = glyphs.get_glyph(ch, field_, box_glyphs, cache)
        _paste_ink(out, g.ink_rgb, g.ink_mask, x, cell_top)
        x += g.ink_w + _ADVANCE_GAP

    return out


def _replace_one_box(
    image: np.ndarray,
    field_: Field,
    box: tuple[int, int, int, int],
    new_value: str,
    box_index: int,
    cache: dict[str, glyphs.Glyph],
    old_value: str | None = None,
) -> np.ndarray:
    out = image
    old_value = field_.value if old_value is None else old_value
    try:
        box_glyphs = glyphs.segment_field(out, field_, old_value, bbox=box)
    except ValueError:
        # The expected text is not present in this box (e.g. a FILLED-only field
        # on a WORKING screenshot). Skip it.
        return out

    if not box_glyphs:
        # No text in this box (e.g. a FILLED-only field on a WORKING screenshot).
        return out

    if len(new_value) != len(old_value):
        return _render_variable(out, field_, box, new_value, box_glyphs, cache)

    bx, by, bw, bh = box
    bg_rgb = glyphs.estimate_background(out[by : by + bh, bx : bx + bw])

    box_sources = field_.glyph_sources_for(box_index)

    for i, new_ch in enumerate(new_value):
        old_ch = old_value[i]
        if new_ch == old_ch:
            continue

        target = box_glyphs[i]
        _repaint_cell(out, target.cell_bbox, bg_rgb)
        source = glyphs.get_glyph(new_ch, field_, box_glyphs, cache, box_sources, old_value)
        _paste_glyph(out, source, target)

    return out


def replace_field(
    image: np.ndarray,
    field_: Field,
    new_value: str,
    old_value: str | None = None,
) -> np.ndarray:
    """Replace the value of a single field, returning a new image array.

    If ``old_value`` is not provided, it is detected from the first box via OCR
    so the replacement works on any screenshot regardless of its current value.
    """
    new_value = str(new_value)

    out = image.copy()

    if old_value is None:
        from utils_tos_screenshots import ocr

        detected = ocr.detect_value(out, field_.boxes[0])
        if detected:
            old_value = detected

    for box_index, box in enumerate(field_.boxes):
        # A fresh cache per box so each location reuses its own font/color glyphs.
        cache: dict[str, glyphs.Glyph] = {}
        out = _replace_one_box(out, field_, box, new_value, box_index, cache, old_value)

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