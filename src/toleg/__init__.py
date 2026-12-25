"""toleg — async client for the TMCELL Töleg payment API (com.belgilabs.tmcellpay).

Reverse-engineered from the Flutter app; protobuf schemas recovered with Blutter.
"""
from __future__ import annotations

from ._proto import toleg_pb2 as pb
from .client import DEFAULT_BASE_URL, TolegClient
from .errors import TolegAPIError, TolegError, TolegHTTPError
from .session import Session
from .utils import normalize_phone

__version__ = "0.2.1"

__all__ = [
    "TolegClient",
    "pb",
    "DEFAULT_BASE_URL",
    "Session",
    "normalize_phone",
    "TolegError",
    "TolegHTTPError",
    "TolegAPIError",
    "__version__",
]
