---
id: m2-scheduling
lang: en
title: "Scheduling with cron and systemd timers"
minutes: 480
outcomes:
  - "Read and write schedules for cron and for systemd timers, and prove when they will run."
  - "Explain why a job works by hand and not at night, and repair it."
  - "Make sure that a missed, failed, hanging or empty job is noticed."
  - "Build a book about all jobs, and an examiner that names the ones that are late."
  - "Clean up an inherited crontab and move it to timers made from one table."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** Twenty-three days

Yesterday the shop in Bo asked for a file from last week. I opened the backup folder. The newest backup was twenty-three days old.

There was no error message. There was no message at all. That was the message, and nobody heard it: on that day somebody had changed a folder name, and since then the job had failed every night at two o'clock, politely, into nothing.

We were lucky, the file was still on Musa's laptop. I do not want to be lucky again.

Learn how to let work run by itself. That is easy, you need an hour for it. And then learn the part that takes the rest of the day: **how do you notice that it did not run?**

## Before you begin

You need lesson 1 of this chapter, and services from chapter 2. Work in six sittings of about eighty minutes. Some steps wait for the next full minute. That is what it is like with clocks.

```console
$ mkdir -p ~/lil/linux/w07/jobs && cd ~/lil/linux/w07/jobs
$ sudo apt-get update > /dev/null; sudo apt-get install -y cron > /dev/null 2>&1; systemctl is-active cron; date
active
Thu Dec 31 17:20:38 UTC 2026
```

## Concept

### 1. Three questions for every job

| Question | If you forget it |
|---|---|
| **When** does it run? | it runs sixty times instead of once, or on seven days in a year |
| **As whom, and in what surroundings?** | it works by hand and fails at night |
| **Who notices** if it does not run? | twenty-three days |

Most people answer the first question and go home.

### 2. The alarm clock and the caretaker

**cron** is an alarm clock. It is fifty years old, it is on every Unix machine, it wakes the job at the right minute, and then it turns over and sleeps on. Whether the job got up, it does not know.

**A systemd timer** is a caretaker. He wakes the job, stays beside it, writes down what it says, stops it if it takes too long, and knows afterwards how it ended. If the machine was off at two o'clock, he makes up for it in the morning.

| | cron | timer |
|---|---|---|
| to write | one line | two small files |
| output | by mail, if there is mail. Otherwise **thrown away** | in the journal, always |
| missed because the machine was off | gone | made up with `Persistent=true` |
| twice at the same time | possible, take `flock` | impossible for one unit |
| time limit, memory limit, user | do it yourself | one line each |
| result | nobody knows | `systemctl status`, `OnFailure=` |

You must be able to read cron, because you will find it on every server that you take over. New jobs you make with timers.

### 3. Silence is not success

There are five ways for a job to go wrong, and only the first is loud:

1. it fails with an error
2. it does not **start** (machine off, line wrong, cron stopped)
3. it hangs, and never ends
4. it ends with 0, but the result is **empty or old**
5. it runs well, and the one who should tell you about faults is broken

So an alarm "tell me if it fails" catches one out of five. You need the opposite: **"tell me if I have not heard of a success for too long."** People call this a *dead man's switch*, after the pedal in a train that the driver must hold down. If he lets go, the train stops.

## Watch it done

Sorie writes a small job. By hand it works:

```console
$ mkdir -p tools data; printf '#!/usr/bin/env bash\necho "12 sales"\n' > tools/kfl-sales; chmod +x tools/kfl-sales
$ cat > report.sh <<'END'
> #!/usr/bin/env bash
> kfl-sales > data/report.txt
> echo "report written"
> END
$ chmod +x report.sh; export PATH="$PATH:$PWD/tools"; ./report.sh; cat data/report.txt
report written
12 sales
```

"Now I hand it to cron, every minute, and go home:"

```console
$ rm data/report.txt; echo "* * * * * $PWD/report.sh" | crontab -; crontab -l
* * * * * /home/ama/lil/linux/w07/jobs/report.sh
$ sleep $((63 - $(date +%-S))); ls data; sudo journalctl -t CRON --since "-2min" -o cat --no-pager | grep -v pam_
(ama) CMD (/home/ama/lil/linux/w07/jobs/report.sh)
(CRON) info (No MTA installed, discarding output)
```

"No report. And what does the journal say? That the job was started, and `No MTA installed, discarding output`. In plain words: **there was a complaint, and I threw it away.** Now I let the complaint into a file:"

```console
$ echo "* * * * * $PWD/report.sh >> $PWD/cron.log 2>&1" | crontab -; sleep $((63 - $(date +%-S))); cat cron.log
/home/ama/lil/linux/w07/jobs/report.sh: line 2: data/report.txt: No such file or directory
report written
```

"In cron the work begins in the home folder, so `data/` does not exist there. If it did, the next fault would come: `kfl-sales` is in a folder that only **my** `PATH` knows. And do you see what comes last? **'report written'.** A script that lies. It has no `set -e`. If I had only looked at the last line, everything would have been fine. For twenty-three days."

```console
$ crontab -r; crontab -l   # fails
no crontab for ama
```

## Lab

### Part A. When? (sitting 1)

**A1. Five fields.**

```text
 ┌─ minute 0-59
 │  ┌─ hour 0-23
 │  │  ┌─ day of the month 1-31
 │  │  │  ┌─ month 1-12
 │  │  │  │  ┌─ day of the week 0-7   (0 and 7 are Sunday)
 30 2  *  *  1-5   /usr/local/bin/backup
```

| Sign | Means | Example |
|---|---|---|
| `*` | every | `* * * * *` every minute |
| `,` | and | `0 8,12,18 * * *` |
| `-` | from, to | `0 9-17 * * 1-5` |
| `/` | every so many | `*/15 * * * *` |

**A2. A tool that says when.** cron itself never tells you when a line will run. So build the tool:

Save this as `cronwhen.py`:

```python
#!/usr/bin/env python3
# file: cronwhen.py
# Says when a cron line runs next.  Usage: cronwhen.py "30 2 * * 1-5" [HOW-MANY] [FROM, such as 2027-01-31T10:00]
import sys
from datetime import datetime, timedelta

DAYS = {name: i for i, name in enumerate("sun mon tue wed thu fri sat".split())}
MONTHS = {name: i + 1 for i, name in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}


def field(text, low, high, names=None):
    """'1-5,10,*/20' becomes the set of all numbers that are meant."""
    number = lambda t: (names or {}).get(t.lower(), None) if not t.isdigit() else int(t)
    good = set()
    for part in text.split(","):
        span, _, step = part.partition("/")
        if span == "*":
            first, last = low, high
        elif "-" in span:
            first, last = (number(t) for t in span.split("-", 1))
        else:
            first = number(span)
            last = high if step else first
        if first is None or last is None or not low <= first <= last <= high or step == "0":
            raise ValueError(f"'{part}' is not possible here ({low}-{high})")
        good.update(range(first, last + 1, int(step or 1)))
    return good


def main():
    if not 2 <= len(sys.argv) <= 4 or len(sys.argv[1].split()) != 5:
        sys.exit('usage: cronwhen.py "MINUTE HOUR DAY MONTH WEEKDAY" [HOW-MANY] [FROM]')
    fields = sys.argv[1].split()
    how_many = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    now = datetime.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else datetime.now()
    try:
        minutes, hours = field(fields[0], 0, 59), field(fields[1], 0, 23)
        days, months = field(fields[2], 1, 31), field(fields[3], 1, 12, MONTHS)
        weekdays = {d % 7 for d in field(fields[4], 0, 7, DAYS)}
    except ValueError as fault:
        sys.exit(f"cronwhen: {fault}")
    # The strange rule of cron: if BOTH day fields are limited, ONE of them is enough.
    either = not fields[2].startswith("*") and not fields[4].startswith("*")
    t, end, found = now.replace(second=0, microsecond=0) + timedelta(minutes=1), now + timedelta(days=366 * 5), 0
    while t < end and found < how_many:
        by_date, by_week = t.day in days, (t.weekday() + 1) % 7 in weekdays
        if t.month not in months or not ((by_date or by_week) if either else (by_date and by_week)):
            t = t.replace(hour=0, minute=0) + timedelta(days=1)
        elif t.hour not in hours:
            t = t.replace(minute=0) + timedelta(hours=1)
        else:
            if t.minute in minutes:
                print(t.strftime("%a %d %b %Y %H:%M"))
                found += 1
            t += timedelta(minutes=1)
    if not found:
        sys.exit("never, in the next five years")


main()
```

