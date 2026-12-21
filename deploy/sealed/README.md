# Sealed settings

Files here are encrypted with [age](https://age-encryption.org) to the learning server's SSH host key
(`/etc/ssh/ssh_host_ed25519_key`). Only that server can open them; the repository holds ciphertext only.
Used when a value cannot be placed in GitHub Actions secrets.

- `offsite.rclone.age`: rclone settings for the Cloudflare R2 bucket `lil-backups` (a key limited to that one bucket).
  Opened by `infra/hetzner/provision.sh` into `/root/.config/rclone/rclone.conf`.

If the server is rebuilt (new host key), mint a new R2 key in Cloudflare, seal it to the new host key and replace the file.
Revoke the old key in Cloudflare (API token "lil-backups-r2").
