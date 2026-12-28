# How to run the TOS screenshot replacement tools

This project modifies ThinkOrSwim (TOS) mobile screenshots by replacing one
numeric field at a time, using digit glyphs learned from the same field/font in
other screenshots.

We use a local Python virtual environment (not poetry) named
`venv_stocks_screenshots`.

## 1. Create the environment and install libraries (first time only)

```bash
make venv
```

This creates `venv_stocks_screenshots` and installs: `numpy`, `Pillow`,
`matplotlib`, and `jupyter`.

## 2. Run the replacement (once per test)

```bash
make test
```

`make test` runs:

```bash
PYTHONPATH=src ./venv_stocks_screenshots/bin/python bin/run/replace_fields.py \
  "@configs/test_config.jsonc"
```

The config file holds the input image, output image, and all field values:

```jsonc
{
  "input_image": "data/screenshots/demo/IMG_9414.PNG",
  "output_image": "data/screenshots/results/261226Test01.png",
  "order_limit": "12.29",
  "buy_market": false,
  "filled_price": "12.32",
  "filled_date": "26/12/2026",
  "filled_time": "14:32",
  "shares": "100"
}
```

Show the result:

```bash
open data/screenshots/results/261226Test01.png
```

## CLI arguments

1. Inline JSON config, e.g. `{"order_limit": "12.37"}`, or a config-file
   reference starting with `@`, e.g. `@configs/test_config.jsonc`.
   Config files accept `#` and `//` comments plus trailing commas, so you can
   keep every parameter and comment out the lines you don't need.

Optional flags: `--initial-image`, `--output-image` (override the config's
`input_image`/`output_image`), plus `--layout`, `--segments`, `--shares`.

Optional flags: `--layout` and `--segments`.

## 3. Run the step-by-step notebook (optional)

```bash
source venv_stocks_screenshots/bin/activate
jupyter notebook notebooks/tos_screenshots.ipynb
```

The notebook shows each step: the field crop, the character segmentation, the
field box, and a before/after image.

## How the glyph learning works

A field is a fixed rectangle stored in the layout JSON
([`configs/order_limit.json`](configs/order_limit.json)), together with
the value it currently shows:

```json
"order_limit": {
  "x": 164, "y": 566, "w": 93, "h": 30,
  "value": "12.35"
}
```

On run, the code:

1. Crops the rectangle and detects text as bright pixels on the dark background.
2. Splits the value into one glyph per character by finding separated bright columns.
3. Keeps characters that are already in the current value.
4. For any other character, looks it up in `glyph_sources`.

Each entry in `glyph_sources` says which screenshot contains that digit, what
its whole value is, and (optionally) the digit region if that screenshot shows
the price at a different position (for example a different screen):

```json
"6": {
  "image": "data/screenshots/demo/IMG_9446.PNG",
  "value": "12.36",
  "bbox": [164, 615, 94, 30]
}
```

To add a new digit, drop its screenshot into `data/screenshots/demo/` and add
an entry under `glyph_sources`. If a needed digit is missing, the script raises
a clear error telling you which character needs a source.

## Changing the order type (e.g. buy market)

To turn the order row into a market order (`BUY MKT`), pass the boolean option:

```bash
PYTHONPATH=src ./venv_stocks_screenshots/bin/python bin/run/replace_fields.py \
  "data/screenshots/demo/IMG_9414.PNG" \
  '{"buy_market": true}' \
  "data/screenshots/results/buy_market.png"
```

This erases the `@12.35 LMT` segment and pastes `MKT`, using the region
definition in [`configs/order_row.json`](configs/order_row.json)
(the `MKT` glyphs are learned from [`IMG_9415.PNG`](data/screenshots/demo/IMG_9415.PNG)).

## Replacing the trade number

The trade number is the `#`-prefixed order ID (e.g. `#1009129728730`). It is
left-aligned at a fixed x position, but its y position depends on the order
state (FILLED vs WORKING). To replace it, add these options to the config:

```jsonc
{
  "replace_trade_number": true,
  "screenshot_live_folder": "data/screenshots/live/261228",
  "trade_number": "1009129728730"
}
```

- `replace_trade_number` — enable the replacement.
- `screenshot_live_folder` — folder of live screenshots whose trade numbers are
  used to learn the digit glyphs (the font is the same as the demo screenshots).
- `trade_number` — the new number (digits only, no `#`).

The code scans every live screenshot's trade number, OCR-labels each digit, and
collects one glyph per digit (0-9). It then erases the old number and re-renders
the new one left-to-right after the `#`. The `#` prefix is kept from the original
screenshot.

## Batch processing (all demos of one day)

To process every demo screenshot of a day in one go, use the batch config
([`configs/batch_config.jsonc`](configs/batch_config.jsonc)):

```jsonc
{
  "input_image_folder": "data/screenshots/demo/261228",
  "output_image_folder": "data/screenshots/results/261228_batch",
  "screenshot_live_folder": "data/screenshots/live/261228",
  "account_individual": true,
  "replace_bottom": true,
  "replace_trade_number": true
}
```

Run it with:

```bash
make batch
```

The trade number is not given explicitly:

- The first N demo images **copy the trade number exactly** (pixel-for-pixel)
  from the N live screenshots (in sorted order), preserving the live image's
  exact kerning and antialiasing.
- Any further image takes the latest live number and adds a random increment in
  [0, 100], re-rendering the digits (each new number is unique and only uses
  digits that have a learned glyph).

If you don't have time to prepare live screenshots, set
`"render_all_numbers": true` in the config to re-render a fresh number for every
image instead of copying from live.

The output filename is built from each demo image's own metadata:

    {initial_name}_{stock}_{side}_{LMT_price|MKT}_{shares}shares.PNG

For example: `IMG_9450_EDHL_SELL_LMT_9.28_19000shares.PNG`. The stock name,
side, price, and share count are read from the screenshot via OCR.

### Creating the folders for a new day

```bash
make folder DATE=261229
```

This creates `data/screenshots/demo/261229`, `data/screenshots/live/261229`,
and `data/screenshots/results/261229_batch`.

## Values of a different length

The value does not have to keep the same number of characters as `12.35`. For
example, a shorter price works too:

```bash
PYTHONPATH=src ./venv_stocks_screenshots/bin/python bin/run/replace_fields.py \
  "data/screenshots/demo/IMG_9414.PNG" \
  '{"order_limit": "5.78"}' \
  "data/screenshots/results/order_578.png"
```

Values of a different length are re-rendered left-aligned after `@`, using each
digit glyph and a fixed advance gap. This is approximate (the font has variable
kerning) but produces a clean, readable number.

## Required Python libraries (summary)

- `numpy` — array/mask operations.
- `Pillow` — image loading, saving, and compositing.
- `matplotlib` — displaying crops and before/after images.
- `jupyter` — running the step-by-step notebook.