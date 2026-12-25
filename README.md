# toleg-python-sdk

Async Python SDK for the **TMCELL Töleg** payment app backend
(`com.belgilabs.tmcellpay`, v2.15.7), reconstructed from the app's Flutter `libapp.so`.

- **Base URL:** `https://ta.belgi.com.tm`
- **Transport:** `/api/v*` → Protocol Buffers (`application/x-protobuf`); `/qrpay/v1/*` → JSON
- **Auth:** `Authorization: Bearer <token>` + a `lang` header (locale)
- **Style:** async ([httpx](https://www.python-httpx.org/)), thin — one method per endpoint
- **Persisted sessions:** save the token once, skip the OTP flow next time

> ⚠️ **Unofficial.** Not affiliated with TMCELL / Belgi. For authorized testing and
> integration with your own account only. You are responsible for how you use it.

## Install

```bash
pip install -e ".[dev]"
```

Requires Python 3.10+. Runtime deps: `httpx`, `protobuf`.

## Quickstart

```python
import asyncio
from toleg import TolegClient

async def main():
    async with TolegClient() as api:
        # 1. register -> the backend sends an OTP by SMS
        await api.register(Phone="61234567", Os="android",
                           OsVersion="14", AppVersion="2.15.7", Locale="tk")
        # 2. verify the OTP; login() stores the returned token on the client
        user = await api.login(phone="61234567", code="1234")
        # 3. authenticated calls
        bal = await api.balance(service="tmcell", account="")   # own TMCell balance
        print(bal.amount, bal.currency)                          # -> "0.58" "TMT"

asyncio.run(main())
```

> **Phone format:** the backend wants the **bare 8-digit local number**, no `+993`.
> Use `toleg.normalize_phone("+993 61 23 45 67") == "61234567"` to be safe.

## Sessions (skip OTP on later runs)

```python
from toleg import Session, TolegClient

sess = Session.load(".toleg_session.json")
if sess and sess.token:
    api = TolegClient(token=sess.token, device_id=sess.device_id)
# ... after a fresh login:
Session(phone="61234567", device_id=api.device_id, token=api.token).save(".toleg_session.json")
```

The session file holds a bearer token — keep it private (it is git-ignored).

## TMCell mobile top-up

TMCell mobile top-up uses `OrderPB.type = "tmcell"` via **`create`** then **`submit`**
(not the `telecom_*`/`telphone` endpoints — `telphone` is the *landline* service).

```python
from toleg import pb

card = pb.CardPB(number="9934............", month="01", year="2035",  # 4-digit year!
                 holder="NAME SURNAME", cvc="123", bankType="halkbank")
# amount is in tiyin: 1 TMT = 100
order = pb.OrderPB(type="tmcell", payNumber="61234567", amount=100, card=card)

res = await api.create(order)          # POST /api/v6/create
if res.errorCode == 0 and res.id:
    code = input("SMS code: ")          # bank sends an OTP for the payment
    done = await api.submit(id=res.id, authCode=int(code))   # POST /api/v6/submit
```

Key gotchas (all confirmed against the live API):

| Field | Correct value |
|-------|---------------|
| `amount` | tiyin — multiply TMT by 100 (`1 TMT → 100`) |
| card `year` | **4 digits** (`2035`), not `35` — wrong length → `invalid_card` |
| card `bankType` | `halkbank` (Halkbank) or `alem` (Altyn Asyr / other banks) |
| `submit` id | the **numeric** `OrderPB.id` from `create`, not the string `orderId` |
| service for TMCell | `tmcell` (mobile). `telphone` = landline, `telinet` = home internet |

The card must have its bank **online-payment / SMS-confirmation service** enabled,
or `create` returns `errorCode=1, msg="sms_service_off_or_invalid_card"`.

## Ready-made script

`scripts/topup.py` runs the whole flow from a `.env` file (see `.env.example`):
register → interactive OTP → save session → show balance → optional real top-up.

```bash
cp .env.example .env      # fill in your phone + card
python scripts/topup.py   # dry-run unless TOPUP_CONFIRM=yes
```

`scripts/history.py` prints your payment history; `scripts/smoke.py` is an interactive
end-to-end check. Set `TOLEG_DEBUG=1` to log HTTP methods, status codes and sizes only.

## Endpoints

Thin, one method per endpoint (64 total, including legacy methods). Groups:

- **Auth/account:** `register`, `verify` / `login`, `device`, `services`, `balance`,
  `notifications`, `feedback`, `history_v6`
- **Generic payment:** `create`, `submit` (used by TMCell mobile, `type="tmcell"`)
- **Saved numbers:** `saved_numbers_v6`, `saved_numbers_add|edit|delete|reorder|verify`,
  `saved_numbers_balances`
- **Services:** `telecom_*`, `ags_*`, `alemtv_*` (v6+v7), `bm_*`, `jet_*`, `sazz_*`,
  `belet_balance_*`, `tut_*`
- **QR (JSON):** `qr_entities`, `qr_feed`, `qr_history`, `qr_make_payment`, `qr_submit`,
  `qr_cancel_payment`, `qr_merchants`, `qr_partner_applications`

Full reference: [`docs/API.md`](docs/API.md). Protobuf schema: `src/toleg/_proto/toleg.proto`
(54 messages / 385 modeled fields). Note `UserPB` uses PascalCase fields (`Phone`, `Code`, `Token`).

## Error handling

```python
from toleg import TolegHTTPError, TolegAPIError

api = TolegClient(token=..., raise_on_error_code=True)  # raise on business errors
```

- `TolegHTTPError` — non-2xx HTTP response
- `TolegAPIError` — backend business error (non-zero `errorCode`), when `raise_on_error_code=True`

Otherwise methods return the parsed `*PB` message; inspect `.errorCode` / `.msg` yourself.

## Token processing in Android 2.15.7

The SDK includes an adapter interface, not a built-in decoder for protected
Android credentials. Without a provider, login retains legacy plain-token
behavior. A protected login response must be handled by a trusted provider.
Use only a local, authorized implementation of TokenProvider. The provider
receives sensitive values. Do not log or forward them.

    async with TolegClient.from_session(
        token_provider=provider, persist_rotation=True
    ) as api:
        await api.services()
        print(api.meta_seen, api.rotation_status)

For fresh sign-in use TolegClient(token_provider=provider) and login().
The provider accepts the login envelope and phone via login_token(), and
response metadata and the previous credential via refresh_token().
Only the verified result becomes api.token. The returned UserPB preserves
the original server response. Low-level verify() does not set a session.

On successful authenticated responses outside register/verify, X-Req-Meta is
processed once per response. No operation is replayed. meta_seen indicates
whether metadata was observed during this client's lifetime. rotation_status
is the latest result, not a validation of the current credential.

- none / unchanged: no update.
- provider_required / rejected: no provider or unusable metadata. Keep current token.
- updated: installed in memory and saved only if explicitly enabled.
- session_changed / save_failed: updated in memory only. Check the session file
  before restarting. Use a single writer per file. File replacement is atomic,
  but concurrent processes do not share a lock.

from_session defaults to read-only persistence and checks the standard HTTPS
origin. set_token() or a fresh login detaches the previous file binding.

## History and sessions

    async for order in api.iter_history(service="tmcell", limit=20, max_pages=3):
        print(order.id, order.status)

Use history_v6(page=1, limit=20, search="...", service="tmcell") for a single
page. tut_history accepts page and limit. qr_history accepts page.
The iterator stops on missing or inconsistent pagination, including a repeated page.
The CLI reads a saved session, checks TOLEG_PHONE when configured, and never sends OTPs.

    python scripts/history.py --service tmcell --page 1 --limit 20
    python scripts/history.py --all

HTTP 401 clears the matching client token in memory. The session file stays
unchanged. HTTP 403 and transport failures do not trigger automatic sign-in.
Session files are plaintext. Restrict access to their directory.

## Tests

```bash
pytest                                   # offline (httpx MockTransport, no network)
TOLEG_LIVE=1 TOLEG_TOKEN=... pytest tests/test_live.py -s   # read-only live
```

## Regenerating from the schema

```bash
python scripts/gen_proto.py     # data/proto_schema.json -> toleg.proto
python -m grpc_tools.protoc -Isrc/toleg/_proto --python_out=src/toleg/_proto --pyi_out=src/toleg/_proto \
    src/toleg/_proto/toleg.proto
python scripts/gen_client.py --check  # check endpoint methods against the map
```

## How it was built

Schemas and the endpoint map were recovered statically from the Flutter AOT snapshot
(`libapp.so`, Dart 3.13.7) with [Blutter](https://github.com/worawit/blutter): protobuf
`BuilderInfo` provides the modeled field tags/types/names, and `proto_api_client.dart` gives the
path ↔ message ↔ verb mapping. No traffic interception was needed.

## License

Proprietary. All rights reserved. See [LICENSE](LICENSE).
