---
id: m2-scheduling
lang: en
title: "Scheduling with cron and systemd timers"
minutes: 120
outcomes:
  - "Schedule tasks with cron."
  - "Use systemd timers."
  - "Ensure scheduled jobs run and are monitored."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Make tasks run on schedule

Admin tasks often need to run on a schedule — backups, cleanups, reports. Learn to schedule reliably with cron and systemd timers, and (crucially) make sure the jobs actually run and you'd know if they didn't.

## Concept

**cron** runs commands on a schedule (the classic crontab); **systemd timers** do the same with systemd's advantages (logging via the journal, dependencies, catch-up for missed runs). The schedule is the easy part. The hard, important part is **reliability and visibility**: a scheduled job that silently fails (the backup that hasn't run for a month, discovered only when you need it) is worse than no job. So you ensure jobs **log** their outcome, and you **monitor** that they ran and succeeded (a missed-backup alert). Scheduling without verification is a false sense of security — the discipline is making the schedule trustworthy.

## Watch it done

Sorie schedules a backup with a systemd timer, logging each run to the journal, and adds a check that alerts if it hasn't succeeded in 24 hours. 'Scheduling the job is easy,' he says. 'Knowing it actually ran is the point. The worst outage is the backup you thought was running and wasn't.'

## Lab

1. Schedule a recurring task with cron and with a systemd timer; compare them.
2. Make the job log its outcome.
3. Add verification/alerting that the job ran and succeeded (detect a silent failure).
4. Commit the schedules, the job and the verification.

## Your variation

Deliberately make the job fail and show your verification catching it — proof the monitoring works.

## Workplace note

Reliable, verified scheduling is essential — and the verification is the part most people skip, with painful consequences (the backup that wasn't running). An admin who ensures scheduled jobs are monitored prevents silent, catastrophic failures.
