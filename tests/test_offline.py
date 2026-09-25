"""Offline tests: exercise the whole client (serialize -> request -> parse)
against an in-process httpx MockTransport. No network needed."""
from __future__ import annotations

import httpx
import pytest

from toleg import TolegClient, pb


def make_client(handler, **kw) -> TolegClient:
    return TolegClient(transport=httpx.MockTransport(handler), **kw)


@pytest.mark.asyncio
async def test_register_roundtrip_and_headers():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["path"] = request.url.path
        captured["ct"] = request.headers.get("content-type")
        captured["auth"] = request.headers.get("authorization")
        captured["lang"] = request.headers.get("lang")
        captured["device"] = request.headers.get("deviceId")
        # decode the protobuf request body
        req = pb.UserPB()
        req.ParseFromString(request.content)
        captured["phone"] = req.Phone
        # respond with a UserPB carrying a token
        resp = pb.UserPB(Phone=req.Phone, Token="tok-123", RegistrationCooldown=60)
        return httpx.Response(200, content=resp.SerializeToString(),
                              headers={"content-type": "application/x-protobuf"})

    async with make_client(handler, device_id="dev-abc", locale="tk") as api:
        user = await api.register(Phone="+99361234567", Os="android", Locale="tk")

    assert captured["path"] == "/api/v6/register"
    assert captured["ct"] == "application/x-protobuf"
    assert captured["lang"] == "tk"          # app sends a `lang` header
    assert captured["device"] is None        # ... and NO deviceId header
    assert captured["auth"] is None  # no token yet
    assert captured["phone"] == "+99361234567"
    assert user.Token == "tok-123"
    assert user.RegistrationCooldown == 60


@pytest.mark.asyncio
async def test_login_sets_bearer_token():
    seen_auth = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_auth.append(request.headers.get("authorization"))
        if request.url.path == "/api/v6/verify":
            resp = pb.UserPB(Token="JWT.abc.def")
            return httpx.Response(200, content=resp.SerializeToString())
        # subsequent authed call
        resp = pb.BalancePB(amount="12.50", currency="TMT")
        return httpx.Response(200, content=resp.SerializeToString())

    async with make_client(handler) as api:
        user = await api.login(phone="+99361234567", code="1234")
        assert user.Token == "JWT.abc.def"
        assert api.token == "JWT.abc.def"
        bal = await api.balance(service="telecom")

    assert bal.amount == "12.50"
    # first call (verify) had no auth; second (balance) carried the bearer
    assert seen_auth[0] is None
    assert seen_auth[1] == "Bearer JWT.abc.def"


@pytest.mark.asyncio
async def test_get_query_params():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["path"] = request.url.path
        captured["query"] = dict(request.url.params)
        return httpx.Response(200, content=pb.BalancePB(amount="0").SerializeToString())

    async with make_client(handler, token="t") as api:
        await api.balance(service="alemtv")

    assert captured["path"] == "/api/v6/balance"
    assert captured["query"] == {"service": "alemtv"}


@pytest.mark.asyncio
async def test_qrpay_json_transport():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["path"] = request.url.path
        captured["ct"] = request.headers.get("content-type")
        return httpx.Response(200, json={"items": [], "ok": True})

    async with make_client(handler, token="t") as api:
        out = await api.qr_history()

    assert captured["path"] == "/qrpay/v1/history"
    assert captured["ct"] == "application/json"
    assert out == {"items": [], "ok": True}


@pytest.mark.asyncio
async def test_http_error_raised():
    from toleg import TolegHTTPError

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, content=b"unauthorized")

    async with make_client(handler) as api:
        with pytest.raises(TolegHTTPError) as ei:
            await api.services()
    assert ei.value.status_code == 401


@pytest.mark.asyncio
async def test_error_code_raises_when_enabled():
    from toleg import TolegAPIError

    def handler(request: httpx.Request) -> httpx.Response:
        resp = pb.OrderPB(errorCode=42, msgTitle="Nope", msg="bad")
        return httpx.Response(200, content=resp.SerializeToString())

    async with make_client(handler, token="t", raise_on_error_code=True) as api:
        with pytest.raises(TolegAPIError) as ei:
            await api.create(amount=100)
    assert ei.value.error_code == 42
