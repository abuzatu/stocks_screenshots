"""Find the exact bottom nav bar boundary (separator line)."""
import numpy as np
from PIL import Image

for fn, label in [
    ("data/screenshots/tos/live/IMG_9460 2.PNG", "live"),
    ("data/screenshots/tos/demo/261228/IMG_9450.PNG", "demo"),
]:
    img = np.array(Image.open(fn)).astype(np.int32)
    g = img.mean(axis=2)
    print(f"=== {label} ===")
    # Scan rows 2260-2430 to find the separator line (transition from gray to black)
    for y in range(2260, 2430, 5):
        print(f"  y{y}: mean={g[y].mean():.1f}")