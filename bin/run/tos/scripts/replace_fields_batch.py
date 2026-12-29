"""Batch-replace fields across all demo screenshots of one day.

Reads a batch config (JSONC) with:

- ``input_image_folder`` — folder of demo screenshots to process.
- ``output_image_folder`` — folder to write the results into.
- ``screenshot_live_folder`` — folder of live screenshots whose trade numbers
  are reused (and whose digit glyphs are learned).
- ``account_individual``, ``replace_bottom``, ``replace_trade_number`` — booleans.

The trade number is not given explicitly. Instead:

- The first N demo images reuse the N live trade numbers (in sorted order).
- Any further demo image takes the latest live number and adds a random
  increment in [0, 100].

The output filename is built from the demo image's own metadata:

    {initial_name}_{ticker}_{side}_{LMT_price|MKT}_{shares}shares.PNG

For example: ``IMG_9450_NQ_SELL_LMT_9.28_1200shares.PNG``.

Example:
    python bin/run/replace_fields_batch.py "@configs/tos/batch_config.jsonc"
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import random
import re
from pathlib import Path

from utils_tos_screenshots import io, order_info, segments, trade_number

DEFAULT_LAYOUT = "configs/tos/order_limit.json"
DEFAULT_SEGMENTS = "configs/tos/order_row.json"
DEFAULT_SHARES = "configs/tos/shares.json"


def _parse_jsonc(text: str) -> dict:
    lines = [ln for ln in text.splitlines() if not ln.strip().startswith(("#", "//"))]
    cleaned = "\n".join(lines)
    cleaned = re.sub(r",\s*([}\]])", r"\1", cleaned)
    return json.loads(cleaned)


def _load_config(spec: str) -> dict:
    if spec.startswith("@"):
        return _parse_jsonc(Path(spec[1:]).read_text())
    return _parse_jsonc(spec)


def _sorted_pngs(folder: str) -> list[str]:
    return sorted(glob.glob(os.path.join(folder, "*.PNG")))


def _read_live_trade_numbers(live_folder: str) -> list[str]:
    """Return the unique trade numbers of the live screenshots, in order.

    Duplicate numbers (e.g. the same screenshot copied twice) are kept only once.
    """
    numbers: list[str] = []
    seen: set[str] = set()
    for f in _sorted_pngs(live_folder):
        img = io.load_image(f)
        num = trade_number.read_trade_number(img)
        if num and num not in seen:
            seen.add(num)
            numbers.append(num)
    return numbers


def _read_live_images(live_folder: str) -> list:
    """Return the loaded image of each unique live trade number, in order."""
    images: list = []
    seen: set[str] = set()
    for f in _sorted_pngs(live_folder):
        img = io.load_image(f)
        num = trade_number.read_trade_number(img)
        if num and num not in seen:
            seen.add(num)
            images.append(img)
    return images


def _build_output_name(initial_name: str, image, ticker_override: str | None) -> str:
    """Build the output filename from the demo image's metadata."""
    ticker = ticker_override or order_info.read_ticker(image)
    row = order_info.read_order_row(image)
    shares_value = order_info.read_shares(image)

    side = row["side"] or "UNKNOWN"
    if row["type"] == "MKT":
        order_part = "MKT"
    else:
        order_part = f"LMT_{row['price']}" if row["price"] else "LMT"

    return f"{initial_name}_{ticker}_{side}_{order_part}_{shares_value}shares.PNG"


