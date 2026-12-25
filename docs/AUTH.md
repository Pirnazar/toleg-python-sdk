# Authentication and sessions

[README](../README.md) · [API reference](API.md) · [Provider interface](../src/toleg/auth.py)

## First sign-in

This function sends a **real SMS** when called. Use it for an account you
control. The optional provider must be supplied for protected login responses.
Without a provider this example assumes the legacy plain-token format.

```python
from getpass import getpass
from pathlib import Path
from uuid import uuid4

from toleg import Session, TokenProvider, TolegClient, normalize_phone

async def sign_in(raw_phone: str, path: Path, provider: TokenProvider | None = None):
    phone = normalize_phone(raw_phone)
    if len(phone) != 8 or not phone.isascii() or not phone.isdigit():
        raise ValueError("Expected eight local digits")
    if path.exists():
        raise FileExistsError("Reuse the existing session or choose another file")

    device_id = str(uuid4())
    async with TolegClient(
        device_id=device_id, token_provider=provider, raise_on_error_code=True
    ) as api:
        await api.register(Phone=phone, Os=api.os_name, Locale=api.locale)
        code = getpass("SMS code: ").strip()
        if not code:
            raise ValueError("Empty SMS code")
        await api.login(phone=phone, code=code)
        if not api.token:
            raise RuntimeError("Sign-in returned no credential")
        Session(phone=phone, device_id=device_id, token=api.token).save(str(path))
```

Call `await sign_in(phone, Path(".toleg_session.json"), provider)` from your
async application. Use a private directory. `normalize_phone` strips formatting
and the country prefix from a full Turkmen number. It does not validate ownership.

| Method | Effect |
| --- | --- |
| `register(Phone=..., ...)` | Requests SMS. Keyword construction defaults `AppVersion` to the client's app version. |
| `verify(Phone=..., Code=...)` | Returns the raw `UserPB`. Leaves client authentication unchanged. |
| `login(phone=..., code=...)` | Clears the previous token and file binding, calls `verify`, then installs a successful credential in memory. |
| `set_token(value)` | Replaces the in-memory token and detaches the saved file. `None` clears the token. |

Save `api.token` after login. The returned `UserPB.Token` can still contain
the original envelope. Never print either value. If the backend reports
`UserPB.ErrorCode`, check the result or enable `raise_on_error_code=True`.

## Reuse a session

`TolegClient.from_session()` loads `.toleg_session.json` from the current
working directory. It checks the saved data locally. The first API call is
the first network request. The loader requires the standard HTTPS base URL
and enabled TLS verification. Use a separate path per account.

```python
from pathlib import Path
from toleg import TokenProvider, TolegClient

async def check_catalog(path: Path, provider: TokenProvider):
    async with TolegClient.from_session(
        path, token_provider=provider, persist_rotation=True
    ) as api:
        catalog = await api.services()
        return len(catalog.services), api.meta_seen, api.rotation_status
```

Omit `persist_rotation` for read-only file access. A fresh login or manual
`set_token` detaches the file. To persist later rotations, reopen the saved
session with `persist_rotation=True`. The file is plaintext. Use one writer
per file. Atomic replacement does not lock out other processes.

## Token provider

`TokenProvider` is an async protocol. Supply a trusted implementation that
validates the service's protected credentials. The SDK does not bundle an
Android decoder or automatically detect protected login strings. A basic
printable-ASCII check cannot establish authenticity.

| Callback | Required behavior |
| --- | --- |
| `login_token(value, *, phone)` | Return the verified bearer credential. Raise if the response cannot be validated. |
| `refresh_token(metadata, *, current_token)` | Return the verified replacement, or `None` for no change. Raise on invalid metadata. |

The client passes sensitive data to these callbacks. Keep it local, avoid
logging inputs and never treat raw `X-Req-Meta` as a bearer credential.
A rejected login raises `TolegAuthError`. A rejected rotation leaves the
operation's response available to the caller. The client never replays it.

## Rotation status

The client examines `X-Req-Meta` on successful HTTP responses except
registration and verification. Both JSON and protobuf calls use this logic.
Before installing a successor, it checks that the request used the current
credential and that the credential did not change during provider processing.

`meta_seen` stays true once a header is observed. `rotation_status` reports
the latest processing result. A subsequent response with no header leaves
both indicators unchanged. Neither property proves that a session is valid.

| Status | Meaning and next action |
| --- | --- |
| `none` | No rotation result yet. No action required. |
| `provider_required` | Metadata was observed without a provider. The credential did not change. |
| `unchanged` | The provider returned the same token or no replacement. |
| `rejected` | Metadata was empty, duplicated or rejected, or the successor was unusable. Check the provider without logging its inputs. |
| `updated` | The in-memory token changed. With an active persistence binding the SDK also saved it. |
| `session_changed` | The file no longer matched the loaded session. The new token remains in memory only. Check which account owns the file. |
| `save_failed` | Saving failed. Check directory permissions before closing the client. The new token remains in memory only. |

## Failure handling

- HTTP 401 clears the matching in-memory credential. An older response cannot
  clear a newer, different token. The on-disk file is unchanged.
- HTTP 403 and transport failures do not trigger automatic registration.
- A successful HTTP response can still contain a business error. Inspect
  `ErrorCode` on `UserPB` or `errorCode` on other modeled messages.
- If a payment result is uncertain, reconcile the order before any retry.
  Rotation failures never justify a second charge attempt.

## Separate session files

Keep the working session in `.toleg_session.json`. Before a new sign-in,
make a private backup and choose a separate, unused destination for the
new credential. For example, from the repository root in PowerShell:

```powershell
$ErrorActionPreference = "Stop"
$dir = Join-Path ".toleg-sessions" ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $dir | Out-Null
Copy-Item -LiteralPath ".toleg_session.json" -Destination (Join-Path $dir "previous.json")
Write-Output $dir
```

Use the printed directory with the [sign-in function](#first-sign-in).
Pass `Path(directory) / "new.json"` as its destination. The example writes
the file only after login returns a credential. To check the new session,
open that exact path with `TolegClient.from_session(path)`. Omitting the path
would test the original session again.

Both files contain plaintext credentials. This repository ignores
`.toleg-sessions/`, but Git ignore rules do not restrict filesystem access.
Keep backups private and remove them when no longer needed. A local copy
cannot keep a token valid if the server revokes it during another sign-in.

## What was verified

These are observations from SDK 0.2.1 targeting Android 2.15.7, build 157.
The Android profile used system-image metadata, not a connected phone.

| Session and profile | Request | Result | `X-Req-Meta` |
| --- | --- | --- | --- |
| Existing session | Catalog | HTTP 200, decoded | Absent |
| Existing session, four app headers, default model label | Balance and one history page | Both HTTP 200, decoded | Absent on both |
| Existing session, Android 16 image profile | Balance and one history page | Both HTTP 200, decoded | Absent on both |
| Fresh sign-in attempt, Android 16 image profile | SMS registration | HTTP 200 | Absent |
| Fresh sign-in attempt | OTP verification | Cancelled before request | Not observed |
| New session | Catalog, balance and history | No new session was created | Not tested |

Registration was observed directly at the HTTP layer because the SDK
[excludes it from metadata handling](API.md#response-metadata). The original
session file was preserved separately. Its server-side validity after the
cancelled attempt was not rechecked.

[Offline rotation tests](../tests/test_rotation.py) cover provider callbacks,
stale responses and persistence using synthetic credentials. The live checks
did not establish a server trigger for rotation or exercise a protected
login response. Do not infer a refresh schedule from missing headers.
