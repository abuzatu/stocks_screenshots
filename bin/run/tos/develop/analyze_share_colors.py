"""Report BUY/SELL side and shares digit color for every demo/live screenshot."""
import glob
import os

import numpy as np

from utils_tos_screenshots import io, order_info

SUMMARY_BBOX = (48, 517, 160, 20)


def ink_color(image, bbox):
    x, y, w, h = bbox
    region = image[y : y + h, x : x + w].astype(np.float32)
    gray = region.mean(axis=2)
    bg = float(np.median(gray))
    thr = bg + 12 if bg < 128 else bg - 12
    mask = gray > thr if bg < 128 else gray < thr
    if not mask.any():
        return None
    px = region[mask]
    return np.median(px, axis=0).astype(int)


def classify(rgb):
    if rgb is None:
        return "none"
    r, g, b = int(rgb[0]), int(rgb[1]), int(rgb[2])
    if g > r + 30 and g > b + 30:
        return "green"
    if r > g + 30 and r > b + 30:
        return "red"
    return f"other{rgb.tolist()}"


files = sorted(glob.glob("data/screenshots/tos/demo/**/*.PNG", recursive=True))
files += sorted(glob.glob("data/screenshots/tos/live/**/*.PNG", recursive=True))

for f in files:
    img = io.load_image(f)
    row = order_info.read_order_row(img)
    state = order_info.read_order_state(img)
    side = row.get("side") or "?"
    rgb = ink_color(img, SUMMARY_BBOX)
    color = classify(rgb)
    short = f"{os.path.basename(os.path.dirname(f))}/{os.path.basename(f)}"
    print(f"{short:32s} state={state:7s} side={side:4s} type={row.get('type','?'):3s} summary_color={color}")