def _process_one(
    image,
    config: dict,
    segments_config: dict,
    live_image=None,
    new_number=None,
    glyphs_by_digit=None,
):
    """Apply the boolean replacements to a single image (no field values).

    If ``live_image`` is given, the trade number is copied from it. If
    ``new_number`` is also given, only the last two digits are re-rendered (the
    prefix is still copied exactly), using ``glyphs_by_digit``.
    """
    out = image

    if config.get("account_individual"):
        seg = segments_config["account_individual"]
        out = segments.transplant(out, seg["erase"], seg["source"]["image"], seg["source"]["bbox"])

    if config.get("replace_bottom"):
        seg = segments_config["replace_bottom"]
        out = segments.transplant(out, seg["erase"], seg["source"]["image"], seg["source"]["bbox"])

    if config.get("replace_trade_number"):
        if live_image is not None:
            out = trade_number.copy_trade_number(out, live_image, new_number, glyphs_by_digit)
        else:
            live_folder = config["screenshot_live_folder"]
            trade_number_value = config["trade_number"]
            out = trade_number.replace_trade_number(out, live_folder, str(trade_number_value))

    return out


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Batch-replace TOS screenshot fields.")
    parser.add_argument("batch_json", help="Inline JSON config, or @path/to/batch_config.jsonc.")
    parser.add_argument("--layout", default=DEFAULT_LAYOUT, help="Field layout JSON file.")
    parser.add_argument("--segments", default=DEFAULT_SEGMENTS, help="Segment-transplant JSON file.")
    parser.add_argument("--shares", default=DEFAULT_SHARES, help="Shares spot layout JSON file.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = _load_config(args.batch_json)

    input_folder = config.get("input_image_folder")
    output_folder = config.get("output_image_folder")
    live_folder = config.get("screenshot_live_folder")
    if not input_folder:
        raise SystemExit("Batch config requires input_image_folder.")
    if not output_folder:
        raise SystemExit("Batch config requires output_image_folder.")
    if config.get("replace_trade_number") and not live_folder:
        raise SystemExit("replace_trade_number requires screenshot_live_folder.")

    segments_config = segments.load_segments(args.segments)

    demo_files = _sorted_pngs(input_folder)
    if not demo_files:
        raise SystemExit(f"No screenshots found in {input_folder}")

    live_numbers = _read_live_trade_numbers(live_folder) if live_folder else []
    live_images = _read_live_images(live_folder) if live_folder else []
    print(f"Found {len(demo_files)} demo images and {len(live_numbers)} live trade numbers.")

    os.makedirs(output_folder, exist_ok=True)

    latest_number = live_numbers[-1] if live_numbers else None
    ticker_override = config.get("ticker")
    render_all = bool(config.get("render_all_numbers", False))

    # Track every trade number already used so we never reuse one. Starts empty
    # and is built up as we assign numbers (so duplicate live numbers are caught).
    used_numbers: set[str] = set()

    # The set of all unique real live numbers, so generated numbers never collide
    # with a real number (even when render_all is true).
    live_number_set: set[str] = set(live_numbers)

    # Digits that have a learned glyph (from the live screenshots). Generated
    # numbers must only use these digits, otherwise the renderer has no glyph.
    glyphs_by_digit = (
        trade_number.learn_glyphs(live_folder)
        if (config.get("replace_trade_number") and live_folder)
        else {}
    )
    allowed_digits = set(glyphs_by_digit.keys()) or set("0123456789")

    for i, demo_file in enumerate(demo_files):
        image = io.load_image(demo_file)
        initial_name = Path(demo_file).stem

        # Determine the trade number for this image.
        live_image = None
        new_number = None
        if config.get("replace_trade_number"):
            if not render_all and i < len(live_numbers) and live_numbers[i] not in used_numbers:
                # Copy the trade number exactly from the corresponding live image.
                trade_number_value = live_numbers[i]
                live_image = live_images[i]
            else:
                # Take the latest number and add/subtract a small random amount
                # in [-99, +99] (changing only the last two digits), skipping any
                # value already used and any digit without a glyph.
                base = int(latest_number)
                while True:
                    candidate = str(base + random.randint(-99, 99))
                    if candidate in used_numbers:
                        continue
                    if candidate in live_number_set:
                        continue
                    if any(ch not in allowed_digits for ch in candidate):
                        continue
                    break
                trade_number_value = candidate
                # Copy the prefix from the latest live image, re-render only the
                # last two digits.
                live_image = live_images[-1] if live_images else None
                new_number = trade_number_value
            used_numbers.add(trade_number_value)
            config["trade_number"] = trade_number_value
        else:
            trade_number_value = None

        # Build the output filename from the image's own metadata.
        output_name = _build_output_name(initial_name, image, ticker_override)
        output_path = os.path.join(output_folder, output_name)

        out = _process_one(image, config, segments_config, live_image, new_number, glyphs_by_digit)
        io.save_image(output_path, out)

        trade_str = f" trade #{trade_number_value}" if trade_number_value else ""
        print(f"  {initial_name} -> {output_name}{trade_str}")

    print(f"Wrote {len(demo_files)} images to {output_folder}")


if __name__ == "__main__":
    main()