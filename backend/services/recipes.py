from services.recommendations import load_catalogue


def get_recipes(limit):
    catalogue, status = load_catalogue()
    if status != 200:
        return (catalogue, status)
    recipes = list(catalogue["recipes"].values())
    return (recipes[:limit], status)

print(get_recipes(3))