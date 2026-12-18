-- Creates the test database on first container start
-- Mounted by docker-compose.dev.yml into /docker-entrypoint-initdb.d/
-- Note: this only runs when the container is first set up. Postgres only 
-- adds one database on first start (in this case the default db `indecisive`).
-- This ensures we have both databases present on `docker compose up db`.

CREATE DATABASE indecisive_test;
