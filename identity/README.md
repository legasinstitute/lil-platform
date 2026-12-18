# identity

authentik 2026.8.7, the single sign-in for every LIL person and system (ADR 0003).

| File | Purpose |
| --- | --- |
| `blueprints/10-lil-groups.yaml` | The 13 LIL roles as groups (permission matrix). No group, no access. |
| `blueprints/20-lil-passkeys.yaml` | Biometric passkey setup and the staff MFA stage (user verification required). |
| `blueprints/30-lil-staff-onboarding.yaml` | Single-use invitation flow: details, strong password (14+ chars, breach-checked), passkey enrolment. New accounts get no group until the CEO activates them in the Console. |
| `blueprints/40-lil-staff-login.yaml` | Staff sign-in: username, password, passkey every time; 8-hour sessions. |
| `../deploy/compose.yml` | authentik runs in the platform stack: pinned images, localhost-only ports, no Docker socket in the worker. |
| `../deploy/.env.example` | Placeholders only. Real values are generated on the server and kept in Bitwarden. |
| `schema-2026.8.7.json` | authentik's blueprint schema for this exact version, used by CI. |

Check: `python3 tools/validate_blueprints.py`. Upgrading authentik means updating the pinned version, the schema file and re-running the check in the same pull request.

Not yet included (need a running server, F1): the learner sign-in flow, SSO applications for Moodle and the Console, email delivery, and Cloudflare Access in front of admin pages.
