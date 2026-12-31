#!/usr/bin/env bash
# Idempotent provisioning of the LIL production server (Ubuntu 24.04). Run as root by .github/workflows/hetzner-deploy.yml.
# Never prints secrets. Generated passwords stay on the server in /opt/lil/deploy/.env and /root/lil-credentials.txt (mode 600).
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
note() { echo "::notice title=provision::$*"; }
LIL=/opt/lil
ENVF=$LIL/deploy/.env
fail() {
  echo "::error title=provision::failed at line $1: $2"
  if [ -d "$LIL/deploy" ]; then cd "$LIL/deploy"; docker compose ps -a --format '{{.Service}} {{.State}} {{.Status}}' 2>&1 | sed 's/^/::warning title=ps::/'
    for s in postgres moodle authentik-server authentik-worker cloudflared; do docker compose logs --tail 6 "$s" 2>&1 | tail -6 | sed "s/^/::warning title=$s::/"; done; fi
}
trap 'fail $LINENO "$BASH_COMMAND"' ERR
gen() { openssl rand -base64 36 | tr -d '/+=\n' | cut -c1-32; }

# ---------- packages and automatic security updates ----------
apt-get update -qq
apt-get -y -qq -o Dpkg::Options::=--force-confold upgrade
apt-get -y -qq install docker.io docker-compose-v2 unattended-upgrades fail2ban ufw rsync jq curl ca-certificates rclone > /dev/null
cat > /etc/apt/apt.conf.d/52lil-unattended <<'C'
Unattended-Upgrade::Automatic-Reboot "true";
Unattended-Upgrade::Automatic-Reboot-Time "03:30";
Unattended-Upgrade::Remove-Unused-Dependencies "true";
C
printf 'APT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n' > /etc/apt/apt.conf.d/20auto-upgrades

# ---------- SSH: keys only ----------
cat > /etc/ssh/sshd_config.d/00-lil-hardening.conf <<'C'
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin prohibit-password
MaxAuthTries 3
X11Forwarding no
AllowAgentForwarding no
C
sshd -t && systemctl reload ssh
note "SSH: key login only, password login off (Hetzner web console still works)"

# ---------- firewall and brute-force protection ----------
ufw default deny incoming > /dev/null
ufw default allow outgoing > /dev/null
ufw limit 22/tcp > /dev/null
ufw --force enable > /dev/null
systemctl enable --now fail2ban > /dev/null 2>&1
note "ufw: only SSH inbound (rate limited); fail2ban on"

# ---------- swap ----------
if ! swapon --show | grep -q .; then
  fallocate -l 4G /swapfile && chmod 600 /swapfile && mkswap /swapfile > /dev/null && swapon /swapfile
  grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
  sysctl -qw vm.swappiness=10; echo 'vm.swappiness=10' > /etc/sysctl.d/90-lil.conf
fi

# ---------- data volume (never formats or deletes anything) ----------
DATA=/srv/lil
VOL=$(ls /dev/disk/by-id/scsi-0HC_Volume_* 2>/dev/null | head -1 || true)
if [ -n "$VOL" ]; then
  MP=$(findmnt -no TARGET "$(readlink -f "$VOL")" | head -1 || true)
  if [ -z "$MP" ]; then
    UUID=$(blkid -s UUID -o value "$VOL")
    mkdir -p /mnt/lil-volume
    grep -q "$UUID" /etc/fstab || echo "UUID=$UUID /mnt/lil-volume ext4 discard,nofail,defaults 0 2" >> /etc/fstab
    mount /mnt/lil-volume; MP=/mnt/lil-volume
  fi
  mkdir -p "$MP/lil"; ln -sfn "$MP/lil" /srv/lil
  note "data volume mounted at $MP (LIL data in $MP/lil, $(df -h "$MP" | awk 'NR==2{print $4}') free)"
else
  mkdir -p "$DATA"; note "no Hetzner volume found; data on the system disk"
fi
mkdir -p /srv/lil/backups /srv/lil/docker

# ---------- Docker on the data volume ----------
if [ ! -f /etc/docker/daemon.json ]; then
  printf '{"data-root": "/srv/lil/docker", "log-driver": "local", "log-opts": {"max-size": "20m"}, "live-restore": true}\n' > /etc/docker/daemon.json
  systemctl restart docker
fi
systemctl enable --now docker > /dev/null 2>&1
note "docker $(docker version --format '{{.Server.Version}}') with data on /srv/lil/docker"

