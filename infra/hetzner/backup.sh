#!/usr/bin/env bash
# Nightly LIL backup: databases and Moodle files, kept 14 days on the data volume.
set -euo pipefail
cd /opt/lil/deploy
d=/srv/lil/backups/$(date -u +%F)
mkdir -p "$d"; chmod 700 /srv/lil/backups "$d"
docker compose exec -T postgres pg_dumpall -U postgres | gzip > "$d/postgres.sql.gz"
docker compose exec -T moodle tar -C /var/moodledata -czf - --exclude=cache --exclude=localcache --exclude=sessions --exclude=temp . > "$d/moodledata.tar.gz"
sha256sum "$d"/* > "$d/SHA256SUMS"
find /srv/lil/backups -mindepth 1 -maxdepth 1 -type d -mtime +14 -exec rm -rf {} +
echo "$(date -u +%FT%TZ) backup ok $(du -sh "$d" | cut -f1)"
