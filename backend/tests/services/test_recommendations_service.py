from unittest.mock import patch

import pytest
import requests

import services.recommendations as service
from services.recipe_filters import (
    get_area_names,
    get_category_names,
    get_recipe_ids_by_area,
)


def recipe(recipe_id, category):
    return {
        "id": recipe_id,
        "name": f"Recipe {recipe_id}",
        "category": category,
        "country": "Somewhere",
        "thumbnail": f"https://example.com/{recipe_id}.jpg",
    }


RECIPES = {"1": recipe("1", "Chicken"), "2": recipe("2", "Seafood"), "3": recipe("3", "Beef")}


# recommend()

def test_recommend_with_no_filters_returns_all():
    result = service.recommend({"categories": [], "areas": []}, RECIPES, None)

    assert [r["id"] for r in result] == ["1", "2", "3"]


def test_recommend_combines_or_within_and_between():
    answers = {"categories": ["Chicken", "Seafood"], "areas": ["Italian"]}

    result = service.recommend(answers, RECIPES, {"2", "3"})

    assert [r["id"] for r in result] == ["2"]


def test_recommend_no_match_returns_empty():
    answers = {"categories": ["Beef"], "areas": ["French"]}

    assert service.recommend(answers, RECIPES, {"1"}) == []


# load_catalogue()

@pytest.fixture(autouse=True)
def reset_catalogue():
    service.clear_catalogue()
    yield
    service.clear_catalogue()


def test_load_catalogue_builds_and_caches(monkeypatch):
    calls = []

    def fake_by_category(category):
        calls.append(category)
        return {"recipes": [recipe(category[0], category)]}, 200

    monkeypatch.setattr(service, "get_category_names", lambda: (["Beef", "Chicken"], 200))
    monkeypatch.setattr(service, "get_area_names", lambda: (["Italian"], 200))
    monkeypatch.setattr(service, "get_recipes_by_category", fake_by_category)

    catalogue, status = service.load_catalogue()
    service.load_catalogue()

    assert status == 200
    assert catalogue["categories"] == ["Beef", "Chicken"]
    assert catalogue["areas"] == ["Italian"]
    assert set(catalogue["recipes"]) == {"B", "C"}
    # Second call used the cache
    assert calls == ["Beef", "Chicken"]


def test_load_catalogue_passes_on_upstream_error(monkeypatch):
    error = ({"error": {"code": "UPSTREAM_ERROR", "message": "down"}}, 502)
    monkeypatch.setattr(service, "get_category_names", lambda: error)

    assert service.load_catalogue() == error
    # A failure is not cached
    assert service._catalogue is None


# recipe_filters (mocked TheMealDB)

def mock_get(payload):
    patcher = patch("services.recipe_filters.requests.get")
    get_mock = patcher.start()
    get_mock.return_value.json.return_value = payload
    return patcher, get_mock


def test_get_category_names(monkeypatch):
    monkeypatch.setenv("THEMEALDB_API_KEY", "1")
    patcher, get_mock = mock_get({"meals": [{"strCategory": "Beef"}, {"strCategory": "Chicken"}]})

    try:
        assert get_category_names() == (["Beef", "Chicken"], 200)
        assert get_mock.call_args.kwargs["timeout"] == 5
    finally:
        patcher.stop()


def test_get_area_names(monkeypatch):
    monkeypatch.setenv("THEMEALDB_API_KEY", "1")
    patcher, _ = mock_get({"meals": [{"strArea": "Italian", "strCountry": "Italy"}]})

    try:
        assert get_area_names() == (["Italian"], 200)
    finally:
        patcher.stop()


def test_get_recipe_ids_by_area(monkeypatch):
    monkeypatch.setenv("THEMEALDB_API_KEY", "1")
    patcher, _ = mock_get({"meals": [{"idMeal": "1"}, {"idMeal": "2"}]})

    try:
        assert get_recipe_ids_by_area("Italian") == ({"1", "2"}, 200)
    finally:
        patcher.stop()


def test_get_recipe_ids_by_area_no_matches(monkeypatch):
    monkeypatch.setenv("THEMEALDB_API_KEY", "1")
    patcher, _ = mock_get({"meals": None})

    try:
        assert get_recipe_ids_by_area("Narnian") == (set(), 200)
    finally:
        patcher.stop()


def test_request_failure_returns_502(monkeypatch):
    monkeypatch.setenv("THEMEALDB_API_KEY", "1")

    with patch("services.recipe_filters.requests.get", side_effect=requests.Timeout):
        body, status = get_recipe_ids_by_area("Italian")

    assert status == 502
    assert body["error"]["code"] == "UPSTREAM_ERROR"
