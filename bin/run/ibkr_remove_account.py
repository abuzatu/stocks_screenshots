I """Remove the Account value from every IBKR demo screenshot.

Outputs are written to ``data/screenshots/ibkr/results`` with the same base
filename plus an ``_account_removed.png`` suffix.
"""
import glob
import os
from pathlib import Path

import numpy as np
from PIL import Image

from utils_ibkr_screenshots import erase_account_value, find_account_value_bbox

DEMO_DIR = "data/screenshots/ibkr/demo"
RESULTS_DIR = "data/screenshots/ibkr/results"

_EXTENSIONS = ("*.png", "*.PNG", "*.jpg", "*.jpeg", "*.JPG", "*.JPEG")


def _find_images() -> list[str]:
    images: list[str] = []
    for pattern in _EXTENSIONS:
        images.extend(glob.glob(os.path.join(DEMO_DIR, pattern)))
    return sorted(set(images))


def main() -> None:
    files = _find_images()
    if not files:
        print(f"No images found in {DEMO_DIR}")
        return

    Path(RESULTS_DIR).mkdir(parents=True, exist_ok=True)

    for path in files:
        image = np.array(Image.open(path).convert("RGB"))
        bbox = find_account_value_bbox(image)
        out = erase_account_value(image)

        stem = os.path.splitext(os.path.basename(path))[0]
        out_path = os.path.join(RESULTS_DIR, f"{stem}_account_removed.png")
        Image.fromarray(out.astype(np.uint8)).save(out_path)

        status = f"account bbox={bbox}" if bbox else "account NOT FOUND"
        print(f"{os.path.basename(path)}: {status} -> {os.path.basename(out_path)}")


if __name__ == "__main__":
    main()