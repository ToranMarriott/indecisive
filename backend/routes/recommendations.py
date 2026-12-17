from flask import Blueprint, request

from services.recipe_api import error_json_response
from services.recipe_filters import get_recipe_ids_by_area
from services.recipe_ranking import rank_recipes
from services.recommendations import load_catalogue

recommendations_bp = Blueprint("recommendations", __name__)

# Request field -> (error code, label used in the message)
FIELDS = {
    "categories": ("INVALID_CATEGORY", "categories"),
    "areas": ("INVALID_AREA", "areas"),
}


def bad_request(code, message, details):
    body, status = error_json_response(code, message, 400)
    body["error"]["details"] = details
    return body, status


@recommendations_bp.post("/recommendations")
def recommendations():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return error_json_response(
            "INVALID_REQUEST_BODY",
            "Request body is missing or not valid JSON.",
            400,
        )

    # Shape checks first: no API calls needed
    for field in FIELDS:
        if field not in body:
            return bad_request(
                "MISSING_FIELD",
                f"The '{field}' field is required.",
                {"field": field},
            )

        value = body[field]
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            return bad_request(
                "INVALID_FIELD_TYPE",
                f"The '{field}' field must be an array of strings.",
                {"field": field},
            )

    catalogue, status = load_catalogue()
    if status != 200:
        return catalogue, status

    # Values must exactly match TheMealDB's lists
    for field, (code, label) in FIELDS.items():
        invalid = [value for value in body[field] if value not in catalogue[field]]
        if invalid:
            return bad_request(
                code,
                f"One or more selected {label} are not valid.",
                {"field": field, "invalidValues": invalid},
            )

    # OR across selected areas; None means "don't filter on area"
    area_ids = None
    if body["areas"]:
        # Start a lookup for recipes found in the selected cuisines
        area_ids = {}
        for area in body["areas"]:
            # Ask the recipe API for IDs in this cuisine
            ids, status = get_recipe_ids_by_area(area)
            if status != 200:
                return ids, status
            for recipe_id in ids:
                # Create a list the first time this recipe appears
                if recipe_id not in area_ids:
                    area_ids[recipe_id] = []
                # A recipe may match more than one selected cuisine
                area_ids[recipe_id].append(area)

    answers = {"categories": body["categories"], "areas": body["areas"]}
    return {"recipes": rank_recipes(answers, catalogue["recipes"], area_ids)}, 200
