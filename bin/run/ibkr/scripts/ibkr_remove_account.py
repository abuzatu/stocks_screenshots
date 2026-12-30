"""Remove the Account value from IBKR demo screenshots.

Reads a config (JSONC) with:

- ``input_image_folder`` — folder of demo screenshots to process (all images).
- ``output_image_folder`` — folder to write the results into.
- ``input_image`` (optional) — process just this one file instead of the whole
  folder. When set, it overrides ``input_image_folder``.

Outputs are written to ``output_image_folder`` with the same base filename plus
an ``_account_removed.png`` suffix.

Example (all images in a folder):
    python bin/run/ibkr/scripts/ibkr_remove_account.py "@configs/ibkr/remove_account.jsonc"

Example (just one file):
    python bin/run/ibkr/scripts/ibkr_remove_account.py \
        "@configs/ibkr/remove_account.jsonc" \
        --input-image data/screenshots/ibkr/demo/261230_IBKR_805_9.33.png
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
from pathlib import Path

import numpy as np
from PIL import Image

from utils_ibkr_screenshots import erase_account_value, find_account_value_bbox

_EXTENSIONS = ("*.png", "*.PNG", "*.jpg", "*.jpeg", "*.JPG", "*.JPEG")


def _parse_jsonc(text: str) -> dict:
    lines = [ln for ln in text.splitlines() if not ln.strip().startswith(("#", "//"))]
    cleaned = "\n".join(lines)
    cleaned = re.sub(r",\s*([}\]])", r"\1", cleaned)
    return json.loads(cleaned)


def _load_config(spec: str) -> dict:
    if spec.startswith("@"):
        return _parse_jsonc(Path(spec[1:]).read_text())
    return _parse_jsonc(spec)


def _find_images(folder: str) -> list[str]:
    images: list[str] = []
    for pattern in _EXTENSIONS:
        images.extend(glob.glob(os.path.join(folder, pattern)))
    return sorted(set(images))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Remove the Account value from IBKR screenshots.")
    parser.add_argument("config", help="Path to a JSONC config, prefixed with '@'.")
    parser.add_argument(
        "--input-image",
        help="Process just this one image (overrides the config's input_image_folder).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = _load_config(args.config)

    input_folder = config.get("input_image_folder")
    output_folder = config.get("output_image_folder")
    single_image = args.input_image or config.get("input_image")

    if single_image:
        files = [single_image]
    elif input_folder:
        files = _find_images(input_folder)
    else:
        raise SystemExit(
            "No input: set input_image_folder (or input_image) in the config, "
            "or pass --input-image."
        )

    if not output_folder:
        raise SystemExit("No output_image_folder in the config.")

    if not files:
        print(f"No images found in {input_folder}")
        return

    Path(output_folder).mkdir(parents=True, exist_ok=True)

    for path in files:
        image = np.array(Image.open(path).convert("RGB"))
        bbox = find_account_value_bbox(image)
        out = erase_account_value(image)

        stem = os.path.splitext(os.path.basename(path))[0]
        out_path = os.path.join(output_folder, f"{stem}_account_removed.png")
        Image.fromarray(out.astype(np.uint8)).save(out_path)

        status = f"account bbox={bbox}" if bbox else "account NOT FOUND"
        print(f"{os.path.basename(path)}: {status} -> {os.path.basename(out_path)}")


if __name__ == "__main__":
    main()
