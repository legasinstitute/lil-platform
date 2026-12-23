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
- **Adapters** (`access/adapters/`): a base + the authentik adapter (accounts, groups, sessions). Dry-run
  by default; live only in production with `CONSOLE_ADAPTERS_LIVE=1` and a service token. Moodle, portal,
  Zulip and Gatus adapters arrive in later increments.
- **Drift check** (`manage.py drift_check`): nightly comparison of expected vs actual (authentik first).
- **UI**: dashboard, people list/detail, grant + role management, audit viewer, action queue.

Run the tests: `cd console && CONSOLE_TESTING=1 python3 manage.py test`.

## Owner-gated rollout (Increment 1 go-live)

The code is deploy-ready; these steps need the owner and are **not** done by CI. The Console stays
unreachable until they are complete, which is intended (defence in depth).

1. **authentik application** `lil-console` (OIDC): redirect `https://console.legasinstitute.com/oidc/callback/`,
   scopes `openid email profile`, **passkey required** by the bound authentication flow. Note the client
   secret and create a **service API token** for the Console (used by the authentik adapter).
2. **Cloudflare Access** (Zero Trust, free): an Access application for `console.legasinstitute.com`, policy =
   the exact Owner/staff email list. Access forwards `Cf-Access-Authenticated-User-Email`; the app trusts it
   only behind the tunnel and requires a matching Person.
3. **Tunnel + DNS**: route `console.legasinstitute.com` → `http://<OPS_PRIVATE_IP>:8001` on the learning
   server's cloudflared; proxied DNS record.
4. **Secrets** in `deploy/ops/.env` on lil-ops: `CONSOLE_SECRET_KEY`, `CONSOLE_DB_PASS` (both self-generated
   by provisioning), `CONSOLE_OIDC_SECRET`, `AUTHENTIK_API_URL`, `AUTHENTIK_API_TOKEN`, and
   `CONSOLE_REQUIRE_CF_ACCESS=1`, `CONSOLE_ADAPTERS_LIVE=1` for production.
5. **Compose service** (follow-up infra PR): add `console` (built from `console/Dockerfile`, context = repo
   root) and `console-db` (postgres 17) to `deploy/ops/compose.yml`, published on `${OPS_PRIVATE_IP}:8001`;
   add a one-minute `run_scheduled` cron and a nightly `drift_check` cron in `infra/ops/provision.sh`.
   Kept as a separate PR because it changes the live ops deploy and depends on steps 1–4 above.

The first Owners (`seed_roles`) are Alfred Semion Bockarie and Fredo Legas.
