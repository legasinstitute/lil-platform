#!/usr/bin/env bash
# Nightly LIL backup: databases, Moodle files and portal documents, kept 14 days on the data volume.
# If off-site storage is configured (/root/.config/rclone/rclone.conf with remote "offsite"), an encrypted copy is uploaded too.
set -euo pipefail
cd /opt/lil/deploy
day=$(date -u +%F)
d=/srv/lil/backups/$day
mkdir -p "$d"; chmod 700 /srv/lil/backups "$d"
docker compose exec -T postgres pg_dumpall -U postgres | gzip > "$d/postgres.sql.gz"
docker compose exec -T moodle tar -C /var/moodledata -czf - --exclude=cache --exclude=localcache --exclude=sessions --exclude=temp . > "$d/moodledata.tar.gz"
docker compose exec -T portal tar -C /data -czf - . > "$d/portal-documents.tar.gz"  # already encrypted files
cp /opt/lil/deploy/.env "$d/env.backup"; chmod 600 "$d/env.backup"
rm -f "$d/SHA256SUMS"   # a second backup on the same day must not list the old checksum file
sha256sum "$d"/* > "$d/SHA256SUMS"
find /srv/lil/backups -mindepth 1 -maxdepth 1 -type d -mtime +14 -exec rm -rf {} +
echo "$(date -u +%FT%TZ) local backup ok $(du -sh "$d" | cut -f1)"

# Second copy on lil-ops over the private network (write-only account there); lil-ops restores it every night as a drill.
if [ -f /root/.ssh/lil_ops_backup ] && [ -s /root/.lil-ops-ip ]; then
  rsync -a --checksum --delete -e "ssh -i /root/.ssh/lil_ops_backup -o BatchMode=yes -o StrictHostKeyChecking=accept-new -o ConnectTimeout=20" \
    "$d" "lilbackup@$(cat /root/.lil-ops-ip):./" && echo "$(date -u +%FT%TZ) copy on lil-ops ok" || echo "$(date -u +%FT%TZ) copy on lil-ops FAILED"
fi

if [ -f /root/.config/rclone/rclone.conf ] && grep -q '^\[offsite\]' /root/.config/rclone/rclone.conf; then
  BK=$(grep "^BACKUP_PASSPHRASE=" /opt/lil/deploy/.env | cut -d= -f2-); export BK
  tar -C /srv/lil/backups -cf - "$day" | openssl enc -aes-256-cbc -pbkdf2 -iter 200000 -salt -pass env:BK > "/srv/lil/backups/$day.tar.enc"
  rclone copy --quiet "/srv/lil/backups/$day.tar.enc" offsite:lil-backups/
  rclone delete --quiet --min-age 30d offsite:lil-backups/ || true
  rm -f "/srv/lil/backups/$day.tar.enc"
  echo "$(date -u +%FT%TZ) off-site encrypted copy uploaded"
  # Heartbeat to the status page on lil-ops; no heartbeat for 26 hours sends an alert email.
  if [ -s /root/.lil-status-token ] && [ -s /root/.lil-ops-ip ]; then
    curl -fsS -m 10 -X POST -H "Authorization: Bearer $(cat /root/.lil-status-token)" \
      "http://$(cat /root/.lil-ops-ip):8080/api/v1/endpoints/backups_backup-stored-off-site-in-r2/external?success=true" > /dev/null || true
  fi
fi
