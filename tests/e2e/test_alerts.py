def test_alerts_crud(client):
    auth = client.post('/api/v1/auth/register', json={'email': 'alerts@example.com', 'password': 'secret123'})
    token = auth.json()['accessToken']
    headers = {'Authorization': f'Bearer {token}'}

    create = client.post('/api/v1/alerts', json={'name': 'Keyword', 'rule_value': 'python'}, headers=headers)
    assert create.status_code == 200
    alert_id = create.json()['id']

    list_res = client.get('/api/v1/alerts', headers=headers)
    assert list_res.status_code == 200
    assert len(list_res.json()['items']) >= 1

    patch = client.patch(f'/api/v1/alerts/{alert_id}', json={'is_active': False}, headers=headers)
    assert patch.status_code == 200
    assert patch.json()['is_active'] is False
