import pytest
import requests
from unittest.mock import patch

from services import recipe_api
from services.recipe_api import get_recipe_by_id, get_recipes_by_category


class Test_Get_Recipe_By_Id:
    def test_get_recipe_by_id(self, monkeypatch):
        monkeypatch.setenv("THEMEALDB_API_KEY", "1")

        meal = {
            "idMeal": "12345",
            "strMeal": "Tomato Pasta",
            "strCategory": "Pasta",
            "strCountry": "Italy",
            "strMealThumb": "https://example.com/tomato-pasta.jpg",
            "strInstructions": "Boil the pasta.\r\nAdd the sauce.",
            "strIngredient1": "Pasta",
            "strMeasure1": "200g",
            "strIngredient2": "Tomatoes",
            "strMeasure2": "2",
            "strIngredient3": "",
            "strMeasure3": "",
            "strTags": "Vegetarian, Quick",
            "strYoutube": None,
            "strSource": None,
        }

        # Replace HTTP call with mock
        with patch("services.recipe_api.requests.get") as get_mock:
            # Fake response
            response_mock = get_mock.return_value
            response_mock.json.return_value = {"meals": [meal]}

            body, status = get_recipe_by_id("12345")

        assert status == 200
        assert body == {
            "id": "12345",
            "name": "Tomato Pasta",
            "category": "Pasta",
            "country": "Italy",
            "thumbnail": "https://example.com/tomato-pasta.jpg",
            "instructions": "Boil the pasta.\r\nAdd the sauce.",
            "ingredients": [
                {"name": "Pasta", "measure": "200g"},
                {"name": "Tomatoes", "measure": "2"},
            ],
            "tags": ["Vegetarian", "Quick"],
            "youtubeUrl": None,
            "sourceUrl": None,
        }
        get_mock.assert_called_once_with(
            "https://www.themealdb.com/api/json/v1/1/lookup.php", 
            params={"i": "12345"}, 
            timeout=5,
            )

    def test_get_recipe_with_invalid_id(self):
        with patch("services.recipe_api.requests.get") as get_mock:
            body, status = get_recipe_by_id("abcd")

        assert status == 400
        assert body == {
            "error": {
                "code": "INVALID_RECIPE_ID",
                "message": "The recipe id must be numeric.",
            }
        }
        get_mock.assert_not_called()

    def test_get_recipe_by_id_returns_not_found(self, monkeypatch):
        monkeypatch.setenv("THEMEALDB_API_KEY", "1")

        with patch("services.recipe_api.requests.get") as get_mock:
            response_mock = get_mock.return_value
            response_mock.status_code = 200
            response_mock.json.return_value = {"meals": None}

            body, status = get_recipe_by_id("00000")

        assert status == 404
        assert body == {
            "error": {
                "code": "RECIPE_NOT_FOUND",
                "message": "No recipe found with id 00000.",
            }
        }

    def test_get_recipe_by_id_handles_timeout(self, monkeypatch):
        monkeypatch.setenv("THEMEALDB_API_KEY", "1")

        with patch("services.recipe_api.requests.get") as get_mock:
            get_mock.side_effect = requests.Timeout("Timed out")

            body, status = get_recipe_by_id("12345")

        assert status == 502
        assert body == {
            "error": {
                "code": "UPSTREAM_ERROR",
                "message": "The recipe service is currently unavailable. Please try again later.",
            }
        }

    def test_missing_meals_field_is_upstream_error(self, monkeypatch):
        monkeypatch.setenv("THEMEALDB_API_KEY", "1")

        with patch("services.recipe_api.requests.get") as get_mock:
            get_mock.return_value.json.return_value = {}
            body, status = get_recipe_by_id("12345")

        assert status == 502
        assert body["error"]["code"] == "UPSTREAM_ERROR"

    def test_rate_limit_is_upstream_error(self, monkeypatch):
        monkeypatch.setenv("THEMEALDB_API_KEY", "1")

        with patch("services.recipe_api.requests.get") as get_mock:
            get_mock.return_value.status_code = 429
            body, status = get_recipe_by_id("12345")

        assert status == 502
        assert body["error"]["code"] == "UPSTREAM_ERROR"
        get_mock.return_value.json.assert_not_called()

