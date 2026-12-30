"""Study the vertical extent of the shares digits in the output image."""
import numpy as np

from utils_tos_screenshots import io, shares

img = io.load_image("data/screenshots/tos/results/261229Test02.png")

# Check spot0 raw pixels around the shares region (y 517-537).
bbox = [48, 517, 160, 20]
x, y, w, h = bbox
region = img[y : y + h, x : x + w].astype(np.float32)
gray = region.mean(axis=2)
bg = float(np.median(gray))
mask = gray > bg + 12

# Find the vertical extent of ink.
ys = np.where(mask.any(axis=1))[0]
print(f"spot0 bbox={bbox}")
print(f"  ink rows (relative to y=517): {ys.min()}..{ys.max()}  (h={h})")
print(f"  ink rows (absolute): {y+ys.min()}..{y+ys.max()}")

# Also check the source glyph for '7' (the first digit) to see its full extent.
cfg = __import__("json").load(open("configs/tos/shares.json"))
src = cfg["spots"][0]["glyph_sources"]["7"]
src_img = io.load_image(src["image"])
cells = shares._segment_fixed_height(src_img, src["bbox"])
g = cells[src["run"]]
print(f"\n'7' glyph source: {src['image'].split('/')[-1]} run={src['run']}")
print(f"  cell: left={g[0]} top={g[1]} w={g[2]} h={g[3]}")
print(f"  mask ink rows within cell: {np.where(g[5].any(axis=1))[0].min()}..{np.where(g[5].any(axis=1))[0].max()}")

# Check the '0' glyph too.
src0 = cfg["spots"][0]["glyph_sources"]["0"]
src_img0 = io.load_image(src0["image"])
cells0 = shares._segment_fixed_height(src_img0, src0["bbox"])
g0 = cells0[src0["run"]]
print(f"\n'0' glyph source: {src0['image'].split('/')[-1]} run={src0['run']}")
print(f"  cell: left={g0[0]} top={g0[1]} w={g0[2]} h={g0[3]}")
print(f"  mask ink rows within cell: {np.where(g0[5].any(axis=1))[0].min()}..{np.where(g0[5].any(axis=1))[0].max()}")
