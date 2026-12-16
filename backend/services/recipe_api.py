import os
from pathlib import Path

import requests
from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parents[1] / ".env")   # Load env variables


def error_json_response(code, message, status):
    # Create an error in format in api-contracts.md
    body = {
        "error": {
            "code": code,
            "message": message,
        }
    }
    return body, status


def get_recipe_by_id(recipe_id):
    # For invalid ID before calling API
    if not isinstance(recipe_id, str) or not recipe_id.isdigit():
        return error_json_response(
            "INVALID_RECIPE_ID",
            "The recipe id must be numeric.",
            400,
        )

    api_key = os.getenv("THEMEALDB_API_KEY")
    if not api_key:
        return error_json_response(
            "INTERNAL_ERROR",
            "An unexpected server error occured.",
            500,
        )

    # Free key uses "v1", paid "v2"
    if api_key == "1":
        version = "v1"
    else:
        version = "v2"
    url = f"https://www.themealdb.com/api/json/{version}/{api_key}/lookup.php"

    try:
        response = requests.get(
            url,
            params={"i": recipe_id},
            timeout=5,
        )

        response.raise_for_status() # Raises error if ther is one
        data = response.json()

    except (requests.RequestException, ValueError):
        # For upstream errors like: timeouts, connection errors, HTTP errors etc
        return error_json_response(
            "UPSTREAM_ERROR",
            "The recipe service is currently unavailable. Please try again later.",
            502,
        )

    # If API doesn't return a dict containing 'meals'
    if not isinstance(data, dict):
        return error_json_response(
            "UPSTREAM_ERROR",
            "The recipe service is currently unavailable. Please try again later.",
            502,
        )

    meals = data.get("meals")

    if meals is None or meals == []:
        return error_json_response(
            "RECIPE_NOT_FOUND",
            f"No recipe found with id {recipe_id}.",
            404,
        )

    if not isinstance(meals, list) or not isinstance(meals[0], dict):
        return error_json_response(
            "UPSTREAM_ERROR",
            "The recipe service is currently unavailable. Please try again later.",
            502,
        )

    meal = meals[0] # TheMealDB meal
    try:
        ingredients = []

        # Splitting up meal ingredients
        for number in range(1, 21):
            name = (meal.get(f"strIngredient{number}") or "").strip()
            measure = (meal.get(f"strMeasure{number}") or "").strip()

            if name:
                ingredients.append({
                    "name": name,
                    "measure": measure,
                })

        # Split comma-separated tags into a list
        tags = []
        tags_text = meal.get("strTags") or ""

        for tag in tags_text.split(","):
            tag = tag.strip()
            if tag:
                tags.append(tag)

        # Rename DB fields to match api-contracts.md
        recipe = {
            "id": meal["idMeal"],
            "name": meal["strMeal"],
            "category": meal["strCategory"],
            "country": meal["strCountry"],
            "thumbnail": meal["strMealThumb"],
            "instructions": meal["strInstructions"],
            "ingredients": ingredients,
            "tags": tags,
            "youtubeUrl": meal.get("strYoutube") or None,
            "sourceUrl": meal.get("strSource") or None,
        }

    except (KeyError, TypeError, AttributeError):
        # The provider returned a meal with missing or invalid fields.
        return error_json_response(
            "UPSTREAM_ERROR",
            "The recipe service is currently unavailable. Please try again later.",
            502,
        )

    return recipe, 200


def get_recipes_by_category(category):
    api_key = os.getenv("THEMEALDB_API_KEY")
    if not api_key:
        return error_json_response(
            "INTERNAL_ERROR",
            "An unexpected server error occured.",
            500,
        )

    # Free key uses "v1", paid "v2"
    if api_key == "1":
        version = "v1"
    else:
        version = "v2"
    url = f"https://www.themealdb.com/api/json/{version}/{api_key}/filter.php"

    try:
        response = requests.get(
            url,
            params={"c": category},
            timeout=5,
        )

        response.raise_for_status() # Raises error if ther is one
        data = response.json()

    except (requests.RequestException, ValueError):
        # For upstream errors like: timeouts, connection errors, HTTP errors etc
        return error_json_response(
            "UPSTREAM_ERROR",
            "The recipe service is currently unavailable. Please try again later.",
            502,
        )

    meals = data["meals"]

    # null when there are no matches
    if meals is None:
        meals = []

    recipes = []

    try:
        for meal in meals:
            recipes.append({
                "id": meal["idMeal"],
                "name": meal["strMeal"],
                "category": category,
                "country": meal["strCountry"],
                "thumbnail": meal["strMealThumb"],
            })
    except (KeyError, TypeError):
        # Meal is missing a field needed by api-contracts.md
        return error_json_response(
            "UPSTREAM_ERROR",
            "The recipe service is currently unavailable. Please try again later.",
            502,
        )

    # Empty recipe list is still valid
    return {"recipes": recipes}, 200