```console
$ python3 cronwhen.py "30 2 * * 1-5" 4 2027-01-29T10:00
Mon 01 Feb 2027 02:30
Tue 02 Feb 2027 02:30
Wed 03 Feb 2027 02:30
Thu 04 Feb 2027 02:30
$ python3 cronwhen.py "*/15 8-9 * * *" 9 2027-01-29T08:20
Fri 29 Jan 2027 08:30
Fri 29 Jan 2027 08:45
Fri 29 Jan 2027 09:00
Fri 29 Jan 2027 09:15
Fri 29 Jan 2027 09:30
Fri 29 Jan 2027 09:45
Sat 30 Jan 2027 08:00
Sat 30 Jan 2027 08:15
Sat 30 Jan 2027 08:30
$ python3 cronwhen.py "0 25 * * *"   # fails
cronwhen: '25' is not possible here (0-23)
$ python3 cronwhen.py "0 0 30 2 *"   # fails
never, in the next five years
```

The 30th of February. cron would have taken this line without a word.

**A3. Four lines that fool people.** Say what the author wanted, and then look at what he gets:

```console
$ python3 cronwhen.py "* 3 * * *" 3 2027-01-01T00:00
Fri 01 Jan 2027 03:00
Fri 01 Jan 2027 03:01
Fri 01 Jan 2027 03:02
$ python3 cronwhen.py "0 5 1 * 1" 6 2027-01-01T06:00
Mon 04 Jan 2027 05:00
Mon 11 Jan 2027 05:00
Mon 18 Jan 2027 05:00
Mon 25 Jan 2027 05:00
Mon 01 Feb 2027 05:00
Mon 08 Feb 2027 05:00
$ python3 cronwhen.py "*/45 * * * *" 5 2027-01-01T00:00
Fri 01 Jan 2027 00:45
Fri 01 Jan 2027 01:00
Fri 01 Jan 2027 01:45
Fri 01 Jan 2027 02:00
Fri 01 Jan 2027 02:45
$ python3 cronwhen.py "0 2 31 * *" 7 2027-01-01T06:00
Sun 31 Jan 2027 02:00
Wed 31 Mar 2027 02:00
Mon 31 May 2027 02:00
Sat 31 Jul 2027 02:00
Tue 31 Aug 2027 02:00
Sun 31 Oct 2027 02:00
Fri 31 Dec 2027 02:00
```

| Line | Wanted | Gets |
|---|---|---|
| `* 3 * * *` | once at three | **sixty times**, every minute from 3:00 to 3:59 |
| `0 5 1 * 1` | the first, if it is a Monday | every first **and** every Monday |
| `*/45 * * * *` | every 45 minutes | at :00 and at :45, so 45 and then 15 minutes |
| `0 2 31 * *` | the last day of the month | seven times a year |

**A4. Timers say it more clearly.** The order is: weekday, date, time.

```console
$ systemd-analyze calendar "Mon..Fri 02:30" --iterations=2 --base-time="2027-01-29 10:00" | cat
  Original form: Mon..Fri 02:30
Normalized form: Mon..Fri *-*-* 02:30:00
    Next elapse: Mon 2027-02-01 02:30:00 UTC
       From now: 1 month 0 days left
   Iteration #2: Tue 2027-02-02 02:30:00 UTC
       From now: 1 month 1 day left
$ systemd-analyze calendar "*-*~01 02:00" --iterations=3 --base-time="2027-01-01 06:00" | grep -E "Normal|elapse|Iter"
Normalized form: *-*~01 02:00:00
    Next elapse: Sun 2027-01-31 02:00:00 UTC
   Iteration #2: Sun 2027-02-28 02:00:00 UTC
   Iteration #3: Wed 2027-03-31 02:00:00 UTC
$ systemd-analyze calendar "Mon *-*-01..07 05:00" --iterations=2 --base-time="2027-01-01 06:00" | grep -E "elapse|Iter"
    Next elapse: Mon 2027-01-04 05:00:00 UTC
   Iteration #2: Mon 2027-02-01 05:00:00 UTC
$ systemd-analyze calendar "*-*-* 25:00"   # fails
Failed to parse calendar specification '*-*-* 25:00': Invalid argument
```

| Wanted | cron | timer |
|---|---|---|
| each night at 2:30 | `30 2 * * *` | `*-*-* 02:30` |
| Monday to Friday | `30 2 * * 1-5` | `Mon..Fri 02:30` |
| every quarter of an hour | `*/15 * * * *` | `*:0/15` |
| the last day of the month | needs a trick | `*-*~01 02:00` |
| the first Monday | needs a trick | `Mon *-*-01..07 05:00` |
| every 45 minutes | not possible | `OnUnitActiveSec=45min` |

`~` counts from the end of the month. And the tool to test it is already there: `systemd-analyze calendar`. **Never save a schedule that you have not tested in this way.**

**A5. Summer time.** Sierra Leone never changes its clocks. The server of your customer in London does:

```console
$ systemd-analyze calendar "*-*-* 01:30 Europe/London" --iterations=3 --base-time="2027-03-26 12:00" | grep -E "elapse|Iter|UTC"
    Next elapse: Sat 2027-03-27 01:30:00 UTC
   Iteration #2: Mon 2027-03-29 00:30:00 UTC
   Iteration #3: Tue 2027-03-30 00:30:00 UTC
```

Look at the dates: after Saturday the 27th comes **Monday** the 29th. On Sunday there is no 1:30 in London, the clock jumps from 1:00 to 2:00, and the job simply does not happen. In October, 1:30 comes **twice**. So never plan anything important between one and three at night, or let the server run on UTC, as we do.

**Try it yourself, round 1.** Write each of these for cron and for a timer, and test both:

1. on Saturdays at 23:15
2. every ten minutes, but only from 7:00 to 18:59, Monday to Saturday
3. on the first of January, April, July and October at 6:00
4. twice a day, at 6:20 and 18:20

**Answers.**

```console
$ python3 cronwhen.py "15 23 * * 6" 1 2027-01-01T00:00; python3 cronwhen.py "*/10 7-18 * * 1-6" 2 2027-01-02T18:45; python3 cronwhen.py "0 6 1 1,4,7,10 *" 2 2027-01-01T07:00; python3 cronwhen.py "20 6,18 * * *" 2 2027-01-01T07:00
Sat 02 Jan 2027 23:15
Sat 02 Jan 2027 18:50
Mon 04 Jan 2027 07:00
Thu 01 Apr 2027 06:00
Thu 01 Jul 2027 06:00
Fri 01 Jan 2027 18:20
Sat 02 Jan 2027 06:20
$ for c in "Sat 23:15" "Mon..Sat 07..18:0/10" "*-1,4,7,10-01 06:00" "*-*-* 06,18:20"; do systemd-analyze calendar "$c" --base-time="2027-01-01 07:00" | grep elapse; done
    Next elapse: Sat 2027-01-02 23:15:00 UTC
    Next elapse: Fri 2027-01-01 07:10:00 UTC
    Next elapse: Thu 2027-04-01 06:00:00 UTC
    Next elapse: Fri 2027-01-01 18:20:00 UTC
```

