import os
import re
from pathlib import Path
import pytest
from app import create_app
from database.connection import DatabaseConnection

MIGRATIONS_DIR = Path(__file__).parent.parent / "database" / "migrations"


def apply_migrations(db):
    for migration in sorted(MIGRATIONS_DIR.glob("*.sql")):
        db.execute(migration.read_text())


def expected_tables():
    """The tables the reset fixture should leave behind: those created by
    the migrations. Derived from the migration files' own DDL so new
    migrations are picked up automatically.
    """
    tables = set()
    for migration in sorted(MIGRATIONS_DIR.glob("*.sql")):
        sql = migration.read_text()
        for match in re.finditer(
            r"CREATE TABLE(?: IF NOT EXISTS)?\s+(\w+)", sql, re.IGNORECASE
        ):
            tables.add(match.group(1))
    return sorted(tables)


@pytest.fixture(scope="session")
def db():
    if not os.getenv("TEST_DATABASE_URL"):
        pytest.skip(
            "TEST_DATABASE_URL is not set — run `make db-start` from the "
            "repository root and add the local DB URLs to backend/.env "
            "(see backend/.env.example)"
        )
    db = DatabaseConnection(env_var="TEST_DATABASE_URL", require_test_database=True)
    db.connect()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(autouse=True)
def reset_test_database(db):
    rows = db.execute(
        "SELECT tablename FROM pg_tables "
        "WHERE schemaname = 'public' AND tablename <> 'schema_migrations'"
    ) or []
    for row in rows:
        db.execute(f'DROP TABLE IF EXISTS "{row["tablename"]}" CASCADE')

    apply_migrations(db)


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True

    return app.test_client()
