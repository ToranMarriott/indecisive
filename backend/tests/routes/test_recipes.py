import routes.recipes as recipes_route


def mock_get_recipe_by_id(monkeypatch, body, status):
    received_ids = []

    def get_recipe(recipe_id):
        received_ids.append(recipe_id)
        return body, status

    monkeypatch.setattr(recipes_route, "get_recipe_by_id", get_recipe)
    return received_ids


def test_get_recipe_details_route_passes_id_to_service(client, monkeypatch):
    recipe = {
        "id": "123",
        "name": "Tomato Pasta",
        "category": "Pasta",
        "country": "Italy",
        "thumbnail": "https://example.com/tomato-pasta.jpg",
        "instructions": "Boil the pasta.\r\nAdd the sauce.",
        "ingredients": [
            {"name": "Pasta", "measure": "200g"},
            {"name": "Tomatoes", "measure": "2"},
        ],
        "tags": ["Vegetarian"],
        "youtubeUrl": None,
        "sourceUrl": None,
    }

    received_ids = mock_get_recipe_by_id(monkeypatch, recipe, 200)

    response = client.get("/api/recipes/123")

    assert response.status_code == 200
    assert response.json == recipe
    assert received_ids == ["123"]


def test_get_recipe_details_returns_404_for_unknown_id(client, monkeypatch):
    error = {
        "error": {
            "code": "RECIPE_NOT_FOUND",
            "message": "No recipe found with id 999.",
        }
    }

    received_ids = mock_get_recipe_by_id(monkeypatch, error, 404)

    response = client.get("/api/recipes/999")

    assert response.status_code == 404
    assert response.json == error
    assert received_ids == ["999"]


def test_get_recipe_details_returns_502_when_recipe_api_fails(client, monkeypatch):
    error = {
        "error": {
            "code": "UPSTREAM_ERROR",
            "message": "The recipe service is currently unavailable. Please try again later.",
        }
    }

    received_ids = mock_get_recipe_by_id(monkeypatch, error, 502)

    response = client.get("/api/recipes/123")

    assert response.status_code == 502
    assert response.json == error
    assert received_ids == ["123"]
