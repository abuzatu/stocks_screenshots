"""Replace field values in a TOS screenshot.

Supports two kinds of config keys:

- Field replacements, e.g. ``{"order_limit": "12.37"}``.
- The boolean option ``{"buy_market": true}``, which swaps the order row to a
  market order (``BUY MKT``).

Usage:
    python bin/run/replace_fields.py \\
        <initial_image> '<fields_json>' <output_image>

Examples:
    python bin/run/replace_fields.py \\
        "data/screenshots/demo/IMG_9414.PNG" \\
        '{"order_limit": "12.37"}' \\
        "data/screenshots/results/261226Test01.png"

    python bin/run/replace_fields.py \\
        "data/screenshots/demo/IMG_9414.PNG" \\
        '{"buy_market": true}' \\
        "data/screenshots/results/buy_market.png"
"""
from __future__ import annotations

import argparse
import json

from utils_tos_screenshots import io, layout, replace, segments

DEFAULT_LAYOUT = "data/layout/order_limit.json"
DEFAULT_SEGMENTS = "data/layout/order_row.json"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Replace TOS screenshot fields.")
    parser.add_argument("initial_image", help="Path to the original screenshot.")
    parser.add_argument(
        "fields_json",
        help="JSON config, e.g. '{\"order_limit\": \"12.37\"}' or '{\"buy_market\": true}'.",
    )
    parser.add_argument("output_image", help="Full path of the output image.")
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
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    fields = layout.load_layout(args.layout)
    config = json.loads(args.fields_json)

    image = io.load_image(args.initial_image)
    print(f"Loaded {args.initial_image} with shape {image.shape}")

    buy_market = bool(config.pop("buy_market", False))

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
        for name, new_value in config.items():
            field_ = fields[name]
            print(f"  {name}: '{field_.value}' -> '{new_value}'")
        image = replace.replace_fields(image, fields, config)

    io.save_image(args.output_image, image)
    print(f"Wrote {args.output_image}")


if __name__ == "__main__":
    main()