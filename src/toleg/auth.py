"""Optional token processing via a trusted provider."""
import asyncio
from dataclasses import replace
from pathlib import Path
from typing import Protocol

from .session import Session


class TokenProvider(Protocol):
    """Trusted adapter responsible for verifying protected token envelopes."""

    async def login_token(self, value: str, *, phone: str) -> str:
        """Return a verified credential or raise."""
        ...

    async def refresh_token(self, metadata: str, *, current_token: str) -> str | None:
        """Return a verified successor or None when no change is needed."""
        ...


def valid_token(value: str) -> bool:
    return (isinstance(value, str) and bool(value) and value.isascii()
            and value.isprintable() and " " not in value)


class Rotation:
    def __init__(self):
        self.lock = asyncio.Lock()
        self.status = "none"
        self.seen = False
        self.binding: tuple[Path, Session] | None = None

    def persist(self, old: str, new: str) -> None:
        if self.binding is None:
            return
        path, session = self.binding
        try:
            if session.token != old or Session.load(str(path)) != session:
                self.status = "session_changed"
                return
            updated = replace(session, token=new)
            updated.save(str(path))
            self.binding = path, updated
        except OSError:
            self.status = "save_failed"
