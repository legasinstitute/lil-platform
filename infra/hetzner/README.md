# Hetzner production server

- Server `lil`: CPX22, Helsinki, Ubuntu 24.04, IPv4 5.222.86.24, Hetzner backups on, 100 GB volume for data.
- Deploys run from `.github/workflows/hetzner-deploy.yml` on every merge to main that changes deploy, content, theme, identity or this folder.
- Access: GitHub Actions only, with the deploy key (secret `LIL_DEPLOY`); Hetzner API token in `HCLOUD_TOKEN`; email key in `BREVO_SMTP_KEY`;
  tunnel token in `CLOUDFLARE_TUNNEL_TOKEN` (when set, the site goes public through Cloudflare Tunnel).
- `provision.sh` hardens the server (keys only, ufw, fail2ban, automatic security updates, swap), puts Docker data on the volume,
  generates all passwords on the server (`/opt/lil/deploy/.env`, `/root/lil-credentials.txt`, mode 600), starts the stack,
  installs Moodle once, imports all courses, and sets nightly backups (`backup.sh`, 14 days, in `/srv/lil/backups`).
- No inbound web ports: Hetzner firewall `lil-fw` and ufw allow only SSH and ping.
- Email: Brevo (domain verified with brevo-code, DKIM brevo1/brevo2, SPF include:spf.brevo.com, DMARC quarantine).
- Owner access: Hetzner web console as root; `cat /root/lil-credentials.txt` shows the admin logins.

## Speed (Cloudflare)

- Cache rules (zone `legasinstitute.com`, phase `http_request_cache_settings`):
  the public site is cached at Cloudflare's edge for 10 minutes (so a site deploy shows within 10 minutes);
  portal `/static/` and Moodle's revisioned theme, JavaScript and font URLs are cached as their own headers say.
  Signed-in pages are never cached.
- The LIL account pages (`id.`) cache `/static/` for a day.
- Zone settings: HTTP/3, 0-RTT, Early Hints, Brotli and Smart Tiered Cache are on.
- Every deploy logs first-byte times through Cloudflare and at the origin.