# ---------- secrets on the server only ----------
umask 077
if [ ! -f "$ENVF" ]; then
  sed -e "s|^POSTGRES_PASSWORD=.*|POSTGRES_PASSWORD=$(gen)|" -e "s|^MOODLE_DB_PASS=.*|MOODLE_DB_PASS=$(gen)|" \
      -e "s|^AUTHENTIK_DB_PASS=.*|AUTHENTIK_DB_PASS=$(gen)|" -e "s|^AUTHENTIK_SECRET_KEY=.*|AUTHENTIK_SECRET_KEY=$(gen)$(gen)|" \
      -e "s|^SMTP_LOGIN=.*|SMTP_LOGIN=c95d22001@smtp-brevo.com|" "$LIL/deploy/.env.example" > "$ENVF"
  { echo "MOODLE_ADMIN_PASS=$(gen)Aa1!"; echo "AUTHENTIK_BOOTSTRAP_PASSWORD=$(gen)"; echo "AUTHENTIK_BOOTSTRAP_EMAIL=legasinstitute@gmail.com"; } >> "$ENVF"
  note "created deploy/.env with new random passwords"
fi
grep -q '^BACKUP_PASSPHRASE=' "$ENVF" || echo "BACKUP_PASSPHRASE=$(gen)$(gen)" >> "$ENVF"
grep -q '^MOODLE_OIDC_SECRET=' "$ENVF" || echo "MOODLE_OIDC_SECRET=$(gen)$(gen)" >> "$ENVF"
# Learner portal (my.legasinstitute.com)
grep -q '^LIL_DOWNLOADS_DIR=' "$ENVF" || echo "LIL_DOWNLOADS_DIR=/opt/lil-downloads" >> "$ENVF"
mkdir -p /opt/lil-downloads
grep -q '^PORTAL_SECRET_KEY=' "$ENVF" || echo "PORTAL_SECRET_KEY=$(gen)$(gen)" >> "$ENVF"
grep -q '^PORTAL_DB_PASS=' "$ENVF" || echo "PORTAL_DB_PASS=$(gen)" >> "$ENVF"
grep -q '^PORTAL_OIDC_SECRET=' "$ENVF" || echo "PORTAL_OIDC_SECRET=$(gen)$(gen)" >> "$ENVF"
grep -q '^PORTAL_INTERNAL_KEY=' "$ENVF" || echo "PORTAL_INTERNAL_KEY=$(gen)$(gen)" >> "$ENVF"
grep -q '^PORTAL_FILE_KEY=' "$ENVF" || echo "PORTAL_FILE_KEY=$(openssl rand -base64 32 | tr '+/' '-_' | tr -d '\n')" >> "$ENVF"
setkey() { if [ -s "$2" ]; then v=$(cat "$2"); sed -i "s|^$1=.*|$1=$v|" "$ENVF"; rm -f "$2"; fi; }
grep -q "^MOODLE_WS_TOKEN=" "$ENVF" || echo "MOODLE_WS_TOKEN=" >> "$ENVF"
setkey SMTP_KEY /root/.lil-smtp-key
setkey MOODLE_WS_TOKEN /root/.lil-moodle-token
setkey CLOUDFLARE_TUNNEL_TOKEN /root/.lil-tunnel-token
for k in GOOGLE_CLIENT_ID GOOGLE_CLIENT_SECRET; do grep -q "^$k=" "$ENVF" || echo "$k=" >> "$ENVF"; done
setkey GOOGLE_CLIENT_ID /root/.lil-google-id
setkey GOOGLE_CLIENT_SECRET /root/.lil-google-secret
# Private-network address: the Console on lil-ops reaches the portal here over 10.42.0.0/16.
# Join the network if a previous ops deploy left the helper, then record the address for compose
# (portal binds its internal port to it) and open the firewall to the private subnet only.
[ -x /usr/local/sbin/lil-private-net ] && /usr/local/sbin/lil-private-net || true
LEARN_PRIV=$(ip -4 -o addr show 2>/dev/null | awk '$4 ~ /^10\.42\./ {sub(/\/.*/,"",$4); print $4; exit}')
if [ -n "${LEARN_PRIV:-}" ]; then
  if grep -q '^LEARN_PRIVATE_IP=' "$ENVF"; then sed -i "s|^LEARN_PRIVATE_IP=.*|LEARN_PRIVATE_IP=$LEARN_PRIV|" "$ENVF"; else echo "LEARN_PRIVATE_IP=$LEARN_PRIV" >> "$ENVF"; fi
  command -v ufw > /dev/null && ufw allow from 10.42.0.0/16 to any port 8000 proto tcp > /dev/null 2>&1 || true
  note "portal reachable to the Console on $LEARN_PRIV:8000 (private subnet only)"
else
  note "no private-network address yet; Console link stays offline until the next deploy"
