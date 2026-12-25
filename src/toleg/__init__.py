"""toleg — async client for the TMCELL Töleg payment API (com.belgilabs.tmcellpay).

Reverse-engineered from the Flutter app; protobuf schemas recovered with Blutter.
"""
from __future__ import annotations

from ._proto import toleg_pb2 as pb
from .auth import TokenProvider
from .client import DEFAULT_BASE_URL, TolegClient
from .errors import TolegAuthError, TolegAPIError, TolegError, TolegHTTPError
from .session import Session
from .utils import format_device_model, normalize_phone

__version__ = "0.2.1"

__all__ = [
    "TolegClient",
    "TokenProvider",
    "TolegAuthError",
    "pb",
    "DEFAULT_BASE_URL",
    "Session",
    "format_device_model",
    "normalize_phone",
    "TolegError",
    "TolegHTTPError",
    "TolegAPIError",
    "__version__",
]
