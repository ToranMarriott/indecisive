from services.recipe_ranking import rank_recipes


def recipe(recipe_id, category):
    return {"id": recipe_id, "category": category}


RECIPES = {
    "1": recipe("1", "Chicken"),
    "2": recipe("2", "Seafood"),
    "3": recipe("3", "Beef"),
}


def test_unanswered_questions_have_no_matches_or_score():
    result = rank_recipes({"categories": [], "areas": []}, RECIPES, None)

    assert [item["id"] for item in result] == ["1", "2", "3"]
    assert all(item["score"] == 0 and item["matched_preferences"] == [] for item in result)


def test_category_and_cuisine_must_both_match():
    answers = {"categories": ["Chicken", "Seafood"], "areas": ["Italian"]}
    result = rank_recipes(answers, RECIPES, {"2": ["Italian"], "3": ["Italian"]})

    assert [item["id"] for item in result] == ["2"]
    assert result[0]["score"] == 2
    assert result[0]["matched_preferences"] == [
        {"question": "categories", "value": "Seafood"},
        {"question": "areas", "value": "Italian"},
    ]


def test_no_match_returns_empty_list():
    answers = {"categories": ["Beef"], "areas": ["French"]}

    assert rank_recipes(answers, RECIPES, {"1": ["French"]}) == []


def test_returns_two_when_only_two_recipes_match():
    answers = {"categories": ["Chicken", "Seafood"], "areas": []}

    result = rank_recipes(answers, RECIPES, None)

    assert [item["id"] for item in result] == ["1", "2"]


def test_returns_only_three_when_more_than_three_match():
    recipes = {str(i): recipe(str(i), "Chicken") for i in (5, 4, 3, 2, 1)}
    result = rank_recipes({"categories": ["Chicken"], "areas": []}, recipes, None)

    assert len(result) == 3
    assert [item["id"] for item in result] == ["1", "2", "3"]


def test_more_matched_cuisines_rank_first():
    answers = {"categories": [], "areas": ["Italian", "French"]}
    area_ids = {"1": ["Italian"], "2": ["Italian", "French"], "3": ["French"]}
    result = rank_recipes(answers, RECIPES, area_ids)

    assert [item["id"] for item in result] == ["2", "1", "3"]
    assert [item["score"] for item in result] == [2, 1, 1]
