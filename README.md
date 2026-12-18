# indecisive.

*Good food. Less thinking.*

Indecisive is a food discovery and recommendation application designed to help users decide what to eat.

## Technology Stack

- **Frontend:** React, TypeScript (served by nginx)
- **Backend:** Python, Flask (served by gunicorn)
- **Database:** PostgreSQL
- **Deployment:** Docker Compose on a single EC2 instance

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

Contains the Excalidraw project design (wireframes, user journeys, architecture, shared design system) and the deployment runbook.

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
http://localhost:5173 for local development. In production this becomes
the instance's public DNS name (http://ec2-...compute.amazonaws.com, no
port) because nginx serves the frontend and proxies /api/* on a single
origin. See [docs/deployment.md](docs/deployment.md) for the full
environment variable reference.

## Environment Variables

Sensitive credentials must be stored in local `.env` files and must not be committed to version control.

Use `.env.example` to document required environment variables without including sensitive values.

## Deployment

The application is deployed to a single AWS EC2 instance (Amazon Linux 2023,
free tier) using Docker Compose. Three containers run on the instance:

| Container  | Image                | Role                                        |
|------------|----------------------|---------------------------------------------|
| `frontend` | nginx                | Serves the React build, proxies `/api/*`    |
| `backend`  | gunicorn + Flask     | REST API (`/api/health` health check)       |
| `db`       | postgres 17          | Database, persisted in a named volume       |

The public URL is the instance's **Public IPv4 DNS** name — nginx serves
the frontend and forwards `/api/*` to the backend, so the browser only ever
talks to port 80. No Elastic IP is used (EIPs cost ~$3.60/month when the
instance is stopped); the trade-off is that a stop/start can change the
address — see [docs/deployment.md](docs/deployment.md).

### Deployment URLs

| Environment  | URL                                                                          |
|--------------|------------------------------------------------------------------------------|
| Production   | `http://ec2-16-171-174-41.eu-north-1.compute.amazonaws.com`                  |
| Health check | `http://ec2-16-171-174-41.eu-north-1.compute.amazonaws.com/api/health`       |

### Running the stack with Docker

From the repository root, with a `.env` created from `.env.example`:

```bash
docker compose up -d --build
```

### Continuous Integration and Deployment

Pull requests are automatically verified using GitHub Actions. Changes merged into `main` trigger the continuous deployment pipeline, which builds, publishes and deploys the application to EC2.

Production images are versioned using Git commit SHA tags, allowing releases to be identified and redeployed explicitly.

### Technical Documentation

| Document | Description |
|---|---|
| [Design System](docs/design-system.md) | Shared styling, typography and design tokens |
| [Continuous Integration](docs/ci.md) | Automated checks and branch protection |
| [Continuous Deployment](docs/cd.md) | Automated deployment, credentials and recovery procedures |
| [Deployment Infrastructure](docs/deployment.md) | EC2 architecture, configuration and infrastructure setup |


```bash
docker-compose -f docker-compose.yml -f docker-compose.ghcr.yml pull
docker-compose -f docker-compose.yml -f docker-compose.ghcr.yml up -d
```

Full setup instructions — instance launch, bootstrap, environment
configuration and the CI/CD handoff — are documented in
[`docs/deployment.md`](docs/deployment.md).

## Project Status

The initial repository structure and development environments have been established. Application functionality will be implemented incrementally through milestones and development tickets managed in Trello.
