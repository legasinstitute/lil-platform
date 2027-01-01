# What works and what does not (1 January 2027)

"Works" means: tested by using it, on the real stack or live, with real data. Evidence is named where it matters. This describes `main`, which is what is live.

## Public site: works

Home, Paths (25), path pages, How it works, Library (29 books in PDF and EPUB, 29 project kits, 25 path guides), Interactive (214 step-through pictures), Set up, About, Lab Kit downloads, 404 page, Log in, Create free account, footer links, sitemap, share picture.

Small faults: the home page link still says "including those being written", but no path is unwritten. Contact is a Gmail address. The site footer page "Verify a certificate" leads to the portal's working check.

## Learner portal: works

| Page | Working |
|---|---|
| Sign-up and sign-in | Google, or email with a 6-digit code, password reset, Log out everywhere |
| Enrolment | Complete enrolment, with checks (age 17 and up) |
| Dashboard | Continue, path cards, news, sessions, certificates, documents |
| Paths | Join this path, Leave this path, Continue, order and Foundations lock |
| Course | Setup steps, Start, Continue, Review, handed-in work with feedback |
| Profile | Save, Download my data, Delete my account (**records the request only**) |
| Documents | Upload (encrypted), Download, Delete |
| Help | Send to a tutor, Send reply, Mark as resolved |
| Live sessions | Join now, recordings, calendar link |
| Tutors, My cohort | Work, but empty until staff add tutors and cohorts |
| Certificates | PDF, badge data, public Verify |

Partly: We have no record of a test of Google sign-in with a real person's account. "Delete my account" removes documents at once, but the account itself must be removed by hand; the code for it is on the unfinished branch.

## Moodle: works

Lessons in order, interactive pictures, automatic marking by `lil-check` code (220 tasks), hand-in for a tutor (631 tasks), feedback back to the learner, progress to the portal, log out. Run end to end by `tests/e2e/marking.sh`.

Partly: a learner can finish a course and get the certificate while handed-in work still waits for a mark. The owner has not decided whether to stop that.

Since 31 December 2026 (found by the owner while taking the first course):

- "Next" always leads somewhere: a step to tick off is ticked off first; on a check or task that is not finished it says what is missing (`local_lil`, `explainer::guide_next`).
- Lessons, tasks and checks open one after the other, tasks included.
- All answers of a question are visible. Moodle 5.3 itself hides the first one behind a layout fault; the theme repairs it (`moodle/theme/lil/scss/post.scss`, last part). Check it again after each Moodle update.
- "Edit mode" is for staff only. Learners do not see the list of participants.
- Light and dark can be chosen in Moodle, on the website and in the portal. The website and the portal share the choice (cookie `lil_theme`); Moodle keeps its own.
- The menu My LIL, Paths and Help is on every Moodle page.
- Interactive lessons show inside the lesson. The web server is started again on each deploy, because Docker does not notice a changed `deploy/site/nginx.conf`. The smoke test checks this on the live site.

## Console: page by page (live version)

| Page | Buttons | State |
|---|---|---|
| Dashboard | Links, live numbers | Works. Numbers change only when the page is loaded again |
| People | Add person | Partly. Adds them, but sends no email, and Cloudflare must be changed by hand until `CF_API_TOKEN` is set |
| Person | Suspend, Restore | Works in the Console at once; the Cloudflare part waits for the token |
| Person | Make Owner, Remove Owner, Apply role, Grant, Remove | Works |
| Person | Edit details, remove a person, last day of access | Missing |
| Roles | none | View only. Cannot create or edit a role |
| Learners | Search, page through | Works |
| Learner | Grant exemption, Remove exemption | Works |
| Learner | Enrol, Unenrol (Moodle) | **Expected to fail**: it looks for the course by the wrong field |
| Marking | Filters, file download, Pass, Ask for more work | Works |
| Academics | Links | Works, read only by design |
| Tutors | New, Edit, Save tutor, Assign, Remove | Works |
| Cohorts | none | View only. Cannot create a cohort |
| Events | New, Edit, Save event, Cancel, Broadcast | Works |
| Announcements | New draft, Save draft, Send | Works. Fault: opening a saved draft shows an empty message, so it must be typed again |
| Analytics | none | Works, live figures |
| Audit log | none | Works. No filter or download |
| Settings | Add, Save, Delete | **Dummy**: values are saved, but nothing uses them |
| Queue | Try again, Drop | Works, but by hand |
| Confirm it is you | Confirm and continue | **Dummy**: a button, not a real second check |
| Sign out | | Works |

