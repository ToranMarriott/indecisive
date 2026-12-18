CREATE TABLE IF NOT EXISTS schema_migrations (
    version    integer PRIMARY KEY,
    filename   text NOT NULL,
    applied_at timestamptz NOT NULL DEFAULT now()
);

INSERT INTO schema_migrations (version, filename)
VALUES (1, '001_create_schema_migrations.sql')
ON CONFLICT (version) DO NOTHING;
