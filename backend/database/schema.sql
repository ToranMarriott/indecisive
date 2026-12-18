-- Baseline schema for the indecisive database.
--
-- Executed when a fresh development database is created (by
-- scripts/setup-dev-db.sh) and by the test suite's db fixture. Existing
-- tables are left untouched, so it is safe to re-run.
--
-- Schema changes made after the baseline go in database/migrations/ as
-- ordered, numbered files — see docs or the README's migration section.

CREATE TABLE IF NOT EXISTS schema_migrations (
    version    integer PRIMARY KEY,
    filename   text NOT NULL,
    applied_at timestamptz NOT NULL DEFAULT now()
);