def test_register_login_and_me(client):
    register = client.post('/api/v1/auth/register', json={'email': 'test@example.com', 'password': 'secret123', 'name': 'Test'})
    assert register.status_code == 200
    data = register.json()
    token = data['accessToken']

    login = client.post('/api/v1/auth/login', json={'email': 'test@example.com', 'password': 'secret123'})
    assert login.status_code == 200

    me = client.get('/api/v1/auth/me', headers={'Authorization': f'Bearer {token}'})
    assert me.status_code == 200
    assert me.json()['email'] == 'test@example.com'
