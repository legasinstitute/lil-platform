# LIL learner portal (my.legasinstitute.com)

The learner's home at LIL: create an account, complete enrolment, see courses and records, upload documents.

- Sign-in only through the LIL account (authentik, application `lil-portal`): email + 6-digit code, or Google.
  No passwords are stored here.
- Enrolment form (names, date of birth 17+, location, education, work, goals, consents) is required once,
  before any course. Moodle enforces it too (`moodle/local/lil`): a learner who has not enrolled is sent here.
- "Start this course" records the enrolment and opens `learn.legasinstitute.com/lil/enrol.php?course=<id>`,
  which signs the learner in, enrols them and opens the course.
- Documents (optional): PDF, JPG or PNG up to 10 MB; type checked from the file itself, images re-encoded
  (strips hidden content and location data), PDFs with active content or passwords refused. Files are encrypted
  with `PORTAL_FILE_KEY` and stored in the `portal-data` volume, downloaded only as attachments, by the learner or
  staff. Every staff download is in the audit log. Learners can delete documents and request account deletion.
- Staff use `/admin/` (any `lil-*` group except `lil-learner`; `lil-admin` is superuser). Staff must use a passkey.
- Moodle asks `/internal/learner` (shared key `PORTAL_INTERNAL_KEY`, refused if the request came through Cloudflare).

Secrets are generated on the server by `infra/hetzner/provision.sh` into `deploy/.env`; none are in this repository.

Run the tests: `pip install -r portal/requirements.txt && python3 tools/build_portal_courses.py &&
cd portal && PORTAL_TESTING=1 python3 manage.py test tests`.
