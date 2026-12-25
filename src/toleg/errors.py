"""Exceptions raised by the Toleg client."""
from __future__ import annotations


class TolegError(Exception):
    """Base class for all toleg errors."""


class TolegHTTPError(TolegError):
    """Non-2xx HTTP response from the Toleg backend."""

    def __init__(self, status_code: int, path: str, body: bytes | None = None):
        self.status_code = status_code
        self.path = path
        self.body = body
        super().__init__(f"HTTP {status_code} for {path}")


class TolegAPIError(TolegError):
    """Backend returned a business error (non-zero ``errorCode``)."""

    def __init__(self, error_code: int, title: str = "", message: str = "", path: str = ""):
        self.error_code = error_code
        self.title = title
        self.message = message
        self.path = path
        super().__init__(f"errorCode={error_code} {title!r}: {message!r} ({path})")


class TolegAuthError(TolegError):
    """Authentication material cannot be used."""
