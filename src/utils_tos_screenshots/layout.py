"""Field layout configuration.

A "field" is a rectangular region of a screenshot that renders a value
(e.g. the limit price). Field regions and their rendered text live in a JSON
file so new fields can be added without changing code.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np


@dataclass(frozen=True)
class Field:
    """One editable text region in a screenshot."""

    name: str
    x: int
    y: int
    w: int
    h: int
    value: str
    glyph_sources: dict[str, dict[str, Any]] = field(default_factory=dict)

    @property
    def bbox(self) -> tuple[int, int, int, int]:
        """Return ``(x, y, w, h)`` of the field region."""
        return (self.x, self.y, self.w, self.h)


def _field_from_dict(name: str, cfg: dict[str, Any]) -> Field:
    return Field(
        name=name,
        x=int(cfg["x"]),
        y=int(cfg["y"]),
        w=int(cfg["w"]),
        h=int(cfg["h"]),
        value=str(cfg["value"]),
        glyph_sources=cfg.get("glyph_sources", {}),
    )


def load_layout(path: str | Path) -> dict[str, Field]:
    """Load field definitions from a JSON file."""
    data = json.loads(Path(path).read_text())
    return {name: _field_from_dict(name, cfg) for name, cfg in data["fields"].items()}


def crop(image: np.ndarray, field_: Field) -> np.ndarray:
    """Crop the image to a field region."""
    x, y, w, h = field_.bbox
    return image[y : y + h, x : x + w].copy()


def draw_field_boxes(image: np.ndarray, fields: dict[str, Field]) -> np.ndarray:
    """Return a copy of the image with a red rectangle around each field."""
    out = image.copy()
    for f in fields.values():
        x, y, w, h = f.bbox
        out[y, x : x + w] = (255, 0, 0)
        out[y + h, x : x + w] = (255, 0, 0)
        out[y : y + h, x] = (255, 0, 0)
        out[y : y + h, x + w] = (255, 0, 0)
    return out