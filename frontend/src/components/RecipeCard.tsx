import { Link } from "react-router";
import type { Recipe } from "../types/recipe";
import "./RecipeCard.css";

type RecipeCardProps = Recipe & {
  tabIndex?: number;
};

export default function RecipeCard({
  id,
  name,
  thumbnail,
  country,
  category,
  tabIndex,
}: RecipeCardProps) {
  return (
    <article className="recipe-card">
      <Link
        to={`/recipes/${id}`}
        className="recipe-card-link"
        tabIndex={tabIndex}
      >
        <img src={thumbnail} alt={name} className="recipe-card-image" />
        <h3 className="recipe-card-name">{name}</h3>
      </Link>
      <div className="recipe-card-details">
        <p className="recipe-card-country">{country}</p>
        <p className="recipe-card-category">{category}</p>
      </div>
    </article>
  );
}