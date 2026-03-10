def test_sources_crud(client):
    auth = client.post('/api/v1/auth/register', json={'email': 'src@example.com', 'password': 'secret123'})
    token = auth.json()['accessToken']
    headers = {'Authorization': f'Bearer {token}'}

    create = client.post('/api/v1/sources', json={'name': 'Example', 'url': 'https://example.com', 'type': 'page', 'scrape_mode': 'static_html'}, headers=headers)
    assert create.status_code == 200
    source_id = create.json()['id']

    list_res = client.get('/api/v1/sources', headers=headers)
    assert list_res.status_code == 200
    assert len(list_res.json()['items']) >= 1

    patch = client.patch(f'/api/v1/sources/{source_id}', json={'name': 'Changed'}, headers=headers)
    assert patch.status_code == 200
    assert patch.json()['name'] == 'Changed'

    delete = client.delete(f'/api/v1/sources/{source_id}', headers=headers)
    assert delete.status_code == 200
