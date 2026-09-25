"""Opt-in live tests against the real backend (read-only).

Enabled only when TOLEG_LIVE=1 and a token is supplied, e.g.:
    TOLEG_LIVE=1 TOLEG_TOKEN=... TOLEG_DEVICE_ID=... pytest tests/test_live.py -s

These make real network calls; keep them read-only.
"""
from __future__ import annotations

import os

import pytest

from toleg import TolegClient

pytestmark = pytest.mark.skipif(
    os.environ.get("TOLEG_LIVE") != "1" or not os.environ.get("TOLEG_TOKEN"),
    reason="set TOLEG_LIVE=1 and TOLEG_TOKEN to run live tests",
)


def _client() -> TolegClient:
    return TolegClient(
        token=os.environ["TOLEG_TOKEN"],
        device_id=os.environ.get("TOLEG_DEVICE_ID"),
        base_url=os.environ.get("TOLEG_BASE_URL", "https://ta.belgi.com.tm"),
    )


@pytest.mark.asyncio
async def test_services_live():
    async with _client() as api:
        svc = await api.services()
        assert svc is not None
        print("services:", len(svc.services), "showQrTab:", svc.showQrTab)


@pytest.mark.asyncio
async def test_saved_numbers_live():
    async with _client() as api:
        sn = await api.saved_numbers_v6()
        print("saved numbers:", len(sn.numbers))


@pytest.mark.asyncio
async def test_history_live():
    async with _client() as api:
        h = await api.history_v6()
        print("orders:", len(h.orders))
