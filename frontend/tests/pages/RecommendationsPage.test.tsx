import {
  MemoryRouter,
  Route,
  Routes,
  useLocation,
  useParams,
} from "react-router";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import RecommendationsPage from "../../src/pages/RecommendationsPage/RecommendationsPage";
import { getRecommendations } from "../../src/services/recommendations";

vi.mock("../../src/services/recommendations", () => ({
  getRecommendations: vi.fn(),
}));

const mockQuestionnaireAnswers = {
  categories: ["Chicken"],
  areas: ["Indian"],
};

const mockRecipes = [
  {
    id: "52795",
    category: "Chicken",
    country: "India",
    name: "Chicken Handi",
    thumbnail:
      "https://www.themealdb.com/images/media/meals/wyxwsp1486979827.jpg",
  },
];

function MockQuestionnairePage() {
  const location = useLocation();

  return (
    <div>
      <h1>Questionnaire page</h1>
      <p>{JSON.stringify(location.state)}</p>
    </div>
  );
}
function MockRecipePage() {
  const { id } = useParams();

  return (
    <div>
      <h1>Recipe Page</h1>
      <p>{id}</p>
    </div>
  );
}

describe("Recommendations Page", () => {
  beforeEach(() => {
    vi.resetAllMocks();
  });

  it("displays returned recipe cards", async () => {
    vi.mocked(getRecommendations).mockResolvedValue({
      recipes: mockRecipes,
    });

    render(
      <MemoryRouter
        initialEntries={[
          { pathname: "/recommendations", state: mockQuestionnaireAnswers },
        ]}
      >
        <RecommendationsPage />
      </MemoryRouter>,
    );

    const recipeImage = await screen.findByRole("img", {
      name: "Chicken Handi",
    });

    expect(
      await screen.findByRole("heading", { name: "Chicken Handi" }),
    ).toBeTruthy();
    expect(await screen.findByText("India")).toBeTruthy();
    expect(await screen.findByText("Chicken")).toBeTruthy();

    expect(recipeImage.getAttribute("src")).toBe(mockRecipes[0].thumbnail);
  });

  it("navigates to the selected recipe details page", async () => {
    vi.mocked(getRecommendations).mockResolvedValue({
      recipes: mockRecipes,
    });

    render(
      <MemoryRouter
        initialEntries={[
          {
            pathname: "/recommendations",
            state: mockQuestionnaireAnswers,
          },
        ]}
      >
        <Routes>
          <Route path="/recommendations" element={<RecommendationsPage />} />
          <Route path="/recipes/:id" element={<MockRecipePage />} />
        </Routes>
      </MemoryRouter>,
    );

    const recipeLinkedCard = await screen.findByRole("link", {
      name: /Chicken Handi/i,
    });

    await userEvent.click(recipeLinkedCard);

    expect(recipeLinkedCard.getAttribute("href")).toBe("/recipes/52795");
    expect(
      await screen.findByRole("heading", { name: "Recipe Page" }),
    ).toBeTruthy();

    expect(screen.getByText("52795")).toBeTruthy();
  });

  it("displays empty results message and link", async () => {
    vi.mocked(getRecommendations).mockResolvedValue({
      recipes: [],
    });

    render(
      <MemoryRouter
        initialEntries={[
          {
            pathname: "/recommendations",
            state: mockQuestionnaireAnswers,
          },
        ]}
      >
        <RecommendationsPage />
      </MemoryRouter>,
    );

    const adjustLink = screen.findByRole("link", {
      name: "Adjust your answers",
    });

    expect(await screen.findByText("No suitable recipes found")).toBeTruthy();
    expect(
      await screen.findByText(
        "Try adjusting your preferences to find more recipes.",
      ),
    ).toBeTruthy();
    expect((await adjustLink).getAttribute("href")).toBe("/questionnaire");
  });

  it("displays error message and retry button", async () => {
    vi.mocked(getRecommendations).mockRejectedValue(
      new Error("Failed to retrieve recommendations"),
    );
    render(
      <MemoryRouter
        initialEntries={[
          {
            pathname: "/recommendations",
            state: mockQuestionnaireAnswers,
          },
        ]}
      >
        <RecommendationsPage />
      </MemoryRouter>,
    );

    expect(await screen.findByText("Something went wrong")).toBeTruthy();
    expect(
      await screen.findByText(
        "Unable to retrieve recommendations. Please try again.",
      ),
    ).toBeTruthy();
    expect(await screen.findByRole("button", { name: "Retry" })).toBeTruthy();
  });

  it("successfully retries a failed request", async () => {
    vi.mocked(getRecommendations)
      .mockRejectedValueOnce(new Error("Request failed"))
      .mockResolvedValueOnce({
        recipes: mockRecipes,
      });

    render(
      <MemoryRouter
        initialEntries={[
          {
            pathname: "/recommendations",
            state: mockQuestionnaireAnswers,
          },
        ]}
      >
        <RecommendationsPage />
      </MemoryRouter>,
    );
    expect(await screen.findByText("Something went wrong")).toBeTruthy();
    expect(
      await screen.findByText(
        "Unable to retrieve recommendations. Please try again.",
      ),
    ).toBeTruthy();

    const retryButton = await screen.findByRole("button", { name: "Retry" });
    expect(retryButton).toBeTruthy();

    await userEvent.click(retryButton);

    expect(
      await screen.findByRole("heading", { name: "Chicken Handi" }),
    ).toBeTruthy();
    expect(await screen.findByText("India")).toBeTruthy();
    expect(await screen.findByText("Chicken")).toBeTruthy();

    expect(screen.queryByText("Something went wrong")).toBeNull();

    expect(
      screen.queryByText(
        "Unable to retrieve recommendations. Please try again.",
      ),
    ).toBeNull();

    expect(getRecommendations).toHaveBeenCalledTimes(2);
  });

  it("displays loading indicator", async () => {
    vi.mocked(getRecommendations).mockReturnValue(new Promise(() => {}));
    render(
      <MemoryRouter
        initialEntries={[
          { pathname: "/recommendations", state: mockQuestionnaireAnswers },
        ]}
      >
        <RecommendationsPage />
      </MemoryRouter>,
    );

    expect(await screen.findByRole("status")).toBeTruthy();

    expect(screen.queryByRole("heading", { name: "Chicken Handi" })).toBeNull();
    expect(screen.queryByText("India")).toBeNull();
    expect(screen.queryByText("Chicken")).toBeNull();
  });

  it("redirects when questionnaire answers are missing", async () => {
    render(
      <MemoryRouter initialEntries={["/recommendations"]}>
        <Routes>
          <Route path="/recommendations" element={<RecommendationsPage />} />
          <Route path="/questionnaire" element={<h1>Questionnaire page</h1>} />
        </Routes>
      </MemoryRouter>,
    );

    expect(
      await screen.findByRole("heading", {
        name: "Questionnaire page",
      }),
    ).toBeTruthy();

    expect(getRecommendations).not.toHaveBeenCalled();
  });

  it("passes correct answers to the service", async () => {
    vi.mocked(getRecommendations).mockResolvedValue({
      recipes: mockRecipes,
    });

    render(
      <MemoryRouter
        initialEntries={[
          { pathname: "/recommendations", state: mockQuestionnaireAnswers },
        ]}
      >
        <RecommendationsPage />
      </MemoryRouter>,
    );
    await screen.findByRole("heading", { name: "Chicken Handi" });

    expect(getRecommendations).toHaveBeenCalledWith(mockQuestionnaireAnswers);
  });

  it("passes previous answers back to the questionnaire", async () => {
    vi.mocked(getRecommendations).mockResolvedValue({
      recipes: mockRecipes,
    });

    render(
      <MemoryRouter
        initialEntries={[
          {
            pathname: "/recommendations",
            state: mockQuestionnaireAnswers,
          },
        ]}
      >
        <Routes>
          <Route path="/recommendations" element={<RecommendationsPage />} />
          <Route path="/questionnaire" element={<MockQuestionnairePage />} />
        </Routes>
      </MemoryRouter>,
    );

    const changeYourPreferencesLink = await screen.findByRole("link", {
      name: "Change your preferences",
    });

    await userEvent.click(changeYourPreferencesLink);

    expect(
      await screen.findByRole("heading", { name: "Questionnaire page" }),
    ).toBeTruthy();

    expect(
      screen.getByText(JSON.stringify(mockQuestionnaireAnswers)),
    ).toBeTruthy();
  });
});
