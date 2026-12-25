"""Read-only history, session isolation and regeneration checks."""
import runpy
import subprocess
import sys
from pathlib import Path

import httpx
import pytest

from toleg import Session, TolegClient, TolegHTTPError, pb

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("last,cap,expected", [(2, None, [1, 2]), (2, 1, [1]), (0, None, [1])])
async def test_history_pages(last, cap, expected):
    calls = []

    def handler(request):
        query = dict(request.url.params)
        page = int(query.pop("page"))
        assert query == {"limit": "5", "service": "sample", "search": "a & b"}
        calls.append(page)
        assert page <= 2
        result = pb.OrdersPB(orders=[pb.OrderPB(id=page)])
        if last:
            result.paginate.CopyFrom(pb.Paginate(currentPage=page, lastPage=last))
        return httpx.Response(200, content=result.SerializeToString())

    async with TolegClient(transport=httpx.MockTransport(handler)) as api:
        stream = api.iter_history(limit=5, service="sample", search="a & b", max_pages=cap)
        assert not calls
        assert [order.id async for order in stream] == expected
        assert calls == expected


async def test_repeated_page_stops():
    def handler(request):
        assert int(request.url.params["page"]) <= 2
        result = pb.OrdersPB(orders=[pb.OrderPB(id=10)],
                             paginate=pb.Paginate(currentPage=1, lastPage=4))
        return httpx.Response(200, content=result.SerializeToString())

    async with TolegClient(transport=httpx.MockTransport(handler)) as api:
        assert [o.id async for o in api.iter_history()] == [10]


async def test_history_queries():
    calls = []

    def handler(request):
        calls.append(dict(request.url.params))
        return httpx.Response(200, content=b"{}" if "qrpay" in request.url.path else b"")

    async with TolegClient(transport=httpx.MockTransport(handler)) as api:
        await api.history_v6()
        await api.tut_history(page=2, limit=4)
        await api.qr_history(page=3)
        with pytest.raises(ValueError):
            await api.history_v6(limit=-1)
        with pytest.raises(ValueError):
            await api.qr_history(page=False)
    assert calls == [{}, {"page": "2", "limit": "4"}, {"page": "3"}]


@pytest.mark.parametrize("status,rotate,expected", [(401, False, None), (403, False, "old"),
                                                    (500, False, "old"), (401, True, "new")])
async def test_session_invalidation(status, rotate, expected):
    def handler(request):
        if rotate:
            api.set_token("new")
        return httpx.Response(status)

    async with TolegClient(token="old", transport=httpx.MockTransport(handler)) as api:
        with pytest.raises(TolegHTTPError):
            await api.services()
        assert api.token == expected


def test_history_rejects_different_account(tmp_path):
    load = runpy.run_path(str(ROOT / "scripts/history.py"))["load_session"]
    path = tmp_path / "session.json"
    Session("61234567", "test-device", "sample").save(path)
    assert load("+99361234567", path).token == "sample"
    with pytest.raises(SystemExit):
        load("61234568", path)


def test_generated_methods_match():
    subprocess.run([sys.executable, str(ROOT / "scripts/gen_client.py"), "--check"], check=True)
