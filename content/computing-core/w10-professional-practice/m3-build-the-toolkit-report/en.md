---
id: m3-build-the-toolkit-report
lang: en
title: "Build the capstone: the KFL daily report"
minutes: 300
outcomes:
  - "Build an automated, tested, documented tool that combines files, data, SQL, networking checks and security practice."
  - "Deliver it through Git with pull requests and a change record."
  - "Write the toolkit report that explains design, tests, risks and limits."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah (copied: Mariama Kamara)
**Subject:** Capstone: the KFL daily report

Every morning Mariama needs one page that tells her whether KFL's systems and operations are healthy. Today someone assembles it by hand from five places. Build a tool that does it automatically. This is your Computing Core capstone. You will defend it to me and a tutor.

## Concept

**The brief** (full version in `CC/W10/capstone-brief.md`):

Write `kfl-daily` (Python, run by cron or Task Scheduler) that, for a given date, produces `daily-YYYY-MM-DD.md` and `.html` with:

1. **Operations**: shipments yesterday by route and status, revenue, and unpaid balance over 30 days (SQL on `kfl.db`).
2. **Courier integration**: errors and failed logins from the courier logs, with the top source IP and any anomaly flagged (log parsing).
3. **Tracking**: shipments with no scan in 48 hours (JSON samples or the local practice API).
4. **Health checks**: DNS resolves, HTTPS answers with 200, certificate days remaining for three configured hosts (network). Uses the local practice targets provided by the Lab Kit.
5. **Housekeeping**: disk free on the machine and size of the reports folder.

**Non-functional requirements**

- Configuration in a file (`config.toml`); secrets only from environment variables; no secrets in Git.
- Clear exit codes; logs to a file; never crashes on missing data: reports "unavailable" for that section.
- Tests for the core functions (`pytest` or `unittest`), passing in CI (GitHub Actions in your repository, provided as a starter workflow).
- README, `--help`, change record for deployment, and a `docs/report.md` toolkit report.

**The toolkit report** (3–5 pages): purpose; design (diagram); data sources; how each section is computed; testing; security considerations (secrets, permissions, input handling); limits and known issues; what you would do next.

**Work in increments**: one section per pull request. Commit early and often.

**Visual:** the step-through "From five sources to one page" shows the data flowing from database, logs, API, network checks and disk into the single report.

## Watch it done

Kwame shows a finished example from a previous cohort (anonymised): its repository structure, a pull request for the "health checks" section with tests and review comments, the CI run, and the morning report that Mariama receives. He points out the "limits" section: "certificate check does not follow redirects; tested on Ubuntu only."

## Lab

1. Run `lil-check seed cc-w10` to get the capstone brief, the seeded dataset (`kfl.db`, logs, JSON samples) and the starter CI workflow.
2. Build `kfl-daily` in your `kfl-tools` repository, one section per pull request (at least five PRs).
3. Write tests for at least eight functions; CI must pass.
4. Write the README, change record and `docs/report.md`.
5. Run `lil-check cc-capstone`. It runs your tool against a hidden date in the seeded data and compares each section, scans for secrets, and checks tests, CI configuration and documentation.
6. Submit your repository link for the defence (Mission 4).

## Your variation

Mariama asks for the report to be emailed automatically at 06:00. Describe how you would add it securely (where the email credentials live, what happens if sending fails) without writing it yet.

## Check

Answer the questions in this Mission's check.

## Workplace note

This is a realistic junior IT or automation task: combine several sources into a reliable daily view, built and shipped the professional way. It is also a strong portfolio piece. Employers value the documentation and tests as much as the code.
