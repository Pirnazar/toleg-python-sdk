from toleg import normalize_phone


def test_normalize_phone_variants():
    assert normalize_phone("+993 61 23 45 67") == "61234567"
    assert normalize_phone("61234567") == "61234567"
    assert normalize_phone("99361234567") == "61234567"
    assert normalize_phone("+99361234567") == "61234567"
    assert normalize_phone("  993-61-234567 ") == "61234567"
    # 8-digit local that happens to start with 993 is left as-is (len == 8)
    assert normalize_phone("99312345") == "99312345"


def test_android_device_model():
    import pytest
    from toleg import format_device_model

    fields = dict(manufacturer="Example", model="SM-A_12", release="15.1")
    for name in ("", "!!!", "sm a12", "SM-A_12"):
        assert format_device_model(**fields, name=name) == "Example SMA12, Android 15.1"
    assert format_device_model(**fields, name="Test Phone #1") == "Example TestPhone1 SMA12, Android 15.1"
    with pytest.raises(ValueError):
        format_device_model(manufacturer="Invalid\r\nHeader", model="a", release="16")
