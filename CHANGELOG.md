# Changelog

## 0.2.1

- Document saved-session checks and the incomplete fresh sign-in separately.
  Exclude local session backups under `.toleg-sessions/` from Git.

- Support Android device label formatting while preserving literal model headers.

- Send installation, OS, version and model headers on protobuf and JSON calls.

- Add an optional TokenProvider for protected login and X-Req-Meta rotation,
  with opt-in session persistence. No proprietary decoder is bundled.

- Add lazy filtered history, optional pagination, account checks in the history CLI,
  atomic session saves with private temporary files and safer 401 handling.
- Add generator drift checks for client methods.

## 0.2.0

- Target Android 2.15.7 (build 157). Use the v8 services catalog and handle
  UserPB errors with raise_on_error_code. Explicit AppVersion overrides remain supported.
- Add Nowca and electricity methods and models. The three AlemTV v6 methods
  remain for compatibility only. Use v7 with the current app.
- Omit HTTP bodies, URLs and headers from debug logs. Avoid printing OTPs,
  tokens and nested card data in topup and smoke scripts.
- Offline compatibility checks only. Live payment behavior is unverified.

## 0.1.0

Initial release.

- Async, thin client (`TolegClient`) covering 56 endpoints — protobuf for `/api/v*`,
  JSON for `/qrpay/v1/*`.
- `register` / `verify` / `login` OTP flow; persisted `Session` (skip OTP on later runs).
- Balance, services, saved numbers, history, notifications, feedback.
- Service payments: `telecom_*`, `ags_*`, `alemtv_*`, `bm_*`, `jet_*`, `sazz_*`,
  `belet_balance_*`, `tut_*`; generic `create` / `submit` (used by TMCell mobile).
- `normalize_phone()` helper (backend expects the bare 8-digit local number).
- Protobuf schema (`toleg.proto`, 47 messages / 301 fields) recovered with Blutter.
- Correct request `lang` header + `Bearer` auth (no `deviceId` header).
- Offline test suite (httpx `MockTransport`) and opt-in live tests.
- `scripts/topup.py`, `scripts/history.py`, `scripts/smoke.py`.

### Known-good field conventions (verified live)

- `amount` is in tiyin (1 TMT = 100).
- Card `year` must be 4 digits (`2035`), `bankType` is `halkbank` or `alem`.
- TMCell mobile top-up: `create` (`type="tmcell"`) then `submit` with the **numeric**
  `OrderPB.id` (not the string `orderId`).
