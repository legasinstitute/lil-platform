#!/bin/sh
# Creates the learner portal database and user if they do not exist yet (safe to run on every deploy).
# Run from deploy/: sh postgres/ensure-portal.sh   (reads PORTAL_DB_PASS from .env)
set -eu
cd "$(dirname "$0")/.."
PW=$(grep '^PORTAL_DB_PASS=' .env | cut -d= -f2-)
[ -n "$PW" ] || { echo "PORTAL_DB_PASS missing in .env"; exit 1; }
docker compose exec -T postgres psql -v ON_ERROR_STOP=1 -U postgres -d postgres -q -v pw="$PW" <<'SQL'
SELECT 'CREATE ROLE portal LOGIN' WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'portal')\gexec
ALTER ROLE portal WITH LOGIN PASSWORD :'pw';
SELECT 'CREATE DATABASE portal OWNER portal ENCODING ''UTF8'' TEMPLATE template0' WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'portal')\gexec
SQL
echo "portal database ready"
