from app.core.security import get_password_hash, verify_password


def test_hash_and_verify_password():
    hashed = get_password_hash('secret123')
    assert hashed != 'secret123'
    assert verify_password('secret123', hashed) is True
