#!/usr/bin/env bash
#
# Drop the database and build it again from scratch.
#
#     ./postgres/rebuild.sh
#
# schema.sql is all CREATE TABLE, so re-running it over an existing
# database changes nothing -- every statement fails with "already exists"
# and the old column definitions survive. While the project has no data
# worth keeping, dropping and rebuilding is the honest way to apply a
# schema change. Once there is data, this is replaced by migrations.
#
# The role lives in the cluster, not the database, so it survives the
# drop; only the per-database grants have to be reapplied.

set -euo pipefail

DB="${ZUITR_DB_NAME:-zuitr}"
APP_USER="${ZUITR_DB_USER:-zuitr_db_user}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "==> dropping and recreating $DB"
psql -q -d postgres -c "DROP DATABASE IF EXISTS $DB;"
psql -q -d postgres -c "CREATE DATABASE $DB;"
echo " "

echo "==> granting to $APP_USER"
psql -q -d postgres -c "GRANT CONNECT ON DATABASE $DB TO $APP_USER;"
psql -q -d "$DB" -c "GRANT USAGE ON SCHEMA public TO $APP_USER;"
psql -q -d "$DB" -c "ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO $APP_USER;"
psql -q -d "$DB" -c "ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO $APP_USER;"
echo " "

echo "==> schema"
psql -q -v ON_ERROR_STOP=1 -d "$DB" -f "$HERE/schema.sql"
echo " "

echo "==> seed"
psql -q -v ON_ERROR_STOP=1 -d "$DB" -f "$HERE/seed.sql"
echo " "

echo "==> tables"
psql -d "$DB" -c '\dt'
echo " "

echo "==> done"
