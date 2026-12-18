import { MemoryRouter } from "react-router";
import "@testing-library/jest-dom/vitest";
import { render, screen } from "@testing-library/react";
import App from "../src/App";

describe("App", () => {
  it("renders the home page successfully", () => {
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
