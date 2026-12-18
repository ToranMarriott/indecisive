import { MemoryRouter, Route, Routes, useLocation } from "react-router";
import QuestionnairePage from "../../src/pages/QuestionnairePage/QuestionnairePage";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

const TestRecommendationsPage = () => {
  const location = useLocation();

  return (
    <div>
      <h1>Recommendations Page</h1>

      <p>Categories: {location.state.categories.join(", ")}</p>
      <p>Cuisines: {location.state.areas.join(", ")}</p>
    </div>
  );
};

function MockRecommendationsPage() {
  const location = useLocation();

  return (
    <div>
      <h1>Recommendations Page</h1>
      <p>Categories: {location.state.categories.join(", ")}</p>
      <p>Cuisines: {location.state.areas.join(", ")}</p>
    </div>
  );
}

const mockPreviousQuestionnaireAnswers = {
  categories: ["Chicken"],
  areas: ["Indian"],
};

describe("Questionnaire", () => {
  it("renders the first question", () => {
    render(
      <MemoryRouter>
        <QuestionnairePage />
      </MemoryRouter>,
    );
    expect(
      screen.getByRole("group", { name: "What type of food do you fancy?" }),
    ).toBeTruthy();
  });

  it("displays a selected category", async () => {
    render(
      <MemoryRouter>
        <QuestionnairePage />
      </MemoryRouter>,
    );

    const selectCategory = screen.getByRole("combobox", {
      name: "Select food categories",
    });

    await userEvent.selectOptions(selectCategory, "Chicken");

    const chickenPill = screen.getByRole("button", { name: "Remove Chicken" });

    expect(chickenPill).toBeTruthy();
  });

  it("allows multiple selections", async () => {
    render(
      <MemoryRouter>
        <QuestionnairePage />
      </MemoryRouter>,
    );

    const selectCategory = screen.getByRole("combobox", {
      name: "Select food categories",
    });

    await userEvent.selectOptions(selectCategory, "Chicken");
    await userEvent.selectOptions(selectCategory, "Lamb");

    const chickenPill = screen.getByRole("button", { name: "Remove Chicken" });

    const lambPill = screen.getByRole("button", { name: "Remove Lamb" });

    expect(chickenPill).toBeTruthy();

    expect(lambPill).toBeTruthy();
  });

  it("removes a selected answer", async () => {
    render(
      <MemoryRouter>
        <QuestionnairePage />
      </MemoryRouter>,
    );

    const selectCategory = screen.getByRole("combobox", {
      name: "Select food categories",
    });

    await userEvent.selectOptions(selectCategory, "Chicken");

    const chickenPill = screen.getByRole("button", { name: "Remove Chicken" });

    await userEvent.click(chickenPill);

    expect(screen.queryByRole("button", { name: "Remove Chicken" })).toBeNull();
  });

  it("navigates to the next question", async () => {
    render(
      <MemoryRouter>
        <QuestionnairePage />
      </MemoryRouter>,
    );

    const nextButton = screen.getByRole("button", { name: "Next" });

    await userEvent.click(nextButton);

    expect(
      screen.getByRole("group", {
        name: "Which cuisine are you in the mood for?",
      }),
    ).toBeTruthy();

    expect(
      screen.queryByRole("group", { name: "What type of food do you fancy?" }),
    ).toBeNull();
  });

  it("retains selected answers when navigating backwards", async () => {
    render(
      <MemoryRouter>
        <QuestionnairePage />
      </MemoryRouter>,
    );

    const selectCategory = screen.getByRole("combobox", {
      name: "Select food categories",
    });

    await userEvent.selectOptions(selectCategory, "Chicken");

    const nextButton = screen.getByRole("button", { name: "Next" });

    await userEvent.click(nextButton);

    const backButton = screen.getByRole("button", { name: "Back" });

    await userEvent.click(backButton);

    expect(
      screen.getByRole("group", { name: "What type of food do you fancy?" }),
    ).toBeTruthy();

    expect(screen.getByRole("button", { name: "Remove Chicken" })).toBeTruthy();
  });

  it("disables submit when both questions are unanswered", async () => {
    render(
      <MemoryRouter>
        <QuestionnairePage />
      </MemoryRouter>,
    );

    const nextButton = screen.getByRole("button", { name: "Next" });

    await userEvent.click(nextButton);

    const submitButton = screen.getByRole("button", {
      name: "Submit",
    }) as HTMLButtonElement;

    expect(submitButton.disabled).toBe(true);
  });

  it("enables submit when only a category is selected", async () => {
    render(
      <MemoryRouter>
        <QuestionnairePage />
      </MemoryRouter>,
    );

    const selectCategory = screen.getByRole("combobox", {
      name: "Select food categories",
    });

    await userEvent.selectOptions(selectCategory, "Chicken");

    const nextButton = screen.getByRole("button", { name: "Next" });

    await userEvent.click(nextButton);

    const submitButton = screen.getByRole("button", {
      name: "Submit",
    }) as HTMLButtonElement;

    expect(submitButton.disabled).toBe(false);
  });

  it("enables submit when only a cuisine is selected", async () => {
    render(
      <MemoryRouter>
        <QuestionnairePage />
      </MemoryRouter>,
    );

    const nextButton = screen.getByRole("button", { name: "Next" });

    await userEvent.click(nextButton);

    const selectCuisine = screen.getByRole("combobox", {
      name: "Select cuisines",
    });

    await userEvent.selectOptions(selectCuisine, "Italian");

    const submitButton = screen.getByRole("button", {
      name: "Submit",
    }) as HTMLButtonElement;

    expect(submitButton.disabled).toBe(false);
  });

  it("navigates to recommendations with selected answers", async () => {
    render(
      <MemoryRouter initialEntries={["/questionnaire"]}>
        <Routes>
          <Route path="/questionnaire" element={<QuestionnairePage />} />
          <Route
            path="/recommendations"
            element={<TestRecommendationsPage />}
          />
        </Routes>
      </MemoryRouter>,
    );

    const selectFoodCategory = screen.getByRole("combobox", {
      name: "Select food categories",
    });

    await userEvent.selectOptions(selectFoodCategory, "Chicken");

    const nextButton = screen.getByRole("button", { name: "Next" });

    await userEvent.click(nextButton);

    const selectCuisine = screen.getByRole("combobox", {
      name: "Select cuisines",
    });

    await userEvent.selectOptions(selectCuisine, "Italian");

    const submitButton = screen.getByRole("button", {
      name: "Submit",
    }) as HTMLButtonElement;

    await userEvent.click(submitButton);

    expect(
      screen.getByRole("heading", { name: "Recommendations Page" }),
    ).toBeTruthy();

    expect(screen.getByText("Categories: Chicken")).toBeTruthy();

    expect(screen.getByText("Cuisines: Italian")).toBeTruthy();
  });

  it("restores previously selected answers when returning to the questionnaire", async () => {
    render(
      <MemoryRouter
        initialEntries={[
          {
            pathname: "/questionnaire",
            state: mockPreviousQuestionnaireAnswers,
          },
        ]}
      >
        <QuestionnairePage />
      </MemoryRouter>,
    );

    expect(screen.getByRole("button", { name: "Remove Chicken" })).toBeTruthy();

    const nextButton = screen.getByRole("button", { name: "Next" });

    await userEvent.click(nextButton);

    expect(
      await screen.findByRole("button", { name: "Remove Indian" }),
    ).toBeTruthy();
  });

  it("allows users to update previous answers and submit the updated preferences", async () => {
    render(
      <MemoryRouter
        initialEntries={[
          {
            pathname: "/questionnaire",
            state: mockPreviousQuestionnaireAnswers,
          },
        ]}
      >
        <Routes>
          <Route path="/questionnaire" element={<QuestionnairePage />} />
          <Route
            path="/recommendations"
            element={<MockRecommendationsPage />}
          />
        </Routes>
      </MemoryRouter>,
    );

    const chickenPill = screen.getByRole("button", { name: "Remove Chicken" });

    await userEvent.click(chickenPill);

    const selectFoodCategory = screen.getByRole("combobox", {
      name: "Select food categories",
    });

    await userEvent.selectOptions(selectFoodCategory, "Seafood");

    const nextButton = screen.getByRole("button", { name: "Next" });

    await userEvent.click(nextButton);

    const selectCuisineCategory = screen.getByRole("combobox", {
      name: "Select cuisines",
    });

    const indianCuisine = screen.getByRole("button", { name: "Remove Indian" });

    await userEvent.click(indianCuisine);

    await userEvent.selectOptions(selectCuisineCategory, "Italian");

    const submitButton = screen.getByRole("button", { name: "Submit" });

    await userEvent.click(submitButton);

    expect(
      await screen.findByRole("heading", {
        name: "Recommendations Page",
      }),
    ).toBeTruthy();

    expect(screen.getByText("Categories: Seafood")).toBeTruthy();

    expect(screen.getByText("Cuisines: Italian")).toBeTruthy();

    expect(screen.queryByText("Categories: Chicken")).toBeNull();
  });
});
