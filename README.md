# indecisive.

*Good food. Less thinking.*

Indecisive is a food discovery and recommendation application designed to help users decide what to eat.

## Technology Stack

- **Frontend:** React, TypeScript
- **Backend:** Python, Flask
- **Database:** PostgreSQL

## Project Structure

The project is organised as a monorepo, with separate directories for the frontend, backend and supporting documentation.

### Frontend (`frontend/`)

The frontend is a React application written in TypeScript and initialised using Vite.

| Directory         | Purpose                            |
|-------------------|------------------------------------|
| `src/assets/`     | Images, logos and static assets    |
| `src/components/` | Reusable UI components             |
| `src/pages/`      | Individual application pages       |
| `src/services/`   | Communication with the backend API |
| `src/hooks/`      | Reusable React hooks               |
| `src/context/`    | Shared application state           |
| `src/types/`      | TypeScript type definitions        |
| `src/styles/`     | Global styling and design tokens   |
| `tests/`          | Frontend tests                     |

### Backend (`backend/`)

The backend uses Python and Flask to provide a REST API, handle business logic and manage communication with the database and external services.

| Directory       | Purpose                                      |
|-----------------|----------------------------------------------|
| `routes/`       | API endpoints and request handling           |
| `services/`     | Business logic and external API integrations |
| `repositories/` | Database queries and persistence             |
| `models/`       | Application data models                      |
| `database/`     | Database schema and seed data                |
| `tests/`        | Backend tests                                |

Backend dependencies are managed using `requirements.txt` and an isolated Python virtual environment.

### Documentation (`docs/`)

Contains the Excalidraw project design, including application wireframes, user journeys, architecture and the shared design system.

## Getting Started

### Frontend

From the repository root:

```bash
cd frontend
nvm use
npm install
npm run dev
```

The frontend development server is available at `http://localhost:5173`.

### Frontend Testing

Frontend tests are written using Vitest and React Testing Library, with jsdom providing a simulated browser environment. Tests are located in the frontend/tests/ directory.

From the repository root:

```bash
cd frontend
npm test
```

Tests run in watch mode by default, automatically rerunning when relevant files change. Press q or Ctrl + C to exit watch mode.

### Backend

From the repository root:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

API runs at http://localhost:5000. 
To verify, run: 

```bash
curl http://localhost:5000/api/health
```
The endpoint should return: {"status": "ok"}

To run backend tests:
```bash
cd backend
source .venv/bin/activate
python -m pytest
```

The .env file sets FRONTEND_ORIGIN, which defaults to
http://localhost:5173 for local development. 

## Environment Variables

Sensitive credentials must be stored in local `.env` files and must not be committed to version control.

Use `.env.example` to document required environment variables without including sensitive values.

## Project Status

The initial repository structure and development environments have been established. Application functionality will be implemented incrementally through milestones and development tickets managed in Trello.