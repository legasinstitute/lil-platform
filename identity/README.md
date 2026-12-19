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
| `blueprints/50-lil-learner-signup.yaml` | Learner self sign-up (12+ char breach-checked password, age 17+ confirmation, email verification, lil-learner group, external user type) and email password recovery; linked from the default sign-in page. |
| `blueprints/60-lil-moodle-sso.yaml` | OpenID Connect provider and application for Moodle; client secret from the server environment. Moodle side: `deploy/moodle/lil_oauth2.php`. |
| `schema-2026.8.7.json` | authentik's blueprint schema for this exact version, used by CI. |

Check: `python3 tools/validate_blueprints.py`. Upgrading authentik means updating the pinned version, the schema file and re-running the check in the same pull request.

Not yet included: SSO for the Console, and Cloudflare Access in front of admin pages.
