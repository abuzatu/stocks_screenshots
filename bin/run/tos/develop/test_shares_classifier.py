"""Test the template classifier against known ground-truth images."""
import glob

from utils_tos_screenshots import io, shares

# Import the classifier from the regeneration script.
import importlib.util
spec = importlib.util.spec_from_file_location(
    "reg", "bin/run/tos/develop/regenerate_shares_glyphs.py"
)
reg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reg)

# Ground truth (decoded from ASCII art): image -> spot0 digit string.
GT = {
    "IMG_9450.PNG": "19000",
    "IMG_9451.PNG": "7000",
    "IMG_9452.PNG": "900",
    "IMG_9453.PNG": "50",
    "IMG_9454.PNG": "1000",
    "IMG_9455 2.PNG": "10000",
    "IMG_9459 2.PNG": "2000",
    "IMG_9476.PNG": "27480",
    "IMG_9477.PNG": "16878",
    "IMG_9478.PNG": "13000",
    "IMG_9479.PNG": "1000",
    "IMG_9480.PNG": "19860",
    "IMG_9481.PNG": "15540",
    "IMG_9482.PNG": "14000",
    "IMG_9483.PNG": "1020",
    "IMG_9484.PNG": "1000",
    "IMG_9485.PNG": "1000",
    "IMG_9488.PNG": "900",
    "IMG_9414.PNG": "200",
    "IMG_9415.PNG": "100",
    "IMG_9416.PNG": "100",
    "IMG_9417.PNG": "29901",
    "IMG_9418.PNG": "200",
    "IMG_9419.PNG": "200",
    "IMG_9420.PNG": "500",
    "IMG_9421.PNG": "100",
    "IMG_9422.PNG": "100",
    "IMG_9423.PNG": "7000",
    "IMG_9424.PNG": "100",
    "IMG_9425.PNG": "100",
    "IMG_9426.PNG": "100",
    "IMG_9427.PNG": "200",
    "IMG_9428.PNG": "1000",
    "IMG_9430.PNG": "175",
    "IMG_9431.PNG": "932",
    "IMG_9432.PNG": "200",
    "IMG_9433.PNG": "2000",
    "IMG_9434.PNG": "1000",
    "IMG_9435.PNG": "200",
    "IMG_9436.PNG": "7000",
    "IMG_9437.PNG": "1000",
    "IMG_9438.PNG": "100",
    "IMG_9439.PNG": "200",
    "IMG_9440.PNG": "212",
    "IMG_9441.PNG": "932",
    "IMG_9442.PNG": "702",
    "IMG_9443.PNG": "702",
    "IMG_9444.PNG": "970",
    "IMG_9445.PNG": "970",
    "IMG_9446.PNG": "970",
    "IMG_9447.PNG": "970",
    "IMG_9448.PNG": "970",
    "IMG_9470.PNG": "215",
    "IMG_9471.PNG": "215",
    "IMG_9472.PNG": "215",
    "IMG_9460 2.PNG": "128",
    "IMG_9461 2.PNG": "128",
    "IMG_9462.PNG": "128",
    "IMG_9463.PNG": "217",
    "IMG_9464.PNG": "217",
    "IMG_9465.PNG": "217",
    "IMG_9466.PNG": "217",
    "IMG_9467.PNG": "217",
    "IMG_9468.PNG": "217",
    "IMG_8883.PNG": "7",
    "IMG_8886.PNG": "1",
    "IMG_8887.PNG": "1",
    "IMG_8888.PNG": "1",
}

ok = 0
bad = 0
for fn, truth in GT.items():
    matches = glob.glob(f"data/screenshots/tos/**/{fn}", recursive=True)
    if not matches:
        print(f"{fn}: NOT FOUND")
        continue
    img = io.load_image(matches[0])
    runs = shares._segment_fixed_height(img, [48, 517, 160, 20])
    if not runs:
        print(f"{fn}: no runs")
        continue
    n_digits = len(runs) - 1 - 1  # sign + digits + 1 suffix
    digits = "".join(reg._classify_digit(runs[1 + i][5]) for i in range(n_digits))
    status = "OK " if digits == truth else "BAD"
    if digits == truth:
        ok += 1
    else:
        bad += 1
    print(f"{status} {fn:18s} truth={truth:8s} got={digits}")

print(f"\n{ok} OK, {bad} BAD")
