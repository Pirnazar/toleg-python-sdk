# Toleg API — endpoint reference

Reconstructed from `com.belgilabs.tmcellpay` v2.15.7. Base URL `https://ta.belgi.com.tm`.
Auth: `Authorization: Bearer <token>` + `lang` header. `/api/v*` = protobuf, `/qrpay/v1/*` = JSON.

| Verb | Path | Transport | Response |
|------|------|-----------|----------|
| POST | `/api/v3/feedback` | proto | FeedbackPB |
| GET | `/api/v3/history/` | proto | — |
| GET | `/api/v3/notifications` | proto | NotificationsPB |
| GET | `/api/v6/ags/get-charges?apartment_id=` | proto | AgsReqPB |
| POST | `/api/v6/ags/submit` | proto | AgsReqPB |
| GET | `/api/v6/alemtv/card-check?card_number=` | proto | AlemtvReqPB |
| POST | `/api/v6/alemtv/make-payment` | proto | AlemtvReqPB |
| POST | `/api/v6/alemtv/submit` | proto | AlemtvReqPB |
| GET | `/api/v6/balance?service=&account=` | proto | BalancePB |
| POST | `/api/v6/bm/make-payment` | proto | BMOrderPB |
| POST | `/api/v6/bm/submit` | proto | BMOrderPB |
| GET | `/api/v6/bm/tariffs` | proto | BMTariffsPB |
| POST | `/api/v6/create` | proto | OrderPB |
| POST | `/api/v6/device` | proto | UserPB |
| GET | `/api/v6/history?page=&limit=&search=&service=` | proto | OrdersPB |
| GET | `/api/v6/jet/get-charges?apartment_id=` | proto | JetReqPB |
| POST | `/api/v6/jet/submit` | proto | JetReqPB |
| POST | `/api/v6/register` | proto | UserPB |
| GET | `/api/v6/saved-numbers` | proto | SavedNumbersPB |
| POST | `/api/v6/saved-numbers/add` | proto | SavedNumberPB |
| POST | `/api/v6/saved-numbers/delete` | proto | — |
| POST | `/api/v6/saved-numbers/edit` | proto | SavedNumberPB |
| POST | `/api/v6/saved-numbers/reorder` | proto | — |
| POST | `/api/v6/saved-numbers/verify` | proto | SavedNumberPB |
| GET | `/api/v6/saved-numbers?home-page=1` | proto | SavedNumbersPB |
| POST | `/api/v6/sazz/create` | proto | SazzOrderPB |
| GET | `/api/v6/sazz/plans` | proto | SazzPlansPB |
| POST | `/api/v6/sazz/submit` | proto | SazzOrderPB |
| GET | `/api/v7/electricity/balance?account=` | proto | ElectricityAccountPB |
| GET | `/api/v7/electricity/quote?account=&reading_value=` | proto | ElectricityQuotePB |
| GET | `/api/v7/nowca/check?phone=` | proto | NowcaCheckPB |
| GET | `/api/v7/nowca/tariffs` | proto | NowcaTariffsPB |
| POST | `/api/v7/electricity/make-payment` | proto | ElectricityOrderPB |
| POST | `/api/v7/electricity/submit` | proto | ElectricityOrderPB |
| POST | `/api/v7/nowca/make-payment` | proto | NowcaOrderPB |
| POST | `/api/v7/nowca/submit` | proto | NowcaOrderPB |
| GET | `/api/v8/services` | proto | ServicesPB |
| POST | `/api/v6/submit` | proto | OrderPB |
| GET | `/api/v6/telecom/balance?service=&account=` | proto | BalancePB |
| POST | `/api/v6/telecom/make-payment` | proto | OrderPB |
| POST | `/api/v6/telecom/submit` | proto | OrderPB |
| POST | `/api/v6/tut` | proto | TutOrderPB |
| GET | `/api/v6/tut/` | proto | — |
| GET | `/api/v6/tut/config` | proto | TutOrderPB |
| GET | `/api/v6/tut/history?page=&limit=` | proto | TutOrdersPB |
| POST | `/api/v6/tut/submit` | proto | TutOrderPB |
| POST | `/api/v6/verify` | proto | UserPB |
| POST | `/api/v7/ags/make-payment` | proto | AgsReqPB |
| GET | `/api/v7/alemtv/check?account=` | proto | AlemtvReqPB |
| POST | `/api/v7/alemtv/make-payment` | proto | AlemtvReqPB |
| POST | `/api/v7/alemtv/submit` | proto | AlemtvReqPB |
| GET | `/api/v7/belet-balance/recommendations` | proto | BeletBalanceRecommendations |
| POST | `/api/v7/belet-balance/submit` | proto | BeletBalanceOrderPB |
| POST | `/api/v7/belet-balance/top-up` | proto | BeletBalanceOrderPB |
| POST | `/api/v7/jet/make-payment` | proto | JetReqPB |
| POST | `/api/v8/saved-numbers/balances` | proto | SavedNumbersPB |
| POST | `/qrpay/v1/cancel-payment` | json | JSON |
| GET | `/qrpay/v1/entities` | json | JSON |
| GET | `/qrpay/v1/feed` | json | JSON |
| GET | `/qrpay/v1/history?page=` | json | JSON |
| POST | `/qrpay/v1/make-payment` | json | JSON |
| GET | `/qrpay/v1/merchants/` | json | JSON |
| POST | `/qrpay/v1/partner-applications` | json | JSON |
| POST | `/qrpay/v1/submit` | json | JSON |

## Notes

- **TMCell mobile top-up:** `POST /api/v6/create` with `OrderPB{type:"tmcell", payNumber, amount, card}`, then `POST /api/v6/submit` with `OrderPB{id, authCode}` (numeric `id` from create).
- **Balance:** `GET /api/v6/balance?service=&account=` (e.g. `service=tmcell`, empty account = self).
- **amount** is in tiyin (1 TMT = 100). Card **year** is 4 digits. Card **bankType**: `halkbank` or `alem`.
- Protobuf messages: see `src/toleg/_proto/toleg.proto` (47 messages / 301 fields).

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
