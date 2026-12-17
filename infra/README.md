# infra

Servers, firewall, DNS, backups and monitoring as code. OpenTofu creates resources at Hetzner and Cloudflare; Ansible configures and hardens servers.

Status: F1, waiting for the Hetzner project and the domain. No credentials ever live here: OpenTofu reads them from environment variables set in GitHub Actions secrets.
