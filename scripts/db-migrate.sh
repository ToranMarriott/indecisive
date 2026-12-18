#!/usr/bin/env bash
#
# Applies pending SQL migrations to a database, in order.
#
# Migrations live in backend/database/migrations/ as NNN_name.sql files.
# Applied versions are tracked in the schema_migrations table, so running
# this repeatedly is safe and never destroys existing data — only the
# migrations that haven't been applied yet are executed, each inside its
# own transaction.
#
# Usage:
#   make db-migrate                  # apply pending migrations to the dev database
#   make db-migrate TEST_DB=indecisive_test   # ...to the test database
#
# Environment overrides:
#   DEV_DB / TEST_DB / DB_PORT  (same as setup-dev-db.sh)

set -euo pipefail

DEV_DB="${DEV_DB:-indecisive}"
TEST_DB="${TEST_DB:-indecisive_test}"
DB_PORT="${DB_PORT:-5433}"

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MIGRATIONS_DIR="$REPO_ROOT/backend/database/migrations"

# Same inline environment as setup-dev-db.sh: the base compose file
# interpolates from the root .env, which a dev machine may not have.
export POSTGRES_DB="$DEV_DB"
export POSTGRES_USER="$DEV_DB"
export POSTGRES_PASSWORD="$DEV_DB"
export COMPOSE_PROJECT_NAME="indecisive-dev"
export FRONTEND_ORIGIN="http://localhost:5173"
export DATABASE_URL="postgresql://$DEV_DB:$DEV_DB@localhost:$DB_PORT/$DEV_DB"
export SECRET_KEY="dev-only"

compose_db() {
  docker compose -f "$REPO_ROOT/docker-compose.yml" \
                 -f "$REPO_ROOT/docker-compose.dev.yml" \
                 exec -T db "$@"
}

# The target database must exist; point the user at db-start if not.
if [[ "$(compose_db psql -U "$DEV_DB" -d postgres -qAt \
        -c "SELECT 1 FROM pg_database WHERE datname = '$DEV_DB'")" != "1" ]]; then
  echo "database '$DEV_DB' does not exist — run 'make db-start' first" >&2
  exit 1
fi

# Target database: DEV_DB by default, or TEST_DB when invoked with the
# single argument "test". `make db-migrate` passes "test" because local
# day-to-day work happens against the test database; the dev database is
# primarily seeded and accessed on the EC2 instance.
TARGET_DB="$DEV_DB"
if [[ "${1:-}" == "test" ]]; then
  TARGET_DB="$TEST_DB"
fi

if [[ "$(compose_db psql -U "$DEV_DB" -d postgres -qAt \
        -c "SELECT 1 FROM pg_database WHERE datname = '$TARGET_DB'")" != "1" ]]; then
  echo "database '$TARGET_DB' does not exist — run 'make db-start' first" >&2
  exit 1
fi

# The tracking table may not exist yet on a database created before the
# migration runner was introduced. Create it if missing; individual
# migrations record their own version row.
compose_db psql -U "$DEV_DB" -d "$TARGET_DB" -qAt -c \
  "CREATE TABLE IF NOT EXISTS schema_migrations (
     version    integer PRIMARY KEY,
     filename   text NOT NULL,
     applied_at timestamptz NOT NULL DEFAULT now()
  )" 2>/dev/null > /dev/null || true

applied=0
for migration in "$MIGRATIONS_DIR"/*.sql; do
  filename="$(basename "$migration")"
  version="${filename%%_*}"

  already=$(compose_db psql -U "$DEV_DB" -d "$TARGET_DB" -qAt -c \
    "SELECT 1 FROM schema_migrations WHERE version = $version" 2>/dev/null || true)

  if [[ "$already" == "1" ]]; then
    continue
  fi

  echo "applying $filename to $TARGET_DB"
  compose_db psql -U "$DEV_DB" -d "$TARGET_DB" -v ON_ERROR_STOP=1 <<SQL
BEGIN;
$(cat "$migration")
COMMIT;
SQL
  applied=$((applied + 1))
done

if [[ "$applied" -eq 0 ]]; then
  echo "no pending migrations"
else
  echo "applied $applied migration(s)"
fi
