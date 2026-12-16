import os
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")   # Load env variables

def get_recipe_by_id(recipe_id):
    api_key = os.getenv("THEMEALDB_API_KEY")
    if not api_key:
        raise ValueError("THEMEALDB_API_KEY not set")

    # Free key uses "v1", paid "v2"
    if api_key == "1":
        version = "v1"
    else:
        version = "v2"
    url = f"https://www.themealdb.com/api/json/{version}/{api_key}/lookup.php"

    response = requests.get(url, params={"i": recipe_id}, timeout=5)
    response.raise_for_status() # Raises error if ther is one

    meal = response.json()["meals"][0] # TheMealDB meals list
    # Ingredient splitting
    ingredients = []
    for num in range(1, 21):
        name = (meal.get(f"strIngredient{num}") or "").strip()
        measure = (meal.get(f"strMeasure{num}") or "").strip()

        if name != "":
            ingredients.append({"name": name, "measure": measure})

    recipe = {
        "id": meal["idMeal"],
        "name": meal["strMeal"],
        "category": meal["strCategory"],
        "country": meal["strCountry"],
        "thumbnail": meal["strMealThumb"],
        "instructions": meal["strInstructions"],
        "ingredients": ingredients,
        "tags": [
            tag.strip() for tag in (meal.get("strTags") or "").split(",") if tag.strip() != ""
        ],
        "youtubeUrl": meal.get("strYoutube") or None,
        "sourceUrl": meal.get("strSource") or None
    }

    print(recipe)

    return recipe
