from app import create_app

def test_frontend_origin_is_allowed(monkeypatch):
    # monkeypatch - pytest fixture for temporarily changing values
    monkeypatch.setenv("FRONTEND_ORIGIN", "http://localhost:5170")

    # Create the client after setting the environment variable because 
    # create_app() reads FRONTEND_ORIGIN when it configures CORS. 
    # So can't use 'client' fixture
    client = create_app().test_client()

    response = client.get(
        "/api/health",
        headers={"Origin": "http://localhost:5170"},
    )

    # Confirm the frontend is allowed by CORS
    assert response.headers["Access-Control-Allow-Origin"] == (
        "http://localhost:5170"
    )

def test_frontend_origin_is_not_allowed(monkeypatch):
    monkeypatch.setenv("FRONTEND_ORIGIN", "http://localhost:5170")
    client = create_app().test_client()

    response = client.get(
        "/api/health",
        headers={"Origin": "https://www.example.com"},
    )

    assert response.headers.get("Access-Control-Allow-Origin") is None