*A good place to stop.*

### Part B. As whom, and in what surroundings? (sitting 2)

**B1. Look at the world through cron's eyes.**

```console
$ echo "* * * * * { env | sort; pwd; } > /tmp/cron-world.txt" | crontab -; sleep $((63 - $(date +%-S))); crontab -r; cat /tmp/cron-world.txt; env | wc -l; echo "$PATH" | cut -c1-90
HOME=/home/ama
LANG=C.UTF-8
LOGNAME=ama
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/games:/usr/local/games:/snap/bin
PWD=/home/ama
SHELL=/bin/sh
/home/ama
21
/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/games:/usr/local/games:/
```

| At your desk | In cron |
|---|---|
| your `PATH`, with your own additions | the plain one of the system. On Ubuntu 24.04 it holds `/usr/local/bin`, on Debian, Red Hat and older Ubuntus often only `/usr/bin:/bin` |
| `bash` | `/bin/sh`, which knows no `[[ ]]`, no arrays |
| your `.bashrc`, your names | none of it is read |
| the folder where you stand | the home folder |
| somebody reads the messages | nobody |

**B2. Try it without waiting.** You do not have to wait until two in the night. Make a poor world yourself, the poorest that you can meet:

```console
$ env -i HOME="$HOME" LOGNAME="$USER" PATH=/usr/bin:/bin SHELL=/bin/sh sh -c "cd; $PWD/report.sh"
/home/ama/lil/linux/w07/jobs/report.sh: line 2: data/report.txt: No such file or directory
report written
```

At once the same fault as at night. What runs here runs under every cron on every machine. **This line is the most useful one of the whole lesson.** Every job must pass it before it is planned.

Now the repaired script. It needs nothing from outside:

```console
$ cat > report.sh <<'END'
> #!/usr/bin/env bash
> set -euo pipefail
> here=$(cd "$(dirname "$0")" && pwd)
> PATH=$here/tools:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
> kfl-sales > "$here/data/report.txt.new"
> mv "$here/data/report.txt.new" "$here/data/report.txt"
> echo "report written"
> END
$ env -i HOME="$HOME" PATH=/usr/bin:/bin sh -c "cd; $PWD/report.sh"; cat data/report.txt
report written
12 sales
```

Why two lines and not `kfl-sales > ... && mv ...`? Because that is how I had written it first, and it was wrong. You remember lesson 1, A2: left of `&&` the `-e` is asleep. My "repaired" script had said "report written" once more, without a report. I only noticed when I took the folder away and looked. **Take the folder away and look.** You will do that in part D.

**B3. The percent sign.** In a crontab `%` means "new line". This line has killed thousands of backups:

```console
$ echo '* * * * * echo "backup of $(date +%F)" > /tmp/percent.txt 2>&1' | crontab -; sleep $((63 - $(date +%-S))); cat /tmp/percent.txt; sudo journalctl -t CRON --since "-1min" -o cat --no-pager | grep CMD
cat: /tmp/percent.txt: No such file or directory
(ama) CMD (echo "backup of $(date +)
$ echo '* * * * * echo "backup of $(date +\%F)" > /tmp/percent.txt 2>&1' | crontab -; sleep $((63 - $(date +%-S))); cat /tmp/percent.txt; crontab -r
backup of 2026-12-31
```

Look at the first `CMD` line: everything from `%` on is gone. The way out is `\%`, or, better: **no logic in the crontab.** One line, one script.

**B4. Five places for cron.** Where do you look when you take over a server?

| Place | Who | Special |
|---|---|---|
| `crontab -e`, in `/var/spool/cron/crontabs/` | each user | five fields and the command |
| `/etc/crontab`, `/etc/cron.d/*` | the system | **six** fields: the sixth is the user |
| `/etc/cron.hourly`, `daily`, `weekly`, `monthly` | the system | whole scripts, no line at all |

```console
$ cat /etc/cron.d/* | grep -v '^#' | grep . | cut -c1-110; ls /etc/cron.daily
30 3 * * 0 root test -e /run/systemd/system || SERVICE_MODE=1 /usr/lib/x86_64-linux-gnu/e2fsprogs/e2scrub_all_
10 3 * * * root test -e /run/systemd/system || SERVICE_MODE=1 /sbin/e2scrub_all -A -r
apt-compat  dpkg  man-db  plocate
$ printf '#!/bin/sh\necho hello\n' | sudo tee /etc/cron.daily/kfl.sh > /dev/null; sudo chmod +x /etc/cron.daily/kfl.sh; run-parts --test /etc/cron.daily; sudo mv /etc/cron.daily/kfl.sh /etc/cron.daily/kfl; echo "--"; run-parts --test /etc/cron.daily; sudo rm /etc/cron.daily/kfl
/etc/cron.daily/apt-compat
/etc/cron.daily/dpkg
/etc/cron.daily/man-db
/etc/cron.daily/plocate
--
/etc/cron.daily/apt-compat
/etc/cron.daily/dpkg
/etc/cron.daily/kfl
/etc/cron.daily/man-db
/etc/cron.daily/plocate
```

`kfl.sh` is **not** in the list: `run-parts` skips every name with a dot, without a word. The same holds for files in `/etc/cron.d`.

A tool that finds everything that will ever run by itself on a machine:

Save this as `all-jobs.sh`:

```bash
#!/usr/bin/env bash
# file: all-jobs.sh
# Shows everything on this machine that runs by itself.   Usage: sudo all-jobs.sh
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
shopt -s nullglob
lines() { grep -vE '^[[:space:]]*(#|$)|^[A-Za-z_]+[[:space:]]*=' "$1" || true; }
echo "== crontabs of the users"
for f in /var/spool/cron/crontabs/*; do lines "$f" | sed "s/^/$(basename "$f"): /"; done
echo "== crontabs of the system (with a user in column 6)"
for f in /etc/crontab /etc/cron.d/*; do
  case $(basename "$f") in *.*) echo "$f: NEVER READ, there is a dot in the name" ;; *) lines "$f" | sed "s|^|$f: |" ;; esac
done
echo "== scripts by period"
for p in hourly daily weekly monthly; do
  for f in "/etc/cron.$p"/*; do
    case $(basename "$f") in *.*) state="NEVER, a dot in the name" ;; *) if [ -x "$f" ]; then state=ok; else state="NEVER, not executable"; fi ;; esac
    echo "$p: $f ($state)"
  done
done
echo "== timers"
systemctl list-timers --all --no-legend --no-pager | awk '{print $(NF-1)}' | sort
```

