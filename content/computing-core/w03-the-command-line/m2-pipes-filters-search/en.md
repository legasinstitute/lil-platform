---
id: m2-pipes-filters-search
lang: en
title: "Pipes, filters and search"
minutes: 150
outcomes:
  - "Chain commands with pipes and redirect output to files."
  - "Search and count with grep, sort, uniq, cut, awk and find."
  - "Answer real questions from logs with one-line commands."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** What happened on Valentine's Day?

On 14 February the courier integration stopped accepting logins for an hour. The vendor wants numbers: how many failed logins, from which IP addresses, at what times. Also, why does the sync fail every night? Answer from the logs, and show me the commands so I can rerun them.

## Concept

Unix tools each do one job well; a **pipe** `|` sends one command's output into the next. **Redirection** saves output: `> file` (overwrite), `>> file` (append), `2>` (errors).

| Tool | Job | Example |
|---|---|---|
| `grep` | lines matching a pattern | `grep -i "error" file`, `-c` count, `-v` invert, `-r` recursive, `-E` extended regex |
| `cut` | pick columns | `cut -d' ' -f1,3` |
| `awk` | fields and simple logic | `awk '{print $2}'`, `awk '$5 > 2000'` |
| `sort` | order | `sort`, `-n` numbers, `-r` reverse, `-k2` by field |
| `uniq` | collapse repeats (after sort) | `uniq -c` counts |
| `head`/`tail` | first/last N | `head -5` |
| `wc` | count | `wc -l` |
| `find` | files by name, time, size | `find . -name "*.log" -size +100k` |

**Reading a pipeline:** `grep "login failed" *.log | grep -o "ip=[0-9.]*" | sort | uniq -c | sort -rn | head` means: failed-login lines → just the IP field → sorted → counted → most frequent first → top 10.

**Regular expressions** in brief: `.` any character, `*` repeat, `[0-9]+` one or more digits (with `-E`), `^` start of line, `$` end.

**Visual:** the step-through "How a pipe passes data" shows 8 log lines flowing through `grep`, `cut`, `sort` and `uniq -c`, with the data shrinking at each stage.

## Watch it done

```bash
cd ~/LIL/CC/W03/courier-logs
grep -h "2027-02-14" by-month/2027-02/*.log errors/*.log | grep -c "login failed"
grep -h "login failed" -r . | grep "2027-02-14" | grep -oE "ip=[0-9.]+" | sort | uniq -c | sort -rn | head -3
grep -h "login failed" -r . | grep "2027-02-14" | cut -c12-13 | sort | uniq -c   # by hour
grep -h "timeout contacting" -r . | cut -c12-16 | sort | uniq -c | sort -rn | head
```

## Lab

Answer each question with one pipeline. Put the pipeline and the answer in `CC/W03/answers-m2.md`.

1. How many ERROR lines in total? How many per component?
2. On 14 February: how many failed logins, the top three source IPs with counts, and the busiest hour.
3. At what times does the nightly sync timeout happen, and on how many nights?
4. The five slowest API responses in January (date, time, ms).
5. Using `find`: all log files larger than 50 KB, and all files changed in the last day.
6. Save the 14 February failed-login lines to `CC/W03/feb14-failed-logins.txt` with redirection.
7. Run `lil-check cc-w03-m2` (it recomputes the answers from the same logs).

## Your variation

Write a pipeline that lists every distinct component that ever logged an ERROR, with counts, sorted from most to least. Explain each stage in one line.

## Check

Answer the questions in this Mission's check.

## Workplace note

Security analysts and system administrators answer questions like these daily, often under pressure during incidents. Big organisations use log platforms (Elastic, Splunk, Loki), but the questions and the thinking are the same, and the command line is always there when the platform is down.
