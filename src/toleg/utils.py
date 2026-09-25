"""Small helpers for the Toleg client."""
from __future__ import annotations

import re


def normalize_phone(raw: str) -> str:
    """Return the bare Turkmenistan local number the backend expects.

    The Toleg API wants the 8-digit local MSISDN **without** the +993 country
    code. This strips spaces/punctuation/'+', and a leading 993 country code.

    >>> normalize_phone("+993 61 23 45 67")
    '61234567'
    >>> normalize_phone("61234567")
    '61234567'
    >>> normalize_phone("99361234567")
    '61234567'
    """
    digits = re.sub(r"\D", "", raw or "")
    if digits.startswith("993") and len(digits) > 8:
        digits = digits[3:]
    return digits