```console
$ shellcheck all-jobs.sh && echo "30 2 * * * $PWD/report.sh" | crontab - && sudo touch /etc/cron.d/backup.old && sudo bash all-jobs.sh; crontab -r; sudo rm /etc/cron.d/backup.old
== crontabs of the users
ama: 30 2 * * * /home/ama/lil/linux/w07/jobs/report.sh
== crontabs of the system (with a user in column 6)
/etc/crontab: 17 *      * * *   root    cd / && run-parts --report /etc/cron.hourly
/etc/crontab: 25 6      * * *   root    test -x /usr/sbin/anacron || { cd / && run-parts --report /etc/cron.daily; }
/etc/crontab: 47 6      * * 7   root    test -x /usr/sbin/anacron || { cd / && run-parts --report /etc/cron.weekly; }
/etc/crontab: 52 6      1 * *   root    test -x /usr/sbin/anacron || { cd / && run-parts --report /etc/cron.monthly; }
/etc/cron.d/backup.old: NEVER READ, there is a dot in the name
/etc/cron.d/e2scrub_all: 30 3 * * 0 root test -e /run/systemd/system || SERVICE_MODE=1 /usr/lib/x86_64-linux-gnu/e2fsprogs/e2scrub_all_cron
/etc/cron.d/e2scrub_all: 10 3 * * * root test -e /run/systemd/system || SERVICE_MODE=1 /sbin/e2scrub_all -A -r
== scripts by period
daily: /etc/cron.daily/apt-compat (ok)
daily: /etc/cron.daily/dpkg (ok)
daily: /etc/cron.daily/man-db (ok)
daily: /etc/cron.daily/plocate (ok)
weekly: /etc/cron.weekly/man-db (ok)
== timers
apt-daily-upgrade.timer
apt-daily.timer
dpkg-db-backup.timer
e2scrub_all.timer
fstrim.timer
man-db.timer
motd-news.timer
plocate-updatedb.timer
systemd-tmpfiles-clean.timer
ua-timer.timer
```

**B5. Not twice.** cron starts the next one even if the last one is still working:

```console
$ printf '#!/bin/sh\necho "$(date +%%T) start"; sleep 80; echo "$(date +%%T) end"\n' > slow.sh; chmod +x slow.sh
$ echo "* * * * * $PWD/slow.sh >> $PWD/slow.log" | crontab -; sleep $((125 - $(date +%-S))); pgrep -fc '^/bin/sh /home.*slow.sh'; crontab -r; cat slow.log
2
17:26:01 start
17:27:01 start
```

Two at the same time after two minutes, and after a night there would be hundreds. You know the remedy from lesson 1: `flock -n /run/lock/slow.lock /path/slow.sh` in the crontab.

**Try it yourself, round 2.** This line has four faults. Find them all without letting it run: `0 2 * * * cd /srv/shop && tar czf backup-$(date +%u).tar.gz . && rclone copy backup-*.gz far: > /dev/null 2>&1`

**Answer.** 1. `%` cuts it off. 2. `rclone` is perhaps in `/usr/local/bin`, which is not in the `PATH` of every cron. 3. All complaints of `rclone` go to `/dev/null`. 4. The archive is packed into the folder that is being packed, so tomorrow's holds today's. And if `cd` fails? Then nothing happens, thanks to `&&`, but nobody will know.

*A good place to stop.*

### Part C. Timers (sitting 3)

**C1. Two files.** The service says **what**, the timer says **when**. They have the same name:

```console
$ sudo install -d -o "$USER" /opt/kfl /opt/kfl/data; cp report.sh /opt/kfl/; cp -r tools /opt/kfl/
$ sudo tee /etc/systemd/system/kfl-report.service > /dev/null <<END
> [Unit]
> Description=Sales report of the KFL shops
> [Service]
> Type=oneshot
> User=$USER
> ExecStart=/opt/kfl/report.sh
> TimeoutStartSec=5min
> END
$ sudo tee /etc/systemd/system/kfl-report.timer > /dev/null <<'END'
> [Unit]
> Description=Sales report, every night
> [Timer]
> OnCalendar=*-*-* 02:30
> RandomizedDelaySec=10min
> Persistent=true
> [Install]
> WantedBy=timers.target
> END
$ systemd-analyze verify /etc/systemd/system/kfl-report.timer && sudo systemctl daemon-reload
```

`Type=oneshot` means: a job, that does its work and ends. **First the service alone, by hand:**

```console
$ sudo systemctl start kfl-report; systemctl status kfl-report --no-pager | head -5 | cut -c1-90; journalctl -u kfl-report -o cat --no-pager | tail -3
○ kfl-report.service - Sales report of the KFL shops
     Loaded: loaded (/etc/systemd/system/kfl-report.service; static)
     Active: inactive (dead)

Dec 31 17:27:05 kfl-lab01 systemd[1]: Starting kfl-report.service - Sales report of the KF
report written
kfl-report.service: Deactivated successfully.
Finished kfl-report.service - Sales report of the KFL shops.
```

Here is the great advantage: what you start by hand is **exactly** what will run at night. The same user, the same poor world. No surprise at half past two.

```console
$ sudo systemctl enable -q --now kfl-report.timer; systemctl list-timers kfl-report --no-pager | cut -c1-120
NEXT                        LEFT LAST PASSED UNIT             ACTIVATES
Fri 2027-01-01 02:38:51 UTC   9h -         - kfl-report.timer kfl-report.service

1 timers listed.
Pass --all to see loaded but inactive timers, too.
```

You enable the **timer**, never the service.

**C2. Making up for what was missed.** We pretend that the last run was three days ago, as if the machine had been switched off:

```console
$ sudo systemctl stop kfl-report.timer; sudo touch -d '3 days ago' /var/lib/systemd/timers/stamp-kfl-report.timer; rm -f /opt/kfl/data/report.txt
$ sudo sed -i 's/^RandomizedDelaySec=.*/RandomizedDelaySec=0/' /etc/systemd/system/kfl-report.timer; sudo systemctl daemon-reload; sudo systemctl start kfl-report.timer; sleep 2; ls -l --time-style=+%T /opt/kfl/data
total 4
-rw-r--r-- 1 ama ama 9 17:27:06 report.txt
```

It was started at once. Without `Persistent=true` nothing would have happened until the next night. For a machine in a shop that is switched off every evening, that is the difference between a backup and no backup.

**C3. Only once, and not for ever.**

```console
$ sudo systemd-run -q --unit=kfl-slow --property=Type=oneshot --no-block sleep 5; sudo systemctl start --no-block kfl-slow; pgrep -fc '^/usr/bin/sleep 5$|^sleep 5$'
1
$ sudo systemd-run --wait --unit=kfl-hang --property=Type=oneshot --property=TimeoutStartSec=2 sleep 1000 2>&1 | grep -v '^Running'; systemctl is-failed kfl-hang; sudo systemctl reset-failed kfl-hang
Job for kfl-hang.service failed because a timeout was exceeded.
See "systemctl status kfl-hang.service" and "journalctl -xeu kfl-hang.service" for details.
failed
```

One unit runs once at a time, there is no need for a lock. And a job that hangs is ended after `TimeoutStartSec`, and **counts as failed**. Careful: for `oneshot` there is no limit unless you give one.

**C4. "In ten minutes, please."** A single alarm without any file:

```console
$ sudo systemd-run --on-active=3s --timer-property=AccuracySec=100ms --unit=kfl-once touch /tmp/once-done; ls /tmp/once-done; sleep 5; ls /tmp/once-done
Running timer as unit: kfl-once.timer
Will run service as unit: kfl-once.service
ls: cannot access '/tmp/once-done': No such file or directory
/tmp/once-done
```

You used that as a rescue in chapter 6. And for ordinary users there are `systemctl --user` and `loginctl enable-linger NAME`, so that the jobs go on when the user has signed out.

**Try it yourself, round 3.** Make a timer `kfl-watch` that writes the free space of `/` into the journal every 20 seconds. Watch it three times, and remove everything without a trace.

**Answer.** Note `AccuracySec`: without it systemd may be up to a minute late, to save power.

