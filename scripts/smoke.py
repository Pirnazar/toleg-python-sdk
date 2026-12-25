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
from getpass import getpass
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
            AppVersion=api.app_version, Locale="tk",
        )
        print("    register ->", _fmt(u))

        code = getpass("    Enter OTP from SMS: ").strip()
        u = await api.login(phone=phone, code=code)
        print("    verify ->", _fmt(u))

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
    if msg.ErrorCode:
        raise SystemExit(f"Authentication failed (code {msg.ErrorCode})")
    return f"cooldown={msg.RegistrationCooldown}s" if msg.RegistrationCooldown else "(ok)"


if __name__ == "__main__":
    asyncio.run(main())