**32 of 55 permissions do nothing** when given: academics.edit, academics.publish, audit.export, backups.run, backups.view, cohorts.manage, community.manage, community.view, config.edit, config.view, documents.verify, documents.view, finance.manage, finance.view, health.maintenance, health.view, identity.group.edit, identity.policy.edit, identity.view, incidents.manage, incidents.view, learners.delete, learners.export, moodle.config.edit, moodle.view, partners.manage, partners.view, people.edit, people.impersonate_reset, people.remove, suppliers.manage, suppliers.view.

The nightly "drift check" is a placeholder that prints a number. The Console's own database is in no backup.

Not there at all: own dashboards for vendors, partners and tutors; vendor and partner records; finance; incidents; service health and backup pages; answering learners' questions; checking learners' documents; withdrawing certificates; passkeys.

## Servers and automation: works

Deploys, tunnel, firewall, status page with email alerts, nightly backup in three places, nightly restore test. On 31 December 2026 all nine checks on the status page were healthy, the restore test included. The last `ops-deploy` run is marked failed only because of its final step on 26 December (an old checksum list); everything before that step was applied, and the nightly test has passed since.

Partly: never tested under load; the learning server has 2 CPUs and 4 GB for everything. Brevo's free plan allows 300 emails a day (announcements are held to 200).

## Courses

All 29 courses are complete and open in Moodle, signed off by the owner on 26 December 2026.

| Depth | Courses |
|---|---|
| Rebuilt to the new standard (about 1,500 words a lesson, tested programs) | Linux Administration (weeks 1 to 9 signed off by the owner; week 10 lesson 1 complete, sign-off pending), Networking |
| Complete, but the owner calls them too thin (about 300 to 700 words a lesson, Digital Essentials about 1,000) | the other 28 |

**New standard since 31 December 2026:** every lesson must meet `content/_templates/BOOK-STANDARD.md`. Done and on `main`, each run for real with 0 unexpected results and the owner's sign-off recorded (Alfred Semion Bockarie): Linux Administration weeks 1 to 9; `w10-hardening/m1-hardening` (hardening, 44 commands on a full VM, signed off 1 January 2027); and `w10-hardening/m2-security-monitoring` (auditd, a fast file fingerprint and a watchman, 34 commands on a full VM; sign-off pending the owner's review). `w00-setup` is the generated setup mission, not a book, so the standard does not apply to it.

Still to do for Linux, in order:
- `w10-hardening/m3-security-project` (the incident-response project): written to full book depth and shellcheck-clean, on branch `content/w10-m2-m3-wip` (**not** merged). Its script logic — the fingerprint, the security-state watch, the evidence collector and the drill scorer — ran and scored correctly in a container. But the lesson boots a throwaway `systemd-nspawn` machine for almost every step (about fifteen boots), and that repeated full-machine boot hangs under emulation: ~18 minutes on a single boot in the VM, and a time-out nested in the container. It is too slow to certify here, and too slow for a learner on a modest laptop. **Fix before it ships:** rework its `fresh.sh` so the throwaway machines run a command directly (`systemd-nspawn --pipe`, no full boot) instead of booting systemd each time, and rewrite the one step that needs a live network interface (containment) so it does not depend on a booted machine. Then it runs in seconds per step and can be certified like m1 and m2. Do not mark it `book: complete` on `main` until that run passes with 0 unexpected results.
- `w11-capstone/m1-capstone-build` and `w11-capstone/m2-capstone-defend`: not yet written. They will likely use the same throwaway-machine tooling, so do the `fresh.sh` rework above first.
- `w11-capstone/m1-capstone-build` and `w11-capstone/m2-capstone-defend`: not yet written.
- Then the other 28 courses. At this depth, with every command tested for real, each course is days of work, not hours; a claim that all 28 could be finished in one night would not be honest.

Networking is deeper than the rest but does not meet the standard yet. `python3 tools/book_check.py` prints the count for each course.

Placeholders found: none in the seven courses that were searched for them. Programs in the Linux Administration lessons (weeks 1 to 9, and w10 lessons 1 and 2) are run for real: the setup missions and quick lessons in a booted container, and the disk, storage, networking, service, recovery, hardening and monitoring lessons on a full virtual machine with real restarts. Programs in other courses are tested by machine only for Networking. The tool versions in `labkits/tools.yaml` were not install-tested. About 90 source sites refuse automatic checks, so nobody has confirmed those links.

## Not started

Community space (Zulip), videos, public questions-and-answers page, load test, accessibility test, independent security test, published policies, French.
