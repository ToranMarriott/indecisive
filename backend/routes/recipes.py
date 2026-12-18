from flask import Blueprint, request
from services.recipes import get_recipes
from services.recipe_api import get_recipe_by_id

recipes_bp = Blueprint("recipes", __name__)


@recipes_bp.get("/recipes")
def list_recipes():
    try:
        limit = int(request.args.get("limit", "20"))
        if limit <= 0:
            raise ValueError
    except ValueError:
        return (
            {
                "error": {
                    "code": "BAD_REQUEST",
                    "message": "Limit argument must be a positive integer.",
                }
            },
            400,
        )
    body, status = get_recipes(limit)
    if status != 200:
        return (body, status)
    return ({"recipes": body}, status)


@recipes_bp.get("/recipes/<recipe_id>")
def recipe_details(recipe_id):
    return get_recipe_by_id(recipe_id)
