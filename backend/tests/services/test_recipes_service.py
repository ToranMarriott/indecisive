from unittest.mock import Mock
from services.recipes import get_recipes


def create_recipes(num):
    mock_recipes = ({"categories": [], "areas": [], "recipes": {}}, 200)
    for i in range(num):
        mock_recipes[0]["recipes"][f"{i+1}"] = {"name": f"test-recipe {i + 1}"}
    return mock_recipes


def test_get_recipes_returns_max_20_recipes(monkeypatch):
    mock_recipes = create_recipes(25)
    mock_fetch = Mock(return_value=mock_recipes)
    monkeypatch.setattr("services.recipes.load_catalogue", mock_fetch)
    recipes, status = get_recipes(20)
    assert len(recipes) == 20
    assert status == 200


def test_get_recipes_returns_less_than_20(monkeypatch):
    mock_recipes = create_recipes(15)
    mock_fetch = Mock(return_value=mock_recipes)
    monkeypatch.setattr("services.recipes.load_catalogue", mock_fetch)
    recipes, status = get_recipes(20)
    assert len(recipes) == 15
    assert status == 200


def test_get_recipes_returns_empty_list_when_catalogue_empty(monkeypatch):
    mock_recipes = create_recipes(0)
    mock_fetch = Mock(return_value=mock_recipes)
    monkeypatch.setattr("services.recipes.load_catalogue", mock_fetch)
    recipes, status = get_recipes(20)
    assert len(recipes) == 0
    assert status == 200


def test_get_recipes_returns_error_when_upstream_failure(monkeypatch):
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
    monkeypatch.setattr("services.recipes.load_catalogue", mock_fetch)
    body, status = get_recipes(20)
    assert status == 502
    assert body == mock_error[0]
