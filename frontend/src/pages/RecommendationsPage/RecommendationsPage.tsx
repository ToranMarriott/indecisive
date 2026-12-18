import { Link, useLocation, useNavigate } from "react-router";
import "./RecommendationsPage.css";
import { useEffect, useState } from "react";
import type { QuestionnaireAnswers } from "../../types/questionnaire";
import { getRecommendations } from "../../services/recommendations";
import type { Recipe } from "../../types/recipe";
import RecipeCard from "../../components/RecipeCard";
import { WarningCircleIcon, MagnifyingGlassIcon } from "@phosphor-icons/react";

export default function RecommendationsPage() {
  const [recipes, setRecipes] = useState<Recipe[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [retryCount, setRetryCount] = useState(0);

  const location = useLocation();
  const navigate = useNavigate();

  const questionnaireAnswers: QuestionnaireAnswers | null = location.state;

  useEffect(() => {
    if (!questionnaireAnswers) {
      navigate("/questionnaire");
    }
  }, [questionnaireAnswers, navigate]);

  useEffect(() => {
    if (
      !questionnaireAnswers ||
      (questionnaireAnswers.categories.length === 0 &&
        questionnaireAnswers.areas.length === 0)
    ) {
      return;
    }

    let ignore = false;

    const fetchRecipes = async () => {
      try {
        const response = await getRecommendations(questionnaireAnswers);

        if (!ignore) {
          setRecipes(response.recipes);
        }
      } catch {
        if (!ignore) {
          setError("Unable to retrieve recommendations. Please try again.");
        }
      } finally {
        if (!ignore) {
          setIsLoading(false);
        }
      }
    };

    fetchRecipes();

    return () => {
      ignore = true;
    };
  }, [questionnaireAnswers, retryCount]);

  const handleRetry = () => {
    setError(null);
    setIsLoading(true);
    setRetryCount((previous) => previous + 1);
  };

  if (isLoading) {
    return (
      <div className="recommendations-status" role="status">
        <div className="recommendations-spinner" aria-hidden="true" />

        <h2 className="recommendations-status-heading">
          Finding your recipes...
        </h2>

        <p className="recommendations-status-message">
          We're looking for recipes that match your preferences.
        </p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="recommendations-status">
        <WarningCircleIcon
          size={40}
          className="recommendations-error-icon"
          aria-hidden="true"
        />
        <h2 className="recommendations-status-heading">Something went wrong</h2>
        <p className="recommendations-status-message" role="alert">
          {error}
        </p>
        <button className="button-primary" onClick={handleRetry}>
          Retry
        </button>
      </div>
    );
  }

  if (recipes.length === 0) {
    return (
      <div className="recommendations-status">
        <MagnifyingGlassIcon
          size={40}
          className="recommendations-empty-icon"
          aria-hidden="true"
        />
        <h2 className="recommendations-status-heading">
          No suitable recipes found
        </h2>

        <p className="recommendations-status-message">
          Try adjusting your preferences to find more recipes.
        </p>

        <Link
          to="/questionnaire"
          state={questionnaireAnswers}
          className="button-secondary"
        >
          Adjust your answers
        </Link>
      </div>
    );
  }

  return (
    <section className="recommendations-wrapper">
      <h1 className="recommendations-heading">Your recipe recommendations</h1>

      <p className="recommendations-subtitle">
        We've found some recipes based on your preferences.
      </p>
      <div className="recommendations-grid">
        {recipes.map((recipe) => {
          return (
            <RecipeCard
              key={recipe.id}
              id={recipe.id}
              name={recipe.name}
              thumbnail={recipe.thumbnail}
              category={recipe.category}
              country={recipe.country}
            />
          );
        })}
      </div>
      <div className="recommendations-actions">
        <Link
          to="/questionnaire"
          state={questionnaireAnswers}
          className="button-secondary"
        >
          Change your preferences
        </Link>
      </div>
    </section>
  );
}
