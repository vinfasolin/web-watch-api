from app.core.pagination import normalize_take


def test_normalize_take_caps_and_defaults():
    assert normalize_take(None) == 20
    assert normalize_take(999) == 100
    assert normalize_take(0) == 20
