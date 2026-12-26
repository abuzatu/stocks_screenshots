"""Replace field values in a TOS screenshot.

Usage:
    python bin/run/replace_fields.py \\
        <initial_image> '<fields_json>' <output_image>

Example:
    python bin/run/replace_fields.py \\
        "data/screenshots/demo/IMG_9414.PNG" \\
        '{"order_limit": "12.37"}' \\
        "data/screenshots/results/261226Test01.png"
"""
from __future__ import annotations

import argparse
import json

from utils_tos_screenshots import io, layout, replace

DEFAULT_LAYOUT = "data/layout/order_limit.json"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Replace TOS screenshot fields.")
    parser.add_argument("initial_image", help="Path to the original screenshot.")
    parser.add_argument(
        "fields_json",
        help="JSON mapping field name to the new value, e.g. '{\"order_limit\": \"12.37\"}'.",
    )
    parser.add_argument("output_image", help="Full path of the output image.")
    parser.add_argument(
        "--layout",
        default=DEFAULT_LAYOUT,
        help="Path to the field layout JSON file.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    fields = layout.load_layout(args.layout)
    new_values = json.loads(args.fields_json)

    image = io.load_image(args.initial_image)
    print(f"Loaded {args.initial_image} with shape {image.shape}")

    for name, new_value in new_values.items():
        field_ = fields[name]
        print(f"  {name}: '{field_.value}' -> '{new_value}'")

    result = replace.replace_fields(image, fields, new_values)
    io.save_image(args.output_image, result)
    print(f"Wrote {args.output_image}")


if __name__ == "__main__":
    main()