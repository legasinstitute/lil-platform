#!/usr/bin/env bash
# Idempotent provisioning of lil-ops (Ubuntu 24.04), run as root by .github/workflows/ops-deploy.yml.
# Same hardening as the learning server. Web services listen on the private network only.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
note() { echo "::notice title=ops::$*"; }
trap 'echo "::error title=ops::failed at line $LINENO: $BASH_COMMAND"' ERR
LIL=/opt/lil; OPS=$LIL/deploy/ops; ENVF=$OPS/.env
gen() { openssl rand -base64 36 | tr -d '/+=\n' | cut -c1-32; }

apt-get update -qq
apt-get -y -qq -o Dpkg::Options::=--force-confold upgrade
apt-get -y -qq install docker.io docker-compose-v2 unattended-upgrades fail2ban ufw rsync jq curl ca-certificates > /dev/null
printf 'Unattended-Upgrade::Automatic-Reboot "true";\nUnattended-Upgrade::Automatic-Reboot-Time "03:45";\nUnattended-Upgrade::Remove-Unused-Dependencies "true";\n' > /etc/apt/apt.conf.d/52lil-unattended
printf 'APT::Periodic::Update-Package-Lists "1";\nAPT::Periodic::Unattended-Upgrade "1";\n' > /etc/apt/apt.conf.d/20auto-upgrades
hostnamectl set-hostname lil-ops

cat > /etc/ssh/sshd_config.d/00-lil-hardening.conf <<'C'
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin prohibit-password
MaxAuthTries 3
X11Forwarding no
AllowAgentForwarding no
C
sshd -t && systemctl reload ssh

# Private network: bring the interface up with DHCP if the image did not.
bash "$LIL/infra/ops/private-net.sh"
PRIV=$(ip -4 -o addr show | awk '$4 ~ /^10\.42\./ {split($4,a,"/"); print a[1]; exit}')
[ -n "$PRIV" ] || { echo "::error title=ops::no private network address"; exit 1; }

ufw default deny incoming > /dev/null; ufw default allow outgoing > /dev/null
ufw limit 22/tcp > /dev/null
ufw allow from 10.42.0.0/16 to any port 8080 proto tcp > /dev/null
ufw --force enable > /dev/null
systemctl enable --now fail2ban > /dev/null 2>&1
note "ssh keys only; ufw: SSH (rate limited) plus private network to the web services; private address $PRIV"

if ! swapon --show | grep -q .; then
  fallocate -l 4G /swapfile && chmod 600 /swapfile && mkswap /swapfile > /dev/null && swapon /swapfile
  grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
  echo 'vm.swappiness=10' > /etc/sysctl.d/90-lil.conf; sysctl -q -p /etc/sysctl.d/90-lil.conf
fi
[ -f /etc/docker/daemon.json ] || { printf '{"log-driver": "local", "log-opts": {"max-size": "20m"}, "live-restore": true}\n' > /etc/docker/daemon.json; systemctl restart docker; }
systemctl enable --now docker > /dev/null 2>&1

# Backups from the learning server arrive over the private network into /srv/backups (write-only rsync, one key).
id lilbackup > /dev/null 2>&1 || useradd --system --create-home --home-dir /home/lilbackup --shell /bin/sh lilbackup
install -d -m 700 -o lilbackup -g lilbackup /srv/backups /home/lilbackup/.ssh
if [ -s /root/.lil-backup-pubkey ]; then
  printf 'restrict,from="10.42.0.0/16",command="/usr/bin/rrsync -wo /srv/backups" %s\n' "$(cat /root/.lil-backup-pubkey)" > /home/lilbackup/.ssh/authorized_keys
  chown lilbackup:lilbackup /home/lilbackup/.ssh/authorized_keys; chmod 600 /home/lilbackup/.ssh/authorized_keys
fi

# Secrets and settings (root-only file).
umask 077
touch "$ENVF"
setkv() { if grep -q "^$1=" "$ENVF"; then sed -i "s|^$1=.*|$1=$2|" "$ENVF"; else echo "$1=$2" >> "$ENVF"; fi; }
grep -q '^GATUS_PUSH_TOKEN=' "$ENVF" || setkv GATUS_PUSH_TOKEN "$(gen)"
setkv OPS_PRIVATE_IP "$PRIV"
setkv SMTP_LOGIN "c95d22001@smtp-brevo.com"
setkv ALERT_EMAIL "legasinstitute@gmail.com"
[ -s /root/.lil-smtp-key ] && setkv SMTP_KEY "$(cat /root/.lil-smtp-key)"
chmod 600 "$ENVF"; umask 022

# Console secrets, generated once and kept in the ops .env. The OIDC secret is shared with the
# learning server's authentik by ops-deploy.yml so the two sides match. Harmless when unused.
grep -q '^CONSOLE_SECRET_KEY=' "$ENVF" || setkv CONSOLE_SECRET_KEY "$(gen)$(gen)"
grep -q '^CONSOLE_DB_PASS=' "$ENVF" || setkv CONSOLE_DB_PASS "$(gen)"
grep -q '^CONSOLE_OIDC_SECRET=' "$ENVF" || setkv CONSOLE_OIDC_SECRET "$(gen)$(gen)"
chmod 600 "$ENVF"

cd "$OPS"
docker compose pull -q
docker compose up -d --remove-orphans
docker compose restart gatus > /dev/null  # pick up a changed gatus.yaml (bind-mounted file is replaced by rsync)
for i in $(seq 1 30); do curl -fsS "http://$PRIV:8080/api/v1/endpoints/statuses" > /dev/null 2>&1 && break; sleep 2; done
curl -fsS "http://$PRIV:8080/api/v1/endpoints/statuses" > /dev/null && note "status monitor up on $PRIV:8080 ($(curl -fsS "http://$PRIV:8080/api/v1/endpoints/statuses" | jq length) checks)"

# The Console (ADR 0004) runs when enabled — by a committed marker file or CONSOLE_ENABLE=1 in the .env.
# Until then this block is skipped and nothing above is affected.
[ -f "$OPS/console.enabled" ] && setkv CONSOLE_ENABLE 1
if grep -q '^CONSOLE_ENABLE=1' "$ENVF"; then
  ufw allow from 10.42.0.0/16 to any port 8001 proto tcp > /dev/null || true
  docker compose --profile console build console
  docker compose --profile console up -d console-db console
  for i in $(seq 1 30); do curl -fsS "http://$PRIV:8001/healthz" > /dev/null 2>&1 && break; sleep 2; done
  curl -fsS "http://$PRIV:8001/healthz" > /dev/null && note "console up on $PRIV:8001" || { echo "::error title=ops::console did not answer on :8001"; exit 1; }
  # Scheduled-change worker every minute; nightly drift check.
  printf '* * * * * root cd %s && docker compose exec -T console python3 manage.py run_scheduled > /dev/null 2>&1\n30 3 * * * root cd %s && docker compose exec -T console python3 manage.py drift_check >> /var/log/lil-console-drift.log 2>&1\n' "$OPS" "$OPS" > /etc/cron.d/lil-console
  note "console scheduled-change worker (1 min) and drift check (03:30 UTC) installed"
fi

install -m 700 "$LIL/infra/ops/restore-drill.sh" /usr/local/sbin/lil-restore-drill
echo '30 4 * * * root /usr/local/sbin/lil-restore-drill >> /var/log/lil-restore-drill.log 2>&1' > /etc/cron.d/lil-restore-drill
note "restore drill nightly at 04:30 UTC; backups kept 14 days in /srv/backups"
