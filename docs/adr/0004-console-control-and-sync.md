# 0004 LIL Console: full control, exact permissions, immediate sync

Status: accepted, 2026-12-21. Owner request: "absolute control" for the CEO, exact permissions for every other person, and every change reflected immediately on the system it targets (except scheduled changes).

## Where it runs

Django app in `console/`, on lil-ops (10.42.1.1), reached at console.legasinstitute.com through the learning server's Cloudflare Tunnel. Two locks in front of it:

1. Cloudflare Access (Zero Trust free plan): only named email addresses reach the page at all.
2. Sign-in with the LIL account (authentik OIDC), passkey required for every Console user, re-authentication within 10 minutes for high-risk actions.

It talks to the other systems over the private network only, with one service credential per system, stored on lil-ops in `deploy/ops/.env`.

## People and permissions

- A Person is anyone with Console access: staff, tutors, volunteers, mentors, content authors, reviewers, partners, vendors, auditors and others. They are not learners. A learner who becomes a tutor has two records, linked.
- Permissions are a fixed catalogue of `area.action` strings, for example `people.invite`, `people.suspend`, `learners.view`, `learners.export`, `documents.view`, `paths.publish`, `cohorts.manage`, `events.broadcast`, `moodle.config.edit`, `identity.policy.edit` and `audit.export`. The catalogue lives in code (`console/access/catalogue.py`), and every view and every API call checks one permission.
- A Grant gives one permission to one Person, with an optional scope and an optional expiry. A scope is a path, a course, a cohort, a partner organisation or a vendor contract. "Tutor for Computing Core, cohort 2027-01, until 30 June" is a set of grants with scope and expiry.
- Roles are named bundles of grants that you can edit: Owner, Administrator, Academic lead, Tutor, Volunteer guide, Content author, Reviewer, Safeguarding lead, Finance, Community and events, Communications, Support desk, Partner, Vendor and Auditor. You can add more in the Console. Giving a role copies its grants, which you can then trim per person.
- Owners (Alfred Semion Bockarie and Fredo Legas) hold every permission. Only an Owner can grant or remove Owner, and the last Owner cannot be removed.
- Every page and every list is filtered by the viewer's grants. A person never sees a menu item, record or count they have no permission for.

## Immediate sync

Every change made in the Console is a ChangeRecord with:

- who made it;
- what changed, with before and after;
- the target system;
- a status: applied, failed or scheduled.

A change is applied straight away, in the same request, through that system's adapter:

- authentik API: accounts, groups, sessions, policies;
- Moodle web services and CLI: enrolments, cohorts, roles, course visibility, site settings;
- portal internal API: learner records, exemptions, announcements;
- Zulip API: streams and members;
- Gatus: maintenance windows.

The page shows the result. A failed change is shown, retried once, and kept in the action queue until it is resolved. Nothing is reported as done unless the target system confirmed it.

Scheduled changes run at their time from a worker on lil-ops, through the same adapters. Examples are access that expires, an event announcement, or a course opening.

Drift check: every night the Console compares what it expects with what each system holds (accounts, groups, enrolments, tutor assignments) and lists differences.

## Audit

The audit log is append-only and hash-chained (each entry includes the hash of the previous one). It records every view of personal data and every change. A signed export runs nightly to the backup copy. Owners and Auditors can read it, and nobody can edit it.

## Teaching and community operations from the Console

The Console manages and publishes all of these:

- tutors and volunteer guides assigned per course and cohort;
- cohorts;
- events: meet-and-greets, open lectures, live sessions on Jitsi Meet rooms, office hours;
- recorded videos: unlisted LIL YouTube channel, linked from the course;
- announcements.

Publishing sends an announcement to the learner dashboard, by email (Brevo) and to the community (Zulip) in one action. The owner chose this free hosting for video on 2026-12-21.

## Increments

1. Access core: people, grants, roles, Cloudflare Access, authentik sync, audit chain.
2. Learners and academics: learner records (moving from the portal admin), paths, courses, tutors, cohorts, Moodle sync.
3. Events and broadcast: events, announcements, Zulip, email.
4. Operations: health (Gatus), backups and drills, incidents, configuration with preview, finance and suppliers, partners, analytics (Metabase), drift check.
