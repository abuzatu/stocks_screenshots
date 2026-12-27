"""Field layout configuration.

A "field" is an editable text region. It can appear at one or more positions
on screen (for example the filled price appears in two table rows), so each
field holds a list of boxes plus the value currently rendered there.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

Box = tuple[int, int, int, int]  # (x, y, w, h)


@dataclass(frozen=True)
class Field:
    """One editable text region, possibly at several screen positions."""

    name: str
    boxes: tuple[Box, ...]
    value: str
    glyph_sources: dict[str, dict[str, Any]] = field(default_factory=dict)
    box_glyph_sources: tuple[dict[str, dict[str, Any]], ...] = ()

    @property
    def bbox(self) -> Box:
        """Return the first box (convenience for single-box fields)."""
        return self.boxes[0]

    def glyph_sources_for(self, box_index: int) -> dict[str, dict[str, Any]]:
        """Return glyph sources for a specific box, falling back to shared ones."""
        if box_index < len(self.box_glyph_sources):
            return self.box_glyph_sources[box_index]
        return self.glyph_sources


def _field_from_dict(name: str, cfg: dict[str, Any]) -> Field:
    raw_boxes = cfg.get("boxes")
    if raw_boxes is None:
        raw_boxes = [[cfg["x"], cfg["y"], cfg["w"], cfg["h"]]]
    boxes = tuple((int(b[0]), int(b[1]), int(b[2]), int(b[3])) for b in raw_boxes)
    box_glyph_sources = tuple(cfg.get("box_glyph_sources", []))
    return Field(
        name=name,
        boxes=boxes,
        value=str(cfg["value"]),
        glyph_sources=cfg.get("glyph_sources", {}),
        box_glyph_sources=box_glyph_sources,
    )


def load_layout(path: str | Path) -> dict[str, Field]:
    """Load field definitions from a JSON file."""
    data = json.loads(Path(path).read_text())
    return {name: _field_from_dict(name, cfg) for name, cfg in data["fields"].items()}


def crop(image: np.ndarray, field_: Field) -> np.ndarray:
    """Crop the image to a field's first box."""
    x, y, w, h = field_.bbox
    return image[y : y + h, x : x + w].copy()


def draw_field_boxes(image: np.ndarray, fields: dict[str, Field]) -> np.ndarray:
    """Return a copy of the image with a red rectangle around every field box."""
    out = image.copy()
    for f in fields.values():
        for x, y, w, h in f.boxes:
            out[y, x : x + w] = (255, 0, 0)
            out[y + h, x : x + w] = (255, 0, 0)
            out[y : y + h, x] = (255, 0, 0)
            out[y : y + h, x + w] = (255, 0, 0)
    return out