# Toleg SDK 0.2.1 — API reference

[README](../README.md) · [Authentication and rotation](AUTH.md) · [Schema](../src/toleg/_proto/toleg.proto)

The table describes the Python client targeting Android 2.15.7. It includes
legacy methods and is not a guarantee of live server support. The default
origin is `https://ta.belgi.com.tm`. API routes use protobuf and QR routes
use JSON. Authenticated calls use a bearer token. The `lang` header selects
the locale.

## Application headers

The SDK sends these headers on both protobuf and JSON calls.

| Header | Client parameter | Default |
| --- | --- | --- |
| `X-Install-Id` | `device_id` | Saved session ID with `from_session()`, otherwise a UUID per client if omitted |
| `X-App-Os` | `os_name` | `android` (target platform) |
| `X-App-Version` | `app_version` | `2.15.7` |
| `X-Device-Model` | `device_model` | `Python SDK` |

For the Android 2.15.7 format, supply `device_manufacturer`, `device_model`
and `android_release` together. `device_name` is optional. Both name and model
retain only ASCII letters and digits. A missing or case-insensitively
duplicate name is omitted. For example, manufacturer `Example`, model
`A-12`, name `A 12` and release `16` yield `Example A12, Android 16`.
The public `format_device_model(manufacturer=..., model=..., release=..., name=...)`
helper produces the same value. A standalone `device_model` remains a literal
header for compatibility. The top-up script uses `TOLEG_DEVICE_MANUFACTURER`,
`TOLEG_DEVICE_MODEL`, `TOLEG_OS_VERSION` and optional `TOLEG_DEVICE_NAME`.
A personal device name can identify the user. Leave it blank for privacy.

The SDK does not collect hardware information. Reuse the same `device_id` across
client instances to keep the installation identifier stable. The identifier is
sent to the configured API origin. Explicit `extra_headers` take precedence
case-insensitively. The top-up script accepts `TOLEG_DEVICE_MODEL` and
`TOLEG_APP_VERSION` for these headers.

## Response metadata

