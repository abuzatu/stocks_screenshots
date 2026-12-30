opy """Compare the total value position in the output vs a 5-digit reference image."""
import glob

from utils_tos_screenshots import io, shares

# Reference 5-digit image and the output.
for fn in ["IMG_9441.PNG", "IMG_9417.PNG"]:
    matches = glob.glob(f"data/screenshots/tos/**/{fn}", recursive=True)
    if not matches:
        continue
    img = io.load_image(matches[0])
    bbox = [820, 1128, 200, 40]
    runs = shares._segment_fixed_height(img, bbox)
    print(f"\n=== {fn} (reference) ===")
    for i, r in enumerate(runs):
        print(f"  run{i}: x={r[0]} w={r[2]} right={r[0]+r[2]}")

# Output
out = io.load_image("data/screenshots/tos/results/261229Test03.png")
bbox = [820, 1128, 200, 40]
runs = shares._segment_fixed_height(out, bbox)
print(f"\n=== OUTPUT 261229Test03.png ===")
for i, r in enumerate(runs):
    print(f"  run{i}: x={r[0]} w={r[2]} right={r[0]+r[2]}")