```console
$ printf '[Service]\nType=oneshot\nExecStart=/usr/bin/df -h --output=avail /\n' | sudo tee /etc/systemd/system/kfl-watch.service > /dev/null
$ printf '[Timer]\nOnActiveSec=1\nOnUnitActiveSec=20\nAccuracySec=1s\n' | sudo tee /etc/systemd/system/kfl-watch.timer > /dev/null
$ sudo systemctl daemon-reload; sudo systemctl start kfl-watch.timer; sleep 50; journalctl -u kfl-watch --no-pager -o short-iso | grep -E ' [0-9.]+[GM]$' | awk '{print substr($1, 12, 8), $NF}'
17:27:17 47G
17:27:38 47G
17:27:59 47G
$ sudo systemctl stop kfl-watch.timer; sudo rm /etc/systemd/system/kfl-watch.*; sudo systemctl daemon-reload; systemctl list-timers --all | grep -c kfl-watch   # fails
0
```

*A good place to stop.*

### Part D. Who notices? (sitting 4)

**D1. The loud fault.** One place for all alarms, and a unit that calls it:

```console
$ sudo tee /usr/local/bin/kfl-alert > /dev/null <<'END'
> #!/bin/sh
> # One place for all alarms.  Usage: kfl-alert WHO TEXT...    Today a file and the journal, tomorrow a message to a phone.
> who=$1; shift
> mkdir -p /var/log/kfl && echo "$(date '+%F %T') $who: $*" >> /var/log/kfl/alerts.log
> logger -p user.err -t kfl-alert -- "$who: $*"
> END
$ sudo chmod 755 /usr/local/bin/kfl-alert
$ printf '[Unit]\nDescription=Alarm for %%i\n[Service]\nType=oneshot\nExecStart=/usr/local/bin/kfl-alert %%i "failed, see: journalctl -u %%i"\n' | sudo tee /etc/systemd/system/kfl-alert@.service
[Unit]
Description=Alarm for %i
[Service]
Type=oneshot
ExecStart=/usr/local/bin/kfl-alert %i "failed, see: journalctl -u %i"
$ sudo sed -i '/^Description/a OnFailure=kfl-alert@%n.service' /etc/systemd/system/kfl-report.service; sudo systemctl daemon-reload
$ mv /opt/kfl/data /opt/kfl/data.old; sudo systemctl start kfl-report   # fails
Job for kfl-report.service failed because the control process exited with error code.
See "systemctl status kfl-report.service" and "journalctl -xeu kfl-report.service" for details.
$ sleep 1; cat /var/log/kfl/alerts.log; mv /opt/kfl/data.old /opt/kfl/data; sudo systemctl start kfl-report && echo fine
2026-12-31 17:28:06 kfl-report.service: failed, see: journalctl -u kfl-report.service
fine
```

`%n` is the name of the unit, and `kfl-alert@.service` is a pattern: whatever stands behind the `@` becomes `%i`. One alarm unit for all jobs.

**D2. The four quiet faults.** Now switch the timer off, as a colleague might do "just for a moment":

```console
$ sudo systemctl stop kfl-report.timer; systemctl is-failed kfl-report; tail -1 /var/log/kfl/alerts.log
inactive
2026-12-31 17:28:06 kfl-report.service: failed, see: journalctl -u kfl-report.service
```

No failure, no new alarm. This job will never run again, and **everything is green**. That is exactly what happened to Sorie. Now you know why you need a book.

## Project 1: the book of the jobs (sitting 5)

Two programs. The first one runs a job and writes down what happened. The second one reads the book and says who is **late**.

Save this as `kfl-job`:

```bash
#!/usr/bin/env bash
# file: kfl-job
# Runs a job and keeps the book about it.
# Usage: kfl-job NAME COMMAND [ARGUMENTS...]
# Exit status: that of the job; 75 if the same job is still running
set -uo pipefail
[ $# -ge 2 ] || { sed -n '4s/^# //p' "$0" >&2; exit 2; }
name=$1; shift
[[ $name =~ ^[a-z][a-z0-9-]*$ ]] || { echo "kfl-job: '$name' is no good name" >&2; exit 2; }
book=${KFL_BOOKS:-/var/lib/kfl-jobs}/$name
mkdir -p "$book" || exit 2
exec 9> "$book/lock"
flock -n 9 || { echo "kfl-job: $name is still running since $(cat "$book/started")" >&2; exit 75; }

date '+%F %T' > "$book/started"
begin=$(date +%s)
"$@" 9>&- 2>&1 | tee "$book/output.new"          # 9>&-: the job must not inherit the lock
status=${PIPESTATUS[0]}
end=$(date +%s)
tail -n 200 "$book/output.new" > "$book/output"; rm -f "$book/output.new"
echo "$begin $end $status" > "$book/last.new" && mv "$book/last.new" "$book/last"
[ "$status" != 0 ] || cp "$book/last" "$book/good"    # the last SUCCESS is the important line
echo "$(date -d "@$begin" '+%F %T') status=$status seconds=$((end - begin))" >> "$book/history"
tail -n 400 "$book/history" > "$book/history.new" && mv "$book/history.new" "$book/history"
exit "$status"
```

Save this as `kfl-late`:

```bash
#!/usr/bin/env bash
# file: kfl-late
# Reads the books and says which jobs are late, failed, stuck, or without a result.
# Usage: kfl-late TABLE      a line in the table:  NAME | LATE AFTER HOURS | PROOF (a command, may be empty)
# Exit status: 0 all good, 1 at least one needs a person, 2 wrong use
set -uo pipefail
if [ $# != 1 ] || [ ! -r "$1" ]; then sed -n '4s/^# //p' "$0" >&2; exit 2; fi
books=${KFL_BOOKS:-/var/lib/kfl-jobs} now=$(date +%s) bad=0 all=0
say()  { printf '%-5s %-14s %s\n' "$1" "$name" "$2"; [ "$1" = good ] || bad=$((bad + 1)); }
ago()  { local s=$((now - $1)); if [ "$s" -lt 7200 ]; then echo "$((s / 60)) min ago"; else echo "$((s / 3600)) h ago"; fi; }
trim() { sed 's/^[[:space:]]*//; s/[[:space:]]*$//' <<< "$1"; }
while IFS='|' read -r name hours proof || [ -n "$name" ]; do
  name=$(trim "$name") hours=$(trim "$hours") proof=$(trim "$proof")
  case $name in ''|\#*) continue ;; esac
  all=$((all + 1)); book=$books/$name
  [[ $hours =~ ^[0-9]+$ ]] || { say BAD "the table says '$hours' hours, that is no number"; continue; }
  if [ ! -s "$book/good" ]; then
    if [ -s "$book/last" ]; then say BAD "has NEVER ended well: $(tail -1 "$book/output")"; else say BAD "has never run"; fi
    continue
  fi
  read -r _ good_end _ < "$book/good"; read -r _ last_end last_status < "$book/last"
  if [ $((now - good_end)) -gt $((hours * 3600)) ]; then
    if [ "$last_status" != 0 ] && [ "$last_end" -gt "$good_end" ]; then why="It fails: $(tail -1 "$book/output")"
    elif ! flock -n "$book/lock" true; then why="It is stuck, running since $(cat "$book/started")"
    else why="It was not even started"; fi
    say BAD "last success $(ago "$good_end"), allowed are $hours h. $why"
  elif [ -n "$proof" ] && ! timeout 60 bash -c "$proof" > /dev/null 2>&1; then
    say BAD "says success ($(ago "$good_end")), but the proof fails: $proof"
  elif [ "$last_status" != 0 ]; then
    say warn "last try failed with $last_status, last success $(ago "$good_end"): $(tail -1 "$book/output")"
  else say good "$(ago "$good_end")"; fi
done < "$1"
[ "$all" -gt 0 ] || { echo "no job in the table. That is suspicious." >&2; exit 1; }
echo "$all job(s), $bad need(s) a person"; [ "$bad" = 0 ]
```

**The heart is one line in `kfl-job`:** `[ "$status" != 0 ] || cp last good`. The examiner does not look for faults. It looks for **how old the last success is**. So it catches the job that never starts.

