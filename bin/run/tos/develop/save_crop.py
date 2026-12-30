"""Save a crop of the shares region from input and output for visual inspection."""
from PIL import Image

from utils_tos_screenshots import io

inp = io.load_image("data/screenshots/tos/demo/261229_2/IMG_9488.PNG")
out = io.load_image("data/screenshots/tos/results/261229Test02.png")

# Crop the shares region (with margin) and save side by side.
x, y, w, h = 40, 510, 190, 45
crop_in = inp[y : y + h, x : x + w]
crop_out = out[y : y + h, x : x + w]

# Stack vertically for comparison.
import numpy as np
combined = np.concatenate([crop_in, crop_out], axis=0)
Image.fromarray(combined.astype(np.uint8)).save("data/screenshots/tos/results/_shares_crop.png")
print("saved _shares_crop.png (top=input, bottom=output)")
