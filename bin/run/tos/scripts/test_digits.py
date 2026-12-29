"""Generate filled_price samples for every cent from .10 to .19.

Run from the project root with PYTHONPATH set to src:

    PYTHONPATH=src ./venv_stocks_screenshots/bin/python bin/run/test_digits.py

Each output is written to data/screenshots/tos/results/261226Test02_<cents>.png.
"""
from __future__ import annotations

from utils_tos_screenshots import io, layout, replace

IMAGE = "data/screenshots/tos/demo/IMG_9414.PNG"
LAYOUT = "configs/tos/order_limit.json"
OUT_DIR = "data/screenshots/tos/results"


def main() -> None:
    image = io.load_image(IMAGE)
    fields = layout.load_layout(LAYOUT)

    for cents in range(10, 20):
        value = f"12.{cents}"
        path = f"{OUT_DIR}/261226Test02_{cents}.png"
        try:
            result = replace.replace_fields(image, fields, {"filled_price": value})
            io.save_image(path, result)
            print(f"{value} -> {path}")
        except Exception as exc:  # noqa: BLE001 - report and continue
            print(f"{value} -> ERROR ({exc})")


if __name__ == "__main__":
    main()