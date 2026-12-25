"""Offline rotation tests. No device secrets or real session files."""
import asyncio

import httpx
import pytest

from toleg import Session, TolegAuthError, TolegClient, TolegHTTPError, pb


class Provider:
    def __init__(self):
        self.calls = []

    async def login_token(self, value, *, phone):
        if (value, phone) != ("login-envelope", "sample"):
            raise ValueError("sensitive-context")
        return "token-A"

    async def refresh_token(self, metadata, *, current_token):
        self.calls.append((metadata, current_token))
        if metadata != "refresh-envelope":
            raise ValueError("sensitive-context")
        return "token-B"


def catalog(meta="refresh-envelope", status=200):
    return httpx.Response(status, headers={"X-Req-Meta": meta},
                          content=pb.ServicesPB(showQrTab=True).SerializeToString())


async def test_login_then_refresh(capsys):
    seen = []

    def handler(request):
        seen.append(request.headers.get("authorization"))
        if len(seen) == 1:
            user = pb.UserPB(Token="login-envelope")
            return httpx.Response(200, content=user.SerializeToString())
        if len(seen) == 2:
            return catalog()
        return httpx.Response(200, json={})

    provider = Provider()
    async with TolegClient(token_provider=provider, debug=True,
                           transport=httpx.MockTransport(handler)) as api:
        await api.login("sample", "otp")
        assert api.token == "token-A"
        assert (await api.services()).showQrTab
        assert api.meta_seen and api.rotation_status == "updated"
        await api.qr_history()
    assert seen == [None, "Bearer token-A", "Bearer token-B"]
    assert provider.calls == [("refresh-envelope", "token-A")]
    log = capsys.readouterr().out
    assert "envelope" not in log and "token-" not in log


async def test_login_rejection():
    def handler(request):
        return httpx.Response(200, content=pb.UserPB(Token="unknown").SerializeToString())

    async with TolegClient(token="old", token_provider=Provider(),
                           transport=httpx.MockTransport(handler)) as api:
        with pytest.raises(TolegAuthError) as exc:
            await api.login("sample", "otp")
        assert "sensitive-context" not in str(exc.value)
        assert api.token is None


@pytest.mark.parametrize("persist,changed", [(False, False), (True, False), (True, True)])
async def test_session_rotation(tmp_path, persist, changed):
    path = tmp_path / "test.json"
    Session("sample", "device", "token-A").save(path)
    async with TolegClient.from_session(
        path, token_provider=Provider(), persist_rotation=persist,
        transport=httpx.MockTransport(lambda request: catalog()),
    ) as api:
        if changed:
            Session("different", "device", "outside").save(path)
        await api.services()
        assert api.token == "token-B"
        assert api.rotation_status == ("session_changed" if changed else "updated")
    assert Session.load(path).token == ("outside" if changed else "token-B" if persist else "token-A")


@pytest.mark.parametrize("provider,status", [(None, "provider_required"), (Provider(), "rejected")])
async def test_untrusted_header_never_becomes_token(provider, status):
    seen = []

    def handler(request):
        seen.append(request.method)
        return httpx.Response(200, headers={"x-req-meta": "untrusted"}, json={})

    async with TolegClient(token="old", token_provider=provider,
                           transport=httpx.MockTransport(handler)) as api:
        await api.qr_history()
        assert api.token == "old" and api.rotation_status == status
        assert seen == ["GET"]


async def test_late_response_does_not_undo_rotation():
    started, release = asyncio.Event(), asyncio.Event()
    provider = Provider()

    async def handler(request):
        if not started.is_set():
            started.set()
            await release.wait()
            return catalog("late")
        return catalog()

    async with TolegClient(token="token-A", token_provider=provider,
                           transport=httpx.MockTransport(handler)) as api:
        first = asyncio.create_task(api.services())
        await started.wait()
        await api.services()
        release.set()
        await first
        assert api.token == "token-B"
        assert provider.calls == [("refresh-envelope", "token-A")]


async def test_error_response_cannot_rotate():
    provider = Provider()
    async with TolegClient(token="token-A", token_provider=provider,
                           transport=httpx.MockTransport(lambda r: catalog(status=401))) as api:
        with pytest.raises(TolegHTTPError):
            await api.services()
        assert not provider.calls and api.token is None


@pytest.mark.parametrize("options", [{"verify": False}, {"base_url": "https://example.invalid"}])
def test_session_restricts_transport(tmp_path, options):
    path = tmp_path / "session.json"
    Session("sample", "test-device", "token-A").save(path)
    with pytest.raises(TolegAuthError):
        TolegClient.from_session(path, **options)


async def test_invalid_successor_does_not_replace_session(tmp_path):
    class Invalid(Provider):
        async def refresh_token(self, metadata, *, current_token):
            return "bad\r\nheader"

    path = tmp_path / "session.json"
    Session("sample", "test-device", "token-A").save(path)
    async with TolegClient.from_session(
        path, token_provider=Invalid(), persist_rotation=True,
        transport=httpx.MockTransport(lambda request: catalog()),
    ) as api:
        await api.services()
        assert api.rotation_status == "rejected"
        assert api.token == "token-A"
    assert Session.load(path).token == "token-A"
