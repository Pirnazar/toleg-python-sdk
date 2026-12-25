"""Lightweight on-disk session store (token + device id) for the Toleg client.

The token is persisted so you don't have to re-run the OTP flow every time.
Stored as plain JSON вЂ” keep the file private (it grants API access).
"""
from __future__ import annotations

import json
import os
import tempfile
import time
from dataclasses import asdict, dataclass, field

DEFAULT_SESSION_FILE = ".toleg_session.json"


@dataclass
class Session:
    phone: str = field(repr=False)
    device_id: str = field(repr=False)
    token: str | None = field(default=None, repr=False)
    created_at: float = 0.0

    @classmethod
    def load(cls, path: str = DEFAULT_SESSION_FILE) -> "Session | None":
        try:
            with open(path, encoding="utf-8") as f:
                d = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError, UnicodeDecodeError):
            return None
        if not isinstance(d, dict):
            return None
        if not all(isinstance(d.get(k), str) and d[k].strip() for k in ("phone", "device_id")):
            return None
        if d.get("token") is not None and not isinstance(d["token"], str):
            return None
        stamp = d.get("created_at", 0)
        if type(stamp) not in (int, float) or not 0 <= stamp < 1e12:
            return None
        return cls(
            phone=d.get("phone"),
            device_id=d.get("device_id"),
            token=d.get("token"),
            created_at=d.get("created_at", 0.0),
        )

    def save(self, path: str = DEFAULT_SESSION_FILE) -> None:
        if not self.created_at:
            self.created_at = time.time()
        directory = os.path.dirname(os.path.abspath(path))
        tmp = tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=directory, prefix=".toleg-", suffix=".tmp",
            delete=False,
        )
        try:
            with tmp as f:
                json.dump(asdict(self), f, indent=2)
            os.replace(tmp.name, path)
        except BaseException:
            try:
                os.unlink(tmp.name)
            except FileNotFoundError:
                pass
            raise

    @property
    def age_seconds(self) -> float:
        return time.time() - self.created_at if self.created_at else float("inf")
