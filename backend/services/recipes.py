from services.recommendations import load_catalogue
from random import sample


def get_recipes(limit):
    catalogue, status = load_catalogue()
    if status != 200:
        return (catalogue, status)
    recipes = list(catalogue["recipes"].values())
    return (sample(recipes, min(limit, len(recipes))), status)


print(get_recipes(3))
