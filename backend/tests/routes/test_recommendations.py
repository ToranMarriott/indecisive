def test_recommendations(client):
    response = client.post("/api/recommendations",  json={"categories": [], "areas": []})

    # Check status and body
    assert response.status_code == 200
    assert response.json == {"recipes": []}
