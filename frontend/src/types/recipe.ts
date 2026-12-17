export interface Recipe {
  category: string;
  country: string;
  id: string;
  name: string;
  thumbnail: string;
}

export interface RecommendationsResponse {
  recipes: Recipe[];
}
