from unittest.mock import patch
from services.recipe_api import get_recipe_by_id

def test_get_recipe_by_id(monkeypatch):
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

        recipe = get_recipe_by_id("12345")

    assert recipe["id"] == "12345"
    assert recipe["name"] == "Tomato Pasta"
    assert recipe["category"] == "Pasta"
    assert recipe["country"] == "Italy"
    assert recipe["thumbnail"] == "https://example.com/tomato-pasta.jpg"
    assert recipe["instructions"] == "Boil the pasta.\r\nAdd the sauce."
    assert recipe["ingredients"] == [
        {"name": "Pasta", "measure": "200g"},
        {"name": "Tomatoes", "measure": "2"}
    ]
    assert recipe["tags"] == ["Vegetarian", "Quick"]
    assert recipe["youtubeUrl"] is None
    assert recipe["sourceUrl"] is None

    get_mock.assert_called_once_with(
        "https://www.themealdb.com/api/json/v1/1/lookup.php", 
        params={"i": "12345"}, 
        timeout=5,
        )

# id	idMeal
# name	strMeal
# category	strCategory
# country	strCountry
# thumbnail	strMealThumb
# instructions	strInstructions
# ingredients	strIngredient1–20 + strMeasure1–20, paired, empty ones removed
# tags	strTags split on ,
# youtubeUrl	strYoutube (empty → null)
# sourceUrl	strSource (empty → null)