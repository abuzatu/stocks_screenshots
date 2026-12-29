"""Replace field values in a TOS screenshot.

The second argument is either an inline JSON object or, when it starts with
``@``, the path of a JSON file (which may contain ``#`` or ``//`` comments and
trailing commas).

Supported keys:
- ``order_limit`` (limit price), ``filled_price`` (fills price), and
  ``shares`` (quantity), plus the boolean ``buy_market``.

Examples:
    python bin/run/replace_fields.py \\
        "data/screenshots/tos/demo/IMG_9414.PNG" \\
        '{"order_limit": "12.37"}' \\
        "data/screenshots/tos/results/out.png"

    python bin/run/replace_fields.py \\
        "data/screenshots/tos/demo/IMG_9414.PNG" \\
        "@configs/tos/test_config.jsonc" \\
        "data/screenshots/tos/results/out.png"
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from utils_tos_screenshots import io, layout, replace, segments, shares, trade_number

DEFAULT_LAYOUT = "configs/tos/order_limit.json"
DEFAULT_SEGMENTS = "configs/tos/order_row.json"
DEFAULT_SHARES = "configs/tos/shares.json"


def _parse_jsonc(text: str) -> dict:
    """Parse JSON while ignoring ``#``/``//`` line comments and trailing commas."""
    lines = [ln for ln in text.splitlines() if not ln.strip().startswith(("#", "//"))]
    cleaned = "\n".join(lines)
    cleaned = re.sub(r",\s*([}\]])", r"\1", cleaned)
    return json.loads(cleaned)


def _load_config(spec: str) -> dict:
    if spec.startswith("@"):
        return _parse_jsonc(Path(spec[1:]).read_text())
    return _parse_jsonc(spec)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Replace TOS screenshot fields.")
    parser.add_argument(
        "fields_json",
        help="Inline JSON config, or @path/to/config.jsonc (comments allowed in the file).",
    )
    parser.add_argument(
        "--initial-image",
        default=None,
        help="Path to the original screenshot (overrides config's input_image).",
    )
    parser.add_argument(
        "--output-image",
        default=None,
        help="Full path of the output image (overrides config's output_image).",
    )
    parser.add_argument(
        "--layout",
        default=DEFAULT_LAYOUT,
        help="Path to the field layout JSON file.",
    )
    parser.add_argument(
        "--segments",
        default=DEFAULT_SEGMENTS,
        help="Path to the segment-transplant JSON file.",
    )
    parser.add_argument(
        "--shares",
        default=DEFAULT_SHARES,
        help="Path to the shares spot layout JSON file.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    fields = layout.load_layout(args.layout)
    config = _load_config(args.fields_json)

    initial_image = args.initial_image or config.pop("input_image", None)
    output_image = args.output_image or config.pop("output_image", None)
    if initial_image is None:
        raise SystemExit("No input image: pass --initial-image or set input_image in the config.")
    if output_image is None:
        raise SystemExit("No output image: pass --output-image or set output_image in the config.")

    image = io.load_image(initial_image)
    print(f"Loaded {initial_image} with shape {image.shape}")

    buy_market = bool(config.pop("buy_market", False))
    account_individual = bool(config.pop("account_individual", False))
    replace_bottom = bool(config.pop("replace_bottom", False))
    replace_trade_number = bool(config.pop("replace_trade_number", False))
    screenshot_live_folder = config.pop("screenshot_live_folder", None)
    trade_number_value = config.pop("trade_number", None)

    if account_individual:
        seg_config = segments.load_segments(args.segments)["account_individual"]
        image = segments.transplant(
            image,
            seg_config["erase"],
            seg_config["source"]["image"],
            seg_config["source"]["bbox"],
        )
        print("  account -> Individual")

    if replace_bottom:
        seg_config = segments.load_segments(args.segments)["replace_bottom"]
        image = segments.transplant(
            image,
            seg_config["erase"],
            seg_config["source"]["image"],
            seg_config["source"]["bbox"],
        )
        print("  bottom bar -> black/blue")

    if replace_trade_number:
        if screenshot_live_folder is None:
            raise SystemExit("replace_trade_number requires screenshot_live_folder in the config.")
        if trade_number_value is None:
            raise SystemExit("replace_trade_number requires trade_number in the config.")
        image = trade_number.replace_trade_number(
            image, screenshot_live_folder, str(trade_number_value)
        )
        print(f"  trade number -> '{trade_number_value}'")

    if buy_market:
        seg_config = segments.load_segments(args.segments)["buy_market"]
        image = segments.transplant(
            image,
            seg_config["erase"],
            seg_config["source"]["image"],
            seg_config["source"]["bbox"],
        )
        print("  order row -> BUY MKT")
    else:
        shares_value = config.pop("shares", None)
        if shares_value is not None:
            shares_config = json.loads(Path(args.shares).read_text())
            image = shares.replace_shares(image, shares_config, str(shares_value))
            print(f"  shares -> '{shares_value}'")

        for name, new_value in config.items():
            field_ = fields[name]
            # Auto-append the trailing comma for date fields if the user
            # omitted it (the rendered date always ends with a comma).
            if name in ("order_date", "filled_date") and not str(new_value).endswith(","):
                new_value = f"{new_value},"
                config[name] = new_value
            print(f"  {name}: '{field_.value}' -> '{new_value}'")
        image = replace.replace_fields(image, fields, config)

    io.save_image(output_image, image)
    print(f"Wrote {output_image}")


if __name__ == "__main__":
    main()