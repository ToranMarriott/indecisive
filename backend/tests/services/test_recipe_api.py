import pytest
import requests
from unittest.mock import patch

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

class Test_Get_Recipes_By_Category:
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
        