Now six jobs, one of each kind. We put the clock back in the books, so that you do not have to wait for days:

```console
$ shellcheck kfl-job kfl-late && sudo install -m 755 kfl-job kfl-late /usr/local/bin/; export KFL_BOOKS=$PWD/books
$ for n in fine crash missed stuck empty; do kfl-job $n sh -c 'echo ok > /tmp/result; echo done' > /dev/null; done; kfl-job newborn sh -c 'echo "no such shop" >&2; exit 3' | cat
no such shop
$ old=$(( $(date +%s) - 23 * 86400 )); for n in crash missed stuck; do echo "$old $old 0" | tee books/$n/good > books/$n/last; done
$ kfl-job crash sh -c 'echo "cannot open /srv/shop: No such file"; exit 1'   # fails
cannot open /srv/shop: No such file
$ (kfl-job stuck sleep 300 &) ; sleep 1; kfl-job stuck date   # fails
kfl-job: stuck is still running since 2026-12-31 17:28:07
$ : > /tmp/result; printf '%s\n' '# name | hours | proof' 'fine | 26 |' 'crash | 26 |' 'missed | 26 |' 'stuck | 26 |' 'empty | 26 | test -s /tmp/result' 'newborn | 26 |' 'forgotten | 26 |' > jobs.txt
$ kfl-late jobs.txt; echo "status $?"; pkill -f '^sleep 300'
good  fine           0 min ago
BAD   crash          last success 552 h ago, allowed are 26 h. It fails: cannot open /srv/shop: No such file
BAD   missed         last success 552 h ago, allowed are 26 h. It was not even started
BAD   stuck          last success 552 h ago, allowed are 26 h. It is stuck, running since 2026-12-31 17:28:07
BAD   empty          says success (0 min ago), but the proof fails: test -s /tmp/result
BAD   newborn        has NEVER ended well: no such shop
BAD   forgotten      has never run
7 job(s), 6 need(s) a person
status 1
```

Six different faults, six different sentences, and each one says **where to look**. The job `empty` is the most dangerous kind: status 0, on time, and nothing in the file. Only the **proof** finds it.

**And who watches the watchman?** `kfl-late` is a job as well, and its timer can also be switched off. There are only two honest answers:

1. It sends a message **every day**, also when everything is good. A human notices when the daily message is missing. That works for one or two messages, not for forty.
2. **Another machine** asks: "How old is the last report of `kfl-late`?" Two machines that look at each other. You build that in the project of the next lesson.

## Project 2, on your own: the inherited crontab (sitting 6)

You take over a server. This is the crontab, eight lines, all "tested":

```text
0 2 * * *     cd /srv/backup; ./backup.sh
30 2 31 * *   /usr/local/bin/month-end
* 3 * * *     /usr/local/bin/cleanup
0 4 * * *     tar czf /srv/backup/shop-$(date +%F).tar.gz /srv/shop
0 5 1 * 1     /usr/local/bin/first-monday
*/45 * * * *  /usr/local/bin/sync-prices
0 6 * * *     /usr/local/bin/report > /dev/null 2>&1
@reboot       /usr/local/bin/stock-service &
```

1. Write a table `INHERITED.md`: for each line, what the author **wanted**, what really **happens**, and what you will do.
2. Design one table `jobs.table` for the new world: name, when, user, time limit, late after how many hours, command, proof.
3. Write `make-timers.sh [--dry-run] TABLE`: it checks the whole table first (also each schedule!), makes a service and a timer for each line, with `kfl-job`, `OnFailure`, `Persistent` and a limit, removes the units that are no longer in the table, and writes the table for `kfl-late`. The second run changes nothing.
4. Prove with three jobs that it works.

One of the eight lines is no job at all. Which one? Plan three hours.

## Solution

**1. The table.**

| Line | Wanted | Happens | Do |
|---|---|---|---|
| `cd ...; ./backup.sh` | backup at two | if the folder is missing, the script is looked for in the home folder: "not found", into nothing | full path, book, alarm |
| `30 2 31` | month end | seven times a year | `*-*~01 02:30` |
| `* 3` | once at three | sixty times | `03:00` |
| `tar ... %F` | a dated archive | cut off at `%`, **never ran once** | into a script |
| `0 5 1 * 1` | first Monday | each first **and** each Monday | `Mon *-*-01..07 05:00` |
| `*/45` | every 45 minutes | :00, :45, :00 | `every 45min` |
| `> /dev/null 2>&1` | no mails | no complaints either | the journal takes them |
| `@reboot ... &` | a program that is always there | started once, and gone for ever after a crash | **a service** (chapter 2), not a job |

**2. and 3. The generator.**

Save this as `make-timers.sh`:

```bash
#!/usr/bin/env bash
# file: make-timers.sh
# Makes services and timers from one table, and removes those that are no longer in it.
# Usage: sudo make-timers.sh [--dry-run] TABLE
# A line:  NAME | WHEN | USER | LIMIT | LATE AFTER HOURS | COMMAND | PROOF
#          WHEN is an OnCalendar expression, or "every 45min"
# Exit status: 0 done, 1 the table has mistakes (nothing was changed), 2 wrong use
set -euo pipefail
dry=no; if [ "${1:-}" = --dry-run ]; then dry=yes; shift; fi
if [ $# != 1 ] || [ ! -r "$1" ]; then sed -n '4s/^# //p' "$0" >&2; exit 2; fi
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
units=/etc/systemd/system mark="# made by make-timers.sh, do not edit"
new=$(mktemp -d); trap 'rm -rf "$new"' EXIT
line=0 mistakes=0
wrong() { echo "line $line: $*" >&2; mistakes=$((mistakes + 1)); }
trim()  { sed 's/^[[:space:]]*//; s/[[:space:]]*$//' <<< "$1"; }

# 1. Check everything, and write the new units into a folder of our own.
: > "$new/jobs.txt"
while IFS='|' read -r name when user limit late command proof || [ -n "$name" ]; do
  line=$((line + 1)); name=$(trim "$name")
  case $name in ''|\#*) continue ;; esac
  when=$(trim "$when") user=$(trim "$user") limit=$(trim "$limit") late=$(trim "$late") command=$(trim "$command") proof=$(trim "$proof")
  [[ $name =~ ^[a-z][a-z0-9-]*$ ]] || { wrong "'$name' is no good name"; continue; }
  [ ! -e "$new/kfl-$name.timer" ] || wrong "$name stands there twice"
  if [[ $when == every\ * ]]; then
    systemd-analyze timespan "${when#every }" > /dev/null 2>&1 || wrong "$name: no time span: '$when'"
    clock="OnActiveSec=${when#every }"$'\n'"OnUnitActiveSec=${when#every }"
  else
    systemd-analyze calendar "$when" > /dev/null 2>&1 || wrong "$name: no schedule: '$when'"
    clock="OnCalendar=$when"$'\n'"Persistent=true"
  fi
  id "$user" > /dev/null 2>&1 || wrong "$name: no user '$user'"
  systemd-analyze timespan "$limit" > /dev/null 2>&1 || wrong "$name: no time limit: '$limit'"
  [[ $late =~ ^[1-9][0-9]*$ ]] || wrong "$name: late after '$late' hours?"
  program=${command%% *}
  [[ $program == /* && -x $program ]] || wrong "$name: '$program' is no program with a full path"
  case $command in *[\|\&\;\<\>\$%\"\']*) wrong "$name: no | & ; < > \$ % or quotes in the command. Write a script" ;; esac
  printf '%s\n' "$mark" '[Unit]' "Description=KFL job $name" 'OnFailure=kfl-alert@%n.service' '[Service]' 'Type=oneshot' "User=$user" \
    "StateDirectory=kfl-jobs/$name" "TimeoutStartSec=$limit" 'Nice=10' "ExecStart=/usr/local/bin/kfl-job $name $command" > "$new/kfl-$name.service"
  printf '%s\n' "$mark" '[Unit]' "Description=Clock of the KFL job $name" '[Timer]' "$clock" 'AccuracySec=1s' '[Install]' 'WantedBy=timers.target' > "$new/kfl-$name.timer"
  echo "$name | $late | $proof" >> "$new/jobs.txt"
done < "$1"
[ "$mistakes" = 0 ] || { echo "$mistakes mistake(s), nothing was changed" >&2; exit 1; }
[ -s "$new/jobs.txt" ] || { echo "no job in the table, nothing was changed" >&2; exit 1; }

# 2. Compare with what is there, and change only what is different.
changes=0
step() { changes=$((changes + 1)); if [ "$dry" = yes ]; then echo "would: $1"; else echo "$1"; fi; [ "$dry" = no ]; }
shopt -s nullglob
for old in "$units"/kfl-*.timer; do
  base=$(basename "$old" .timer)
  if head -1 "$old" | grep -F -- "$mark" > /dev/null && [ ! -e "$new/$base.timer" ] && step "remove $base"; then
    systemctl disable -q --now "$base.timer"; rm "$units/$base.timer" "$units/$base.service"
  fi
done
restart=()
for f in "$new"/kfl-*; do
  base=$(basename "$f")
  if [ -e "$units/$base" ] && ! head -1 "$units/$base" | grep -F -- "$mark" > /dev/null; then echo "$base was made by hand, I leave it alone" >&2; continue; fi
  if ! cmp -s "$f" "$units/$base" && step "write $base"; then install -m 644 "$f" "$units/$base"; case $base in *.timer) restart+=("$base") ;; esac; fi
done
if ! cmp -s "$new/jobs.txt" /etc/kfl/jobs.txt && step "write /etc/kfl/jobs.txt"; then install -D -m 644 "$new/jobs.txt" /etc/kfl/jobs.txt; fi
if [ "$dry" = no ] && [ "$changes" -gt 0 ]; then
  systemctl daemon-reload
  if [ "${#restart[@]}" -gt 0 ]; then systemctl enable -q "${restart[@]}"; systemctl restart "${restart[@]}"; fi
fi
echo "$(wc -l < "$new/jobs.txt") job(s), $changes change(s)"
```

