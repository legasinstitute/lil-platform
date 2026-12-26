# console

The LIL Console (Django): the CEO command centre — people, exact permissions, immediate sync to every
system, and an append-only audit log. Design: ADR 0004.

## What Increment 1 ships (this directory)

The **access core**, fully built and tested:

- **Permission catalogue** (`access/catalogue.py`): 55 `area.action` permissions across every area, each
  with a label, area, `high_risk` and `scopable` flag. The single source of truth — every view checks one.
- **People, Roles, Grants** (`access/models.py`): a Person is anyone with Console access (not a learner).
  A Grant gives one permission to one Person, optionally scoped (path / course / cohort / partner / vendor)
  and optionally expiring. Roles are editable bundles; applying one copies its grants. Owners hold
  everything; only an Owner grants Owner; the last Owner cannot be removed.
- **Enforcement** (`access/perms.py`): `has_perm`, the `@require(perm)` decorator (unauthorised → 404 so
  nothing is even revealed), grant-filtered navigation, and a re-auth gate for high-risk actions.
- **Hash-chained audit log** (`access/audit.py`, `AuditEntry`): append-only; each entry hashes the
  previous one, so tampering with any earlier entry breaks every hash after it. `verify_chain()` proves it.
- **Immediate-sync change pipeline** (`access/changes.py`): every mutation is a `ChangeRecord` applied
  through the target system's adapter in the same request, retried once on failure, and kept in the action
  queue until resolved. Nothing is reported done unless the adapter confirmed it. Scheduled changes run
  later from `manage.py run_scheduled`.
- **Adapters** (`access/adapters/`): a base + the authentik (accounts, groups, sessions), Cloudflare
  Access (allow-list), portal (Foundations exemption, over the private network), and Moodle (enrolment
  and account suspend/restore via Web Services) adapters. Dry-run by default; each goes live in
  production only once its service credential is present. `zulip` and `gatus` route to a no-op adapter:
  the community platform isn't deployed and Gatus is config-file driven (no runtime write API), so they
  gain real adapters when a live backend with a write API exists.
  - **Moodle Web Services token (owner-created).** In Moodle: Site admin → Server → Web services —
    enable web services + the REST protocol, create a dedicated `lil-console` service with the
    enrolment/user functions, and issue a token for a service account. Store it as the repo secret
    `MOODLE_WS_TOKEN`; ops-deploy writes it into `deploy/ops/.env` and the Moodle adapter goes live.
    Until then the adapter stays dry-run. `MOODLE_WS_URL` defaults to `https://learn.legasinstitute.com`.
- **Drift check** (`manage.py drift_check`): nightly comparison of expected vs actual (authentik first).
- **UI**: dashboard, people list/detail, grant + role management, audit viewer, action queue.

Run the tests: `cd console && CONSOLE_TESTING=1 python3 manage.py test`.

## Rollout status

Done:
- **authentik application** `lil-console` (OIDC) — blueprint `identity/blueprints/66-lil-console-sso.yaml`,
  deployed. `ak_secrets.py` sets its client secret from `CONSOLE_OIDC_SECRET`.
- **Cloudflare Access** — a Zero Trust Access application for `console.legasinstitute.com` with an
  allow-list policy (one-time email PIN) admitting the Owner/staff emails. Layered in front of the
  authentik passkey login.
- **Compose + provisioning** — `console` and `console-db` services (compose profile `console`) in
  `deploy/ops/compose.yml`; `infra/ops/provision.sh` generates the Console secrets and, when enabled,
  builds and starts the Console, opens the private-network port, and installs the `run_scheduled`
  (1-minute) and `drift_check` (nightly) crons; `ops-deploy.yml` shares `CONSOLE_OIDC_SECRET` with
  authentik. **All of this is gated behind `CONSOLE_ENABLE=1` and the `console` profile, so it is
  dormant until the flip below** — an ordinary deploy never touches it or the status monitor.

## Go-live flip (owner)

1. On lil-ops, set `CONSOLE_ENABLE=1` in `/opt/lil/deploy/ops/.env` (the Console secrets are already
   generated there by provisioning). Changes are live (`CONSOLE_ADAPTERS_LIVE=1` in `deploy/ops/compose.yml`).
   A system whose key is missing refuses the change and says which key it needs: `CF_API_TOKEN` (Cloudflare
   Access list), `MOODLE_WS_TOKEN` (Moodle enrolment), `AUTHENTIK_API_URL` and `AUTHENTIK_API_TOKEN` (sign-in accounts).
2. Re-run **ops-deploy** (it provisions the Console and shares its OIDC secret with authentik) and then
   **hetzner-deploy** (so `ak_secrets.py` sets the matching secret on the authentik provider).
3. Add the tunnel route + DNS: `console.legasinstitute.com` → `http://<OPS_PRIVATE_IP>:8001` on the
   learning server's cloudflared, and a proxied DNS record. (The Cloudflare Access application already
   guards the hostname.)

The first Owners (`seed_roles`) are Alfred Semion Bockarie and Fredo Legas.
