"""Register (once), show balance, and top up your OWN TMCell (telphone) balance.

Reads config from a local .env file (see .env.example). The OTP is always asked
interactively at run time. The session (device id + token) is saved to disk so
subsequent runs skip registration/OTP until the token expires.

This performs a REAL card payment when TOPUP_CONFIRM=yes — use only with your own
number and card.

Run (from the package root):
    ../toleg_reverse/venv/Scripts/python.exe scripts/topup.py
"""
from __future__ import annotations

import asyncio
from getpass import getpass
import os
import sys
import uuid

# Windows consoles are often cp1251/charmap and choke on Turkmen text (ň, ý, ...).
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# --- make 'toleg' importable when run from the package root without install ---
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

from toleg.client import DEFAULT_APP_VERSION, DEFAULT_USER_AGENT
from toleg import Session, TolegClient, TolegHTTPError, normalize_phone, pb  # noqa: E402

SERVICE = "tmcell"  # TMCell mobile: OrderPB.type + balance service (NOT "telphone" = landline)


def load_env(path: str = ".env") -> None:
    """Minimal .env loader (no external dependency)."""
    if not os.path.exists(path):
        return
    for raw in open(path, encoding="utf-8"):
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def env(name: str, default: str | None = None, required: bool = False) -> str | None:
    val = os.environ.get(name, default)
    if required and not val:
        raise SystemExit(f"Missing required env var: {name} (put it in .env)")
    return val


def show(msg, label: str) -> None:
    allowed = {"amount", "currency", "errorCode", "RegistrationCooldown"}
    nonempty = {fd.name: value for fd, value in msg.ListFields() if fd.name in allowed}
    print(f"[{label}] {nonempty}")
    if getattr(msg, "ErrorCode", 0):
        raise SystemExit(f"{label} failed (code {msg.ErrorCode})")


async def _token_valid(api: TolegClient) -> bool:
    """Cheap authed call to check whether the saved token still works."""
    try:
        await api.services()
        return True
    except TolegHTTPError as e:
        if e.status_code == 401:
            return False
        raise


async def authenticate(api: TolegClient, phone: str, session_path: str) -> None:
    """Reuse a saved token if valid; otherwise run register -> OTP -> verify and save."""
    sess = Session.load(session_path)
    if sess and sess.token and sess.phone == phone:
        api.set_token(sess.token)
        print(f"[*] found saved session (age {int(sess.age_seconds)}s) — validating ...")
        if await _token_valid(api):
            print("[*] saved session is valid — skipping registration/OTP.")
            return
        print("[*] saved token expired — re-authenticating.")
        api.set_token(None)

    # fresh auth
    print(f"[*] register ... (OTP will be sent by SMS)")
    show(await api.register(
        Phone=phone, Os="android", OsVersion=env("TOLEG_OS_VERSION", "14"),
        AppVersion=api.app_version, Locale=env("TOLEG_LOCALE", "tk"),
    ), "register")

    otp = getpass("    Enter OTP from SMS: ").strip()
    show(await api.login(phone=phone, code=otp), "verify")
    if not api.token:
        raise SystemExit("No token returned from verify — check the OTP.")

    Session(phone=phone, device_id=api.device_id, token=api.token).save(session_path)
    print(f"[*] session saved to {session_path}")


