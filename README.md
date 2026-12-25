# toleg-python-sdk

Async Python client for TMCELL Töleg. SDK **0.2.1** targets Android **2.15.7**
(build 157, `com.belgilabs.tmcellpay`). This unofficial project is independent
of TMCELL and Belgi. Use it only with accounts you are authorized to access.

[Authentication and sessions](docs/AUTH.md) · [API reference](docs/API.md) ·
[Changelog](CHANGELOG.md) · [Protobuf schema](src/toleg/_proto/toleg.proto)

## Android 2.15.7 verification

The SDK decoded the catalog, balance and history with an existing session.
None of those responses included `X-Req-Meta`. A separate SMS request
returned HTTP 200 without that header. The sign-in stopped before OTP
verification, so a fresh session and live token renewal remain unverified.

See the [verification matrix](docs/AUTH.md#what-was-verified) and
[how to keep sessions separate](docs/AUTH.md#separate-session-files).

## Install

From a checkout, using Python 3.10 or later:

```bash
python -m pip install .
```

For development, use `python -m pip install -e ".[dev]"` instead.
Runtime dependencies are `httpx>=0.27` and `protobuf>=7.35.1`.

## Read the catalog with a saved session

This example makes one network request. It never requests an SMS, creates a
payment or writes the session file. If you have no session yet, see
[first sign-in](docs/AUTH.md#first-sign-in).

```python
import asyncio

from toleg import TolegClient

async def main():
    async with TolegClient.from_session(raise_on_error_code=True) as api:
        catalog = await api.services()
        print("Services:", len(catalog.services))
        print("Metadata observed:", api.meta_seen)
        print("Rotation:", api.rotation_status)

if __name__ == "__main__":
    asyncio.run(main())
```

The default file is `.toleg_session.json` in the working directory.
It contains a **plaintext bearer token**. Keep it private and out of version
control. A catalog response alone does not prove that a token was renewed.

**Protected tokens:** the SDK accepts a trusted `TokenProvider` for login and
`X-Req-Meta` rotation. It ships without a proprietary decoder. Without a
provider, `login()` assumes a plain token and response metadata cannot update
the token. See [provider setup and status codes](docs/AUTH.md#token-provider).

Both transports send [application headers](docs/API.md#application-headers).
The client uses the saved installation ID when opened with `from_session()`.
The default model label is `Python SDK`. For Android formatting pass
`device_manufacturer`, `device_model` and `android_release` to the constructor
or `from_session()`. The optional `device_name` may contain personal information.

## Balance and history

The following function takes an open, authenticated client. It reads your
own mobile balance and at most three pages of TMCell orders.

```python
from toleg import TolegClient

async def show_account(api: TolegClient) -> None:
    balance = await api.balance(service="tmcell", account="")
    if balance.errorCode:
        print("Balance error:", balance.errorCode)
        return
    print(balance.amount, balance.currency)
    async for order in api.iter_history(service="tmcell", limit=20, max_pages=3):
        print(order.id, order.status)
```

For one page use `history_v6(page=1, limit=20, search="...", service="tmcell")`.
`tut_history` accepts `page` and `limit`. `qr_history` accepts `page`.
Page numbers and limits must be positive integers.

The history CLI reads the saved session and checks `TOLEG_PHONE` if set.
It never requests an OTP. By default it reads one page.

```bash
python scripts/history.py --service tmcell --page 1 --limit 20
python scripts/history.py --all
```

## Scripts and side effects

| Script | Behavior |
| --- | --- |
| `scripts/history.py` | Reads history using a saved session. Use `--help` for filters. |
| `scripts/smoke.py` | Starts a real sign-in using the `TOLEG_PHONE` environment variable. Prompts for an OTP. |
| `scripts/topup.py` | Reads `.env`, checks the session, can request an OTP, reads the balance and optionally initiates a real payment. |

Keep `TOPUP_CONFIRM=no` while testing. The top-up dry run skips the payment
step only. It can still contact Töleg and send an SMS. Values `yes`, `y`,
`true` and `1` enable real payment requests. Never retry an uncertain payment
until you have reconciled the order with the bank and Töleg.

For `scripts/topup.py`, `TOLEG_DEBUG=1` enables HTTP method, status and size
logging. The script can still display account information or a confirmation
link. Do not share raw console output, response objects, OTPs or card details.

## API coverage and errors

The [reference](docs/API.md) maps 64 SDK methods to routes, including legacy
AlemTV v6 methods. It covers Nowça, electricity, saved numbers, notifications,
history, payments and QR services. The schema models 54 messages and 385 fields.

- `TolegAuthError` signals unusable session data or rejected login credentials.
- `TolegHTTPError` carries the non-2xx HTTP status. Treat its `body` as sensitive.
- `TolegAPIError` is raised for protobuf business errors when
  `raise_on_error_code=True`. Otherwise inspect `errorCode` or `UserPB.ErrorCode`.
- Transport and timeout exceptions come from HTTPX. JSON methods return decoded
  JSON or `None` for an empty body. Check the service-specific result yourself.

## Development

```bash
python -m pytest -q tests --ignore=tests/test_live.py
python scripts/gen_client.py --check
```

The offline suite uses synthetic responses. Live tests require both
`TOLEG_LIVE=1` and `TOLEG_TOKEN`. They contact the real service.

To rebuild the Python protobuf bindings after editing `scripts/data/proto_schema.json`:

```bash
python scripts/gen_proto.py
python -m grpc_tools.protoc -Isrc/toleg/_proto --python_out=src/toleg/_proto --pyi_out=src/toleg/_proto src/toleg/_proto/toleg.proto
```

`python scripts/gen_client.py` writes a preview to `scripts/_methods_generated.py`.
It does not overwrite the client. Review changes against `src/toleg/client.py`
and run `--check` again.

The interface was reconstructed from the Android Flutter snapshot (Dart 3.13.7)
using [Blutter](https://github.com/worawit/blutter). Static analysis and
offline tests cannot establish live compatibility for every operation.

## License

Proprietary. All rights reserved. See [LICENSE](LICENSE).
