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

### Database

The local development database runs as `postgres:17-alpine` in Docker — the
same major version as production — published on host port **5433**, so a
Homebrew Postgres on 5432 can keep running undisturbed. Two databases are
created on the one container:

| Database         | Purpose                                                        |
|------------------|----------------------------------------------------------------|
| `indecisive_test`| **The database you work against locally** — the test suite uses it, and it's what `db-psql` and `db-migrate` target |
| `indecisive`     | Development database — primarily seeded and accessed on the EC2 instance |

From the repository root:

```bash
make db-start    # start the container and create both databases
make db-reset    # drop the volume and start fresh
make db-migrate  # apply pending migrations to the test database
make db-psql     # open a psql shell in the test database
make db-stop     # stop the container (data is kept)
```

Freshly created databases are initialised with the baseline schema
(`backend/database/schema.sql`) and seed data (`backend/database/seed.sql`),
then brought up to date with `make db-migrate`. The test suite's reset
fixture rebuilds the schema the same way — by replaying every file in
`backend/database/migrations/` — so tables defined in migrations survive
the reset between tests.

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

### Backend Testing

Backend tests are written using pytest and located in the `backend/tests/`
directory. Run them from the `backend` directory with the virtual
environment activated:

```bash
cd backend
source .venv/bin/activate
python -m pytest
```

Database-backed tests connect to the `indecisive_test` database using
`TEST_DATABASE_URL` from `backend/.env`. The test fixtures open the
connection once per run and reset the database before every test, so tests
always start from a clean, correctly-structured database. The connection is
guarded: a URL that doesn't point at a database named like a test database
is refused, so a test run can never reach the development database.

If `TEST_DATABASE_URL` is unset (e.g. a fresh clone without `backend/.env`,
or CI), the database-backed tests skip rather than fail.

The .env file sets FRONTEND_ORIGIN, which defaults to
http://localhost:5173 for local development. In production this becomes
the instance's public DNS name (http://ec2-...compute.amazonaws.com, no
port) because nginx serves the frontend and proxies /api/* on a single
origin. See [docs/deployment.md](docs/deployment.md) for the full
environment variable reference.

### Database Migrations

Schema changes are made through ordered, numbered SQL files in
`backend/database/migrations/` (e.g. `002_add_ingredients_table.sql`).
Applied versions are tracked in the `schema_migrations` table, so applying
migrations never destroys existing data — only migrations that haven't been
applied yet are executed, each inside its own transaction.

To apply pending migrations to the test database (the database you work
against locally):

```bash
make db-migrate
```

**Writing a migration:** create `backend/database/migrations/NNN_description.sql`
with the next number, using idempotent DDL (`CREATE TABLE IF NOT EXISTS`,
`ADD COLUMN IF NOT EXISTS`, ...) and recording its own version, e.g.:

```sql
INSERT INTO schema_migrations (version, filename)
VALUES (2, '002_description.sql')
ON CONFLICT (version) DO NOTHING;
```

**Applying migrations to an existing database** (including production on
the EC2 instance): the runner is idempotent and safe to re-run, so simply
run `make db-migrate` again after pulling new migrations. Databases created
before the migration runner existed are brought up to date automatically —
the tracking table is created if missing, and the baseline migration
(`001`) records the starting version without touching any data.

To migrate a database other than the test one (e.g. the local dev
database), call the runner directly:

```bash
./scripts/db-migrate.sh        # targets the dev database
./scripts/db-migrate.sh test   # targets the test database
```

> ⚠️ On the EC2 instance the database has no published port, so migrations
> are applied through the container: `docker-compose exec db psql ...`, or
> by copying the migrations directory to the instance and running the same
> SQL. Never run `docker-compose down -v` — it deletes the `postgres_data`
> volume. See [docs/deployment.md](docs/deployment.md).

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
