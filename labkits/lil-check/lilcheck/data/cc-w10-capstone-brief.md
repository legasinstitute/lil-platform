# Computing Core capstone: kfl-daily

Build a Python tool that produces Mariama's daily one-page report for a given date.

## Sections
1. Operations (SQL on kfl.db): shipments yesterday by route and status; revenue; unpaid balance > 30 days.
2. Courier integration (logs): ERROR count by component; failed logins; top source IP; anomaly flag (>100 failed logins from one IP).
3. Tracking (JSON or local practice API): shipments with no scan for > 48 hours.
4. Health checks: for each host in config, DNS resolves, HTTPS returns 200, certificate days remaining (local practice targets from lil-check).
5. Housekeeping: disk free %, reports folder size.

Definitions: the report for date D covers "yesterday" = D minus one day (UTC) for sections 1 and 2. Unpaid balance > 30 days = the sum of (fee minus payments made before D) for shipments shipped before D minus 30 days that are not fully paid. Section 2 counts ERROR lines by component (the word after ERROR), 'login failed' lines, and the top ip= on them. Section 3 lists shipments whose last event is not 'delivered' and is more than 48 hours before D 08:00 UTC. A section whose data does not cover the date is reported as "unavailable".

## Requirements
- Python 3.12+, standard library plus optional 'requests' and 'pytest' (pinned in requirements.txt).
- Entry point at the repository root: `python kfl_daily.py ...` or `python -m kfl_daily ...`.
- config.toml for settings (tomllib), with at least: `[data] db`, `logs_dir`, `samples_dir`; `[health] hosts` (a list); `[output] dir`. Secrets only via environment variables.
- CLI: kfl-daily --date YYYY-MM-DD [--config path] [--out dir]; --help.
- Exit codes: 0 ok, 1 partial (a section unavailable), 2 bad input.
- Output in the output folder: daily-YYYY-MM-DD.md, .html and .json; log file.
- The JSON file has the keys `operations` ({"shipments_by_route_status": {route: {status: count}}, "revenue": int, "unpaid_over_30_days": int}), `integration` ({"errors_by_component": {component: count}, "failed_logins": int, "top_failed_ip": str or null, "anomaly": bool}), `tracking` ({"stale_shipments": [sorted shipment IDs]}), `health` and `housekeeping`; any of them may be the string "unavailable".
- Pre-check: `lil-check cc-capstone` runs your tool with its own config on two hidden dates and compares the JSON sections.
- Tests: at least 8 functions; GitHub Actions CI (starter workflow provided) green.
- Docs: README, CHANGELOG, change record, docs/report.md (toolkit report, 3-5 pages).

## Defence (Mission 4)
15 minutes: 5-minute demo, 10 minutes of questions on design, testing, security and limits.
