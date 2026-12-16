# API Contracts

This document defines the data exchanged between the frontend and the backend. Both sides should build against these structures so features can be built independently.

Recipe data comes from [TheMealDB](https://www.themealdb.com/api.php). Our API reshapes it into the structures below. The frontend never calls TheMealDB directly.

---

## 1. Questionnaire

The user answers two multiple-choice questions (more can be added). Each question allows **multiple selections** and has an **"I'm not sure / pick for me"** option. A short note at the top of the questionnaire tells users to pick "I'm not sure" if they are undecided.

| Question | Request field | Allowed values |
|----------|---------------|----------------|
| What type of food do you fancy? | `categories` | Values from TheMealDB category list (`list.php?c=list`), e.g. `"Beef"`, `"Chicken"`, `"Dessert"`, `"Seafood"`, `"Vegetarian"` |
| Which cuisine are you in the mood for? | `areas` | Values from TheMealDB area list (`list.php?a=list`), e.g. `"British"`, `"Italian"`, `"Jamaican"`, `"Mexican"` |

- Values are case-sensitive and must exactly match TheMealDB's list.

- **"I'm not sure / pick for me"** is sent as an **empty array** (`[]`), meaning "don't filter on this question".

- Ingredient-based search is not part of the questionnaire. It is handled by the AI chatbot.

---

## 2. Filtering method

TheMealDB's `filter.php` accepts only one condition per call, so the backend combines results itself:

- **Within a question: OR.** Results for each selected value are merged.
  `["Chicken", "Seafood"]` returns Chicken recipes **or** Seafood recipes.

- **Between questions: AND.** Only recipes present in every question's results are kept (matched by id).

- **Empty array:** that question is skipped and all recipes for that question are returned.

- **Both arrays empty:** all recipes are returned.

Example: `categories: ["Chicken", "Seafood"]`, `areas: ["Italian"]` → (Chicken **OR** Seafood) **AND** Italian.

**Category caching:** filter responses do not include a recipe's category. On startup the backend calls `filter.php?c=<category>` for every category and caches a map of recipe id → summary:

```
id → { name, thumbnail, country, category }
```

The name, thumbnail and country come from the same filter responses, so this adds no extra API calls. The cache is used to:

- add `category` to every result, so it is always available

- return all recipes when both arrays are empty, with no API calls

- look up summaries during filtering

### Implementation guide

The backend uses Python **sets** for the OR/AND logic and a **dictionary** to keep each recipe's summary data.

| Logic | Set operation | Python | Example |
|---|---|---|---|
| OR (within a question) | union | `a \| b` | `{1, 2} \| {2, 3}` → `{1, 2, 3}` |
| AND (between questions) | intersection | `a & b` | `{1, 2} & {2, 3}` → `{2}` |

**Steps:**

1. **For each question with selections**, call `filter.php` once per selected value. For every meal returned:
   - add `idMeal` to that question's ID set (union across its values, i.e. OR)

   - save its summary in a shared dictionary: `summaries[idMeal] = { name, thumbnail, country }`

2. **Skip any question with an empty array.** Don't intersect with it.

3. **Intersect** the ID sets of the remaining questions (AND).

4. **Build the response:** for each remaining ID, take the summary from `summaries[id]` and the `category` from the startup cache. No extra API calls are needed.

5. **If both arrays are empty**, there is nothing to filter on: return every recipe from the startup cache.

**Worked example:** `categories: ["Chicken", "Seafood"]`, `areas: ["Italian"]`

| Step | Result |
|---|---|
| `c=Chicken` | `{1, 2, 3}` |
| `c=Seafood` | `{4, 5}` |
| Categories (union) | `{1, 2, 3, 4, 5}` |
| `a=Italian` | `{2, 5, 9}` |
| Final (intersection) | `{2, 5}` |

The same meal may appear in several filter responses. Writing it to `summaries` again just overwrites the same key with identical data, which is harmless.

---

## 3. `POST /api/recommendations`

Returns recipes matching the user's questionnaire answers.

### Request body

| Field | Type | Required | Notes |
|---|---|---|---|
| `categories` | array of strings | Yes | `[]` = "I'm not sure" |
| `areas` | array of strings | Yes | `[]` = "I'm not sure" |

```json
{
  "categories": ["Chicken", "Seafood"],
  "areas": ["Italian"]
}
```

### Success response: `200 OK`

| Field | Type | Always present |
|---|---|---|
| `recipes` | array | Yes (may be empty) |
| `recipes[].id` | string | Yes |
| `recipes[].name` | string | Yes |
| `recipes[].category` | string | Yes |
| `recipes[].country` | string | Yes |
| `recipes[].thumbnail` | string (URL) | Yes |

```json
{
  "recipes": [
    {
      "id": "53011",
      "name": "Chicken Quinoa Greek Salad",
      "category": "Chicken",
      "country": "Greece",
      "thumbnail": "https://www.themealdb.com/images/media/meals/k29viq1585565980.jpg"
    },
    {
      "id": "52879",
      "name": "Chicken Parmentier",
      "category": "Chicken",
      "country": "France",
      "thumbnail": "https://www.themealdb.com/images/media/meals/uwvxpv1511557015.jpg"
    }
  ]
}
```

Ingredients and instructions are not included, so the results load quickly. They come from `GET /api/recipes/:id`.

**No matches** is still a valid request, so it returns `200` with an empty list. The frontend shows a message such as *"Sorry, we don't have this combination yet — check back soon as we're always adding new recipes."*

```json
{ "recipes": [] }
```

### Errors

| Status | Code | When |
|---|---|---|
| 400 | `INVALID_REQUEST_BODY` | Body is missing or not valid JSON |
| 400 | `MISSING_FIELD` | `categories` or `areas` is missing |
| 400 | `INVALID_FIELD_TYPE` | A field is not an array, or contains non-string items |
| 400 | `INVALID_CATEGORY` | A category is not in TheMealDB's list |
| 400 | `INVALID_AREA` | An area is not in TheMealDB's list |
| 502 | `UPSTREAM_ERROR` | TheMealDB is unavailable or returned an error |
| 500 | `INTERNAL_ERROR` | Unexpected server error |

---

## 4. `GET /api/recipes/:id`

Returns full details for one recipe. Called when the user selects a result.

### Path parameter

| Parameter | Type | Notes |
|---|---|---|
| `id` | numeric string | The `id` from a recommendations result |

### Success response: `200 OK`

| Field | Type | Always present | Notes |
|---|---|---|---|
| `id` | string | Yes | |
| `name` | string | Yes | |
| `category` | string | Yes | |
| `country` | string | Yes | |
| `thumbnail` | string (URL) | Yes | |
| `instructions` | string | Yes | Steps separated by `\r\n` |
| `ingredients` | array of `{ name, measure }` | Yes | Empty slots removed, values trimmed |
| `tags` | array of strings | Yes | `[]` if none, never `null` |
| `youtubeUrl` | string or `null` | No | |
| `sourceUrl` | string or `null` | No | |

```json
{
  "id": "52879",
  "name": "Chicken Parmentier",
  "category": "Chicken",
  "country": "France",
  "thumbnail": "https://www.themealdb.com/images/media/meals/uwvxpv1511557015.jpg",
  "instructions": "For the topping, boil the potatoes in salted water until tender...",
  "ingredients": [
    { "name": "Potatoes", "measure": "1.5kg" },
    { "name": "Butter", "measure": "30g" },
    { "name": "Double Cream", "measure": "5 tblsp" }
  ],
  "tags": ["Meat", "Dairy"],
  "youtubeUrl": "https://www.youtube.com/watch?v=tiG-xlmeyjg",
  "sourceUrl": "https://www.bbc.co.uk/food/recipes/chicken_parmentier_25434"
}
```

**Mapping from TheMealDB (`lookup.php?i=<id>`):**

| Our field | TheMealDB field |
|---|---|
| `id` | `idMeal` |
| `name` | `strMeal` |
| `category` | `strCategory` |
| `country` | `strCountry` |
| `thumbnail` | `strMealThumb` |
| `instructions` | `strInstructions` |
| `ingredients` | `strIngredient1–20` + `strMeasure1–20`, paired, empty ones removed |
| `tags` | `strTags` split on `,` |
| `youtubeUrl` | `strYoutube` (empty → `null`) |
| `sourceUrl` | `strSource` (empty → `null`) |

### Errors

| Status | Code | When |
|---|---|---|
| 400 | `INVALID_RECIPE_ID` | `id` is not numeric |
| 404 | `RECIPE_NOT_FOUND` | No recipe exists with that id |
| 502 | `UPSTREAM_ERROR` | TheMealDB is unavailable or returned an error |
| 500 | `INTERNAL_ERROR` | Unexpected server error |

---

## 5. Error response format

Every error response from every endpoint uses this shape:

| Field | Type | Required | Notes |
|---|---|---|---|
| `error.code` | string | Yes | Fixed, machine-readable. The frontend should branch on this. |
| `error.message` | string | Yes | Human-readable. May change, so don't branch on it. |
| `error.details` | object | No | Extra context, mainly for `400`s |

**400: invalid category**

```json
{
  "error": {
    "code": "INVALID_CATEGORY",
    "message": "One or more selected categories are not valid.",
    "details": {
      "field": "categories",
      "invalidValues": ["Chiken"]
    }
  }
}
```

**400: missing field**

```json
{
  "error": {
    "code": "MISSING_FIELD",
    "message": "The 'areas' field is required.",
    "details": { "field": "areas" }
  }
}
```

**404: recipe not found**

```json
{
  "error": {
    "code": "RECIPE_NOT_FOUND",
    "message": "No recipe found with id 99999."
  }
}
```

**502: upstream error**

```json
{
  "error": {
    "code": "UPSTREAM_ERROR",
    "message": "The recipe service is currently unavailable. Please try again later."
  }
}
```
