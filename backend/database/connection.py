import os
import psycopg
from psycopg.rows import dict_row


class DatabaseConnection:
    TEST_DATABASE_NAMES = frozenset({"indecisive_test"})
    TEST_DATABASE_SUFFIX = "_test"

    CONNECTION_MESSAGE = (
        "DatabaseConnection.execute: Cannot run a SQL query as the "
        "connection to the database was never opened. Did you make sure "
        "to call the method DatabaseConnection.connect() first (in your "
        "app.py file or in your tests)?"
    )

    def __init__(self, env_var="DATABASE_URL", require_test_database=False):
        self.env_var = env_var
        self.require_test_database = require_test_database
        self.connection = None

    def connect(self):
        url = os.getenv(self.env_var)
        if not url:
            raise Exception(
                f"{self.env_var} is not set. Copy backend/.env.example to "
                "backend/.env and fill it in (run `make db-start` from the "
                "repo root for local development)."
            )

        if self.require_test_database:
            self._check_test_database(url)

        try:
            self.connection = psycopg.connect(url, row_factory=dict_row)
        except psycopg.OperationalError:
            raise Exception(
                f"Couldn't connect to the database using {self.env_var}! "
                "Is the database running? (Local development: run "
                "`make db-start` from the repo root.)"
            )

    def seed(self, sql_filename):
        self._check_connection()
        if not os.path.exists(sql_filename):
            raise Exception(f"File {sql_filename} does not exist")
        with self.connection.cursor() as cursor:
            cursor.execute(open(sql_filename, "r").read())
            self.connection.commit()

    def execute(self, query, params=None):
        self._check_connection()
        with self.connection.cursor() as cursor:
            cursor.execute(query, params)
            if cursor.description is not None:
                result = cursor.fetchall()
            else:
                result = None
            self.connection.commit()
            return result

    def close(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None

    def _check_connection(self):
        if self.connection is None:
            raise Exception(self.CONNECTION_MESSAGE)

    def _check_test_database(self, url):
        database = psycopg.conninfo.conninfo_to_dict(url).get("dbname", "")
        if not self._is_test_database_name(database):
            raise Exception(
                f"{self.env_var} points at database '{database}', which does "
                "not look like a test database. Expected a name in "
                f"{sorted(self.TEST_DATABASE_NAMES)} or ending in "
                f"'{self.TEST_DATABASE_SUFFIX}'."
            )

    def _is_test_database_name(self, name):
        if name in self.TEST_DATABASE_NAMES:
            return True
        return any(
            name.startswith(known) and name[len(known):].startswith("_")
            for known in self.TEST_DATABASE_NAMES
        )