`X-Req-Meta` is a response header. The SDK checks it on successful HTTP
responses from the protobuf and JSON clients, except for
`/api/v6/register` and `/api/v6/verify`. For those two routes, `api.meta_seen`
does not indicate whether a header arrived. The registration observation
in the [verification matrix](AUTH.md#what-was-verified) came from a separate
HTTP response check that recorded only header presence and status.

For a single read, use a newly opened client so an earlier response cannot
affect `meta_seen`. See [rotation status](AUTH.md#rotation-status) for how to
interpret the result. No documented server condition guarantees a refresh.

## Client helpers

| Call | Purpose |
| --- | --- |
| `TolegClient.from_session(path, persist_rotation=False, token_provider=None)` | Load a plaintext SDK session. The path defaults to `.toleg_session.json`. |
| `await api.login(phone, code)` | Verify an OTP and set the in-memory credential. |
| `api.set_token(token)` | Replace the token and detach file persistence. |
| `api.iter_history(page=1, limit=None, search=None, service=None, max_pages=None)` | Async iterator over orders. Use `async for`. |
| `await api.aclose()` | Close the HTTP client when not using `async with`. |

For `X-Req-Meta`, see the [status table](AUTH.md#rotation-status).
The SDK requires a trusted provider to process protected tokens.

## Endpoint methods

Call these methods with `await api.method(...)`. Query values shown as blank
are supplied as method arguments. The history filters and balance `account`
are optional. `account=""` sends an explicit empty value. Passing `None`
omits that parameter. The home-page filter is fixed by the SDK.

For typed protobuf POSTs, pass a message via `req` or its keyword fields.
Do not mix the two. Methods returning `bytes` expose an unparsed response.
JSON methods return decoded data or `None` for an empty response.

| Python method | HTTP | Path and query keys | Result |
| --- | --- | --- | --- |
| `feedback` | POST | `/api/v3/feedback` | `FeedbackPB` |
| `history_v3` | GET | `/api/v3/history/{id}` | `bytes` |
| `notifications` | GET | `/api/v3/notifications` | `NotificationsPB` |
| `ags_get_charges` | GET | `/api/v6/ags/get-charges?apartment_id=` | `AgsReqPB` |
| `ags_submit` | POST | `/api/v6/ags/submit` | `AgsReqPB` |
| `alemtv_card_check` | GET | `/api/v6/alemtv/card-check?card_number=` | `AlemtvReqPB` |
| `alemtv_make_payment_v6` | POST | `/api/v6/alemtv/make-payment` | `AlemtvReqPB` |
| `alemtv_submit_v6` | POST | `/api/v6/alemtv/submit` | `AlemtvReqPB` |
| `balance` | GET | `/api/v6/balance?service=&account=` | `BalancePB` |
| `bm_make_payment` | POST | `/api/v6/bm/make-payment` | `BMOrderPB` |
| `bm_submit` | POST | `/api/v6/bm/submit` | `BMOrderPB` |
| `bm_tariffs` | GET | `/api/v6/bm/tariffs` | `BMTariffsPB` |
| `create` | POST | `/api/v6/create` | `OrderPB` |
| `device` | POST | `/api/v6/device` | `UserPB` |
| `history_v6` | GET | `/api/v6/history?page=&limit=&search=&service=` | `OrdersPB` |
| `jet_get_charges` | GET | `/api/v6/jet/get-charges?apartment_id=` | `JetReqPB` |
| `jet_submit` | POST | `/api/v6/jet/submit` | `JetReqPB` |
| `register` | POST | `/api/v6/register` | `UserPB` |
| `saved_numbers_v6` | GET | `/api/v6/saved-numbers` | `SavedNumbersPB` |
| `saved_numbers_add` | POST | `/api/v6/saved-numbers/add` | `SavedNumberPB` |
| `saved_numbers_delete` | POST | `/api/v6/saved-numbers/delete` | `bytes` |
| `saved_numbers_edit` | POST | `/api/v6/saved-numbers/edit` | `SavedNumberPB` |
| `saved_numbers_reorder` | POST | `/api/v6/saved-numbers/reorder` | `bytes` |
| `saved_numbers_verify` | POST | `/api/v6/saved-numbers/verify` | `SavedNumberPB` |
| `saved_numbers_v6_2` | GET | `/api/v6/saved-numbers?home-page=1` | `SavedNumbersPB` |
| `sazz_create` | POST | `/api/v6/sazz/create` | `SazzOrderPB` |
| `sazz_plans` | GET | `/api/v6/sazz/plans` | `SazzPlansPB` |
| `sazz_submit` | POST | `/api/v6/sazz/submit` | `SazzOrderPB` |
| `submit` | POST | `/api/v6/submit` | `OrderPB` |
| `telecom_balance` | GET | `/api/v6/telecom/balance?service=&account=` | `BalancePB` |
| `telecom_make_payment` | POST | `/api/v6/telecom/make-payment` | `OrderPB` |
| `telecom_submit` | POST | `/api/v6/telecom/submit` | `OrderPB` |
| `tut_v6` | POST | `/api/v6/tut` | `TutOrderPB` |
| `tut_config` | GET | `/api/v6/tut/config` | `TutOrderPB` |
| `tut_history` | GET | `/api/v6/tut/history?page=&limit=` | `TutOrdersPB` |
| `tut_submit` | POST | `/api/v6/tut/submit` | `TutOrderPB` |
| `tut_v6_2` | POST | `/api/v6/tut/{id}` | `bytes` |
| `verify` | POST | `/api/v6/verify` | `UserPB` |
| `ags_make_payment` | POST | `/api/v7/ags/make-payment` | `AgsReqPB` |
| `alemtv_check` | GET | `/api/v7/alemtv/check?account=` | `AlemtvReqPB` |
| `alemtv_make_payment_v7` | POST | `/api/v7/alemtv/make-payment` | `AlemtvReqPB` |
| `alemtv_submit_v7` | POST | `/api/v7/alemtv/submit` | `AlemtvReqPB` |
| `belet_balance_recommendations` | GET | `/api/v7/belet-balance/recommendations` | `BeletBalanceRecommendations` |
| `belet_balance_submit` | POST | `/api/v7/belet-balance/submit` | `BeletBalanceOrderPB` |
| `belet_balance_top_up` | POST | `/api/v7/belet-balance/top-up` | `BeletBalanceOrderPB` |
| `electricity_balance` | GET | `/api/v7/electricity/balance?account=` | `ElectricityAccountPB` |
| `electricity_make_payment` | POST | `/api/v7/electricity/make-payment` | `ElectricityOrderPB` |
| `electricity_quote` | GET | `/api/v7/electricity/quote?account=&reading_value=` | `ElectricityQuotePB` |
| `electricity_submit` | POST | `/api/v7/electricity/submit` | `ElectricityOrderPB` |
| `jet_make_payment` | POST | `/api/v7/jet/make-payment` | `JetReqPB` |
| `nowca_check` | GET | `/api/v7/nowca/check?phone=` | `NowcaCheckPB` |
| `nowca_make_payment` | POST | `/api/v7/nowca/make-payment` | `NowcaOrderPB` |
| `nowca_submit` | POST | `/api/v7/nowca/submit` | `NowcaOrderPB` |
| `nowca_tariffs` | GET | `/api/v7/nowca/tariffs` | `NowcaTariffsPB` |
| `saved_numbers_balances` | POST | `/api/v8/saved-numbers/balances` | `SavedNumbersPB` |
| `services` | GET | `/api/v8/services` | `ServicesPB` |
| `qr_cancel_payment` | POST | `/qrpay/v1/cancel-payment` | `JSON` |
| `qr_entities` | GET | `/qrpay/v1/entities` | `JSON` |
| `qr_feed` | GET | `/qrpay/v1/feed` | `JSON` |
| `qr_history` | GET | `/qrpay/v1/history?page=` | `JSON` |
| `qr_make_payment` | POST | `/qrpay/v1/make-payment` | `JSON` |
| `qr_merchants` | GET | `/qrpay/v1/merchants/{id}` | `JSON` |
| `qr_partner_applications` | POST | `/qrpay/v1/partner-applications` | `JSON` |
| `qr_submit` | POST | `/qrpay/v1/submit` | `JSON` |

## Notes

- Use `balance(service="tmcell", account="")` for the current mobile account.
  `telphone` denotes landline service.
- For mobile payments the SDK models amounts in tiyin (100 per TMT).
  HTTP 200 and an order ID alone do not confirm a successful payment.
- The schema contains 54 messages and 385 modeled fields. `UserPB` uses
  `ErrorCode`, `MsgTitle` and `Msg`. Enable `raise_on_error_code=True` to
  raise `TolegAPIError` for modeled protobuf errors.
- `history_v3` and `tut_v6_2` are legacy ID-based methods with unverified
  side effects. For read-only history use `history_v6` and `tut_history`.

## Android 2.15.7 compared with 2.15.3

Static comparison of the two Android builds. Server behavior was not tested.

- The catalog exposes contactPhones, showCvcWarning and showCvcForceWarning.
  The app uses these in settings, on the home screen and in card guidance.
- The new app separates registration errors and unauthorized-session handling.
  The SDK exposes UserPB.ErrorCode, MsgTitle and Msg. Session files are local to
  the SDK and do not implement the Android token storage format.
- The AlemTV UI uses v7. The three v6 methods are legacy only.
- The QR payment builder no longer contains the transaction_id literal seen
  in 2.15.3. This does not establish a server-side requirement. The SDK leaves
  caller-provided JSON unchanged.
- History supports optional page, limit, search and service. TUT history uses
  page and limit. QR history uses page. These query keys predate 2.15.7.
