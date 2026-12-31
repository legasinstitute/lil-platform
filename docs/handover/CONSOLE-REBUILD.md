# The unfinished job: a Console where everything is real

Branch `feat/console-real-actions`. Do not merge it as it is: the Python side is written, the pages are not, and its tests have not been brought up to date.

## What the owner asked for (26 December 2026)

One way to add staff, tutors, vendors, partners and auditors; he sets exactly what each may see and do; each gets their own dashboard with only that; everything stays in step **by itself, without buttons**; passkeys and MFA at enrolment and for risky actions; partners see totals only; no dummy button, permission, number or feature anywhere; then a thorough check of all of it.

## Done on the branch

Commit 1, learning system (130 portal tests pass):
- `portal/students/console_api.py`: overview and analytics limited by course, partner totals (no names, groups under 5 hidden), cohorts (create, edit, members), learners' questions (list, read, answer with email), documents (list, open, mark as checked), certificates (withdraw, restore), give or take a course, deletion requests and removal.
- `moodle/local/lil/lib.php::local_lil_account_change` and `deploy/moodle/lil_work.php`: `enrol`, `unenrol`, `forget`.
- Certificates survive account deletion (`Certificate.student` may be empty). `AccountRemoval` and `manage.py account_removals` list sign-in accounts still to delete.

Commit 2, Console, Python only (compiles and passes `manage.py check`; **not run**):

| File | What |
|---|---|
| `access/catalogue.py` | Permissions reduced to the ones with a real page or action; roles; kinds of people |
| `access/models.py` | Organisation, Contract, OrgTask, OrgFile, Incident, FinanceEntry, Authenticator, RecoveryCode, Mail, SyncState; new fields on Person and Role |
| `access/perms.py` | Limits by course and path; nobody gives more than they hold; nobody changes a person who holds more |
| `access/people.py` | Add and edit form, preview before saving, suspend, remove, reset passkeys, invite again, Owner, role editor |
| `access/learning.py` | Learners, marking, questions, documents, cohorts, tutors, events, announcements, analytics |
| `access/orgs.py` | Vendors and partners, and the area their own people see (`/workspace/`) |
| `access/operations.py` | Finance, incidents, service health, backups |
| `access/security.py`, `views.py` | Passkeys, authenticator app, recovery codes; a form interrupted by the check is offered again |
| `access/sync.py`, `mailer.py`, `monitor.py`, `live.py` | Automatic sync, email queue, live states from Gatus, live figures at `/live/` |
| `access/options.py` | Three typed settings that do something |
| `access/management/commands/` | `sync` (`--nightly`), `reset_mfa`, new `seed_roles` |
| removed | authentik and Moodle token adapters, Django admin, queue buttons, placeholder drift check |

Later additions to the portal in the same commit: `titles` endpoint, announcement text in the list (fixes the empty draft), small partner groups left out of the sum. Their tests have not been run since.

## Left to do, in order

1. `cd console && CONSOLE_TESTING=1 python3 manage.py makemigrations access`. Check that the migration also works on existing data: production has the Owner, roles, audit log and change records.
2. Pages. New ones, in `console/access/templates/console/`: `backups cohort cohort_form documents finance health help help_thread incident incidents org org_form orgs person_form preview removals resume role_form security sync workspace`. To rewrite for the new view data: `base` (menu is now `menu`, in groups, with a figure beside some links), `dashboard` (`tiles`), `people person roles settings reauth audit analytics learner learners cohorts tutors tutor_form events event_form announcements announcement_form academics_path denied`. To delete: `queue`. Each view's `render(...)` call shows the names it passes.
3. `static/console/console.js`: passkey steps (`/reauth/passkey/add-options|add|check-options|check/`), polling `/live/` every 30 seconds and filling `data-live` elements, reload when `signature` changes unless a form is being edited, refresh of pages that pass `refresh`, role choice ticking the boxes, showing organisation or limit fields only when needed. The security policy forbids inline scripts and styles.
4. Tests. `access/tests.py` still describes the old Console. Add one test that proves every permission is real: a page or action that is refused without it and allowed with it, and a failure for any permission without such a proof. Test passkeys with Playwright's virtual authenticator (`CONSOLE_REQUIRE_MFA=1` switches the second factor on in tests).
5. Infrastructure:
   - `ops-deploy.yml`: write `CF_API_TOKEN` from the GitHub secret into the ops `.env`, the same way as the other keys; add `workflow_dispatch` (this was promised to the owner); remove the Moodle token step.
   - `deploy/ops/compose.yml`: `GATUS_URL=http://gatus:8080`, `SMTP_LOGIN`, `SMTP_KEY`; drop the Moodle variables.
   - `infra/ops/provision.sh`: cron every minute `manage.py sync`, nightly `manage.py sync --nightly` (replaces `run_scheduled` and `drift_check`, which are gone).
   - Nightly dump of the Console database, included in the off-site backup and the restore test.
   - Learning server: a root cron `lil-forget-accounts` that takes addresses from `manage.py account_removals`, deletes each account in authentik and reports it with `--done`.
6. Browser walk as owner, tutor, vendor, partner, auditor and a person with nothing, desktop and phone, and once with the learning system off.
7. Split into pull requests (learning system, Console, infrastructure), merge the learning system first, deploy, check live, update `console/README.md`, ADR 0004 and STATUS.md.

## What only the owner can do

Create a Cloudflare API token with "Access: Apps and Policies, Edit" for LIL's account only, and save it as the GitHub Actions secret `CF_API_TOKEN`. Then the Console keeps Cloudflare's list of people in step by itself. After the rebuild is live, his first Console sign-in asks him to set up a passkey.

## Decided details

Partners: totals only, groups under 5 hidden. Only Owners make Owners; the last Owner cannot be removed. Vendors and partners are always tied to an organisation. Passkey or app at each new session (12 hours at most) and within 10 minutes before a risky action; 5 wrong codes lock for 15 minutes. A write to the learning system is never repeated by itself, because it may have happened already; only Cloudflare, tutors and email are retried.
