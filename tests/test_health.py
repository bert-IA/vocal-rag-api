def test_health(client):  # pytest injecte automatiquement la fixture
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
