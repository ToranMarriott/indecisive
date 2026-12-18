import { Link } from "react-router";
import { useEffect, useState } from "react";
import { getRecipes } from "../../services/recipeService";
import type { Recipe } from "../../types/recipe";
import { RecipeCarousel } from "./RecipeCarousel";
import "./HomePage.css";

export function HomePage() {
  const [loadingState, setLoadingState] = useState(true);
  const [recipes, setRecipes] = useState<Recipe[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchRecipes = async () => {
      try {
        const recipes = await getRecipes();
        setRecipes(recipes);
      } catch (error) {
        if (error instanceof Error) {
          setError(error.message);
        }
      } finally {
        setLoadingState(false);
      }
    };
    fetchRecipes();
  }, []);

  return (
    <div className="home-page">
      <div className="home-page-hero">
        <h1>Hungry. Indecisive.</h1>
        <h2>Sound Familiar?</h2>
        <p>Find something you'll love in seconds.</p>
        <Link to="/questionnaire" className="button-primary">
          Help Me Decide
        </Link>
      </div>
      <div className="home-page-discovery">
        {loadingState && <p className="home-page-status">Recipes loading...</p>}
        {!loadingState && recipes.length > 0 && !error && (
          <RecipeCarousel recipes={recipes} />
        )}
        {error && <p className="home-page-status home-page-error">{error}</p>}
      </div>
    </div>
  );
}
