import os

import requests

from services.recipe_api import error_json_response


def upstream_error():
    return error_json_response(
        "UPSTREAM_ERROR",
        "The recipe service is currently unavailable. Please try again later.",
        502,
    )


def fetch_meals(endpoint, params):
    # Call TheMealDB and return (list of meals, 200) or an error tuple
    api_key = os.getenv("THEMEALDB_API_KEY")
    if not api_key:
        return error_json_response(
            "INTERNAL_ERROR",
            "An unexpected server error occurred.",
            500,
        )

    # Free key uses "v1", paid "v2"
    version = "v1" if api_key == "1" else "v2"
    url = f"https://www.themealdb.com/api/json/{version}/{api_key}/{endpoint}"

    try:
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError):
        return upstream_error()

    if not isinstance(data, dict):
        return upstream_error()

    # TheMealDB returns null when nothing matches
    meals = data.get("meals") or []
    if not isinstance(meals, list):
        return upstream_error()

    return meals, 200


def get_names(list_param, field):
    meals, status = fetch_meals("list.php", {list_param: "list"})
    if status != 200:
        return meals, status

    try:
        return [meal[field] for meal in meals], 200
    except (KeyError, TypeError):
        return upstream_error()


def get_category_names():
    # Valid categories, e.g. ["Beef", "Chicken", ...]
    return get_names("c", "strCategory")


def get_area_names():
    # Valid areas, e.g. ["British", "Italian", ...]
    return get_names("a", "strArea")


def get_recipe_ids_by_area(area):
    # Set of recipe ids for one area
    meals, status = fetch_meals("filter.php", {"a": area})
    if status != 200:
        return meals, status

    try:
        return {meal["idMeal"] for meal in meals}, 200
    except (KeyError, TypeError):
        return upstream_error()
