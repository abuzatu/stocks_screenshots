"""Debug the shares replacement step by step."""
import json

from utils_tos_screenshots import io, shares

cfg = json.loads(open("configs/tos/shares.json").read())
img = io.load_image("data/screenshots/tos/demo/261229_2/IMG_9488.PNG")

for spot_idx, spot in enumerate(cfg["spots"]):
    bbox = spot["erase_bbox"]
    cells = shares._segment_fixed_height(img, bbox)
    print(f"\nspot{spot_idx} {bbox}: {len(cells)} cells")
    n_old = len(str(spot["old_digits"]))
    print(f"  old_digits={spot['old_digits']!r} n_old={n_old}")
    for i, c in enumerate(cells):
        print(f"  cell{i}: left={c[0]} top={c[1]} w={c[2]} h={c[3]}")

# Now try the actual replacement and check if it modifies the image.
out = img.copy()
shares.replace_shares(out, cfg, "800")

# Check if the image was modified.
diff = (out != img).any(axis=2).sum()
print(f"\nAfter replace_shares: {diff} pixels changed")
