"""Async Toleg (TMCELL Töleg) API client.

Thin, method-per-endpoint client for ``com.belgilabs.tmcellpay`` v2.15.7.
Reconstructed from the app's ``libapp.so`` (Blutter). See the package README.

Transport:
  * ``/api/v*``     -> Protocol Buffers  (Content-Type: application/x-protobuf)
  * ``/qrpay/v1/*`` -> JSON              (Content-Type: application/json)

Auth: ``Authorization: Bearer <token>`` and ``lang`` header.
"""
from __future__ import annotations

from pathlib import Path
from uuid import uuid4
from typing import Any, AsyncIterator

import httpx

from ._proto import toleg_pb2 as pb
from .auth import TokenProvider, Rotation, valid_token
from .session import Session
from .utils import format_device_model
from .errors import TolegAuthError, TolegAPIError, TolegHTTPError

__all__ = ["TolegClient", "pb"]

DEFAULT_APP_VERSION = "2.15.7"
DEFAULT_USER_AGENT = "Dart/3.13 (dart:io)"
DEFAULT_BASE_URL = "https://ta.belgi.com.tm"
PROTO_CONTENT_TYPE = "application/x-protobuf"
JSON_CONTENT_TYPE = "application/json"


def _build(cls, req, fields: dict[str, Any]):
    """Return ``req`` if given, else build ``cls(**fields)``."""
    if req is not None:
        return req
    return cls(**fields) if fields else cls()


def _query(**values):
    for key in ("page", "limit"):
        value = values.get(key)
        if value is not None and (type(value) is not int or value < 1):
            raise ValueError(f"{key} must be a positive integer")
    return {k: v for k, v in values.items() if v is not None} or None


def _asmsg(req):
    return req


