"""Region-level text transplant for order-row options.

Some changes replace a whole text segment rather than swapping single digits.
For example, turning ``BUY @12.35 LMT`` into ``BUY MKT`` copies the ``MKT``
region from a market-order screenshot over the erased ``@12.35 LMT`` region.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from utils_tos_screenshots import io


def load_segments(path: str | Path) -> dict:
    """Load segment-transplant definitions from a JSON file."""
    return json.loads(Path(path).read_text())


def _background_color(region: np.ndarray) -> np.ndarray:
    """Estimate the background color of a region using its median pixel."""
    return np.median(region.reshape(-1, 3), axis=0).astype(np.uint8)


def transplant(
    image: np.ndarray,
    erase_bbox: list[int],
    source_image: str | Path,
    source_bbox: list[int],
) -> np.ndarray:
    """Erase ``erase_bbox`` then paste ``source_bbox`` from ``source_image``.

    Coordinates are absolute pixel positions shared by both screenshots
    (the screenshots have the same device and resolution).
    """
    ex, ey, ew, eh = (int(v) for v in erase_bbox)
    bg = _background_color(image[ey : ey + eh, ex : ex + ew])
    image[ey : ey + eh, ex : ex + ew] = bg

    src = io.load_image(Path(source_image))
    sx, sy, sw, sh = (int(v) for v in source_bbox)
    image[sy : sy + sh, sx : sx + sw] = src[sy : sy + sh, sx : sx + sw]
    return image