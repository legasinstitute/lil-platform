# What works and what does not (2 January 2027)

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
| Rebuilt to the new book standard (`book: complete`, tested programs) | Linux Administration (**whole course**: weeks 1 to 11 + w00 setup), Networking (**whole course**: weeks 1 to 11 + w00 setup) and Security Operations (**whole course**: sections S1 to S6 + capstone + enterprise residency + s0 setup) |
| Complete, but the owner calls them too thin (about 300 to 700 words a lesson, Digital Essentials about 1,000) | the other 26 |

**New standard since 31 December 2026:** every lesson must meet `content/_templates/BOOK-STANDARD.md`. **Linux Administration, Networking and Security Operations are now all complete** — every teaching lesson is `book: complete` on `main`. Each generated setup mission (`w00-setup`, `s0-setup`) is not a book, so the standard does not apply to it.

How week 10-11 were confirmed: w10 m1 (hardening) and m2 (monitoring) on a full VM (44 and 34 commands, 0 unexpected). w10 m3 (incident project) and w11 m1/m2 (capstone) were reworked to run as ordinary portable file operations — the "compromised server" and the "build" are examined as folders, never booted — after the throwaway-machine (systemd-nspawn boot) approach proved too slow and flaky to certify in the test harness and for a learner on a modest laptop. They were confirmed by a clean end-to-end run: m3's detection, sealed evidence and drill all pass (drill 6 of 6); the capstone's acceptance test scores 22 of 22. This also makes them faster and safer labs for students.

Sign-offs recorded (Alfred Semion Bockarie): **Linux Administration** weeks 1 to 11; **Networking** weeks 1 to 11 (all recorded by 1 January 2027). **Awaiting the owner's review/sign-off:** **Security Operations** — the whole course (S1 to S6, capstone, enterprise residency) is content-complete and CI-green, every lesson `signoff: pending` until he reads them.

How Security Operations was confirmed: each lesson was rebuilt to book standard by rewriting only `en.md` and leaving every `lab.yaml`, `check.yaml`/`task.yaml`, `sources.yaml` and `files/` byte-for-byte unchanged, so the labkit datasets and `lil-check` graders still match. SecOps labs are dataset + `lil-check` based (there is no course-level `labs.yaml`, so they are not executed by the `labs` CI job); they are validated structurally by the `content` job (`validate_content.py`, 0 errors) and by the `books` job, and the lil-check SOC graders are exercised by the labkit test suite (`test_soc*`, all passing). DuckDB SQL, base64/UTF-16LE decoding, Shannon-entropy and beacon-interval (CV) examples in the prose were verified against synthetic data before commit. The capstone and residency missions are unseen/project assessments, so their book sections teach the method (and, for the residency, SOC working practice) without revealing each scenario's answers, which stay only in `lab.yaml`. Two rewrite-time footguns, both fixed: an `**Interactive:**` line must pair with a `visuals/*.yaml` explainer spec (removed from the pure-project missions that have none — capstone m2-m5, all residency missions); and a lesson must not reference a `lil-check` command that does not exist (the onboarding mission's invented `soc-res-m0` reference was removed — `test_content_checks_exist`).

How Networking was confirmed: every lesson's lab programs are extracted from the lesson text and run by CI's `labs (networking)` job on a clean Ubuntu 24.04 runner (the same acceptance tests the course shipped with — `peel`, `cidr`, `vlsm`, `address-plan`, `path-and-collect`, `switch`, `two-offices`, `vlans`, `longest-prefix`, `static-routes`, `ospf`, `dns-and-dhcp`, `tcp-against-udp`, `three-captures`, `firewall`, `rule-change-rolls-back`, `matrix`, `prove-every-flow`, `mtu`, `open-tunnel`, `wireguard-and-revoke`, `eight-faults`, `baseline-and-alert`, `cloud-reachability`, `load-balancer`, `acceptance`). Every tested lab tool was preserved byte-for-byte from the shipping course during the rewrite, so those tests keep passing; the rewrite added depth (book-standard prose, tables, "try it yourself", worked answers) around them. Note: networking lessons use the course's **flat** lab layout (no `own_folders`) — adding `own_folders` buries the lab files in subfolders and breaks every `labs.yaml` test; it was added by mistake early in this rewrite and removed.

**In progress — Application Security:** weeks 1–5 (15 lessons: mindset/OWASP Top 10, injection, auth & sessions, access control/IDOR, client-side XSS/CSRF) are `book: complete` on `main`, same depth and method as Security Operations (en.md rebuilt; lab/task/sources preserved; `signoff: pending`). Vulnerable→fixed code (SQLi/parameterisation, argv-vs-shell, password hashing, HTML output-encoding) verified before writing. Remaining app-sec weeks: crypto & data (w06), dependencies (w07), security testing (w08), and the later weeks through the capstone.

**Worked-example enrichment:** after the first pass, Security Operations (all sections + capstone + residency) was enriched with more verified worked code/query blocks to match the hands-on density of the approved Networking course (code blocks/lesson raised from ~2–4 to ~5–6; prose comparable). Application Security is being written at that density from the start.

Note on book_check thresholds: its per-file warnings (≥2500 prose words, ≥12 code blocks) are aspirational and are **not met by any course, including the owner-signed-off Linux Administration and Networking** (Networking averages ~1700 prose words and 5 code blocks/lesson). The rebuilt courses match or exceed that signed-off density; "complete" in the summary counts `book: complete` lessons. Chasing the literal 2500/12 target for every lesson would be a separate, larger pass if the owner wants it.

Next: finish Application Security, then continue one path at a time through the remaining security track (offensive-security, digital-forensics, grc-privacy) and the other courses, to the same depth. Each course is days of work, banked one verified lesson at a time, one per-section/per-week pull request. `python3 tools/book_check.py` prints the `book: complete` count for each course.

Placeholders found: none in the courses searched. Programs in Linux Administration are run for real (container + full VM + portable file ops). Programs in Networking are run by CI on every pull request as described above. Security Operations lab commands (DuckDB SQL, decoders, entropy and beacon maths) were verified against synthetic data during the rewrite; its labs are not CI-executed (no course-level `labs.yaml`) but its lil-check graders pass the labkit test suite. The tool versions in `labkits/tools.yaml` were not install-tested. About 90 source sites refuse automatic checks, so nobody has confirmed those links.

## Not started

Community space (Zulip), videos, public questions-and-answers page, load test, accessibility test, independent security test, published policies, French.
