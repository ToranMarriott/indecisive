import "vitest";
import "@testing-library/jest-dom/vitest";
import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter, Routes, Route } from "react-router";

import MainLayout from "../../src/layouts/MainLayout";

describe("MainLayout", () => {
  beforeEach(() =>
    render(
      <MemoryRouter initialEntries={["/test"]}>
        <Routes>
          <Route path="" element={<MainLayout />}>
            <Route path="/" element={<h1>Landing Page</h1>} />
            <Route path="test" element={<h1>test outlet renders</h1>} />
            <Route path="questionnaire" element={<h1>Help Me Decide</h1>} />
          </Route>
        </Routes>
      </MemoryRouter>,
    ),
  );

  test("navigation bar and outlet are rendered", () => {
    expect(
      screen.getByRole("link", { name: "indecisive." }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("heading", { name: "test outlet renders" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("navigation")).toBeInTheDocument();
  });

  test("clicking logo navigates to /", () => {
    const headerLogo = screen.getByRole("link", { name: "indecisive." });
    expect(headerLogo).toHaveAttribute("href", "/");
    fireEvent.click(headerLogo);
    expect(
      screen.getByRole("heading", { name: "Landing Page" }),
    ).toBeInTheDocument();
  });

  test("clicking 'help me decide' navigates to /questionnaire", () => {
    const link = screen.getByRole("link", { name: "Help Me Decide" });
    expect(link).toHaveAttribute("href", "/questionnaire");
    fireEvent.click(link);
    expect(
      screen.getByRole("heading", { name: "Help Me Decide" }),
    ).toBeInTheDocument();
  });

  test("clicking the hamburger button opens and closes the menu", () => {
    const hamburgerButton = screen.getByRole("button", {
      name: "Toggle navigation",
    });
    expect(hamburgerButton).toHaveAttribute("aria-expanded", "false");
    fireEvent.click(hamburgerButton);
    expect(hamburgerButton).toHaveAttribute("aria-expanded", "true");
    fireEvent.click(hamburgerButton);
    expect(hamburgerButton).toHaveAttribute("aria-expanded", "false");
  });

  test("clicking a NavLink closes the menu", () => {
    const hamburgerButton = screen.getByRole("button", {
      name: "Toggle navigation",
    });
    expect(hamburgerButton).toHaveAttribute("aria-expanded", "false");
    fireEvent.click(hamburgerButton);
    expect(hamburgerButton).toHaveAttribute("aria-expanded", "true");
    fireEvent.click(screen.getByRole("link", { name: "Help Me Decide" }));
    expect(hamburgerButton).toHaveAttribute("aria-expanded", "false");
  });
});
