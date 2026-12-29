"""Verify the first image's trade number is an exact copy of the live image."""
import numpy as np
from PIL import Image

live = np.array(Image.open("data/screenshots/tos/live/261228_2/IMG_9464.PNG")).astype(np.int32)
out = np.array(Image.open("data/screenshots/tos/results/261228_22_batch/IMG_9450_EDHL_SELL_LMT_9.28_19000shares.PNG")).astype(np.int32)

# live trade number at y 692, demo at y 642
live_region = live[692:692+30, 45:345]
out_region = out[642:642+30, 45:345]

diff = np.abs(live_region - out_region).sum()
print(f"live region shape: {live_region.shape}")
print(f"out region shape: {out_region.shape}")
print(f"total pixel difference: {diff}")
print(f"exact copy: {diff == 0}")