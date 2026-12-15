def test_health(client):
    response = client.get("/api/health")

    # Check status and body
    assert response.status_code == 200
    assert response.json == {"status": "ok"}
