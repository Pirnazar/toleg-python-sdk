from toleg import normalize_phone


def test_normalize_phone_variants():
    assert normalize_phone("+993 61 23 45 67") == "61234567"
    assert normalize_phone("61234567") == "61234567"
    assert normalize_phone("99361234567") == "61234567"
    assert normalize_phone("+99361234567") == "61234567"
    assert normalize_phone("  993-61-234567 ") == "61234567"
    # 8-digit local that happens to start with 993 is left as-is (len == 8)
    assert normalize_phone("99312345") == "99312345"
