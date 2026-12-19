#!/bin/sh
# Creates the Moodle and authentik databases, each with its own user. Runs once, on first start.
# The learner portal database is created by ensure-portal.sh (also works on an existing server).
set -eu
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname postgres <<SQL
CREATE ROLE moodle LOGIN PASSWORD '${MOODLE_DB_PASS}';
CREATE DATABASE moodle OWNER moodle ENCODING 'UTF8' TEMPLATE template0;
CREATE ROLE authentik LOGIN PASSWORD '${AUTHENTIK_DB_PASS}';
CREATE DATABASE authentik OWNER authentik ENCODING 'UTF8' TEMPLATE template0;
SQL
