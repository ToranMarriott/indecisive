import type { Recipe } from "../types/recipe";

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL;

export const getRecipes = async (): Promise<Recipe[]> => {
  const response = await fetch(`${BACKEND_URL}/recipes?limit=20`);
  if (response.status !== 200) {
    throw new Error("Unable to fetch recipes");
  }
  const data = await response.json();
  return data.recipes;
};
