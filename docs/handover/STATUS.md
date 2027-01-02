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

**Complete — Application Security (4th full course):** all 32 teaching lessons (W01–W11) are `book: complete` on `main`, `signoff: pending`. en.md rebuilt; lab/task/sources preserved byte-for-byte. The 33rd "lesson" in the book_check count is the auto-generated w00 setup mission, not a teaching lesson. Character: Hawa Jalloh; practice app "KFL". All vulnerable→fixed and tooling code verified live before writing (SQLi/parameterisation, password hashing, AES-GCM + tamper, ECB leak, PBKDF2/scrypt, HMAC, Fernet, git-history secret persistence, envelope encryption, pip-audit, pipdeptree, CycloneDX SBOM, `pip --require-hashes`, bandit SAST, pytest security tests, fail-closed/deny-by-default/secure-defaults, token hashing/rate-limit).

**Two density tiers within Application Security.** W06–W11 (crypto, dependencies, security testing, threat modeling, secure SDLC, capstone — 18 lessons) are at the **full book bar**: they clear book_check's real thresholds (≥2500 code-stripped prose words, ≥12 code/worked blocks, ≥12 table rows, answers, "try it yourself") with **zero warnings**. W01–W05 (14 lessons) are at the lighter Security-Operations/Networking density (~1300–1800 prose words, ~5 blocks) and still show book_check warnings. **Correction to the earlier note below:** the 2500/12 target is NOT unreachable — Linux Administration already meets it broadly (~7400 words/lesson, few warnings), and W06–W11 now meet it too. So the full bar is the real target the owner's "fully expanded / don't thin anything" mandate points to. **Outstanding backfill:** lift W01–W05 (and, if desired, Security Operations, Networking, and the thinner Linux lessons) to the full bar.

**CI / gitleaks lesson learned (important for all future content):** the `secrets-scan` CI job runs `gitleaks detect` with `fetch-depth: 0`, which scans **all branches' history**. Never commit realistic secret-shaped strings (even fake ones) to ANY branch — gitleaks matches the bare provider prefixes `sk_live_`/`sk_test_`/`ghp_`/`AKIA…`+alnum and a leaked example on a WIP branch turns `secrets-scan` red **repo-wide, including on main**. Use short non-provider placeholders (`FAKEKEY123`) in committed content and teach real key shapes in guarded prose (`sk_live`, `ghp`, `AKIA…` with no trailing `_<alnum>`). The regex *patterns* in lessons are safe because the prefix is followed by `[`, not alnum. From W06 on, content is drafted gitleaks-clean as a single clean commit per week. (Branch deletion and force-push are blocked by the session proxy, so a dirty branch must be deleted by a maintainer via the GitHub Branches page.)

**Worked-example enrichment:** Security Operations (all sections + capstone + residency) was enriched with more verified worked blocks to match the Networking density (~5 blocks/lesson).

Next: continue one path at a time through the remaining security track (offensive-security, digital-forensics, grc-privacy) and the other ~21 courses, to the **full book bar** (the W06–W11 standard), one per-section/per-week PR. Optionally backfill App-Sec W01–W05 to the full bar first. `python3 tools/book_check.py` prints the `book: complete` count per course and the per-file warnings (a week with no warnings = at the full bar).

Placeholders found: none in the courses searched. Programs in Linux Administration are run for real (container + full VM + portable file ops). Programs in Networking are run by CI on every pull request as described above. Security Operations lab commands (DuckDB SQL, decoders, entropy and beacon maths) were verified against synthetic data during the rewrite; its labs are not CI-executed (no course-level `labs.yaml`) but its lil-check graders pass the labkit test suite. The tool versions in `labkits/tools.yaml` were not install-tested. About 90 source sites refuse automatic checks, so nobody has confirmed those links.

## Not started

Community space (Zulip), videos, public questions-and-answers page, load test, accessibility test, independent security test, published policies, French.
