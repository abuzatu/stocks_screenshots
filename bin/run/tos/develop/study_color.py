"""Check the color and position of rendered digits in the output."""
import numpy as np

from utils_tos_screenshots import io

out = io.load_image("data/screenshots/tos/results/261229Test02.png")

# Check the shares region colors.
x, y, w, h = 48, 515, 170, 35
region = out[y : y + h, x : x + w].astype(np.float32)
gray = region.mean(axis=2)
bg = float(np.median(gray))
mask = gray > bg + 12

# Print the color of the ink pixels.
ink = region[mask]
print(f"ink pixel count: {len(ink)}")
print(f"ink mean color (RGB): {ink.mean(axis=0)}")
print(f"ink min/max per channel: min={ink.min(axis=0)} max={ink.max(axis=0)}")

# Check the '7' digit (run1) specifically - its color.
runs_mask = mask
# find the first digit column run
col = mask.any(axis=0)
# find runs
runs = []
s = None
for i, v in enumerate(col):
    if v and s is None:
        s = i
    elif not v and s is not None:
        runs.append((s, i-1))
        s = None
if s is not None:
    runs.append((s, len(col)-1))

print(f"\ncolumn runs: {runs}")
for ri, (c0, c1) in enumerate(runs):
    cell = region[:, c0:c1+1]
    cmask = mask[:, c0:c1+1]
    cink = cell[cmask]
    if len(cink):
        print(f"  run{ri} (x={x+c0}..{x+c1}): color={cink.mean(axis=0)}")