class TolegClient:
    """Async client for the Toleg backend.

    Example::

        async with TolegClient(device_id="...") as api:
            user = await api.register(Phone="61234567", Os="android", Locale="tk")
            # ... OTP arrives by SMS ...
            user = await api.verify(Phone="61234567", Code="1234")
            api.set_token(user.Token)
            bal = await api.balance(service="tmcell", account="")
    """

    def __init__(
        self,
        token: str | None = None,
        device_id: str | None = None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        locale: str = "tk",
        app_version: str = DEFAULT_APP_VERSION,
        os_name: str = "android",
        device_model: str = "Python SDK",
        device_manufacturer: str | None = None,
        android_release: str | None = None,
        device_name: str = "",
        timeout: float = 30.0,
        verify: bool = True,
        transport: httpx.AsyncBaseTransport | None = None,
        extra_headers: dict[str, str] | None = None,
        raise_on_error_code: bool = False,
        debug: bool = False,
        user_agent: str | None = DEFAULT_USER_AGENT,
        token_provider: TokenProvider | None = None,
    ):
        self.token_provider = token_provider
        self._rotation = Rotation()
        self.token = token
        self.device_id = device_id or str(uuid4())
        if device_manufacturer is not None or android_release is not None or device_name:
            if not device_manufacturer or not android_release or device_model == "Python SDK":
                raise ValueError("Set device_manufacturer, device_model and android_release together")
            device_model = format_device_model(
                manufacturer=device_manufacturer, name=device_name,
                model=device_model, release=android_release,
            )
        self.device_model = device_model
        self.locale = locale
        self.app_version = app_version
        self.os_name = os_name
        self.raise_on_error_code = raise_on_error_code
        self.debug = debug
        self._extra_headers = {k.lower(): v for k, v in (extra_headers or {}).items()}
        hooks = {}
        if debug:
            hooks = {"request": [self._log_request], "response": [self._log_response]}
        client_headers = {}
        if user_agent:
            client_headers["user-agent"] = user_agent
        self._client = httpx.AsyncClient(
            base_url=base_url, timeout=timeout, verify=verify,
            transport=transport, event_hooks=hooks, headers=client_headers,
        )

    @classmethod
    def from_session(cls, path: str | Path = ".toleg_session.json", *,
                     persist_rotation: bool = False, **options) -> "TolegClient":
        """Load a saved SDK session. Persisting verified rotations is opt-in."""
        path = Path(path).absolute()
        session = Session.load(str(path))
        if not session or not session.token or not valid_token(session.token):
            raise TolegAuthError("Missing or invalid saved session")
        if options.get("base_url", DEFAULT_BASE_URL) != DEFAULT_BASE_URL or not options.get("verify", True):
            raise TolegAuthError("Saved sessions require the default HTTPS origin and TLS verification")
        client = cls(token=session.token, device_id=session.device_id, **options)
        if persist_rotation:
            client._rotation.binding = path, session
        return client

    @property
    def rotation_status(self) -> str:
        return self._rotation.status

    @property
    def meta_seen(self) -> bool:
        return self._rotation.seen

    async def _rotate(self, response: httpx.Response) -> None:
        headers = response.headers.get_list("X-Req-Meta")
        if not headers:
            return
        state = self._rotation
        state.seen = True
        if self.token_provider is None:
            state.status = "provider_required"
            return
        if len(headers) != 1 or not headers[0].strip():
            state.status = "rejected"
            return
        async with state.lock:
            old = self.token
            if not old or response.request.headers.get("authorization") != f"Bearer {old}":
                return
            try:
                new = await self.token_provider.refresh_token(headers[0], current_token=old)
            except Exception:
                # Never replay a completed operation because a refresh failed.
                state.status = "rejected"
                return
            if old != self.token:
                return
            if new is None or new == old:
                state.status = "unchanged"
                return
            if not valid_token(new):
                state.status = "rejected"
                return
            self.token = new
            state.status = "updated"
            state.persist(old, new)

    async def _log_request(self, request: httpx.Request) -> None:
        print(f"[http] -> {request.method} body={len(request.content)}B")

    async def _log_response(self, response: httpx.Response) -> None:
        await response.aread()
        print(f"[http] <- {response.status_code} body={len(response.content)}B")

    # ---- lifecycle -------------------------------------------------------
    async def __aenter__(self) -> "TolegClient":
        return self

    async def __aexit__(self, *exc) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        await self._client.aclose()

    def set_token(self, token: str | None) -> None:
        """Set/replace the bearer token used for subsequent requests."""
        self.token = token
        self._rotation.binding = None

    # ---- headers ---------------------------------------------------------
    def _headers(self, content_type: str) -> dict[str, str]:
        h = {
            "accept": content_type,
            "content-type": content_type,
            "lang": self.locale,
            "x-install-id": self.device_id,
            "x-app-os": self.os_name,
            "x-app-version": self.app_version,
            "x-device-model": self.device_model,
        }
        if self.token:
            h["authorization"] = f"Bearer {self.token}"
        h.update(self._extra_headers)
        return h

    # ---- low-level transport --------------------------------------------
    async def _check_http(self, r: httpx.Response, path: str) -> None:
        if r.status_code == 401 and self.token:
            # A late failure must not clear a newer session on a shared client.
            if r.request.headers.get("authorization") == f"Bearer {self.token}":
                self.set_token(None)
        if r.status_code // 100 != 2:
            raise TolegHTTPError(r.status_code, path, r.content)
        if path not in ("/api/v6/register", "/api/v6/verify"):
            await self._rotate(r)

    def _maybe_raise_api(self, msg, path: str):
        if self.raise_on_error_code:
            ec = getattr(msg, "errorCode", 0) or getattr(msg, "ErrorCode", 0)
            if ec:
                raise TolegAPIError(
                    ec,
                    getattr(msg, "msgTitle", "") or getattr(msg, "MsgTitle", "") or "",
                    getattr(msg, "msg", "") or getattr(msg, "Msg", "") or "",
                    path,
                )
        return msg

    async def _post_proto(self, path: str, msg, resp_cls):
        body = msg.SerializeToString() if msg is not None else b""
        r = await self._client.post(path, content=body, headers=self._headers(PROTO_CONTENT_TYPE))
        await self._check_http(r, path)
        if resp_cls is None:
            return r.content
        out = resp_cls()
        out.ParseFromString(r.content)
        return self._maybe_raise_api(out, path)

    async def _get_proto(self, path: str, params, resp_cls):
        r = await self._client.get(path, params=params, headers=self._headers(PROTO_CONTENT_TYPE))
        await self._check_http(r, path)
        if resp_cls is None:
            return r.content
        out = resp_cls()
        out.ParseFromString(r.content)
        return self._maybe_raise_api(out, path)

    async def _post_json(self, path: str, body: dict) -> Any:
        r = await self._client.post(path, json=body, headers=self._headers(JSON_CONTENT_TYPE))
        await self._check_http(r, path)
        return r.json() if r.content else None

    async def _get_json(self, path: str, params) -> Any:
        r = await self._client.get(path, params=params, headers=self._headers(JSON_CONTENT_TYPE))
        await self._check_http(r, path)
        return r.json() if r.content else None

    # ---- login/verify convenience ---------------------------------------
    async def login(self, phone: str, code: str, **fields):
        """POST /api/v6/verify — verify OTP; on success sets ``self.token``.

        Alias for :meth:`verify` that also stores the returned token.
        """
        self.set_token(None)
        user = await self.verify(Phone=phone, Code=code, **fields)
        tok = getattr(user, "Token", "") or ""
        if tok and not getattr(user, "ErrorCode", 0):
            if self.token_provider is not None:
                try:
                    tok = await self.token_provider.login_token(tok, phone=phone)
                except Exception:
                    raise TolegAuthError("Token provider rejected login response") from None
            if not valid_token(tok):
                raise TolegAuthError("Unsupported login credential")
            self.set_token(tok)
        return user

    async def iter_history(
        self, *, page: int = 1, limit: int | None = None,
        search: str | None = None, service: str | None = None,
        max_pages: int | None = None,
    ) -> AsyncIterator[pb.OrderPB]:
        """Yield orders lazily. Stop if pagination is missing or inconsistent."""
        if max_pages is not None and (type(max_pages) is not int or max_pages < 1):
            raise ValueError("max_pages must be a positive integer")
        start = page
        while True:
            result = await self.history_v6(page=page, limit=limit, search=search, service=service)
            meta = result.paginate
            if not result.orders or meta.currentPage not in (0, page):
                return
            for order in result.orders:
                yield order
            if max_pages is not None and page - start + 1 >= max_pages:
                return
            if meta.currentPage != page or page >= meta.lastPage:
                return
            page += 1

    # ===== generated endpoint methods (see scripts/gen_client.py) =========
    async def feedback(self, req=None, **fields):
        """POST /api/v3/feedback  ->  FeedbackPB"""
        msg = _build(pb.FeedbackPB, req, fields)
        return await self._post_proto("/api/v3/feedback", msg, pb.FeedbackPB)

    async def history_v3(self, id: str):
        """GET /api/v3/history/  ->  ?"""
        return await self._get_proto("/api/v3/history/" + str(id), None, None)

    async def notifications(self):
        """GET /api/v3/notifications  ->  NotificationsPB"""
        return await self._get_proto("/api/v3/notifications", None, pb.NotificationsPB)

    async def ags_get_charges(self, apartment_id: str):
        """GET /api/v6/ags/get-charges?apartment_id=  ->  AgsReqPB"""
        return await self._get_proto("/api/v6/ags/get-charges", {"apartment_id": apartment_id}, pb.AgsReqPB)

    async def ags_submit(self, req=None, **fields):
        """POST /api/v6/ags/submit  ->  AgsReqPB"""
        msg = _build(pb.AgsReqPB, req, fields)
        return await self._post_proto("/api/v6/ags/submit", msg, pb.AgsReqPB)

    async def alemtv_card_check(self, card_number: str):
        """GET /api/v6/alemtv/card-check?card_number=  ->  AlemtvReqPB"""
        return await self._get_proto("/api/v6/alemtv/card-check", {"card_number": card_number}, pb.AlemtvReqPB)

    async def alemtv_make_payment_v6(self, req=None, **fields):
        """POST /api/v6/alemtv/make-payment  ->  AlemtvReqPB"""
        msg = _build(pb.AlemtvReqPB, req, fields)
        return await self._post_proto("/api/v6/alemtv/make-payment", msg, pb.AlemtvReqPB)

    async def alemtv_submit_v6(self, req=None, **fields):
        """POST /api/v6/alemtv/submit  ->  AlemtvReqPB"""
        msg = _build(pb.AlemtvReqPB, req, fields)
        return await self._post_proto("/api/v6/alemtv/submit", msg, pb.AlemtvReqPB)

    async def balance(self, service: str, account: str | None = None):
        """GET /api/v6/balance?service=  ->  BalancePB"""
        return await self._get_proto("/api/v6/balance", _query(service=service, account=account), pb.BalancePB)

    async def bm_make_payment(self, req=None, **fields):
        """POST /api/v6/bm/make-payment  ->  BMOrderPB"""
        msg = _build(pb.BMOrderPB, req, fields)
        return await self._post_proto("/api/v6/bm/make-payment", msg, pb.BMOrderPB)

    async def bm_submit(self, req=None, **fields):
        """POST /api/v6/bm/submit  ->  BMOrderPB"""
        msg = _build(pb.BMOrderPB, req, fields)
        return await self._post_proto("/api/v6/bm/submit", msg, pb.BMOrderPB)

    async def bm_tariffs(self):
        """GET /api/v6/bm/tariffs  ->  BMTariffsPB"""
        return await self._get_proto("/api/v6/bm/tariffs", None, pb.BMTariffsPB)

    async def create(self, req=None, **fields):
        """POST /api/v6/create  ->  OrderPB"""
        msg = _build(pb.OrderPB, req, fields)
        return await self._post_proto("/api/v6/create", msg, pb.OrderPB)

    async def device(self, req=None, **fields):
        """POST /api/v6/device  ->  UserPB"""
        msg = _build(pb.UserPB, req, fields)
        return await self._post_proto("/api/v6/device", msg, pb.UserPB)

    async def history_v6(self, *, page: int | None = None, limit: int | None = None, search: str | None = None, service: str | None = None):
        """GET /api/v6/history  ->  OrdersPB"""
        return await self._get_proto("/api/v6/history", _query(page=page, limit=limit, search=search, service=service), pb.OrdersPB)

    async def jet_get_charges(self, apartment_id: str):
        """GET /api/v6/jet/get-charges?apartment_id=  ->  JetReqPB"""
        return await self._get_proto("/api/v6/jet/get-charges", {"apartment_id": apartment_id}, pb.JetReqPB)

    async def jet_submit(self, req=None, **fields):
        """POST /api/v6/jet/submit  ->  JetReqPB"""
        msg = _build(pb.JetReqPB, req, fields)
        return await self._post_proto("/api/v6/jet/submit", msg, pb.JetReqPB)

    async def register(self, req=None, **fields):
        """POST /api/v6/register  ->  UserPB"""
        if req is None:
            fields.setdefault("AppVersion", self.app_version)
        msg = _build(pb.UserPB, req, fields)
        return await self._post_proto("/api/v6/register", msg, pb.UserPB)

    async def saved_numbers_v6(self):
        """GET /api/v6/saved-numbers  ->  SavedNumbersPB"""
        return await self._get_proto("/api/v6/saved-numbers", None, pb.SavedNumbersPB)

    async def saved_numbers_add(self, req=None, **fields):
        """POST /api/v6/saved-numbers/add  ->  SavedNumberPB"""
        msg = _build(pb.SavedNumberPB, req, fields)
        return await self._post_proto("/api/v6/saved-numbers/add", msg, pb.SavedNumberPB)

    async def saved_numbers_delete(self, req=None, **fields):
        """POST /api/v6/saved-numbers/delete  ->  ?"""
        return await self._post_proto("/api/v6/saved-numbers/delete", _asmsg(req), None)

    async def saved_numbers_edit(self, req=None, **fields):
        """POST /api/v6/saved-numbers/edit  ->  SavedNumberPB"""
        msg = _build(pb.SavedNumberPB, req, fields)
        return await self._post_proto("/api/v6/saved-numbers/edit", msg, pb.SavedNumberPB)

    async def saved_numbers_reorder(self, req=None, **fields):
        """POST /api/v6/saved-numbers/reorder  ->  ?"""
        return await self._post_proto("/api/v6/saved-numbers/reorder", _asmsg(req), None)

    async def saved_numbers_verify(self, req=None, **fields):
        """POST /api/v6/saved-numbers/verify  ->  SavedNumberPB"""
        msg = _build(pb.SavedNumberPB, req, fields)
        return await self._post_proto("/api/v6/saved-numbers/verify", msg, pb.SavedNumberPB)

    async def saved_numbers_v6_2(self):
        """GET /api/v6/saved-numbers?home-page=1  ->  SavedNumbersPB"""
        return await self._get_proto("/api/v6/saved-numbers", {"home-page": "1"}, pb.SavedNumbersPB)

    async def sazz_create(self, req=None, **fields):
        """POST /api/v6/sazz/create  ->  SazzOrderPB"""
        msg = _build(pb.SazzOrderPB, req, fields)
        return await self._post_proto("/api/v6/sazz/create", msg, pb.SazzOrderPB)

    async def sazz_plans(self):
        """GET /api/v6/sazz/plans  ->  SazzPlansPB"""
        return await self._get_proto("/api/v6/sazz/plans", None, pb.SazzPlansPB)

    async def sazz_submit(self, req=None, **fields):
        """POST /api/v6/sazz/submit  ->  SazzOrderPB"""
        msg = _build(pb.SazzOrderPB, req, fields)
        return await self._post_proto("/api/v6/sazz/submit", msg, pb.SazzOrderPB)

    async def electricity_balance(self, account: str):
        """GET /api/v7/electricity/balance?account=  ->  ElectricityAccountPB"""
        return await self._get_proto("/api/v7/electricity/balance", {"account": account}, pb.ElectricityAccountPB)

    async def electricity_make_payment(self, req=None, **fields):
        """POST /api/v7/electricity/make-payment  ->  ElectricityOrderPB"""
        msg = _build(pb.ElectricityOrderPB, req, fields)
        return await self._post_proto("/api/v7/electricity/make-payment", msg, pb.ElectricityOrderPB)

    async def electricity_quote(self, account: str, reading_value: str):
        """GET /api/v7/electricity/quote?account=&reading_value=  ->  ElectricityQuotePB"""
        return await self._get_proto("/api/v7/electricity/quote", {"account": account, "reading_value": reading_value}, pb.ElectricityQuotePB)

    async def electricity_submit(self, req=None, **fields):
        """POST /api/v7/electricity/submit  ->  ElectricityOrderPB"""
        msg = _build(pb.ElectricityOrderPB, req, fields)
        return await self._post_proto("/api/v7/electricity/submit", msg, pb.ElectricityOrderPB)

    async def nowca_check(self, phone: str):
        """GET /api/v7/nowca/check?phone=  ->  NowcaCheckPB"""
        return await self._get_proto("/api/v7/nowca/check", {"phone": phone}, pb.NowcaCheckPB)

    async def nowca_make_payment(self, req=None, **fields):
        """POST /api/v7/nowca/make-payment  ->  NowcaOrderPB"""
        msg = _build(pb.NowcaOrderPB, req, fields)
        return await self._post_proto("/api/v7/nowca/make-payment", msg, pb.NowcaOrderPB)

    async def nowca_submit(self, req=None, **fields):
        """POST /api/v7/nowca/submit  ->  NowcaOrderPB"""
        msg = _build(pb.NowcaOrderPB, req, fields)
        return await self._post_proto("/api/v7/nowca/submit", msg, pb.NowcaOrderPB)

    async def nowca_tariffs(self):
        """GET /api/v7/nowca/tariffs  ->  NowcaTariffsPB"""
        return await self._get_proto("/api/v7/nowca/tariffs", None, pb.NowcaTariffsPB)

    async def services(self):
        """GET /api/v8/services  ->  ServicesPB"""
        return await self._get_proto("/api/v8/services", None, pb.ServicesPB)

    async def submit(self, req=None, **fields):
        """POST /api/v6/submit  ->  OrderPB (confirm a generic payment, e.g. TMCell)"""
        msg = _build(pb.OrderPB, req, fields)
        return await self._post_proto("/api/v6/submit", msg, pb.OrderPB)

    async def telecom_balance(self, service: str, account: str | None = None):
        """GET /api/v6/telecom/balance?service=  ->  BalancePB"""
        return await self._get_proto("/api/v6/telecom/balance", _query(service=service, account=account), pb.BalancePB)

    async def telecom_make_payment(self, req=None, **fields):
        """POST /api/v6/telecom/make-payment  ->  OrderPB"""
        msg = _build(pb.OrderPB, req, fields)
        return await self._post_proto("/api/v6/telecom/make-payment", msg, pb.OrderPB)

    async def telecom_submit(self, req=None, **fields):
        """POST /api/v6/telecom/submit  ->  OrderPB"""
        msg = _build(pb.OrderPB, req, fields)
        return await self._post_proto("/api/v6/telecom/submit", msg, pb.OrderPB)

    async def tut_v6(self, req=None, **fields):
        """POST /api/v6/tut  ->  TutOrderPB"""
        msg = _build(pb.TutOrderPB, req, fields)
        return await self._post_proto("/api/v6/tut", msg, pb.TutOrderPB)

    async def tut_v6_2(self, id: str, req=None, **fields):
        """POST /api/v6/tut/  ->  ?"""
        return await self._post_proto("/api/v6/tut/" + str(id), _asmsg(req), None)

    async def tut_config(self):
        """GET /api/v6/tut/config  ->  TutOrderPB"""
        return await self._get_proto("/api/v6/tut/config", None, pb.TutOrderPB)

    async def tut_history(self, *, page: int | None = None, limit: int | None = None):
        """GET /api/v6/tut/history  ->  TutOrdersPB"""
        return await self._get_proto("/api/v6/tut/history", _query(page=page, limit=limit), pb.TutOrdersPB)

    async def tut_submit(self, req=None, **fields):
        """POST /api/v6/tut/submit  ->  TutOrderPB"""
        msg = _build(pb.TutOrderPB, req, fields)
        return await self._post_proto("/api/v6/tut/submit", msg, pb.TutOrderPB)

    async def verify(self, req=None, **fields):
        """POST /api/v6/verify  ->  UserPB"""
        msg = _build(pb.UserPB, req, fields)
        return await self._post_proto("/api/v6/verify", msg, pb.UserPB)

    async def ags_make_payment(self, req=None, **fields):
        """POST /api/v7/ags/make-payment  ->  AgsReqPB"""
        msg = _build(pb.AgsReqPB, req, fields)
        return await self._post_proto("/api/v7/ags/make-payment", msg, pb.AgsReqPB)

    async def alemtv_check(self, account: str):
        """GET /api/v7/alemtv/check?account=  ->  AlemtvReqPB"""
        return await self._get_proto("/api/v7/alemtv/check", {"account": account}, pb.AlemtvReqPB)

    async def alemtv_make_payment_v7(self, req=None, **fields):
        """POST /api/v7/alemtv/make-payment  ->  AlemtvReqPB"""
        msg = _build(pb.AlemtvReqPB, req, fields)
        return await self._post_proto("/api/v7/alemtv/make-payment", msg, pb.AlemtvReqPB)

    async def alemtv_submit_v7(self, req=None, **fields):
        """POST /api/v7/alemtv/submit  ->  AlemtvReqPB"""
        msg = _build(pb.AlemtvReqPB, req, fields)
        return await self._post_proto("/api/v7/alemtv/submit", msg, pb.AlemtvReqPB)

    async def belet_balance_recommendations(self):
        """GET /api/v7/belet-balance/recommendations  ->  BeletBalanceRecommendations"""
        return await self._get_proto("/api/v7/belet-balance/recommendations", None, pb.BeletBalanceRecommendations)

    async def belet_balance_submit(self, req=None, **fields):
        """POST /api/v7/belet-balance/submit  ->  BeletBalanceOrderPB"""
        msg = _build(pb.BeletBalanceOrderPB, req, fields)
        return await self._post_proto("/api/v7/belet-balance/submit", msg, pb.BeletBalanceOrderPB)

    async def belet_balance_top_up(self, req=None, **fields):
        """POST /api/v7/belet-balance/top-up  ->  BeletBalanceOrderPB"""
        msg = _build(pb.BeletBalanceOrderPB, req, fields)
        return await self._post_proto("/api/v7/belet-balance/top-up", msg, pb.BeletBalanceOrderPB)

    async def jet_make_payment(self, req=None, **fields):
        """POST /api/v7/jet/make-payment  ->  JetReqPB"""
        msg = _build(pb.JetReqPB, req, fields)
        return await self._post_proto("/api/v7/jet/make-payment", msg, pb.JetReqPB)

    async def saved_numbers_balances(self, req=None, **fields):
        """POST /api/v8/saved-numbers/balances  ->  SavedNumbersPB"""
        msg = _build(pb.SavedNumbersPB, req, fields)
        return await self._post_proto("/api/v8/saved-numbers/balances", msg, pb.SavedNumbersPB)

    async def qr_cancel_payment(self, body: dict | None = None) -> dict:
        """POST /qrpay/v1/cancel-payment  (JSON)"""
        return await self._post_json("/qrpay/v1/cancel-payment", body or {})

    async def qr_entities(self) -> dict:
        """GET /qrpay/v1/entities  (JSON)"""
        return await self._get_json("/qrpay/v1/entities", None)

    async def qr_feed(self) -> dict:
        """GET /qrpay/v1/feed  (JSON)"""
        return await self._get_json("/qrpay/v1/feed", None)

    async def qr_history(self, *, page: int | None = None) -> dict:
        """GET /qrpay/v1/history  (JSON)"""
        return await self._get_json("/qrpay/v1/history", _query(page=page))

    async def qr_make_payment(self, body: dict | None = None) -> dict:
        """POST /qrpay/v1/make-payment  (JSON)"""
        return await self._post_json("/qrpay/v1/make-payment", body or {})

    async def qr_merchants(self, id: str) -> dict:
        """GET /qrpay/v1/merchants/  (JSON)"""
        return await self._get_json("/qrpay/v1/merchants/" + str(id), None)

    async def qr_partner_applications(self, body: dict | None = None) -> dict:
        """POST /qrpay/v1/partner-applications  (JSON)"""
        return await self._post_json("/qrpay/v1/partner-applications", body or {})

    async def qr_submit(self, body: dict | None = None) -> dict:
        """POST /qrpay/v1/submit  (JSON)"""
        return await self._post_json("/qrpay/v1/submit", body or {})
