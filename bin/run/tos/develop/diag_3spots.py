"""Dump ASCII for all 3 spots of a few images to understand the value relationship."""
import glob

from utils_tos_screenshots import io, shares

for fn in ["IMG_9450.PNG", "IMG_9451.PNG", "IMG_9476.PNG", "IMG_9488.PNG"]:
    matches = glob.glob(f"data/screenshots/tos/demo/**/{fn}", recursive=True)
    img = io.load_image(matches[0])
    print(f"\n########## {fn} ##########")
    for spot_idx, bbox in enumerate(
        [[48, 517, 160, 20], [590, 982, 165, 30], [850, 1132, 123, 30]]
    ):
        runs = shares._segment_fixed_height(img, bbox)
        if not runs:
            print(f"  spot{spot_idx}: no runs")
            continue
        print(f"  --- spot{spot_idx} {bbox}: {len(runs)} runs ---")
        for i, r in enumerate(runs):
            mask = r[5]
            print(f"    run{i} x={r[0]} w={r[2]}:")
            for row in mask:
                print("      " + "".join("#" if v else "." for v in row))
