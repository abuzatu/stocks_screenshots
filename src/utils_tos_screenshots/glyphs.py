"""Digit glyph extraction and lookup.

The TOS screenshots are dark-mode: text is light and the background is dark, so
text is detected as pixels brighter than the local background. Each character
is found as a contiguous run of bright columns.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from utils_tos_screenshots import io
from utils_tos_screenshots.layout import Field


@dataclass
class Glyph:
    """A single character extracted from a screenshot."""

    char: str
    cell_bbox: tuple[int, int, int, int]  # (x, y, w, h) for repainting
    ink_left: int  # absolute
    ink_top: int  # absolute
    ink_w: int
    ink_h: int
    ink_rgb: np.ndarray  # (ink_h, ink_w, 3)
    ink_mask: np.ndarray  # (ink_h, ink_w) bool

    @property
    def dx(self) -> int:
        """Horizontal offset of the ink from the cell left edge."""
        return self.ink_left - self.cell_bbox[0]

    @property
    def dy(self) -> int:
        """Vertical offset of the ink from the cell top edge."""
        return self.ink_top - self.cell_bbox[1]


def _grayscale(image: np.ndarray) -> np.ndarray:
    return image.mean(axis=2).astype(np.float32)


def estimate_background(image: np.ndarray) -> np.ndarray:
    """Estimate the background color from the border pixels of a region."""
    border = np.concatenate(
        [
            image[0, :, :],
            image[-1, :, :],
            image[:, 0, :],
            image[:, -1, :],
        ]
    )
    return border.mean(axis=0).astype(np.uint8)


def _text_threshold(gray: np.ndarray, bg_gray: float) -> float:
    """Return the threshold separating text from background."""
    return bg_gray + 12.0 if bg_gray < 128.0 else bg_gray - 12.0


def _column_runs(mask: np.ndarray) -> list[tuple[int, int]]:
    col = mask.any(axis=0)
    runs: list[tuple[int, int]] = []
    start: int | None = None
    for i, v in enumerate(col):
        if v and start is None:
            start = i
        elif not v and start is not None:
            runs.append((start, i - 1))
            start = None
    if start is not None:
        runs.append((start, len(col) - 1))
    return runs


def segment_field(
    image: np.ndarray,
    field_: Field,
    value: str,
    bbox: tuple[int, int, int, int] | None = None,
) -> list[Glyph]:
    """Split a region into one glyph per character of ``value``.

    Each glyph uses a FIXED height (the full field height), so every character
    shares the same top and bottom. The ink is bottom-aligned within that fixed
    cell, padded with the background above.
    """
    x, y, w, h = field_.bbox if bbox is None else bbox
    region = image[y : y + h, x : x + w].astype(np.float32)
    gray = _grayscale(region)
    bg_rgb = estimate_background(region)
    bg_gray = float(bg_rgb.mean())
    thr = _text_threshold(gray, bg_gray)
    mask = gray > thr if bg_gray < 128.0 else gray < thr

    runs = _column_runs(mask)
    if len(runs) == 0:
        # No text in this box (e.g. a FILLED-only field on a WORKING screenshot).
        return []
    if len(runs) != len(value):
        raise ValueError(
            f"Field '{field_.name}': expected {len(value)} glyphs, "
            f"found {len(runs)} column runs in bbox {[x, y, w, h]}."
        )

    # The full field's vertical extent (the fixed height shared by all glyphs).
    ys_all = np.where(mask.any(axis=1))[0]
    top_full = int(ys_all.min())
    bottom_full = int(ys_all.max())
    cell_h = bottom_full - top_full + 1

    glyphs: list[Glyph] = []
    for (c0, c1), ch in zip(runs, value):
        cell_bbox = (x + c0, y + top_full, c1 - c0 + 1, cell_h)
        cell_mask = mask[:, c0 : c1 + 1]
        ys, xs = np.where(cell_mask)
        ink_top_offset = int(ys.min())
        ink_bottom_offset = int(ys.max())
        ink_left_offset = int(xs.min())
        ink_right_offset = int(xs.max())

        # Fixed-height cell: the ink is bottom-aligned within the full cell,
        # padded with the background above (and below, if any).
        ink_w = ink_right_offset - ink_left_offset + 1
        ink_h = ink_bottom_offset - ink_top_offset + 1
        top_pad = ink_top_offset - top_full
        bottom_pad = bottom_full - ink_bottom_offset

        cell_rgb = np.zeros((cell_h, ink_w, 3), dtype=np.uint8)
        cell_rgb[:] = bg_rgb
        cell_rgb[top_pad : top_pad + ink_h, :] = region[
            ink_top_offset : ink_bottom_offset + 1,
            c0 + ink_left_offset : c0 + ink_right_offset + 1,
        ].astype(np.uint8)

        cell_mask_full = np.zeros((cell_h, ink_w), dtype=bool)
        cell_mask_full[top_pad : top_pad + ink_h, :] = mask[
            ink_top_offset : ink_bottom_offset + 1,
            c0 + ink_left_offset : c0 + ink_right_offset + 1,
        ]

        glyphs.append(
            Glyph(
                char=ch,
                cell_bbox=cell_bbox,
                ink_left=x + c0 + ink_left_offset,
                ink_top=y + top_full,
                ink_w=ink_w,
                ink_h=cell_h,
                ink_rgb=cell_rgb,
                ink_mask=cell_mask_full,
            )
        )
    return glyphs


def get_glyph(
    char: str,
    field_: Field,
    current_glyphs: list[Glyph],
    cache: dict[str, Glyph],
    glyph_sources: dict[str, dict[str, Any]] | None = None,
    old_value: str | None = None,
) -> Glyph:
    """Return a glyph for ``char``.

    Characters already present in the current field are reused from ``current_glyphs``;
    otherwise a source screenshot from ``glyph_sources`` (or ``field_.glyph_sources``)
    is used.
    """
    sources = field_.glyph_sources if glyph_sources is None else glyph_sources
    old_value = field_.value if old_value is None else old_value
    key = f"{field_.name}:{char}"
    if key in cache:
        return cache[key]

    if char in old_value:
        glyph = current_glyphs[old_value.index(char)]
    else:
        if char not in sources:
            raise KeyError(
                f"No glyph source for character {char!r} in field "
                f"'{field_.name}'. Add it to the field 'glyph_sources' in the "
                f"layout JSON (an image whose field value contains {char!r})."
            )
        source = sources[char]
        src_image = io.load_image(Path(source["image"]))
        src_value = str(source["value"])
        src_bbox = tuple(source.get("bbox", field_.bbox))
        src_glyphs = segment_field(src_image, field_, src_value, bbox=src_bbox)
        glyph = src_glyphs[src_value.index(char)]

    cache[key] = glyph
    return glyph