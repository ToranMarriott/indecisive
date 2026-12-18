from unittest.mock import Mock
import pytest


def create_recipes(num):
    mock_recipes = ([], 200)
    for i in range(num):
        mock_recipes[0].append(
            {
                "id": i + 1,
                "name": f"Recipe {i + 1}",
                "category": "Beef",
                "country": "Algeria",
                "thumbnail": "https://www.example.com/example-img",
            }
        )
    return mock_recipes


def test_get_recipes_returns_max_20_recipes_by_default(monkeypatch, client):
    mock_recipes = create_recipes(20)
    mock_fetch = Mock(return_value=mock_recipes)
    monkeypatch.setattr("routes.recipes.get_recipes", mock_fetch)
    response = client.get("/api/recipes")
    body = response.get_json()
    status = response.status_code
    assert len(body["recipes"]) == 20
    assert status == 200
    mock_fetch.assert_called_once_with(20)


def test_a_request_with_a_limit_of_5_calls_the_service_with_5(monkeypatch, client):
    mock_recipes = create_recipes(5)
    mock_fetch = Mock(return_value=mock_recipes)
    monkeypatch.setattr("routes.recipes.get_recipes", mock_fetch)
    response = client.get("/api/recipes?limit=5")
    body = response.get_json()
    status = response.status_code
    assert len(body["recipes"]) == 5
    assert status == 200
    mock_fetch.assert_called_once_with(5)


def test_a_successful_request_returns_the_expected_JSON_and_a_200_status(
    monkeypatch, client
):
    mock_recipes = create_recipes(1)
    mock_fetch = Mock(return_value=mock_recipes)
    monkeypatch.setattr("routes.recipes.get_recipes", mock_fetch)
    response = client.get("/api/recipes?limit=1")
    body = response.get_json()
    status = response.status_code
    assert body == {
        "recipes": [
            {
                "id": 1,
                "name": "Recipe 1",
                "category": "Beef",
                "country": "Algeria",
                "thumbnail": "https://www.example.com/example-img",
            }
        ]
    }
    assert status == 200
    mock_fetch.assert_called_once_with(1)


def test_an_upstream_failure_returns_the_error_JSON_and_status(monkeypatch, client):
    mock_error = (
        {
            "error": {
                "code": "UPSTREAM_ERROR",
                "message": "The recipe service is currently unavailable.",
            }
        },
        502,
    )
    mock_fetch = Mock(return_value=mock_error)
    monkeypatch.setattr("routes.recipes.get_recipes", mock_fetch)
    response = client.get("/api/recipes")
    body = response.get_json()
    status = response.status_code
    assert body == {
        "error": {
            "code": "UPSTREAM_ERROR",
            "message": "The recipe service is currently unavailable.",
        }
    }
    assert status == 502


@pytest.mark.parametrize("limit", ["abc", 2.5, 0, -5])
def test_invalid_limit_args_return_400(monkeypatch, client, limit):
    mock_recipes = create_recipes(5)
    mock_fetch = Mock(return_value=mock_recipes)
    monkeypatch.setattr("routes.recipes.get_recipes", mock_fetch)
    response = client.get(f"/api/recipes?limit={limit}")
    status = response.status_code
    assert status == 400
    mock_fetch.assert_not_called()
