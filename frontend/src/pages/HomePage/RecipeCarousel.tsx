import { useState } from "react";
import type { Recipe } from "../../types/recipe";
import RecipeCard from "../../components/RecipeCard";
import "./RecipeCarousel.css";

type RecipeCarouselProps = {
  recipes: Recipe[];
};

export function RecipeCarousel({ recipes }: RecipeCarouselProps) {
  const [paused, setPaused] = useState(false);
  return (
    <section aria-label="Discover recipes" className="recipe-carousel">
      <button
        className="pause-carousel-btn"
        type="button"
        onClick={() => setPaused((previous) => !previous)}
      >
        {paused ? "Play" : "Pause"}
      </button>
      <div className={`recipe-carousel-track ${paused ? "is-paused" : ""}`}>
        <div className="recipe-carousel-group">
          {recipes.map((recipe) => {
            return <RecipeCard key={recipe.id} {...recipe} />;
          })}
        </div>
        <div className="recipe-carousel-group" aria-hidden="true">
          {recipes.map((recipe) => {
            return <RecipeCard key={recipe.id} {...recipe} tabIndex={-1} />;
          })}
        </div>
      </div>
    </section>
  );
}
