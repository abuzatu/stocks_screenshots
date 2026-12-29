"""Count digits in the shares region by column segmentation."""
import numpy as np
from PIL import Image

img = np.array(Image.open("data/screenshots/tos/demo/261228/IMG_9450.PNG")).astype(np.int32)

# shares ink at x 50..185, y 519..539
g = img[519:539, 50:185].mean(axis=2)
bg = int(np.median(g))
m = g > bg + 12
col = m.sum(axis=0)

# find column runs
runs = []
s = None
for i, v in enumerate(col):
    if v > 0 and s is None:
        s = i
    elif v == 0 and s is not None:
        runs.append((s, i - 1))
        s = None
if s is not None:
    runs.append((s, len(col) - 1))

print("shares column runs (x offset from 50):")
for k, (a, b) in enumerate(runs):
    print(f"  run{k}: x {50+a}..{50+b} w={b-a+1}")

# The '+' is narrow, digits are wider. Count wide runs (digits).
digit_runs = [(a, b) for a, b in runs if (b - a + 1) >= 10]
print(f"\nDigit-like runs (w>=10): {len(digit_runs)}")
for k, (a, b) in enumerate(digit_runs):
    print(f"  digit{k}: x {50+a}..{50+b} w={b-a+1}")