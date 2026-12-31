# Everything left

First: finish the Console ([CONSOLE-REBUILD.md](CONSOLE-REBUILD.md)). Goal set by the owner: ready for a few thousand learners in the first month.

| Area | Task | When | Who |
|---|---|---|---|
| Capacity | Load test the live setup with 300 to 500 learners at once | Before launch | Claude |
| Capacity | Upgrade the learning server (cost needs the owner's yes; the load test decides the size) | Before launch | Both |
| Capacity | Set limits for Moodle, PostgreSQL and the portal (Apache may start 150 workers, too many for 4 GB) | Before launch | Claude |
| Capacity | Watch memory, disk and database, with alerts | Before launch | Claude |
| Email | Paid Brevo plan, then raise `MAIL_DAILY_LIMIT` (200 now) | Before launch | Owner |
| Email | Professional address instead of Gmail, on the site and in the notices | Before launch | Both |
| Email | Test codes and resets in Gmail, Outlook and Yahoo | Before launch | Claude |
| Legal | Register LIL in Sierra Leone | Before launch | Owner |
| Legal | Lawyer checks privacy notice and learner terms (data in Finland, learners aged 17) | Before launch | Owner |
| Legal | Publish the policies P1 to P22 (draft is in the private pack; the About page says they are published) | Before launch | Both |
| Legal | Safeguarding lead, contact and reporting page | Before launch | Owner |
| Teaching | Recruit and train tutors (631 of 851 tasks need a person) | Before launch | Owner |
| Teaching | Automatic marking for the career courses, first units first | First month | Claude |
| Teaching | Promise a marking time and show it to learners | Before launch | Owner |
| Teaching | Share submissions among tutors and flag late ones | First month | Claude |
| Teaching | Give each tutor the tutor guide (29 in the private pack) | Before launch | Owner |
| Teaching | Keep answer guides out of public view (make the repository private) | Before launch | Owner |
| Content | Rebuild all 29 courses to `content/_templates/BOOK-STANDARD.md`, chapter by chapter. Model: `content/linux-administration/w01-the-system`. Real output comes from `tools/fill_console.py --progress LESSON_DIR`, which runs a lesson on the full virtual machine of `tools/lab_vm.sh` (10 minutes to an hour; run it in the background; `LAB_OFFLINE=off` gives it the internet). Find mistakes first with `--container`, which is about ten times quicker but has no IPv6, no LVM and no restart. Progress: `python3 tools/book_check.py` | Now, in order | Claude |
| Content | Owner signs off each rebuilt course | With each course | Owner |
| Content | Short videos, starting with Foundations | First month | Both |
| Content | Test lesson programs by machine for every course; test Windows (WSL) | First month | Claude |
| Content | Install-test the versions in `labkits/tools.yaml` | Before launch | Claude |
| Content | Team project per path with an outside reviewer | Later | Both |
| Learners | Full walk-through on the live site by a real new learner, Google sign-in included | Before launch | Both |
| Learners | Test on cheap Android phones and slow connections | Before launch | Both |
| Learners | Accessibility check to WCAG 2.2 AA | Before launch | Claude |
| Learners | Help page with common questions | Before launch | Claude |
| Learners | Community space with moderators (Zulip is planned; lessons already mention a community) | First month | Both |
| Learners | Add the site to Google Search Console | Before launch | Owner |
| Security | Independent security test | Before launch | Both |
| Security | Check that the Moodle and sign-in admin pages are behind Cloudflare Access | Before launch | Both |
| Security | Limits on sign-up abuse and bots | Before launch | Claude |
| Security | Full restore on a new server, timed | Before launch | Claude |
| Security | A second person who can recover Hetzner, Cloudflare, GitHub, Brevo and the backup passphrase | Before launch | Owner |
| Security | Follow Pillow alert 4 (no fixed version; LIL does not use the affected function) | When fixed | Claude |
| Operations | Support rota and reply times | Before launch | Owner |
| Operations | Runbooks: outage, breach, bad deploy, data request | Before launch | Claude |
| Operations | Monthly budget with real costs | Before launch | Both |
| Operations | Dashboard for sign-ups, starts, finishes and marking delay | First month | Claude |
| Launch | Pilot with 20 to 30 learners for two weeks | Before launch | Both |
| Launch | Open in waves: 200, 1,000, everyone | Before launch | Both |
| Launch | Launch kit: posts, flyer, press note, partner email | Before launch | Claude |
| Launch | Agreements with Christex and CODE | First month | Owner |
| Launch | Jobs support: employer list, CV and interview help | Later | Both |
| Launch | Feedback survey at week 1, week 4 and course end | First month | Claude |

## Small faults found on 31 December 2026

- Home page link "All 25 paths, including those being written" (`tools/build_site.py`): nothing is being written any more.
- `console/README.md`, `labkits/README.md`, `SECURITY.md` ("address to be published") and ADR 0004 describe earlier states.
- `Enrol` and `Unenrol` in the live Console look courses up by the wrong field; the branch replaces them.
- Opening a saved announcement draft shows an empty message; fixed on the branch.
- `Tutors are being assigned. Check back soon` is what learners see until the owner adds the first tutor.