fi
chmod 600 "$ENVF"
if [ -s /root/.lil-offsite ]; then
  install -m 700 -d /root/.config/rclone
  install -m 600 /root/.lil-offsite /root/.config/rclone/rclone.conf; rm -f /root/.lil-offsite
  note "off-site backup storage configured"
fi
{
  echo "LIL production credentials (keep private). Generated $(date -u +%F)."
  echo "Moodle: https://learn.legasinstitute.com  user: admin  password: $(grep ^MOODLE_ADMIN_PASS= "$ENVF" | cut -d= -f2-)"
  echo "authentik: https://id.legasinstitute.com  user: akadmin  password: $(grep ^AUTHENTIK_BOOTSTRAP_PASSWORD= "$ENVF" | cut -d= -f2-)"
  echo "Off-site backup passphrase (needed to decrypt backups; store in Bitwarden): $(grep ^BACKUP_PASSPHRASE= "$ENVF" | cut -d= -f2-)"
} > /root/lil-credentials.txt
chmod 600 /root/lil-credentials.txt
umask 022

# ---------- stack ----------
cd "$LIL/deploy"
PROFILE=""
grep -q '^CLOUDFLARE_TUNNEL_TOKEN=CHANGE_ME' .env || PROFILE="--profile public"
docker compose $PROFILE build -q moodle portal
docker compose up -d --wait --wait-timeout 600 postgres
sh "$LIL/deploy/postgres/ensure-portal.sh"
docker compose up -d --wait --wait-timeout 600 postgres moodle authentik-server authentik-worker site portal

if [ ! -f /srv/lil/.moodle-installed ]; then
  docker compose exec -T -u www-data moodle php /var/www/moodle/admin/cli/install_database.php \
    --agree-license --fullname="Legas Institute of Learning" --shortname="LIL" \
    --adminuser=admin --adminpass="$(grep ^MOODLE_ADMIN_PASS= .env | cut -d= -f2-)" --adminemail=legasinstitute@gmail.com > /dev/null
  touch /srv/lil/.moodle-installed
  note "Moodle installed"
fi
docker compose exec -T -u www-data moodle php /var/www/moodle/admin/cli/upgrade.php --non-interactive > /dev/null || true
docker compose $PROFILE up -d
# compose does not notice a changed file behind a bind mount: the web server would keep its old rules
if docker compose run --rm --no-deps -T site nginx -t > /dev/null 2>&1; then
  docker compose up -d --no-deps --force-recreate --wait --wait-timeout 60 site && note "website server restarted with the current rules"
else
  echo "::warning title=site::deploy/site/nginx.conf is not valid; the website keeps its running rules"
