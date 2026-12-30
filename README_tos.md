# TOS Screenshot Replacement — Learnings & Root Causes

This document captures hard-won lessons from building the ThinkOrSwim (TOS)
screenshot text-replacement tooling. It is written so a future LLM (or human)
can avoid re-discovering the same pitfalls.

The code lives in [`src/utils_tos_screenshots/`](src/utils_tos_screenshots/) and
the per-field configs in [`configs/tos/`](configs/tos/). The shares (quantity)
replacement is the most complex field and is the main subject here.

---

## 1. The shares (quantity) field — three spots, three different values

The shares value appears in **three** places on a TOS screenshot, and they are
**NOT the same value**:

| Spot | bbox (x, y, w, h) | Meaning | Suffix runs |
|------|-------------------|---------|-------------|
| 0 (summary) | `[48, 517, 160, 32]` | position quantity (e.g. `1900`) | 1 merged `.0` run |
| 1 (fills qty) | `[590, 982, 165, 34]` | fill quantity (e.g. `1200`) | 2 runs (`.` and `0`) |
| 2 (total) | `[850, 1132, 123, 34]` | total quantity (same as fill) | 0 runs |

**Root cause #1:** spot0 shows a *different* value than spot1/spot2. Any
ground-truth table or glyph-learning loop that assumes all three spots share the
same digits is wrong. Each spot needs its own value mapping.

The structure of each spot is `sign + digits + suffix`:
- `sign` is run 0 (`+` or `-`).
- `digits` are the middle runs.
- `suffix` is the trailing `.0` (merged into one run in spot0, two runs in spot1,
  absent in spot2).

---

## 2. Digit heights are consistent across states and tickers

**Root cause #2 (question asked during development):** Are digit heights
different between WORKING and FILLED orders, or between different stock names?

**Answer: No.** Measured across all 84 demo/live images:

- spot0 digits: **28–29 px** tall
- spot1/spot2 digits: **30–32 px** tall

The small variation is the *natural* difference between individual glyphs, not a
state/ticker effect:
- `1` is narrow and slightly shorter (~28 px)
- `0` is a full oval (~29 px)
- `9` has a descender (right stem extends below the baseline, ~32 px)

No need to collect images from a single stock or a single state.

---

## 3. Paste at the BASELINE, not the cell top

**Root cause #3 (the "cut below" bug):** When re-rendering a digit, the glyph
was pasted at the **cell top**. Because different digits have different heights
(`1` = 28 px, `0` = 29 px, `9` = 32 px with descender), pasting at the cell top
made shorter digits appear "cut below" relative to taller neighbours.

**Fix:** paste each glyph so its **ink bottom aligns with the target cell's
baseline** (bottom-aligned), not the cell top. See
[`_paste_glyph_bottom()`](src/utils_tos_screenshots/shares.py) which finds the
ink's bottom row within the glyph cell and pastes the full cell so that row
lands on the target baseline.

```python
def _paste_glyph_bottom(image, glyph, left, bottom):
    _left, _top, w, h, rgb, mask = glyph
    ys = np.where(mask.any(axis=1))[0]
    if len(ys) == 0:
        return
    ink_bottom = int(ys.max())
    top = bottom - ink_bottom
    _paste_rgb(image, rgb, left, top)
```

---

## 4. The `9` descender and the bbox height

**Root cause #4:** The original bbox height of `20` px (spot0) was **too short**.
The digits actually span ~29 px (y=519..547), and the `9` descender extends
below the tight bbox. The bbox must be tall enough to capture the full digit
height including descenders, otherwise the bottom of the digits is clipped.

Correct bboxes (with a small margin):
- spot0: `[48, 517, 160, 32]`
- spot1: `[590, 982, 165, 34]`
- spot2: `[850, 1132, 123, 34]`

---

## 5. Erase with a large vertical margin, small horizontal margin

**Root cause #5:** When erasing a digit before re-rendering, a uniform margin
scraped the neighbouring digit. The correct approach is asymmetric margins:

- **Vertical margin `vy = 6`** — large, to remove the `9` descender and faint
  antialiased edge pixels that sit just outside the thresholded bbox.
- **Horizontal margin `hx = 2`** — small, so we never scrape the neighbouring
  digit.

```python
image[
    max(0, old_top - vy) : old_top + old_h + vy,
    max(0, old_left - hx) : old_left + old_w + hx,
] = 0
```

---

## 6. OCR is unreliable for these small digits

**Root cause #6:** Tesseract OCR (`ocr.detect_value`) is **not reliable** for the
small shares digits. It consistently:
- misreads `1` as `4` (the `#`-prefix confusion in the trade number, and the
  narrow `1` glyph),
- fails to recognize `0` at all,
- misreads `9` as `4` or `7`,
- folds the `.0` suffix into an extra digit.

**Do not use OCR to label shares digits.** Instead, use a **hand-decoded
ground-truth table** (image basename → `(sign, digit_string)`), which is
deterministic and complete. See
[`bin/run/tos/develop/regenerate_shares_glyphs.py`](bin/run/tos/develop/regenerate_shares_glyphs.py).

Template matching was also tried and found error-prone (the hand-copied
templates were mislabeled). The ground-truth table is the reliable approach.

---

## 7. Colors: BUY = green, SELL = red

**Root cause #7:** The shares digits are colored by order side:
- **BUY** → green `(64, 168, 41)`
- **SELL** → red `(255, 81, 61)`

The replacement digit must match the live color. The approach is to learn one
glyph shape and **re-tint** it to the live ink color via
[`_recolor_glyph()`](src/utils_tos_screenshots/shares.py) (coverage alpha ×
target color), rather than learning separate green/red glyphs.

The live ink color is detected by [`_spot_ink_color()`](src/utils_tos_screenshots/shares.py)
(the mean of the top-25% brightest pixels in the spot).

---

## 8. Fixed-height cells (the "divide by middle" method)

The user's preferred method (also used for the trade number) is:

1. Take enough space top/bottom/left/right.
2. Segment into **fixed-height cells** — every digit shares the same top and
   bottom (the full number's height plus a small pad).
3. Divide by **column runs** (each contiguous run of bright columns = one glyph).
4. Know the **width** of each digit.
5. Erase each digit cell to black.
6. Re-render the new digit, **bottom-aligned** (see §3).

This is implemented in [`_segment_fixed_height()`](src/utils_tos_screenshots/shares.py)
and [`_redraw_spot()`](src/utils_tos_screenshots/shares.py).

---

## 9. Different-length values

When the new value has a different number of digits than the old value (e.g.
`200` → `1000`), the whole number region must be erased and re-rendered
left-to-right, shifting the suffix by the width change. A common bug was an
undefined `m` variable in the erase margin — always define the margin before use.

---

## Summary of the key files

- [`src/utils_tos_screenshots/shares.py`](src/utils_tos_screenshots/shares.py) — shares replacement logic
- [`configs/tos/shares.json`](configs/tos/shares.json) — per-spot bboxes + glyph sources
- [`bin/run/tos/develop/regenerate_shares_glyphs.py`](bin/run/tos/develop/regenerate_shares_glyphs.py) — rebuild glyph sources from ground truth
- [`src/utils_tos_screenshots/trade_number.py`](src/utils_tos_screenshots/trade_number.py) — the reference method (fixed-height cells + baseline)
- [`src/utils_tos_screenshots/ocr.py`](src/utils_tos_screenshots/ocr.py) — OCR helpers (unreliable for shares digits)
