# How to run the TOS screenshot replacement tools

This project modifies ThinkOrSwim (TOS) mobile screenshots by replacing one
numeric field at a time, using digit glyphs learned from the same field/font in
the other screenshots.

We use a local Python virtual environment (not poetry) for these tools. The
environment is named `venv_stocks_screenshots`.

## 1. Create the environment and install libraries (first time only)

```bash
make venv
```

This creates `venv_stocks_screenshots` and installs the required libraries:
`numpy`, `Pillow`, `matplotlib`, and `jupyter`.

If you prefer to do it by hand:

```bash
python3 -m venv venv_stocks_screenshots
./venv_stocks_screenshots/bin/python -m pip install --upgrade pip
./venv_stocks_screenshots/bin/pip install numpy Pillow matplotlib jupyter
```

## 2. Run the replacement (once per test)

```bash
make test
```

`make test` runs this command:

```bash
PYTHONPATH=src ./venv_stocks_screenshots/bin/python bin/run/replace_fields.py \
  "data/screenshots/demo/IMG_9414.PNG" \
  '{"order_limit": "12.37"}' \
  "data/screenshots/results/261226Test01.png"
```

Show the result:

```bash
open data/screenshots/results/261226Test01.png
```

## CLI arguments

1. The original screenshot path.
2. A JSON mapping from field name to the new value, e.g. `{"order_limit": "12.37"}`.
3. The full output image path, e.g. `data/screenshots/results/261226Test01.png`.

## 3. Run manually (optional)

```bash
source venv_stocks_screenshots/bin/activate
export PYTHONPATH="$(pwd)/src"
python bin/run/replace_fields.py \
  "data/screenshots/demo/IMG_9414.PNG" \
  '{"order_limit": "12.37"}' \
  "data/screenshots/results/261226Test01.png"
```

## 4. Run the step-by-step notebook (optional)

```bash
source venv_stocks_screenshots/bin/activate
jupyter notebook notebooks/tos_screenshots.ipynb
```

The notebook shows each step: the field region of interest (ROI), the digit
glyph segmentation, and a before/after image, so every step can be verified.

## Required Python libraries (summary)

- `numpy` — array/mask operations.
- `Pillow` — image loading, saving, and compositing.
- `matplotlib` — displaying crops and before/after images.
- `jupyter` — running the step-by-step notebook.