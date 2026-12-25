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


def format_device_model(*, manufacturer: str, model: str, release: str, name: str = "") -> str:
    """Build the Android 2.15.7 device label from device_info_plus fields.

    The optional device name may contain personal information. It is never
    collected automatically. Use Android version.release, not the API level.
    """
    for field, value in (("manufacturer", manufacturer), ("release", release)):
        if not value.strip() or not value.isascii() or not value.isprintable():
            raise ValueError(f"{field} must contain printable ASCII")
    cleaned_name = re.sub(r"[^a-zA-Z0-9]", "", name)
    cleaned_model = re.sub(r"[^a-zA-Z0-9]", "", model)
    if not cleaned_model:
        raise ValueError("model must contain ASCII letters or digits")
    if cleaned_name and cleaned_name.lower() != cleaned_model.lower():
        cleaned_model = f"{cleaned_name} {cleaned_model}"
    return f"{manufacturer.strip()} {cleaned_model}, Android {release.strip()}"
