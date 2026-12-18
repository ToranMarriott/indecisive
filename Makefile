# Local dev convenience commands
# Prod/CI commands are found in the README and deployment docs

# The dev database runs postgres:17-alpine in Docker (matching
# prod) on host port 5433. This is so any local Brew postgres services,
# usually on port 5432, are not touched (e.g. I am running postgres 18.7 locally).
# Two databases are created: 
# indecisive (dev_db)
# indecisive_test (test_db)

# Usage:
#   make db-start         # start the container and create both databases
#   make db-reset         # drop the volume and start fresh (wipes data)
#   make db-migrate       # apply pending migrations to the test database (any new files added in database/migrations)
#   make db-psql          # open psql shell in the test database
#   make db-stop          # stop the local container (data is kept)

# All targets pass DEV_DB / TEST_DB / DB_PORT overrides, e.g.:
#   make db-start DB_PORT=5555
# will start both databases on port 5555 instead of 5433

.PHONY: db-start db-reset db-migrate db-psql db-stop

DEV_DB ?= indecisive
TEST_DB ?= indecisive_test
DB_PORT ?= 5433

# Supplies env variables incase you don't already have a .env 
DEV_ENV = \
	COMPOSE_PROJECT_NAME=indecisive-dev \
	POSTGRES_DB=$(DEV_DB) \
	POSTGRES_USER=$(DEV_DB) \
	POSTGRES_PASSWORD=$(DEV_DB) \
	FRONTEND_ORIGIN=http://localhost:5173 \
	DATABASE_URL=postgresql://$(DEV_DB):$(DEV_DB)@localhost:$(DB_PORT)/$(DEV_DB) \
	SECRET_KEY=dev-only

# Starts the dev container and create both dev and test databases
db-start:
	DEV_DB=$(DEV_DB) TEST_DB=$(TEST_DB) DB_PORT=$(DB_PORT) ./scripts/setup-dev-db.sh

# Drops the dev container volume and reinitialises the databases (wiping data)
db-reset:
	DEV_DB=$(DEV_DB) TEST_DB=$(TEST_DB) DB_PORT=$(DB_PORT) ./scripts/setup-dev-db.sh --reset

# Applies pending migrations to the test database
db-migrate:
	DEV_DB=$(DEV_DB) TEST_DB=$(TEST_DB) DB_PORT=$(DB_PORT) ./scripts/db-migrate.sh test

# Opens psql shell in the test database for manual querying
db-psql:
	$(DEV_ENV) docker compose -f docker-compose.yml -f docker-compose.dev.yml \
	exec db psql -U $(DEV_DB) -d $(TEST_DB)

# Stops the dev database container (data is kept)
db-stop:
	$(DEV_ENV) docker compose -f docker-compose.yml -f docker-compose.dev.yml stop db
