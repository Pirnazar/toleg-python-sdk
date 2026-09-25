"""Interactive live smoke test against the real Toleg backend.

Runs the register -> OTP -> verify flow, then a few read calls. Use only with
your own phone number and with authorization to test the API.

Usage (PowerShell):
    $env:TOLEG_PHONE="+99361234567"; python scripts/smoke.py
Optional:
    $env:TOLEG_DEVICE_ID="..."   # else a random uuid is used
    $env:TOLEG_BASE_URL="https://ta.belgi.com.tm"
"""
from __future__ import annotations

import asyncio
import os
import uuid

from toleg import TolegClient, pb


async def main() -> None:
    phone = os.environ.get("TOLEG_PHONE")
    if not phone:
        raise SystemExit("Set TOLEG_PHONE=+9936... first")
    device_id = os.environ.get("TOLEG_DEVICE_ID") or str(uuid.uuid4())
    base_url = os.environ.get("TOLEG_BASE_URL", "https://ta.belgi.com.tm")

    async with TolegClient(device_id=device_id, base_url=base_url) as api:
        print(f"[*] device_id = {device_id}")
        print(f"[*] register {phone} ...")
        u = await api.register(
            Phone=phone, Os="android", OsVersion="14",
            AppVersion="2.15.3", Locale="tk",
        )
        print("    register ->", _fmt(u))

        code = input("    Enter OTP from SMS: ").strip()
        u = await api.login(phone=phone, code=code)
        print("    verify ->", _fmt(u))
        print(f"[*] token = {api.token[:24] + '...' if api.token else None}")

        print("[*] services ...")
        svc = await api.services()
        print(f"    services count = {len(svc.services)}; showQrTab={svc.showQrTab}")

        print("[*] saved_numbers ...")
        sn = await api.saved_numbers_v6()
        print(f"    saved numbers = {len(sn.numbers)}")

        print("[*] history ...")
        h = await api.history_v6()
        print(f"    orders = {len(h.orders)}")


def _fmt(msg) -> str:
    parts = []
    for f in ("Token", "RegistrationCooldown", "errorCode", "msgTitle", "msg"):
        if msg.HasField(f) if _has(msg, f) else hasattr(msg, f):
            try:
                v = getattr(msg, f)
                if v:
                    parts.append(f"{f}={v!r}")
            except Exception:
                pass
    return ", ".join(parts) or "(ok)"


def _has(msg, f):
    try:
        return f in [fd.name for fd in msg.DESCRIPTOR.fields]
    except Exception:
        return False


if __name__ == "__main__":
    asyncio.run(main())
