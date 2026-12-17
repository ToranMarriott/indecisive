from services.recipe_api import get_recipes_by_category
from services.recipe_filters import get_area_names, get_category_names

# Built once, then reused so repeat requests make no category API calls
_catalogue = None


def load_catalogue():
    # Returns ({"categories", "areas", "recipes"}, 200) or an error tuple.
    # "recipes" maps recipe id -> summary (id, name, category, country, thumbnail)
    global _catalogue
    if _catalogue is not None:
        return _catalogue, 200

    categories, status = get_category_names()
    if status != 200:
        return categories, status

    areas, status = get_area_names()
    if status != 200:
        return areas, status

    recipes = {}
    for category in categories:
        body, status = get_recipes_by_category(category)
        if status != 200:
            return body, status
        for recipe in body["recipes"]:
            recipes[recipe["id"]] = recipe

    _catalogue = {"categories": categories, "areas": areas, "recipes": recipes}
    return _catalogue, 200


def clear_catalogue():
    global _catalogue
    _catalogue = None


def recommend(answers, recipes, area_ids):
    # answers: {"categories": [...], "areas": [...]}, [] means "I'm not sure"
    # recipes: id -> summary, from the catalogue
    # area_ids: ids matching the selected areas, or None when areas is []
    matching = set(recipes)

    # Within a question: OR. Between questions: AND.
    if answers["categories"]:
        wanted = set(answers["categories"])
        matching &= {
            recipe_id
            for recipe_id, recipe in recipes.items()
            if recipe["category"] in wanted
        }

    if area_ids is not None:
        matching &= area_ids

    return [recipes[recipe_id] for recipe_id in sorted(matching)]