fi
o=$(grep '^MOODLE_OIDC_SECRET=' .env | cut -d= -f2- | docker compose exec -T -u www-data moodle php /var/www/moodle/admin/cli/lil_oauth2.php --idp=https://id.legasinstitute.com 2>&1 | tail -3 | tr '\n' ' ')
note "SSO: $o"
o=$(docker compose exec -T -u www-data moodle php /var/www/moodle/admin/cli/lil_site.php 2>&1 | tail -2 | tr '\n' ' ')
note "Moodle home: $o"
if [ -n "${PROFILE:-}" ]; then
  a=$(curl -s -o /dev/null -w '%{redirect_url}' https://learn.legasinstitute.com/lil/start.php || true)
  c=$(curl -s -o /dev/null -w '%{http_code} %{redirect_url}' "$a" | cut -c1-120 || true)
  note "Sign-in path: start -> ${a%%\?*} -> $c"
fi
docker compose logs --since 15m authentik-server 2>/dev/null | grep -iE 'invalid_request|malformed|"error"|token' | grep -v healthcheck | tail -4 | cut -c1-400 | sed 's/^/::warning title=aklog::/' || true
o=$(docker compose exec -T -e CONSOLE_OIDC_SECRET="$(grep '^CONSOLE_OIDC_SECRET=' .env | cut -d= -f2-)" authentik-worker ak shell -c "$(cat /opt/lil/identity/scripts/ak_secrets.py)" 2>&1 | grep -E '^identity:|Error' | tail -3 | tr '\n' ' ')
note "$o"
note "all services: $(docker compose ps --format '{{.Service}}' | tr '\n' ' ')"

IMP=""
if [ -d /opt/lil-bundles ]; then
  docker compose cp /opt/lil-bundles/. moodle:/tmp/bundles > /dev/null
  for b in /opt/lil-bundles/*.json; do
    docker compose exec -T -u www-data moodle php /var/www/moodle/admin/cli/lil_import.php --bundle=/tmp/bundles/$(basename "$b") > /tmp/imp.txt
    IMP="$IMP $(basename "$b" .json)[$(tail -1 /tmp/imp.txt | grep -o '[0-9]* created' | head -1)]"
  done
  note "imported:$IMP"
  # once more after the import, so that new lessons, checks and tasks open in order from the first minute
  o=$(docker compose exec -T -u www-data moodle php /var/www/moodle/admin/cli/lil_site.php 2>&1 | tail -1)
  note "course order: $o"
fi

# ---------- queued email (announcements, session invitations) ----------
printf '* * * * * root cd %s && flock -n /run/lil-outbox.lock docker compose exec -T portal python3 manage.py send_outbox >> /var/log/lil-outbox.log 2>&1\n' "$LIL/deploy" > /etc/cron.d/lil-outbox
note "queued email goes out each minute"

# ---------- nightly backups (14 days) ----------
install -m 700 "$LIL/infra/hetzner/backup.sh" /usr/local/sbin/lil-backup
echo '15 2 * * * root /usr/local/sbin/lil-backup >> /var/log/lil-backup.log 2>&1' > /etc/cron.d/lil-backup
note "nightly backups at 02:15 to /srv/lil/backups (plus Hetzner server backups)"
if [ -f /root/.config/rclone/rclone.conf ] && grep -q '^\[offsite\]' /root/.config/rclone/rclone.conf; then
  if rclone lsf offsite:lil-backups/ 2>/dev/null | grep -q "^$(date -u +%F).tar.enc$"; then
    note "off-site: today's encrypted backup is already in R2"
  else
    /usr/local/sbin/lil-backup >> /var/log/lil-backup.log 2>&1 && rclone lsf offsite:lil-backups/ | grep -q "^$(date -u +%F).tar.enc$" \
      && note "off-site: encrypted backup uploaded to R2 ($(rclone size --json offsite:lil-backups/ | jq -r '.bytes/1048576|floor') MB stored)" \
      || echo "::warning title=offsite::upload to R2 failed; see /var/log/lil-backup.log"
  fi
fi

# ---------- health ----------
m=$(curl -s -o /dev/null -w '%{http_code}' -H 'Host: learn.legasinstitute.com' -H 'X-Forwarded-Proto: https' http://127.0.0.1:8080/login/index.php?loginredirect=0 || true)
a=$(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9000/-/health/live/ || true)
p=$(docker compose exec -T portal python3 -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/healthz').status)" 2>/dev/null || echo down)
g=$(docker compose exec -T moodle php -r 'echo @file_get_contents("http://portal:8000/healthz") ?: "unreachable";' 2>/dev/null || true)
note "health: Moodle login page HTTP $m; authentik HTTP $a; portal $p; Moodle->portal $g; public tunnel: ${PROFILE:+on}${PROFILE:-off}"
if [ -n "$PROFILE" ]; then
  sleep 20
  pl=$(curl -s -o /dev/null -w '%{http_code}' https://learn.legasinstitute.com/login/index.php?loginredirect=0 || true)
  pi=$(curl -s -o /dev/null -w '%{http_code}' https://id.legasinstitute.com/-/health/live/ || true)
  ps=$(curl -s -o /dev/null -w "%{http_code}" https://legasinstitute.com/ || true)
  pm=$(curl -s -o /dev/null -w "%{http_code}" https://my.legasinstitute.com/healthz || true)
  pd=$(curl -s -o /dev/null -w "%{http_code} %{size_download}B" https://legasinstitute.com/downloads/lil-labkit-windows-x64.zip || true)
  note "downloads: Windows Lab Kit HTTP $pd"
  pli=$(curl -s -o /dev/null -w '%{http_code} %{redirect_url}' https://my.legasinstitute.com/login/ | cut -c1-90 || true)
  note "public: site HTTP $ps; learn HTTP $pl; id HTTP $pi; portal HTTP $pm; portal login -> $pli"
  t() { curl -s -o /dev/null -w '%{time_starttransfer}s' "$1" || echo "?"; }
  note "speed (first byte, from the server through Cloudflare): site $(t https://legasinstitute.com/) / again $(t https://legasinstitute.com/); learn login $(t https://learn.legasinstitute.com/login/index.php?loginredirect=0); portal $(t https://my.legasinstitute.com/); id $(t https://id.legasinstitute.com/-/health/live/)"
  m1=$(curl -s -o /dev/null -w '%{time_starttransfer}' -H 'Host: learn.legasinstitute.com' -H 'X-Forwarded-Proto: https' http://127.0.0.1:8080/login/index.php?loginredirect=0 || true)
  note "speed at origin (no network): Moodle login ${m1}s"
fi
note "disk: $(df -h / | awk 'NR==2{print $5" used of "$2}'); memory: $(free -m | awk '/Mem/{print $3"/"$2" MB"}')"
