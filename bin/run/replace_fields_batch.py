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
    python bin/run/replace_fields_batch.py "@configs/batch_config.jsonc"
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

DEFAULT_LAYOUT = "configs/order_limit.json"
DEFAULT_SEGMENTS = "configs/order_row.json"
DEFAULT_SHARES = "configs/shares.json"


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
    """Return the trade number (digits only) of each live screenshot, in order."""
    numbers: list[str] = []
    for f in _sorted_pngs(live_folder):
        img = io.load_image(f)
        num = trade_number.read_trade_number(img)
        if num:
            numbers.append(num)
    return numbers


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
):
    """Apply the boolean replacements to a single image (no field values)."""
    out = image

    if config.get("account_individual"):
        seg = segments_config["account_individual"]
        out = segments.transplant(out, seg["erase"], seg["source"]["image"], seg["source"]["bbox"])

    if config.get("replace_bottom"):
        seg = segments_config["replace_bottom"]
        out = segments.transplant(out, seg["erase"], seg["source"]["image"], seg["source"]["bbox"])

    if config.get("replace_trade_number"):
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
    print(f"Found {len(demo_files)} demo images and {len(live_numbers)} live trade numbers.")

    os.makedirs(output_folder, exist_ok=True)

    latest_number = live_numbers[-1] if live_numbers else None
    ticker_override = config.get("ticker")

    # Track every trade number already used so we never reuse one.
    used_numbers: set[str] = set(live_numbers)

    # Digits that have a learned glyph (from the live screenshots). Generated
    # numbers must only use these digits, otherwise the renderer has no glyph.
    allowed_digits = (
        trade_number.available_digits(live_folder)
        if (config.get("replace_trade_number") and live_folder)
        else set("0123456789")
    )

    for i, demo_file in enumerate(demo_files):
        image = io.load_image(demo_file)
        initial_name = Path(demo_file).stem

        # Determine the trade number for this image.
        if config.get("replace_trade_number"):
            if i < len(live_numbers):
                trade_number_value = live_numbers[i]
            else:
                # Take the latest number and add a random increment in [0, 100],
                # skipping any value already used and any digit without a glyph.
                base = int(latest_number)
                while True:
                    candidate = str(base + random.randint(0, 100))
                    if candidate in used_numbers:
                        continue
                    if any(ch not in allowed_digits for ch in candidate):
                        continue
                    break
                trade_number_value = candidate
            used_numbers.add(trade_number_value)
            config["trade_number"] = trade_number_value
        else:
            trade_number_value = None

        # Build the output filename from the image's own metadata.
        output_name = _build_output_name(initial_name, image, ticker_override)
        output_path = os.path.join(output_folder, output_name)

        out = _process_one(image, config, segments_config)
        io.save_image(output_path, out)

        trade_str = f" trade #{trade_number_value}" if trade_number_value else ""
        print(f"  {initial_name} -> {output_name}{trade_str}")

    print(f"Wrote {len(demo_files)} images to {output_folder}")


if __name__ == "__main__":
    main()