import "./App.css";

import { Routes, Route } from "react-router";

import HomePage from "./pages/HomePage/HomePage";
import QuestionnairePage from "./pages/QuestionnairePage/QuestionnairePage";
import RecommendationsPage from "./pages/RecommendationsPage/RecommendationsPage";
import RecipePage from "./pages/RecipePage/RecipePage";
import NotFoundPage from "./pages/NotFoundPage/NotFoundPage";

function App() {
  return (
    <Routes>
      <Route path="/" element={<HomePage />} />
      <Route path="/questionnaire" element={<QuestionnairePage />} />
      <Route path="/recommendations" element={<RecommendationsPage />} />
      <Route path="/recipes/:id" element={<RecipePage />} />
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}

export default App;
