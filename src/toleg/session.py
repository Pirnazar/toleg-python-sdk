"""Lightweight on-disk session store (token + device id) for the Toleg client.

The token is persisted so you don't have to re-run the OTP flow every time.
Stored as plain JSON — keep the file private (it grants API access).
"""
from __future__ import annotations

import json
import os
import time
from dataclasses import asdict, dataclass

DEFAULT_SESSION_FILE = ".toleg_session.json"


@dataclass
class Session:
    phone: str
    device_id: str
    token: str | None = None
    created_at: float = 0.0

    @classmethod
    def load(cls, path: str = DEFAULT_SESSION_FILE) -> "Session | None":
        try:
            with open(path, encoding="utf-8") as f:
                d = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return None
        if not d.get("phone") or not d.get("device_id"):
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
        tmp = f"{path}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(asdict(self), f, indent=2)
        os.replace(tmp, path)

    @property
    def age_seconds(self) -> float:
        return time.time() - self.created_at if self.created_at else float("inf")
