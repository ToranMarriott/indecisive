from flask import Blueprint
from services.recipe_api import get_recipe_by_id

recipes_bp = Blueprint("recipes", __name__)

@recipes_bp.get("/recipes/<recipe_id>")
def recipe_details(recipe_id):
    return get_recipe_by_id(recipe_id)
