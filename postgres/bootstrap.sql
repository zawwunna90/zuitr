-- Zuitr -- one-off database bootstrap.
--
-- Run ONCE, by hand, as a superuser:
--     psql -d postgres -f postgres/bootstrap.sql
--
-- This file deliberately contains no password. Create the role's password
-- separately so it never enters the repository:
--     createuser -P zuitr_db_user
-- then put the same value in .env (which is git-ignored).
--
-- schema.sql creates the tables and can be re-run; this file cannot.

-- 1. A dedicated database for the project
CREATE DATABASE zuitr;

-- 2. A dedicated application role.
--    Created without a password here on purpose -- set it with:
--        ALTER ROLE zuitr_db_user WITH ENCRYPTED PASSWORD :'pw';
--    or create the role with createuser -P before running this file.
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'zuitr_db_user') THEN
        CREATE ROLE zuitr_db_user WITH LOGIN;
    END IF;
END
$$;

-- 3. Database-level privileges
GRANT CONNECT ON DATABASE zuitr TO zuitr_db_user;

-- 4. Connect to the new database for schema-level grants.
--    (psql meta-command: no trailing semicolon.)
\c zuitr

-- 5. The application reads and writes rows; it never creates tables.
GRANT USAGE ON SCHEMA public TO zuitr_db_user;

-- 6. Privileges on tables created from now on by the role running this file
ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO zuitr_db_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT USAGE, SELECT ON SEQUENCES TO zuitr_db_user;
