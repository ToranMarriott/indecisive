import { describe, expect, test, vi } from "vitest";
import createFetchMock from "vitest-fetch-mock";
import { getRecipes } from "../../src/services/recipeService";
import type { Recipe } from "../../src/types/recipe";

const BACKEND_URL = import.meta.env.VITE_BACKEND_URL;

const createTestRecipes = () => {
  const testRecipes: Recipe[] = [];
  for (let i = 0; i < 20; i++) {
    testRecipes.push({
      id: `${i + 1}`,
      name: `Recipe ${i + 1}`,
      category: "Beef",
      country: "Algeria",
      thumbnail: `https://www.example.com/example-img-${i + 1}`,
    });
  }
  return {
    recipes: testRecipes,
  };
};

describe("recipes service", () => {
  describe("getRecipes", () => {
    const fetchMock = createFetchMock(vi);

    beforeEach(() => {
      fetchMock.enableMocks();
    });

    afterEach(() => {
      fetchMock.resetMocks();
      fetchMock.disableMocks();
    });

    test("returns an array of recipe objects", async () => {
      const mockResponse = createTestRecipes();
      fetchMock.mockResponseOnce(JSON.stringify(mockResponse));
      const body = await getRecipes();
      expect(fetchMock).toHaveBeenCalledWith(`${BACKEND_URL}/recipes?limit=20`);
      expect(body).toEqual(mockResponse.recipes);
    });

    test("throws error when backend returns 502", async () => {
      const mockResponse = {
        error: {
          code: "UPSTREAM_ERROR",
          message: "The recipe service is currently unavailable.",
        },
      };
      fetchMock.mockResponseOnce(JSON.stringify(mockResponse), { status: 502 });
      await expect(getRecipes()).rejects.toThrow("Unable to fetch recipes");
      expect(fetchMock).toHaveBeenCalledWith(`${BACKEND_URL}/recipes?limit=20`);
    });
  });
});
