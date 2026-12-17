# Computing Core capstone: kfl-daily

Build a Python tool that produces Mariama's daily one-page report for a given date.

## Sections
1. Operations (SQL on kfl.db): shipments yesterday by route and status; revenue; unpaid balance > 30 days.
2. Courier integration (logs): ERROR count by component; failed logins; top source IP; anomaly flag (>100 failed logins from one IP).
3. Tracking (JSON or local practice API): shipments with no scan for > 48 hours.
4. Health checks: for each host in config, DNS resolves, HTTPS returns 200, certificate days remaining (local practice targets from lil-check).
5. Housekeeping: disk free %, reports folder size.

## Requirements
- Python 3.12+, standard library plus optional 'requests' and 'pytest' (pinned in requirements.txt).
- config.toml for settings (tomllib); secrets only via environment variables.
- CLI: kfl-daily --date YYYY-MM-DD [--config path] [--out dir]; --help.
- Exit codes: 0 ok, 1 partial (a section unavailable), 2 bad input.
- Output: reports/daily-YYYY-MM-DD.md and .html; log file.
- Tests: at least 8 functions; GitHub Actions CI (starter workflow provided) green.
- Docs: README, CHANGELOG, change record, docs/report.md (toolkit report, 3-5 pages).

## Defence (Mission 4)
15 minutes: 5-minute demo, 10 minutes of questions on design, testing, security and limits.
