---
id: m3-shell-scripts
lang: en
title: "Shell scripts"
minutes: 150
outcomes:
  - "Write a bash script with variables, arguments, conditions and loops."
  - "Make scripts safe: set -euo pipefail, quoting, checks before acting."
  - "Schedule a script with cron and write its output to a dated report."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** Every morning, the same five commands

I run the same log checks every morning by hand. Turn them into a script: it should take a date, check the logs, and write a short report file with the counts. Then schedule it to run at 06:30 every day. Make it safe enough that I would let it run unattended.

## Concept

A **shell script** is a text file of commands that runs top to bottom.

```bash
#!/usr/bin/env bash
set -euo pipefail                      # stop on errors, unset variables and failed pipes

day="${1:-$(date +%F)}"                # first argument, or today
logs="$HOME/LIL/CC/W03/courier-logs"
out="$HOME/LIL/CC/W03/reports/report-$day.txt"

if [[ ! -d "$logs" ]]; then
  echo "Log folder not found: $logs" >&2
  exit 1
fi

mkdir -p "$(dirname "$out")"
errors=$(grep -rh "^$day" "$logs" | grep -c " ERROR " || true)
{
  echo "Courier log report for $day"
  echo "ERROR lines: $errors"
  for comp in api sync labels auth db; do
    n=$(grep -rh "^$day" "$logs" | grep " ERROR $comp " -c || true)
    echo "  $comp: $n"
  done
} > "$out"
echo "Report written: $out"
```

**Key ideas**

- **Shebang** `#!/usr/bin/env bash` on line 1; make it runnable with `chmod +x report.sh`; run with `./report.sh 2027-02-14`.
- **Variables** `name="value"` (no spaces round `=`), used as `"$name"`. **Always quote** variables.
- **Arguments** `$1`, `$2`; `${1:-default}` gives a default.
- **Conditions** `if [[ -f file ]]; then ... fi`; tests: `-f` file exists, `-d` folder, `-z` empty string, `==` equal.
- **Loops** `for x in a b c; do ... done`; `while read -r line; do ... done < file`.
- **Exit codes**: 0 means success; anything else is failure. `|| true` lets grep's "no match" (exit 1) through deliberately.
- **Safety:** `set -euo pipefail`; check inputs; never build `rm` paths from unchecked variables.

**Scheduling with cron:** `crontab -e`, then a line such as `30 6 * * * /home/aminata/bin/report.sh >> /home/aminata/report-cron.log 2>&1` (minute, hour, day of month, month, day of week). Use full paths: cron has a minimal environment. On Windows, Task Scheduler does the same for PowerShell scripts.

**Visual:** the linked view "Script runner" shows the script on one side and a trace on the other: each line highlighted as it runs, with variable values.

## Watch it done

Kwame writes the script above, runs `bash -n report.sh` (syntax check) and `shellcheck report.sh` (a free linter that catches quoting mistakes), tests it with three dates including one with no logs, then adds the cron line and checks the next morning's report.

## Lab

1. Install `shellcheck` (`sudo apt install shellcheck`).
2. Write `CC/W03/report.sh` that takes a date, and writes `reports/report-DATE.txt` with: total lines, ERROR count per component, failed logins, and the top source IP for failed logins.
3. It must: use `set -euo pipefail`, quote every variable, refuse a badly formatted date with a clear message and exit code 2, and not crash when a date has no logs.
4. `shellcheck report.sh` must report no warnings.
5. Schedule it with cron for 06:30 daily (or record the crontab line if your lab environment does not run cron). Save `crontab -l` output in `CC/W03/crontab.txt`.
6. Run `lil-check cc-w03-m3`. It runs your script on three dates (one bad, one empty, one busy) and compares the report with its own counts.

## Your variation

Kwame wants the script to delete reports older than 30 days. Write the line you would add, and explain how you made it safe.

## Check

Answer the questions in this Mission's check.

## Workplace note

Scripts that run unattended on servers must be predictable: clear inputs, safe defaults, logged output and meaningful exit codes so monitoring can alert on failure. ShellCheck is widely used in professional teams and in CI pipelines, including LIL's own.
