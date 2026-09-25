"""Tests for the on-disk session store."""
from __future__ import annotations

from toleg import Session


def test_session_roundtrip(tmp_path):
    p = tmp_path / "sess.json"
    Session(phone="+99361234567", device_id="dev-1", token="tok-abc").save(str(p))

    loaded = Session.load(str(p))
    assert loaded is not None
    assert loaded.phone == "+99361234567"
    assert loaded.device_id == "dev-1"
    assert loaded.token == "tok-abc"
    assert loaded.created_at > 0
    assert loaded.age_seconds >= 0


def test_session_missing_file(tmp_path):
    assert Session.load(str(tmp_path / "nope.json")) is None


def test_session_ignores_incomplete(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text('{"token": "x"}', encoding="utf-8")  # no phone/device_id
    assert Session.load(str(p)) is None
