import { Link, NavLink } from "react-router";
import { useState } from "react";

import "./Header.css";

export const Header = () => {
  const [menuOpen, setMenuOpen] = useState(false);
  return (
    <header className="header">
      <Link to="/" className="brand-logo">
        indecisive.
      </Link>
      <button
        className="burger-menu"
        aria-label="Toggle navigation"
        aria-expanded={menuOpen}
        aria-controls="main-navigation"
        onClick={() => setMenuOpen((previous) => !previous)}
      >
        {menuOpen ? "✕" : "☰"}
      </button>
      <nav id="main-navigation" className={menuOpen ? "nav-open" : ""}>
        <NavLink
          to="/questionnaire"
          className="button-primary"
          onClick={() => setMenuOpen(false)}
        >
          Help Me Decide
        </NavLink>
      </nav>
    </header>
  );
};
