import os
import pytest
from conftest import expected_tables
from database.connection import DatabaseConnection

TEST_DB_URL = "postgresql://indecisive:indecisive@localhost:5433/indecisive_test"
DEV_DB_URL = "postgresql://indecisive:indecisive@localhost:5433/indecisive"

# Database connectivity

def test_connectivity_without_test_guard(monkeypatch):
    """The default (non-guarded) connection — the one app.py uses — can
    connect to any database, including the dev one."""
    monkeypatch.setenv("DATABASE_URL", DEV_DB_URL)
    db = DatabaseConnection()

    db.connect()
    try:
        assert db.execute("SELECT current_database() AS name") == [
            {"name": "indecisive"}
        ]
    finally:
        db.close()


def test_connectivity_select_one(db):
    # The test database answers a query
    assert db.execute("SELECT 1 AS one") == [{"one": 1}]


def test_connectivity_reports_server_version(db):
    row = db.execute("SHOW server_version")
    assert row[0]["server_version"].startswith("17")


def test_connectivity_uses_the_test_database(db):
    # The connection is to the test database, not dev
    row = db.execute("SELECT current_database() AS name")
    assert row[0]["name"] == "indecisive_test"


# Ensuring test data does not reach dev db

def test_guard_rejects_the_development_database(monkeypatch):
    """A TEST_DATABASE_URL pointing at the dev database is refused."""
    dev_url = os.getenv("DATABASE_URL")
    if not dev_url:
        pytest.skip("DATABASE_URL is not set")

    monkeypatch.setenv("TEST_DATABASE_URL", dev_url)
    db = DatabaseConnection(env_var="TEST_DATABASE_URL", require_test_database=True)

    with pytest.raises(Exception, match="does not look like a test database"):
        db.connect()


def test_guard_rejects_a_non_test_database_name(monkeypatch):
    """Any database that isn't a test database is refused — e.g. a
    developer who pointed TEST_DATABASE_URL at `myapp` by mistake."""
    monkeypatch.setenv(
        "TEST_DATABASE_URL",
        "postgresql://indecisive:indecisive@localhost:5433/myapp",
    )
    db = DatabaseConnection(env_var="TEST_DATABASE_URL", require_test_database=True)

    with pytest.raises(Exception, match="does not look like a test database"):
        db.connect()


def test_guard_rejects_an_unnamed_database(monkeypatch):
    """A URL with no database name is refused."""
    monkeypatch.setenv(
        "TEST_DATABASE_URL",
        "postgresql://indecisive:indecisive@localhost:5433",
    )
    db = DatabaseConnection(env_var="TEST_DATABASE_URL", require_test_database=True)

    with pytest.raises(Exception, match="does not look like a test database"):
        db.connect()


def test_fixture_connection_is_guarded(db):
    """The session fixture's connection passed the guard — prove it by
    checking the guard accepts exactly what the fixture used."""
    probe = DatabaseConnection(env_var="TEST_DATABASE_URL", require_test_database=True)
    probe.connect()
    try:
        assert probe.execute("SELECT current_database() AS name") == [
            {"name": "indecisive_test"}
        ]
    finally:
        probe.close()


# Fixture reset behaviour

def test_reset_leaves_a_clean_database(db):
    """After the autouse reset fixture ran for this test, the database
    contains exactly the tables the migrations define — no tables left
    over from earlier tests in the same run."""
    rows = db.execute(
        "SELECT tablename FROM pg_tables WHERE schemaname = 'public'"
    )
    assert [row["tablename"] for row in rows] == expected_tables()


def test_reset_between_tests(db):
    """Whatever the previous test created is gone by the time this one
    runs, while a table created here exists — proving the autouse fixture
    resets the database between tests rather than once per session."""
    rows = db.execute(
        "SELECT tablename FROM pg_tables "
        "WHERE schemaname = 'public' ORDER BY tablename"
    )
    assert [row["tablename"] for row in rows] == expected_tables()

    db.execute("CREATE TABLE leftover_probe (id int)")
    rows = db.execute(
        "SELECT tablename FROM pg_tables "
        "WHERE schemaname = 'public' ORDER BY tablename"
    )
    assert [row["tablename"] for row in rows] == sorted(
        expected_tables() + ["leftover_probe"]
    )


# Environment variable handling

