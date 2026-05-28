def test_health(client):  # pytest injecte automatiquement la fixture
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
