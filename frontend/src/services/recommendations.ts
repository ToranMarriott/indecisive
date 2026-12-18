import type { QuestionnaireAnswers } from "../types/questionnaire";
import type { RecommendationsResponse } from "../types/recipe";

const getRecommendations = async (
  questionnaireAnswers: QuestionnaireAnswers,
): Promise<RecommendationsResponse> => {
  const response = await fetch("http://127.0.0.1:5000/api/recommendations", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(questionnaireAnswers),
  });

  if (!response.ok) {
    throw new Error(
      `Response status: ${response.status}. Could not retrieve recommendations.`,
    );
  }
  const data = await response.json();
  console.log(data);
  return data;
};

export { getRecommendations };
