"""Rank recipe results using the current questionnaire answers."""


def rank_recipes(answers, recipes, area_ids):
    # area_ids holds the matching cuisines for each recipe
    # It is None when no cuisine was selected
    results = []

    for recipe_id, recipe in recipes.items():
        # Skip recipes that do not match a selected answer
        if answers["categories"] and recipe["category"] not in answers["categories"]:
            continue
        if answers["areas"] and recipe_id not in area_ids:
            continue

        # Record the answers this recipe matched
        matched_preferences = []
        category = recipe["category"]
        if category in answers["categories"]:
            matched_preferences.append({"question": "categories", "value": category})
        for area in answers["areas"]:
            if area in area_ids[recipe_id]:
                matched_preferences.append({"question": "areas", "value": area})

        # Add the score without changing the original recipe
        recommendation = recipe.copy()
        recommendation["score"] = len(matched_preferences)
        recommendation["matched_preferences"] = matched_preferences
        results.append(recommendation)

    def sort_key(item):
        return (-item["score"], item["id"])

    # Highest score first then recipe ID for ties
    results.sort(key=sort_key)
    # Show no more than three recipes
    return results[:3]
