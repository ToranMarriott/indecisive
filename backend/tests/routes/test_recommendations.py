import pytest

import routes.recommendations as route

CHICKEN = {
    "id": "1",
    "name": "Chicken Parmentier",
    "category": "Chicken",
    "country": "France",
    "thumbnail": "https://example.com/1.jpg",
}
SEAFOOD = {
    "id": "2",
    "name": "Seafood Risotto",
    "category": "Seafood",
    "country": "Italy",
    "thumbnail": "https://example.com/2.jpg",
}
BEEF = {
    "id": "3",
    "name": "Beef Lasagne",
    "category": "Beef",
    "country": "Italy",
    "thumbnail": "https://example.com/3.jpg",
}

CATALOGUE = {
    "categories": ["Beef", "Chicken", "Seafood"],
    "areas": ["French", "Italian", "Jamaican"],
    "recipes": {"1": CHICKEN, "2": SEAFOOD, "3": BEEF},
}

AREA_IDS = {"French": {"1"}, "Italian": {"2", "3"}, "Jamaican": set()}


def ranked(recipe, *matches):
    return {**recipe, "score": len(matches), "matched_preferences": list(matches)}

UPSTREAM = (
    {"error": {"code": "UPSTREAM_ERROR", "message": "The recipe service is currently unavailable."}},
    502,
)


@pytest.fixture(autouse=True)
def fake_recipe_api(monkeypatch):
    # Never call TheMealDB from route tests
    monkeypatch.setattr(route, "load_catalogue", lambda: (CATALOGUE, 200))
    monkeypatch.setattr(route, "get_recipe_ids_by_area", lambda area: (AREA_IDS[area], 200))


def post(client, body):
    return client.post("/api/recommendations", json=body)


# Successful requests

def test_recommendations(client):
    response = post(client, {"categories": [], "areas": []})

    # Both empty returns every recipe
    assert response.status_code == 200
    assert response.json == {"recipes": [ranked(CHICKEN), ranked(SEAFOOD), ranked(BEEF)]}


def test_categories_are_or(client):
    response = post(client, {"categories": ["Chicken", "Seafood"], "areas": []})

    assert response.status_code == 200
    assert response.json == {"recipes": [
        ranked(CHICKEN, {"question": "categories", "value": "Chicken"}),
        ranked(SEAFOOD, {"question": "categories", "value": "Seafood"}),
    ]}


def test_categories_and_areas_are_and(client):
    response = post(client, {"categories": ["Chicken", "Seafood"], "areas": ["Italian"]})

    assert response.status_code == 200
    assert response.json == {"recipes": [ranked(
        SEAFOOD,
        {"question": "categories", "value": "Seafood"},
        {"question": "areas", "value": "Italian"},
    )]}


def test_areas_only(client):
    response = post(client, {"categories": [], "areas": ["Italian"]})

    assert response.status_code == 200
    assert response.json == {"recipes": [
        ranked(SEAFOOD, {"question": "areas", "value": "Italian"}),
        ranked(BEEF, {"question": "areas", "value": "Italian"}),
    ]}


# No matches

def test_no_matches_returns_empty_list(client):
    response = post(client, {"categories": ["Beef"], "areas": ["French"]})

    assert response.status_code == 200
    assert response.json == {"recipes": []}


def test_area_with_no_recipes_returns_empty_list(client):
    response = post(client, {"categories": [], "areas": ["Jamaican"]})

    assert response.status_code == 200
    assert response.json == {"recipes": []}


# Invalid requests

def test_missing_body_returns_400(client):
    response = client.post("/api/recommendations")

    assert response.status_code == 400
    assert response.json["error"]["code"] == 'INVALID_REQUEST_BODY'


def test_invalid_json_returns_400(client):
    response = client.post(
        "/api/recommendations",
        data="{not json",
        content_type="application/json",
    )

    assert response.status_code == 400
    assert response.json["error"]["code"] == "INVALID_REQUEST_BODY"


def test_body_not_an_object_returns_400(client):
    response = post(client, ["Chicken"])

    assert response.status_code == 400
    assert response.json["error"]["code"] == "INVALID_REQUEST_BODY"


@pytest.mark.parametrize("body, field", [
    ({"areas": []}, "categories"),
    ({"categories": []}, "areas"),
    ({}, "categories"),
])
def test_missing_field_returns_400(client, body, field):
    response = post(client, body)

    assert response.status_code == 400
    assert response.json["error"]["code"] == "MISSING_FIELD"
    assert response.json["error"]["details"] == {"field": field}


@pytest.mark.parametrize("body, field", [
    ({"categories": "Chicken", "areas": []}, "categories"),
    ({"categories": [], "areas": None}, "areas"),
    ({"categories": ["Chicken", 5], "areas": []}, "categories"),
])
def test_invalid_field_type_returns_400(client, body, field):
    response = post(client, body)

    assert response.status_code == 400
    assert response.json["error"]["code"] == "INVALID_FIELD_TYPE"
    assert response.json["error"]["details"] == {"field": field}


def test_invalid_category_returns_400(client):
    response = post(client, {"categories": ["Chiken", "Beef"], "areas": []})

    assert response.status_code == 400
    assert response.json["error"]["code"] == "INVALID_CATEGORY"
    assert response.json["error"]["details"] == {
        "field": "categories",
        "invalidValues": ["Chiken"],
    }


def test_category_check_is_case_sensitive(client):
    response = post(client, {"categories": ["chicken"], "areas": []})

    assert response.status_code == 400
    assert response.json["error"]["code"] == "INVALID_CATEGORY"


def test_invalid_area_returns_400(client):
    response = post(client, {"categories": [], "areas": ["Narnian"]})

    assert response.status_code == 400
    assert response.json["error"]["code"] == "INVALID_AREA"
    assert response.json["error"]["details"] == {
        "field": "areas",
        "invalidValues": ["Narnian"],
    }


# External API failures

def test_catalogue_failure_returns_502(client, monkeypatch):
    monkeypatch.setattr(route, "load_catalogue", lambda: UPSTREAM)

    response = post(client, {"categories": [], "areas": []})

    assert response.status_code == 502
    assert response.json["error"]["code"] == "UPSTREAM_ERROR"
    assert response.json["error"]["message"]


def test_area_lookup_failure_returns_502(client, monkeypatch):
    monkeypatch.setattr(route, "get_recipe_ids_by_area", lambda area: UPSTREAM)

    response = post(client, {"categories": [], "areas": ["Italian"]})

    assert response.status_code == 502
    assert response.json["error"]["code"] == "UPSTREAM_ERROR"


# No authentication

def test_no_auth_header_needed(client):
    response = post(client, {"categories": [], "areas": []})

    assert response.status_code != 401
    assert response.status_code != 403