**4. The proof.** Small programs in place of the real ones, first a table full of mistakes, then the good one:

```console
$ unset KFL_BOOKS; shellcheck make-timers.sh; for p in backup month-end cleanup shop-archive first-monday sync-prices report; do printf '#!/bin/sh\necho "%s: done"\n' $p | sudo tee /usr/local/bin/$p > /dev/null; sudo chmod 755 /usr/local/bin/$p; done
$ printf '%s\n' 'backup | *-*-* 26:00 | root | 1h | 26 | /usr/local/bin/backup |' 'Report | *-*-* 06:00 | root | 5min | 26 | report |' 'shop | every now | nobody2 | 1h | x | /usr/local/bin/cleanup > /dev/null |' > bad.table
$ sudo bash make-timers.sh bad.table   # fails
line 1: backup: no schedule: '*-*-* 26:00'
line 2: 'Report' is no good name
line 3: shop: no time span: 'every now'
line 3: shop: no user 'nobody2'
line 3: shop: late after 'x' hours?
line 3: shop: no | & ; < > $ % or quotes in the command. Write a script
6 mistake(s), nothing was changed
$ cat > jobs.table <<END
> # name        | when                  | user | limit | late | command                     | proof
> backup        | *-*-* 02:00           | root | 1h    | 26   | /usr/local/bin/backup       |
> month-end     | *-*~01 02:30          | root | 1h    | 800  | /usr/local/bin/month-end    |
> cleanup       | *-*-* 03:00           | root | 20min | 26   | /usr/local/bin/cleanup      |
> shop-archive  | *-*-* 04:00           | $USER  | 1h    | 26   | /usr/local/bin/shop-archive | /usr/local/bin/proof-shop-archive
> first-monday  | Mon *-*-01..07 05:00  | $USER  | 1h    | 900  | /usr/local/bin/first-monday |
> sync-prices   | every 45min           | $USER  | 10min | 2    | /usr/local/bin/sync-prices  |
> report        | *-*-* 06:00           | $USER  | 5min  | 26   | /usr/local/bin/report       |
> END
```

The proof of `shop-archive` would need a pipe, and `|` already separates the columns of our table. The generator forbids programs with pipes for a good reason, and the same reason holds here: **logic belongs into a script.** So this proof is a small program:

```console
$ printf '#!/bin/sh\n# Is there an archive of the shop that is younger than two days and not empty?\nfind /srv/backup -name "shop-*" -size +0 -mtime -2 | grep . > /dev/null\n' | sudo tee /usr/local/bin/proof-shop-archive > /dev/null
$ sudo chmod 755 /usr/local/bin/proof-shop-archive; sudo rm -f /etc/systemd/system/kfl-report.*; sudo systemctl daemon-reload
$ sudo bash make-timers.sh --dry-run jobs.table | tail -4; sudo bash make-timers.sh jobs.table | tail -1; sudo bash make-timers.sh jobs.table
would: write kfl-sync-prices.service
would: write kfl-sync-prices.timer
would: write /etc/kfl/jobs.txt
7 job(s), 15 change(s)
7 job(s), 15 change(s)
7 job(s), 0 change(s)
$ systemctl list-timers 'kfl-*' --no-pager --no-legend | awk '{print $1, $2, $3, $(NF-1)}'
Thu 2026-12-31 18:13:09 kfl-sync-prices.timer
Fri 2027-01-01 02:00:00 kfl-backup.timer
Fri 2027-01-01 03:00:00 kfl-cleanup.timer
Fri 2027-01-01 04:00:00 kfl-shop-archive.timer
Fri 2027-01-01 06:00:00 kfl-report.timer
Mon 2027-01-04 05:00:00 kfl-first-monday.timer
Sun 2027-01-31 02:30:00 kfl-month-end.timer
$ for j in backup cleanup shop-archive report; do sudo systemctl start kfl-$j; done; kfl-late /etc/kfl/jobs.txt; echo "status $?"
good  backup         0 min ago
BAD   month-end      has never run
good  cleanup        0 min ago
BAD   shop-archive   says success (0 min ago), but the proof fails: /usr/local/bin/proof-shop-archive
BAD   first-monday   has never run
BAD   sync-prices    has never run
good  report         0 min ago
7 job(s), 4 need(s) a person
status 1
```

Read the last output. `shop-archive` ran with status 0, but there is no archive, because our stand-in program only prints a line. **The proof caught it.** And three jobs have never run yet: true on the first day. Now one line leaves the table:

```console
$ sudo install -d /srv/backup; echo data | sudo tee /srv/backup/shop-today.tar > /dev/null; sed -i '/^cleanup/d' jobs.table; sudo bash make-timers.sh jobs.table; systemctl list-unit-files 'kfl-cleanup*' --no-legend | wc -l; for j in month-end first-monday sync-prices; do sudo systemctl start kfl-$j; done; kfl-late /etc/kfl/jobs.txt
remove kfl-cleanup
write /etc/kfl/jobs.txt
6 job(s), 2 change(s)
0
good  backup         0 min ago
good  month-end      0 min ago
good  shop-archive   0 min ago
good  first-monday   0 min ago
good  sync-prices    0 min ago
good  report         0 min ago
6 job(s), 0 need(s) a person
```

**The last piece:** the examiner itself, every half hour, with an alarm if somebody is late. It has its own unit, made by hand:

