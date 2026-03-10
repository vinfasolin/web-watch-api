def test_update_profile(client):
    auth = client.post('/api/v1/auth/register', json={'email': 'profile@example.com', 'password': 'secret123'})
    token = auth.json()['accessToken']
    response = client.patch('/api/v1/users/me', json={'name': 'Updated'}, headers={'Authorization': f'Bearer {token}'})
    assert response.status_code == 200
    assert response.json()['name'] == 'Updated'
