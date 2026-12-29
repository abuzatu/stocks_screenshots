"""Extract order metadata (ticker, side, price, shares) from a TOS screenshot.

The demo screenshots are of the "Orders" screen. The relevant text is:

- Ticker symbol: large text near the top (y ~200-300), e.g. ``NQ``.
- Order row: ``SELL @9.28 LMT`` or ``BUY MKT`` (y ~560-600).
- Shares: ``+1200.0`` (y ~517-537).

OCR is used to read these regions; the results are cleaned into the fields the
batch script needs to build an output filename.
"""
from __future__ import annotations

import re

import numpy as np

from utils_tos_screenshots import ocr

# Regions measured on the demo screenshots (1170x2532).
# The stock name sits alone on its row, below the date/time row (y ~400-500).
_TICKER_BBOX = (0, 400, 400, 100)  # stock name (e.g. "EDHL")
_ORDER_ROW_BBOX = (0, 560, 400, 40)  # "SELL @9.28 LMT" / "BUY MKT"
_SHARES_BBOX = (48, 517, 160, 20)  # "+19000.0"
# The "TRADE FILLS" header appears only on FILLED orders (y ~700-800).
_FILLS_HEADER_BBOX = (0, 700, 400, 100)  # "TRADE FILLS" (FILLED) vs "Cancel Order" (WORKING)


def _clean_ticker(text: str) -> str:
    """Extract the ticker symbol (leading uppercase letters) from OCR text."""
    # OCR of "NQ Nasdaq..." gives something like "NQ UlQeis". Take the leading
    # run of letters/digits before the first space.
    m = re.match(r"([A-Za-z0-9]+)", text.strip())
    return m.group(1).upper() if m else ""


def read_ticker(image: np.ndarray) -> str:
    """Return the stock name (e.g. 'EDHL').

    The stock name sits alone on its row, so single-line mode (psm 7) reads it
    cleanly. We keep the leading run of letters/digits.
    """
    text = ocr.ocr_text(image, _TICKER_BBOX, psm="7", pad=0)
    return _clean_ticker(text)


def read_order_row(image: np.ndarray) -> dict:
    """Return {'side': 'BUY'|'SELL', 'type': 'LMT'|'MKT', 'price': '9.28'}.

    The order row looks like ``SELL @9.28 LMT`` or ``BUY MKT``.
    """
    text = ocr.ocr_text(image, _ORDER_ROW_BBOX)
    upper = text.upper()
    side = "SELL" if "SELL" in upper else ("BUY" if "BUY" in upper else "")
    if "MKT" in upper:
        order_type = "MKT"
        price = ""
    else:
        order_type = "LMT"
        # Extract the price after '@'.
        m = re.search(r"@\s*([0-9]+\.[0-9]+)", text)
        price = m.group(1) if m else ""
    return {"side": side, "type": order_type, "price": price}


def read_shares(image: np.ndarray) -> str:
    """Return the share count as a digit string (e.g. '19000').

    The value is rendered like ``+19000.0``. OCR reads the trailing ``.0`` as an
    extra ``0``, so we drop the last digit (the decimal part).
    """
    text = ocr.ocr_box(image, _SHARES_BBOX)
    digits = "".join(ch for ch in text if ch.isdigit())
    # The rendered value always ends in ".0"; OCR folds that into a trailing "0".
    if len(digits) > 1 and digits.endswith("0"):
        digits = digits[:-1]
    return digits


def read_order_state(image: np.ndarray) -> str:
    """Return 'FILLED' or 'WORKING' by detecting the fills table.

    FILLED orders show a "TRADE FILLS" header (and a fills table) around y 700-800;
    WORKING orders show "Cancel Order" / "Cancel/Replace Order" buttons instead.
    """
    text = ocr.ocr_text(image, _FILLS_HEADER_BBOX, psm="6").upper()
    if "FILL" in text or "FILLS" in text:
        return "FILLED"
    return "WORKING"