async def main() -> None:
    load_env(env("TOLEG_ENV_FILE", ".env"))

    phone = normalize_phone(env("TOLEG_PHONE", required=True))  # backend wants 8-digit local, no +993
    print(f"[*] phone ending in {phone[-2:]}")
    base_url = env("TOLEG_BASE_URL", "https://ta.belgi.com.tm")
    session_path = env("TOLEG_SESSION_FILE", ".toleg_session.json")
    manat = float(env("TOPUP_MANAT", "1") or "1")
    amount_tiyin = int(round(manat * 100))  # app multiplies the entered TMT by 100
    confirm = (env("TOPUP_CONFIRM", "no") or "no").lower() in ("yes", "y", "true", "1")

    # stable device id: saved session > .env > new (persisted on first auth)
    saved = Session.load(session_path)
    device_id = (saved.device_id if saved and saved.phone == phone else None) or env("TOLEG_DEVICE_ID") or str(uuid.uuid4())

    debug = (env("TOLEG_DEBUG", "0") or "0").lower() in ("1", "yes", "true")
    user_agent = env("TOLEG_USER_AGENT", DEFAULT_USER_AGENT)
    async with TolegClient(device_id=device_id, base_url=base_url,
                           locale=env("TOLEG_LOCALE", "tk"), debug=debug,
                           app_version=env("TOLEG_APP_VERSION") or DEFAULT_APP_VERSION,
                           device_model=env("TOLEG_DEVICE_MODEL") or "Python SDK",
                           device_manufacturer=env("TOLEG_DEVICE_MANUFACTURER") or None,
                           android_release=(env("TOLEG_OS_VERSION") if env("TOLEG_DEVICE_MANUFACTURER") else None),
                           device_name=env("TOLEG_DEVICE_NAME") or "",
                           user_agent=user_agent) as api:

        await authenticate(api, phone, session_path)

        # balance: own TMCell mobile balance (service=tmcell, empty account = self)
        print("[*] balance ...")
        show(await api.balance(service=SERVICE, account=""), "balance-before")

        # build top-up
        card = pb.CardPB(
            number=env("TOLEG_CARD_NUMBER", "") or "",
            month=env("TOLEG_CARD_MONTH", "") or "",
            year=env("TOLEG_CARD_YEAR", "") or "",
            holder=env("TOLEG_CARD_HOLDER", "") or "",
            cvc=env("TOLEG_CARD_CVC", "") or "",
            bankType=env("TOLEG_CARD_BANK", "") or "",
        )
        order = pb.OrderPB(type=SERVICE, payNumber=phone, amount=amount_tiyin, card=card)

        print(f"\n[*] TOP-UP: {manat:g} TMT (amount={amount_tiyin} tiyin) to ******{phone[-2:]} via TMCell({SERVICE})")
        print(f"    card: **** {card.number[-4:] if card.number else '????'}  bank={card.bankType or '-'}")
        if not confirm:
            print("    [dry-run] TOPUP_CONFIRM is not 'yes' — NOT sending payment.")
            print("    Set TOPUP_CONFIRM=yes in .env to perform the real charge.")
            return
        if not card.number or not card.cvc:
            raise SystemExit("Card data missing in .env (TOLEG_CARD_NUMBER / TOLEG_CARD_CVC ...).")

        print("[*] sending create (make-payment) ...")
        res = await api.create(order)          # POST /api/v6/create  (TMCell mobile)
        show(res, "create")

        if res.errorCode:
            print(f"[!] backend error {res.errorCode}: {res.msgTitle} / {res.msg}")
            if res.msg == "sms_service_off_or_invalid_card":
                print("    -> Check first: card expiry YEAR must be 4 digits (e.g. 2035, not 35),")
                print("       month 2 digits, holder exactly as on the card. If details are correct,")
                print("       the card's online-payment / SMS service may not be activated at the bank.")
            return

        # confirmation step (bank OTP / 3-D Secure) if requested by the backend
        if res.redirected and res.redirectLink:
            print(f"[!] 3-D Secure required. Open this URL to complete:\n    {res.redirectLink}")
        if res.id or res.authNumber:
            code = getpass("    Enter payment SMS/3DS code (blank to skip submit): ").strip()
            if code:
                res2 = await api.submit(id=res.id, authCode=int(code))  # POST /api/v6/submit
                show(res2, "submit")

        show(await api.balance(service=SERVICE, account=""), "balance-after")


if __name__ == "__main__":
    asyncio.run(main())
