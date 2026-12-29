"""Account-size (net liquidation value) manipulation for TOS screenshots.

The account screen shows the account's net liquidation value prominently, e.g.
``$23,235.96``. This module locates that value and can replace its leading
digits — for example turning ``23`` into ``99`` to display ``$99,235.96`` — by
copying an existing digit glyph (the ``9``, already present in ``.96``) from
within the same value.
"""
from __future__ import annotations

import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from utils_tos_screenshots import glyphs, replace
from utils_tos_screenshots.layout import Field

_MONEY_RE = re.compile(r"^\$[\d,]+\.\d{2}$")
_MONEY_RE_LOOSE = re.compile(r"^[\d,]+\.\d{2}$")


def _ocr_words(image: np.ndarray) -> list[dict]:
    """Return every OCR'd word in ``image`` with its bounding box."""
    pil = Image.fromarray(image.astype(np.uint8))
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        tmp_path = tmp.name
    pil.save(tmp_path)
    try:
        result = subprocess.run(
            ["tesseract", tmp_path, "stdout", "tsv"],
            capture_output=True,
            text=True,
            timeout=60,
        )
    finally:
        Path(tmp_path).unlink(missing_ok=True)

    words: list[dict] = []
    for line in result.stdout.splitlines()[1:]:
        fields = line.split("\t")
        if len(fields) < 12:
            continue
        text = fields[11].strip()
        if not text:
            continue
        try:
            left, top, width, height = map(int, fields[6:10])
        except ValueError:
            continue
        words.append(
            {
                "text": text,
                "left": left,
                "top": top,
                "width": width,
                "height": height,
            }
        )
    return words


def find_account_size(image: np.ndarray) -> tuple[tuple[int, int, int, int] | None, str | None]:
    """Return ``(bbox, text)`` of the account-size value, or ``(None, None)``.

    The account size is the tallest money amount (e.g. ``$23,235.96``) shown in
    the image, which distinguishes it from the smaller values in the lists.
    """
    words = _ocr_words(image)

    candidates = [w for w in words if _MONEY_RE.match(w["text"])]
    if not candidates:
        candidates = [w for w in words if _MONEY_RE_LOOSE.match(w["text"])]
    if not candidates:
        return None, None

    value = max(candidates, key=lambda w: (w["height"], w["width"]))
    bbox = (value["left"], value["top"], value["width"], value["height"])
    return bbox, value["text"]


def replace_leading_digits(
    image: np.ndarray,
    new_prefix: str = "99",
    box: tuple[int, int, int, int] | None = None,
    value: str | None = None,
) -> np.ndarray:
    """Return a copy of ``image`` whose account-size leading digits are replaced.

    Every digit in ``new_prefix`` must already exist somewhere in the value (the
    ``9`` of ``.96`` in the default case), because that glyph is copied in place.
    """
    out = image.copy()
    if box is None or value is None:
        box, value = find_account_size(out)
    if box is None or value is None or "." not in value:
        return out

    field = Field(name="account_size", boxes=(box,), value=value)
    value_glyphs = glyphs.segment_field(out, field, value, bbox=box)

    # Source glyph for each needed character, taken from within the value.
    sources: dict[str, glyphs.Glyph] = {}
    for ch in set(new_prefix):
        if ch in value:
            sources[ch] = value_glyphs[value.index(ch)]
    if len(sources) < len(set(new_prefix)):
        # Cannot inflate: some requested digit has no glyph in the current value.
        return out

    bx, by, bw, bh = box
    bg = glyphs.estimate_background(out[by : by + bh, bx : bx + bw])

    # Positions of the integer-part digits (skip '$' and ',' before the '.').
    dot = value.index(".")
    integer_digit_positions = [
        i for i in range(1, dot) if value[i].isdigit()
    ]

    for pos, ch in zip(integer_digit_positions[: len(new_prefix)], new_prefix):
        target = value_glyphs[pos]
        replace._repaint_cell(out, target.cell_bbox, bg)
        replace._paste_glyph(out, sources[ch], target)

    return out