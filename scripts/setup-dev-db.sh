#!/usr/bin/env bash

# Contains
#   make db-start
#   make db-reset
#   make db-stop
# Details of these found in the Makefile and in the README

# Freshly created databases are initialised with the baseline schema
# (backend/database/schema.sql) and seed data (backend/database/seed.sql)
# Pending migrations are applied separately via `make db-migrate`
#
# Environment overrides:
#   DEV_DB       (default: indecisive)
#   TEST_DB      (default: indecisive_test)
#   DB_PORT  (default: 5433)

set -euo pipefail

DEV_DB="${DEV_DB:-indecisive}"
TEST_DB="${TEST_DB:-indecisive_test}"
DB_PORT="${DB_PORT:-5433}"

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
COMPOSE=(docker compose -f "$REPO_ROOT/docker-compose.yml" -f "$REPO_ROOT/docker-compose.dev.yml")

export POSTGRES_DB="$DEV_DB"
export POSTGRES_USER="$DEV_DB"
export POSTGRES_PASSWORD="$DEV_DB"
export COMPOSE_PROJECT_NAME="indecisive-dev"
export FRONTEND_ORIGIN="http://localhost:5173"
export DATABASE_URL="postgresql://$DEV_DB:$DEV_DB@localhost:$DB_PORT/$DEV_DB"
export SECRET_KEY="dev-only"

RESET=false
if [[ "${1:-}" == "--reset" ]]; then
  RESET=true
fi

if $RESET; then
  echo "removing dev database volume"
  "${COMPOSE[@]}" stop db
  "${COMPOSE[@]}" rm -f db
  docker volume rm "${COMPOSE_PROJECT_NAME}_postgres_data"
fi

echo "starting postgres 17 container (host port $DB_PORT)"
"${COMPOSE[@]}" up -d --no-deps db

echo "waiting for postgres to accept connections"
until "${COMPOSE[@]}" exec -T db pg_isready -U "$DEV_DB" -q; do
  sleep 1
done

SCHEMA_FILE="$REPO_ROOT/backend/database/schema.sql"
SEED_FILE="$REPO_ROOT/backend/database/seed.sql"

# The init script only runs on first volume creation, so ensure both
# databases exist even when reusing an existing volume. POSTGRES_DB may
# differ from DEV_DB (e.g. after a reset), so connect to postgres itself.
for db in "$DEV_DB" "$TEST_DB"; do
  exists=$("${COMPOSE[@]}" exec -T db psql -U "$DEV_DB" -d postgres -qAt \
            -c "SELECT 1 FROM pg_database WHERE datname = '$db'")
  if [[ "$exists" == "1" ]]; then
    echo "$db already exists"
  else
    echo "creating $db"
    "${COMPOSE[@]}" exec -T db psql -U "$DEV_DB" -d postgres -qc \
      "CREATE DATABASE $db"

    # Initialise a fresh database with the baseline schema and seed data
    echo "  applying baseline schema"
    "${COMPOSE[@]}" exec -T db psql -U "$DEV_DB" -d "$db" -v ON_ERROR_STOP=1 \
      < "$SCHEMA_FILE"
    if [[ -f "$SEED_FILE" ]]; then
      echo "  applying seed data"
      "${COMPOSE[@]}" exec -T db psql -U "$DEV_DB" -d "$db" -v ON_ERROR_STOP=1 \
        < "$SEED_FILE"
    fi
  fi
done

echo
echo "Dev  database: postgresql://localhost:$DB_PORT/$DEV_DB"
echo "Test database: postgresql://localhost:$DB_PORT/$TEST_DB"
