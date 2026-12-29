"""Verify the '6' in the rendered date doesn't overlap the '/'."""
import numpy as np
from PIL import Image

img = np.array(Image.open("data/screenshots/tos/results/261227Test01.png")).astype(np.int32)
g = img[347:383, 48:260].mean(axis=2)
bg = int(np.median(g))
m = g > bg + 12
col = m.sum(axis=0)
rr = []
s = None
for i, v in enumerate(col):
    if v > 0 and s is None:
        s = i
    elif v == 0 and s is not None:
        rr.append((s, i - 1))
        s = None
if s is not None:
    rr.append((s, len(col) - 1))
print("rendered date runs (x 48..260):")
for k, (a, b) in enumerate(rr):
    print(f"  run{k}: x {48+a}..{48+b} w={b-a+1}")