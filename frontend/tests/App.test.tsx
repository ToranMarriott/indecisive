import { MemoryRouter } from "react-router";
import "@testing-library/jest-dom/vitest";
import { render, screen } from "@testing-library/react";
import App from "../src/App";
import { getRecipes } from "../src/services/recipeService";

vi.mock("../src/services/recipeService");

describe("App", () => {
  it("renders the home page successfully", () => {
    vi.mocked(getRecipes).mockReturnValue(new Promise(() => {}));

    render(
      <MemoryRouter initialEntries={["/"]}>
        <App />
      </MemoryRouter>,
    );

    expect(
      screen.getByRole("heading", { name: "Hungry. Indecisive." }),
    ).toBeInTheDocument();
  });
});