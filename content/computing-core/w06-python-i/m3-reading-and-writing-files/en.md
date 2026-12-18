---
id: m3-reading-and-writing-files
lang: en
title: "Reading and writing files"
minutes: 150
outcomes:
  - "Read and write text files safely with pathlib and with-blocks."
  - "Process files line by line and handle missing files and bad lines."
  - "Rewrite the Week 3 shell report as a Python program."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** The report script, but on Windows too

Your bash report works on the Linux server, but Hawa's Windows laptop needs it too, and the bash version is getting hard to extend. Rewrite it in Python: same inputs, same report, runs on both systems.

## Concept

**Paths:** use `pathlib`, which works on Windows and Linux:

```python
from pathlib import Path
logs = Path.home() / "LIL" / "CC" / "W03" / "courier-logs"
for p in sorted(logs.rglob("*.log")):
    print(p.name, p.stat().st_size)
```

**Reading and writing:** always use `with` (the file closes even on errors) and say the encoding:

```python
with open(path, encoding="utf-8") as f:
    for line in f:              # one line at a time: fine for huge files
        line = line.rstrip("\n")

out = Path("reports") / f"report-{day}.txt"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
```

Modes: `"r"` read, `"w"` write (replaces), `"a"` append.

**Handling problems**

```python
try:
    text = path.read_text(encoding="utf-8")
except FileNotFoundError:
    print(f"Not found: {path}")
except UnicodeDecodeError:
    text = path.read_text(encoding="utf-8", errors="replace")
```

Count and skip bad lines instead of crashing; report how many were skipped.

**Command-line arguments:** `argparse` gives you `--help` for free:

```python
import argparse
p = argparse.ArgumentParser(description="KFL courier log report")
p.add_argument("day", help="date as YYYY-MM-DD")
p.add_argument("--logs", type=Path, default=logs)
args = p.parse_args()
```

**Exit codes:** `sys.exit(2)` for bad input, like your bash script.

**Visual:** the step-through "A file, line by line" shows a file handle reading one line at a time while a counter updates, compared with reading the whole file at once.

## Watch it done

Kwame writes `report.py` with functions `parse_args`, `iter_lines(logs, day)`, `count_errors(lines)`, `top_ip(lines)`, `write_report(...)`. He validates the date with `datetime.date.fromisoformat`, runs it on Linux and on Windows, and compares the output with the bash version line by line: identical.

## Lab

1. Write `CC/W06/report.py` that produces the same report as your Week 3 `report.sh` for any date, on Windows and Linux: `python report.py YYYY-MM-DD` reads `LIL/CC/W03/courier-logs` in your home folder and writes `reports/report-YYYY-MM-DD.txt`.
2. Requirements: `argparse` with `--help`; date validation with exit code 2; skips and counts unreadable lines; handles a missing log folder with a clear message and exit code 1; writes UTF-8.
3. Write `CC/W06/test_report.py` with tests for `count_errors` and `top_ip` using small in-memory lists of lines.
4. Commit both to your `kfl-tools` repository through a pull request.
5. Run `lil-check cc-w06-m3`. It runs your script on the three test dates and compares the output with its own.

## Your variation

The log folder will soon hold 2 GB of logs. Which part of your program would break or become slow first, and what would you change?

## Check

Answer the questions in this Mission's check.

## Workplace note

Teams often rewrite growing shell scripts in Python for portability, testing and maintainability. Handling bad input and partial data gracefully, and reporting what was skipped, is expected in any production tool.
