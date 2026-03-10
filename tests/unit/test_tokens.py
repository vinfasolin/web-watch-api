from app.core.tokens import create_access_token, decode_token


def test_create_and_decode_access_token():
    token = create_access_token('user-1')
    payload = decode_token(token)
    assert payload['sub'] == 'user-1'
    assert payload['type'] == 'access'
