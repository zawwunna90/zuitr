-- 1. Create a dedicated database for the project
CREATE DATABASE zuitr;

-- 2. Create a dedicated application user / role
CREATE USER zuitr_db_user WITH ENCRYPTED PASSWORD 'X*63CZ+|-8C33y6$';

-- 3. Grant privileges on the database to the application user
GRANT ALL PRIVILEGES ON DATABASE zuitr TO zuitr_db_user;

-- 4. Connect to the new database to set schema-level permissions
\c zuitr;

-- 5. Grant usage and creation rights on the public schema
GRANT ALL ON SCHEMA public TO zuitr_db_user;

-- 6. Set default privileges for future tables/sequences created in public schema
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO zuitr_db_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO zuitr_db_user;

-- 7. Enable helpful built-in extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
