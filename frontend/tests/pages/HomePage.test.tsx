import "@testing-library/jest-dom/vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter, Routes, Route } from "react-router";

import { HomePage } from "../../src/pages/HomePage/HomePage";
import { getRecipes } from "../../src/services/recipeService";

vi.mock("../../src/services/recipeService");

const renderHomePage = () => {
  render(
    <MemoryRouter initialEntries={["/"]}>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route
          path="questionnaire"
          element={<h1>Let's find your next meal.</h1>}
        />
      </Routes>
    </MemoryRouter>,
  );
};

describe("HomePage", () => {
  beforeEach(() => {
    vi.mocked(getRecipes).mockReset();
    vi.mocked(getRecipes).mockReturnValue(new Promise(() => {}));
  });

  test("renders with heading", () => {
    renderHomePage();
    expect(
      screen.getByRole("heading", { name: "Hungry. Indecisive." }),
    ).toBeInTheDocument();
  });

  test("cta 'Help Me Decide' button redirects to /questionnaire", () => {
    renderHomePage();
    const link = screen.getByRole("link", { name: "Help Me Decide" });
    expect(link).toHaveAttribute("href", "/questionnaire");
    fireEvent.click(link);
    expect(
      screen.getByRole("heading", { name: "Let's find your next meal." }),
    ).toBeInTheDocument();
  });

  test("A loading message is displayed while recipes are being fetched", () => {
    vi.mocked(getRecipes).mockReturnValueOnce(new Promise(() => {}));
    renderHomePage();
    expect(screen.getByText("Recipes loading...")).toBeInTheDocument();
  });

  test("A helpful error message is displayed if the service rejects", async () => {
    vi.mocked(getRecipes).mockRejectedValueOnce(
      new Error("Something went wrong"),
    );
    renderHomePage();
    expect(await screen.findByText("Something went wrong")).toBeInTheDocument();
    expect(screen.queryByText("Recipes loading...")).not.toBeInTheDocument();
    const link = screen.getByRole("link", { name: "Help Me Decide" });
    expect(link).toHaveAttribute("href", "/questionnaire");
  });

  test("Renders the recipe carousel once loading completes", async () => {
    vi.mocked(getRecipes).mockResolvedValueOnce([
      {
        id: "1",
        name: "Recipe 1",
        category: "Beef",
        country: "Algeria",
        thumbnail: "https://www.example.com/example-img",
      },
    ]);
    renderHomePage();
    expect(
      await screen.findByRole("region", { name: "Discover recipes" }),
    ).toBeInTheDocument();
    expect(screen.queryByText("Recipes loading...")).not.toBeInTheDocument();
  });

  test("Renders one recipe card per supplied recipe", async () => {
    vi.mocked(getRecipes).mockResolvedValueOnce([
      {
        id: "1",
        name: "Recipe 1",
        category: "Beef",
        country: "Algeria",
        thumbnail: "https://www.example.com/example-img",
      },
      {
        id: "2",
        name: "Recipe 2",
        category: "Beef",
        country: "Algeria",
        thumbnail: "https://www.example.com/example-img",
      },
      {
        id: "3",
        name: "Recipe 3",
        category: "Beef",
        country: "Algeria",
        thumbnail: "https://www.example.com/example-img",
      },
    ]);
    renderHomePage();
    expect(await screen.findAllByRole("article")).toHaveLength(3);
  });
});
