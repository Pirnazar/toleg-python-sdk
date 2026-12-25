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


@pytest.mark.asyncio
async def test_version_catalog_and_safe_debug(capsys):
    versions = []

    def handler(request):
        if request.url.path == "/api/v8/services":
            assert request.method == "GET"
            msg = pb.ServicesPB(additional=["synthetic-service"])
        else:
            assert request.url.path == "/api/v6/register"
            versions.append(pb.UserPB.FromString(request.content).AppVersion)
            msg = pb.UserPB(Token="hidden-response")
        return httpx.Response(200, content=msg.SerializeToString())

    async with make_client(handler, debug=True, token="hidden-header") as api:
        await api.register(Phone="synthetic")
        await api.register(Phone="synthetic", AppVersion="override")
        assert list((await api.services()).additional) == ["synthetic-service"]
    assert versions == ["2.15.7", "override"]
    log = capsys.readouterr().out
    assert "200" in log
    assert "hidden-" not in log and "synthetic" not in log


@pytest.mark.parametrize("method,params,result", [
    ("nowca_check", {"phone": "sample"}, pb.NowcaCheckPB),
    ("nowca_tariffs", {}, pb.NowcaTariffsPB),
    ("electricity_balance", {"account": "sample"}, pb.ElectricityAccountPB),
    ("electricity_quote", {"account": "sample", "reading_value": "123"}, pb.ElectricityQuotePB),
    ("nowca_make_payment", {"tariffId": 1}, pb.NowcaOrderPB),
    ("nowca_submit", {"orderId": 1}, pb.NowcaOrderPB),
    ("electricity_make_payment", {"readingValue": 1}, pb.ElectricityOrderPB),
    ("electricity_submit", {"orderId": 1}, pb.ElectricityOrderPB),
])
async def test_new_services(method, params, result):
    def handler(request):
        group, action = method.split("_", 1)
        assert request.url.path == f"/api/v7/{group}/{action.replace('_', '-')}"
        if action in ("make_payment", "submit"):
            assert request.method == "POST"
            assert result.FromString(request.content) == result(**params)
        else:
            assert request.method == "GET"
            assert dict(request.url.params) == params
        return httpx.Response(200, content=result(msg="sample").SerializeToString())

    async with make_client(handler) as api:
        assert await getattr(api, method)(**params) == result(msg="sample")


async def test_user_error_in_success_response():
    from toleg import TolegAPIError

    def handler(request):
        msg = pb.UserPB(ErrorCode=9, Msg="failed", Token="unused")
        return httpx.Response(200, content=msg.SerializeToString())

    async with make_client(handler) as api:
        await api.login("sample", "sample")
        assert api.token is None
        api.raise_on_error_code = True
        with pytest.raises(TolegAPIError) as exc:
            await api.register()
        assert exc.value.error_code == 9


async def test_app_headers_both_transports(tmp_path):
    from toleg import Session

    path = tmp_path / "session.json"
    Session("sample", "installation", "sample-token").save(path)
    before = path.read_bytes()
    seen = []

    def handler(request):
        seen.append(request.url.path)
        for key, value in {
            "X-Install-Id": "installation", "X-App-Os": "android",
            "X-App-Version": "2.15.7", "X-Device-Model": "Python SDK",
        }.items():
            assert request.headers.get_list(key) == [value]
        assert "deviceId" not in request.headers
        if request.url.path.startswith("/qrpay/"):
            return httpx.Response(200, json={})
        return httpx.Response(200, content=b"")

    async with TolegClient.from_session(path, transport=httpx.MockTransport(handler)) as api:
        await api.balance(service="tmcell", account="")
        await api.history_v6(page=1, limit=1)
        await api.qr_history()
    assert len(seen) == 3
    assert path.read_bytes() == before


async def test_install_id_lifetime_and_header_overrides():
    from uuid import UUID
    ids = []

    def handler(request):
        ids.append(UUID(request.headers["X-Install-Id"]))
        assert request.headers.get_list("X-App-Version") == ["custom"]
        assert request.headers["X-App-Os"] == "test"
        assert request.headers["X-Device-Model"] == "test-client"
        return httpx.Response(200, content=b"")

    async with make_client(handler, os_name="test", device_model="test-client",
                           extra_headers={"X-App-Version": "custom"}) as api:
        await api.services()
        await api.services()
    assert ids[0] == ids[1] and ids[0].version == 4


async def test_android_model_from_saved_session(tmp_path):
    from toleg import Session

    path = tmp_path / "test.json"
    Session("sample", "installation", "synthetic").save(path)

    def handler(request):
        assert request.headers.get_list("X-Device-Model") == ["Example MyPhone AB123, Android 16"]
        assert request.headers["X-Install-Id"] == "installation"
        return httpx.Response(200, content=b"")

    async with TolegClient.from_session(
        path, device_manufacturer="Example", device_name="My Phone", device_model="AB-123",
        android_release="16", transport=httpx.MockTransport(handler),
    ) as client:
        await client.balance(service="tmcell", account="")
        await client.history_v6(page=1, limit=1)
    with pytest.raises(ValueError):
        TolegClient(device_manufacturer="Example", android_release="16")