```console
$ printf '%s\n' '[Unit]' 'Description=Which jobs are late?' 'OnFailure=kfl-alert@%n.service' '[Service]' 'Type=oneshot' 'ExecStart=/usr/local/bin/kfl-late /etc/kfl/jobs.txt' | sudo tee /etc/systemd/system/kfl-late.service > /dev/null
$ printf '%s\n' '[Timer]' 'OnCalendar=*:0/30' '[Install]' 'WantedBy=timers.target' | sudo tee /etc/systemd/system/kfl-late.timer > /dev/null
$ sudo systemctl daemon-reload; sudo systemctl enable -q --now kfl-late.timer; sudo systemctl stop kfl-backup.timer; echo "$old $old 0" | sudo tee /var/lib/kfl-jobs/backup/good | sudo tee /var/lib/kfl-jobs/backup/last > /dev/null
$ sudo systemctl start kfl-late   # fails
Job for kfl-late.service failed because the control process exited with error code.
See "systemctl status kfl-late.service" and "journalctl -xeu kfl-late.service" for details.
$ journalctl -u kfl-late -o cat --no-pager | grep BAD; sleep 2; sudo tail -1 /var/log/kfl/alerts.log
BAD   backup         last success 552 h ago, allowed are 26 h. It was not even started
2026-12-31 17:28:10 kfl-late.service: failed, see: journalctl -u kfl-late.service
```

The timer of the backup is switched off, as it was with Sorie. After half an hour at the latest there is an alarm, **and not after twenty-three days**.

**Compare with yours.** Does your generator check the schedules **before** it changes anything? Does it leave units alone that somebody made by hand? And what does it do with an empty table? (A generator that sees an empty table and removes all jobs is a disaster with a green light.)

## Hand in

```console
$ for t in $(systemctl list-unit-files 'kfl-*.timer' --no-legend | awk '{print $1}'); do sudo systemctl disable -q --now "$t"; done; sudo rm -f /etc/systemd/system/kfl-*; sudo systemctl daemon-reload; rm -rf books data tools slow.* cron.log report.sh bad.table jobs.txt
$ printf '%s\n' '| Line | Wanted | Happens | Do |' '|---|---|---|---|' '| 30 2 31 * * | month end | seven times a year | *-*~01 02:30 |' '| ... | | | |' > INHERITED.md
$ printf '%s\n' '# Jobs that somebody watches' '' '- `kfl-job`: runs a job and keeps the book' '- `kfl-late`: names the jobs without a fresh success' '- `make-timers.sh` and `jobs.table`: all timers from one table' '- `cronwhen.py`, `all-jobs.sh`: tools for old servers' '- `INHERITED.md`: eight old lines, what was wrong with them' > README.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"; git add -A && git commit -qm "Jobs: a book, an examiner, timers from a table" && git ls-files
INHERITED.md
README.md
all-jobs.sh
cronwhen.py
jobs.table
kfl-job
kfl-late
make-timers.sh
```

Complete `INHERITED.md` with all eight lines, in your own words.

## Common mistakes

| You see | Why | Do |
|---|---|---|
| works by hand, not in cron | `PATH`, folder, shell, names | test with `env -i`, full paths |
| `No MTA installed, discarding output` | complaints are thrown away | `>> file 2>&1`, or a timer |
| the line ends in the middle | `%` | `\%`, or a script |
| nothing happens, file in `/etc/cron.d` | dot in the name, no user column, no line end at the end | see B4 |
| the timer exists but never fires | the service was enabled, not the timer | `systemctl enable --now NAME.timer` |
| `list-timers` does not show it | `daemon-reload` or `start` forgotten | both |
| runs up to a minute late | `AccuracySec` is one minute by itself | `AccuracySec=1s` |
| the job was changed, the old one runs | `daemon-reload` forgotten | `systemctl cat NAME` shows what counts |
| everything is green, for weeks | nobody asks about the last **success** | `kfl-late` |

## Go deeper

**Not all at two o'clock.** If two hundred servers begin their backup at 2:00, the network goes down at 2:00. `RandomizedDelaySec=30min` spreads them out. With `FixedRandomDelay=true` each machine keeps its own minute.

**anacron.** On laptops with cron you may find `anacron`. It makes up missed daily jobs, as `Persistent=true` does. `/etc/crontab` shows how the two work together.

**One job on many machines.** As soon as jobs depend on each other over several machines ("first the export in Bo, then the sum in Freetown") neither cron nor timers are enough. Then there are planners such as Airflow, or the CronJobs of Kubernetes. The three questions from the beginning stay the same.

**Do not wait for the clock.** Sometimes "every minute, look whether there is a new file" is only a crutch. systemd can start a service when a file **appears**: a `.path` unit with `DirectoryNotEmpty=`. Look at `man systemd.path`.

## Check yourself

1. What does `* 3 * * *` do?
2. Name four differences between your terminal and the world of cron.
3. What is the test with `env -i` good for?
4. What does `Persistent=true` do, and for which machine is it important?
5. Which unit do you enable, the service or the timer? Which one do you test by hand?
6. Name the five ways for a job to go wrong. Which one does `OnFailure=` catch?
7. Why does the examiner look at the last success and not at the last fault?
8. What is a proof, and which fault does only the proof find?

**Answers.** 1: sixty runs, from 3:00 to 3:59 (A3). 2: `PATH`, shell, folder, names, nobody reads (B1). 3: you see the night faults by day (B2). 4: makes up a missed run; machines that are switched off (C2). 5: enable the timer, test the service (C1). 6: fault, not started, stuck, empty result, broken alarm; the first, and stuck if there is a time limit (concept, C3). 7: a job that never starts makes no fault (D2). 8: a look at the result itself; status 0 with an empty file (project 1).

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** `kfl-late --short` prints only one line: "7 jobs, 1 needs a person: backup". *Hint: that line fits on a phone.*
- **Medium.** Let `kfl-late` warn when a job was much **faster** than usual. A backup that takes 2 seconds instead of 20 minutes has packed nothing. *Hint: `history` holds the seconds; take the middle value of the last ten.*
- **Hard.** Give `cronwhen.py` an option `--timer` that prints the `OnCalendar` line for a cron line. Test it by comparing the next twenty runs of both. *Hint: where both day fields are limited you need two `OnCalendar` lines.*

## Quick reference

| I want | Way |
|---|---|
| see everything that runs by itself | `sudo all-jobs.sh`, `systemctl list-timers --all` |
| test a schedule | `systemd-analyze calendar "Mon..Fri 02:30" --iterations=5` |
| test a job as at night | `env -i HOME=$HOME PATH=/usr/bin:/bin sh -c "cd; /path/job"` |
| run it now | `sudo systemctl start NAME.service` |
| what did it say? | `journalctl -u NAME --since yesterday` |
| run once later | `sudo systemd-run --on-active=10min COMMAND` |
| which jobs are late | `kfl-late /etc/kfl/jobs.txt` |

```ini
# NAME.timer                      # NAME.service
[Timer]                           [Unit]
OnCalendar=*-*-* 02:30            OnFailure=kfl-alert@%n.service
Persistent=true                   [Service]
RandomizedDelaySec=10min          Type=oneshot
[Install]                         TimeoutStartSec=1h
WantedBy=timers.target            ExecStart=/usr/local/bin/kfl-job NAME COMMAND
```

## Workplace note

When you begin a new job as an administrator, ask one question in the first week: "Which jobs run here at night, and when did each of them last succeed?" In most companies nobody can answer. Find out, quietly, and write it down. It is quite likely that you will find a backup that has not run for months. Do not blame anybody. Say: "I found something, and it is repaired already." You will never have to introduce yourself again.