class Test_Get_Recipes_By_Category:
    @pytest.fixture(autouse=True)
    def empty_category_cache(self, monkeypatch):
        # Give each test a fresh cache so test order does not matter.
        monkeypatch.setattr(recipe_api, "category_cache", {}, raising=False)

    def test_get_recipes_by_category(self, monkeypatch):
        monkeypatch.setenv("THEMEALDB_API_KEY", "1")

        meal = {
            "idMeal": "12345",
            "strMeal": "Tomato Pasta",
            "strMealThumb": "https://example.com/tomato-pasta.jpg",
            "strCountry": "Italy",
        }

        with patch("services.recipe_api.requests.get") as get_mock:
            response_mock = get_mock.return_value
            response_mock.json.return_value = {"meals": [meal]}

            body, status = get_recipes_by_category("Pasta")

        assert status == 200
        assert body == {
            "recipes": [
                {
                    "id": "12345",
                    "name": "Tomato Pasta",
                    "category": "Pasta",
                    "country": "Italy",
                    "thumbnail": "https://example.com/tomato-pasta.jpg",
                }
            ]
        }
        get_mock.assert_called_once_with(
            "https://www.themealdb.com/api/json/v1/1/filter.php",
            params={"c": "Pasta"},
            timeout=5,
        )

    def test_no_matches_returns_empty_collection(self, monkeypatch):
        monkeypatch.setenv("THEMEALDB_API_KEY", "1")

        with patch("services.recipe_api.requests.get") as get_mock:
            get_mock.return_value.json.return_value = {"meals": None}
            body, status = get_recipes_by_category("Pasta")

        assert status == 200
        assert body == {"recipes": []}

    def test_missing_meals_field_is_upstream_error(self, monkeypatch):
        monkeypatch.setenv("THEMEALDB_API_KEY", "1")

        with patch("services.recipe_api.requests.get") as get_mock:
            get_mock.return_value.json.return_value = {}
            body, status = get_recipes_by_category("Pasta")

        assert status == 502
        assert body["error"]["code"] == "UPSTREAM_ERROR"

    def test_malformed_meals_is_upstream_error(self, monkeypatch):
        monkeypatch.setenv("THEMEALDB_API_KEY", "1")

        with patch("services.recipe_api.requests.get") as get_mock:
            get_mock.return_value.json.return_value = {"meals": "not a list"}
            body, status = get_recipes_by_category("Pasta")

        assert status == 502
        assert body["error"]["code"] == "UPSTREAM_ERROR"

    def test_timeout_is_upstream_error(self, monkeypatch):
        monkeypatch.setenv("THEMEALDB_API_KEY", "1")

        with patch("services.recipe_api.requests.get") as get_mock:
            get_mock.side_effect = requests.Timeout("Timed out")
            body, status = get_recipes_by_category("Pasta")

        assert status == 502
        assert body["error"]["code"] == "UPSTREAM_ERROR"

    def test_http_error_is_upstream_error(self, monkeypatch):
        monkeypatch.setenv("THEMEALDB_API_KEY", "1")

        with patch("services.recipe_api.requests.get") as get_mock:
            get_mock.return_value.raise_for_status.side_effect = requests.HTTPError(
                "Provider error"
            )
            body, status = get_recipes_by_category("Pasta")

        assert status == 502
        assert body["error"]["code"] == "UPSTREAM_ERROR"

    def test_rate_limit_is_upstream_error(self, monkeypatch):
        monkeypatch.setenv("THEMEALDB_API_KEY", "1")

        with patch("services.recipe_api.requests.get") as get_mock:
            get_mock.return_value.status_code = 429
            body, status = get_recipes_by_category("Pasta")

        assert status == 502
        assert body["error"]["code"] == "UPSTREAM_ERROR"
        get_mock.return_value.json.assert_not_called()

    def test_reuses_a_recent_category_result(self, monkeypatch):
        monkeypatch.setenv("THEMEALDB_API_KEY", "1")
        meal = {
            "idMeal": "12345",
            "strMeal": "Tomato Pasta",
            "strMealThumb": "https://example.com/tomato-pasta.jpg",
            "strCountry": "Italy",
        }

        with patch("services.recipe_api.requests.get") as get_mock:
            get_mock.return_value.json.return_value = {"meals": [meal]}
            first_body, first_status = get_recipes_by_category("Pasta")
            first_body["recipes"][0]["name"] = "Changed by caller"
            second_body, second_status = get_recipes_by_category("Pasta")

        assert first_status == second_status == 200
        assert second_body["recipes"][0]["name"] == "Tomato Pasta"
        assert get_mock.call_count == 1

    def test_refreshes_an_expired_category_result(self, monkeypatch):
        monkeypatch.setenv("THEMEALDB_API_KEY", "1")
        times = iter([100, 701])
        monkeypatch.setattr(recipe_api, "monotonic", lambda: next(times), raising=False)

        with patch("services.recipe_api.requests.get") as get_mock:
            get_mock.return_value.json.side_effect = [
                {"meals": None},
                {"meals": [{
                    "idMeal": "12345",
                    "strMeal": "Tomato Pasta",
                    "strMealThumb": "https://example.com/tomato-pasta.jpg",
                    "strCountry": "Italy",
                }]},
            ]
            first_body, _ = get_recipes_by_category("Pasta")
            second_body, _ = get_recipes_by_category("Pasta")

        assert first_body == {"recipes": []}
        assert len(second_body["recipes"]) == 1
        assert get_mock.call_count == 2

    def test_does_not_cache_provider_errors(self, monkeypatch):
        monkeypatch.setenv("THEMEALDB_API_KEY", "1")

        with patch("services.recipe_api.requests.get") as get_mock:
            get_mock.side_effect = [
                requests.Timeout("Timed out"),
                get_mock.return_value,
            ]
            get_mock.return_value.json.return_value = {"meals": None}
            _, first_status = get_recipes_by_category("Pasta")
            second_body, second_status = get_recipes_by_category("Pasta")

        assert first_status == 502
        assert second_status == 200
        assert second_body == {"recipes": []}
        assert get_mock.call_count == 2
