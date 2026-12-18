import type { Recipe } from "../types/recipe";

export const getRecipes = async (): Promise<Recipe[]> => {
  const response = await fetch("/api/recipes?limit=20");
  if (response.status !== 200) {
    throw new Error("Unable to fetch recipes");
  }
  const data = await response.json();
  return data.recipes;
};