def test_missing_env_var_explains_how_to_fix_it(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    db = DatabaseConnection()

    with pytest.raises(Exception, match="DATABASE_URL is not set"):
        db.connect()


def test_env_var_is_read_at_connect_time_not_import_time(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", DEV_DB_URL)
    db = DatabaseConnection()

    db.connect()
    try:
        assert db.execute("SELECT 1 AS one") == [{"one": 1}]
    finally:
        db.close()


def test_unreachable_database_explains_how_to_fix_it(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://indecisive:indecisive@localhost:5433/does_not_exist",
    )
    db = DatabaseConnection()

    with pytest.raises(Exception, match="Couldn't connect"):
        db.connect()


# Checks for test db

def test_guard_rejects_the_development_database_name(monkeypatch):
    monkeypatch.setenv("TEST_DATABASE_URL", DEV_DB_URL)
    db = DatabaseConnection(env_var="TEST_DATABASE_URL", require_test_database=True)

    with pytest.raises(Exception, match="does not look like a test database"):
        db.connect()


def test_guard_accepts_indecisive_test(monkeypatch):
    monkeypatch.setenv("TEST_DATABASE_URL", TEST_DB_URL)
    db = DatabaseConnection(env_var="TEST_DATABASE_URL", require_test_database=True)

    db.connect()
    try:
        assert db.execute("SELECT current_database() AS name") == [
            {"name": "indecisive_test"}
        ]
    finally:
        db.close()


def test_guard_accepts_per_developer_test_databases(monkeypatch):
    monkeypatch.setenv(
        "TEST_DATABASE_URL",
        "postgresql://indecisive:indecisive@localhost:5433/indecisive_test_ben",
    )
    db = DatabaseConnection(env_var="TEST_DATABASE_URL", require_test_database=True)

    # The database doesn't exist, so connect() fails — but the guard must
    # have passed first (the error is OperationalError, not the guard).
    with pytest.raises(Exception, match="Couldn't connect"):
        db.connect()


def test_guard_rejects_a_similar_but_not_test_name(monkeypatch):
    # `indecisive_testing` is not a test database: the suffix must be exact.
    monkeypatch.setenv(
        "TEST_DATABASE_URL",
        "postgresql://indecisive:indecisive@localhost:5433/indecisive_testing",
    )
    db = DatabaseConnection(env_var="TEST_DATABASE_URL", require_test_database=True)

    with pytest.raises(Exception, match="does not look like a test database"):
        db.connect()


# execute() and seed()

def test_execute_returns_dict_rows(db):
    db.execute("CREATE TABLE guard_smoke (id int)")
    db.execute("INSERT INTO guard_smoke (id) VALUES (%s)", [1])
    assert db.execute("SELECT id FROM guard_smoke ORDER BY id") == [{"id": 1}]


def test_execute_with_multiple_params(db):
    db.execute("CREATE TABLE param_probe (id int, name text)")
    db.execute(
        "INSERT INTO param_probe (id, name) VALUES (%s, %s)", [1, "one"]
    )
    db.execute("INSERT INTO param_probe (id, name) VALUES (%s, %s)", [2, "two"])
    assert db.execute("SELECT id, name FROM param_probe ORDER BY id") == [
        {"id": 1, "name": "one"},
        {"id": 2, "name": "two"},
    ]


def test_execute_without_params(db):
    assert db.execute("SELECT 1 AS one") == [{"one": 1}]


def test_execute_returns_none_for_statements_without_results(db):
    assert db.execute("CREATE TABLE guard_smoke (id int)") is None


def test_query_before_connect_raises(monkeypatch):
    monkeypatch.setenv("TEST_DATABASE_URL", TEST_DB_URL)
    db = DatabaseConnection(env_var="TEST_DATABASE_URL", require_test_database=True)

    with pytest.raises(Exception, match="was never opened"):
        db.execute("SELECT 1")


def test_seed_runs_a_sql_file(db, tmp_path):
    sql_file = tmp_path / "seed.sql"
    sql_file.write_text(
        "CREATE TABLE guard_smoke (id int);\nINSERT INTO guard_smoke VALUES (42);\n"
    )

    db.seed(str(sql_file))
    assert db.execute("SELECT id FROM guard_smoke") == [{"id": 42}]


def test_seed_with_missing_file_raises(db, tmp_path):
    with pytest.raises(Exception, match="does not exist"):
        db.seed(str(tmp_path / "nope.sql"))


def test_seed_before_connect_raises(monkeypatch):
    monkeypatch.setenv("TEST_DATABASE_URL", TEST_DB_URL)
    db = DatabaseConnection(env_var="TEST_DATABASE_URL", require_test_database=True)

    with pytest.raises(Exception, match="was never opened"):
        db.seed("some_file.sql")


# close()

def test_close_is_idempotent(monkeypatch):
    monkeypatch.setenv("TEST_DATABASE_URL", TEST_DB_URL)
    db = DatabaseConnection(env_var="TEST_DATABASE_URL", require_test_database=True)

    db.close()  # never connected
    db.connect()
    db.close()
    db.close()  # already closed


def test_query_after_close_raises(monkeypatch):
    """close() resets the connection, so execute() must refuse again —
    the same guard as never having connected."""
    monkeypatch.setenv("TEST_DATABASE_URL", TEST_DB_URL)
    db = DatabaseConnection(env_var="TEST_DATABASE_URL", require_test_database=True)

    db.connect()
    db.close()

    with pytest.raises(Exception, match="was never opened"):
        db.execute("SELECT 1")
