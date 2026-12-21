#!/usr/bin/env bash
# Nightly restore drill on lil-ops: proves the newest backup from the learning server can actually be restored.
# Checks: checksums, age (< 30 hours), every database restores into a throwaway PostgreSQL, key tables have rows,
# Moodle files and portal documents archives are readable. Reports to the status page; an email alert fires on failure.
set -uo pipefail
ROOT=/srv/backups
ENVF=/opt/lil/deploy/ops/.env
TOKEN=$(grep '^GATUS_PUSH_TOKEN=' "$ENVF" | cut -d= -f2-)
IP=$(grep '^OPS_PRIVATE_IP=' "$ENVF" | cut -d= -f2-)
push() { # key success error
  curl -fsS -X POST -H "Authorization: Bearer $TOKEN" "http://$IP:8080/api/v1/endpoints/$1/external?success=$2&error=$(printf %s "$3" | jq -sRr @uri)" > /dev/null || true
}
fail() { echo "$(date -u +%FT%TZ) DRILL FAILED: $*"; docker rm -f lil-drill-pg > /dev/null 2>&1; push backups_restore-drill false "$*"; exit 1; }

latest=$(ls -1d "$ROOT"/20??-??-?? 2>/dev/null | tail -1)
[ -n "$latest" ] || { push backups_backup-copied-to-second-server false "no backup copied yet"; fail "no backup has been copied to this server"; }
age=$(( $(date +%s) - $(stat -c %Y "$latest/SHA256SUMS") ))
if [ "$age" -ge 108000 ]; then push backups_backup-copied-to-second-server false "newest copy is $((age / 3600)) hours old"; fail "newest backup $(basename "$latest") is $((age / 3600)) hours old"; fi
push backups_backup-copied-to-second-server true ""
(cd "$latest" && sed "s#  .*/#  #" SHA256SUMS | sha256sum -c --quiet -) || fail "checksums do not match in $(basename "$latest")"
tar -tzf "$latest/moodledata.tar.gz" > /dev/null || fail "Moodle files archive unreadable"
tar -tzf "$latest/portal-documents.tar.gz" > /dev/null || fail "portal documents archive unreadable"

docker rm -f lil-drill-pg > /dev/null 2>&1
docker run -d --name lil-drill-pg --network none -e POSTGRES_PASSWORD=drill-only docker.io/library/postgres:17.12-alpine > /dev/null || fail "could not start PostgreSQL"
for i in $(seq 1 60); do docker exec lil-drill-pg pg_isready -U postgres -q && break; sleep 2; done
gunzip -c "$latest/postgres.sql.gz" | docker exec -i lil-drill-pg psql -U postgres -q -o /dev/null > /tmp/lil-drill.log 2>&1
grep -v 'role "postgres" already exists' /tmp/lil-drill.log | grep -q 'ERROR' && fail "restore reported errors: $(grep ERROR /tmp/lil-drill.log | grep -v 'already exists' | head -2 | tr '\n' ' ')"
q() { docker exec lil-drill-pg psql -U postgres -d "$1" -tAc "$2" 2>/dev/null; }
mu=$(q moodle "SELECT count(*) FROM mdl_user WHERE deleted = 0")
mc=$(q moodle "SELECT count(*) FROM mdl_course WHERE id > 1")
au=$(q authentik "SELECT count(*) FROM authentik_core_user")
ps=$(q portal "SELECT count(*) FROM students_student")
docker rm -f lil-drill-pg > /dev/null 2>&1
[ "${mc:-0}" -ge 9 ] || fail "Moodle courses missing after restore ($mc)"
[ "${mu:-0}" -ge 2 ] || fail "Moodle users missing after restore ($mu)"
[ "${au:-0}" -ge 1 ] || fail "sign-in accounts missing after restore ($au)"
[ -n "$ps" ] || fail "portal database missing after restore"
msg="$(basename "$latest"): $mc courses, $mu Moodle users, $au accounts, $ps students restored"
echo "$(date -u +%FT%TZ) drill ok: $msg"
printf '{"at":"%s","backup":"%s","moodle_courses":%s,"moodle_users":%s,"accounts":%s,"students":%s}\n' \
  "$(date -u +%FT%TZ)" "$(basename "$latest")" "$mc" "$mu" "$au" "$ps" > "$ROOT/last-drill.json"
push backups_restore-drill true ""
find "$ROOT" -mindepth 1 -maxdepth 1 -type d -name '20??-??-??' -mtime +14 -exec rm -rf {} +
