def test_forgot_password_returns_ok(client):
    response = client.post('/api/v1/auth/forgot-password', json={'email': 'nobody@example.com'})
    assert response.status_code == 200
    assert response.json()['ok'] is True
