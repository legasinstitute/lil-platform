# infra

Servers, network, backups and monitoring as code. `opentofu/oracle` creates the Always Free server on Oracle Cloud (the launch host); a Hetzner module follows when the budget allows. The platform itself runs from `deploy/compose.yml` behind a Cloudflare Tunnel.

Status: domain legasinstitute.com registered (Cloudflare); waiting for the Oracle account and its GitHub secrets. No credentials ever live here: OpenTofu reads them from environment variables set in GitHub Actions secrets.
