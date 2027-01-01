---
id: m3-automation-project
lang: en
title: "Project: a server that looks after itself"
minutes: 720
outcomes:
  - "Build a set of jobs that carry out the routine work of a server: health, cleaning, updates, backup, restore test, daily report."
  - "Make alarms that people still read after a year: once when it breaks, once when it is good again."
  - "Install, change and remove the whole set with one command, and prove it with tests."
  - "Rehearse six disasters on purpose and measure how long it takes until somebody knows."
  - "Redesign the set for a shop with power cuts and an expensive connection, and defend the decisions."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** I would like to go on holiday

I have counted. On an ordinary day I do the same nine small things on each server: look at the disks, look at the logs, look whether the backup is there, delete old files, look for updates, and so on. With one server that takes a quarter of an hour. We have six, and next year twelve.

I want the servers to do this themselves, and I want to hear from them in two cases only:

1. once in the morning, in ten lines that I can read on my phone at breakfast
2. immediately, when something is broken that a person must repair

And when I hear nothing in the morning, I want to be able to rely on it that this **is** a message, too.

Build it for one server. If it is good, we will take it for all.

## Before you begin

You need the two lessons before this one, and chapters 1 to 6. This is a big project: twelve hours in seven parts. Do one part per sitting. Everything is written here in full, so that you can compare, but the order for you is: **read the task of the part, try it yourself for half an hour, and only then read on.**

```console
$ mkdir -p ~/lil/linux/w07/ops/{bin,jobs,tests} && cd ~/lil/linux/w07/ops
$ sudo apt-get update > /dev/null; sudo apt-get install -y curl jq > /dev/null 2>&1; bash --version | head -1
GNU bash, version 5.2.21(1)-release (x86_64-pc-linux-gnu)
```

## Part 1. The plan

In lesson 2 all jobs stood in one table. This time we try another way, and at the end you can judge for yourself which one you like better: **each job carries its own card.** The first lines of the script say when it runs, how long it may take, and after how many hours without a success somebody should worry:

```text
#!/usr/bin/env bash
# about: Is the machine healthy?
# when:  *:0/15
# limit: 2min
# late:  1
```

A new job is one new file. Nothing else has to be changed. A programmer calls that "convention instead of configuration".

```text
  jobs/health  jobs/cleanup  jobs/updates  jobs/backup  jobs/restore-test  jobs/morning  jobs/watch
        \          |             |             |              |               |            /
         +---------+-------------+--- bin/ops-run (book, limit, lock) -------+-----------+
                                          |                     |
                                    bin/ops-status        bin/ops-alert  ---> message
                                    (who is late?)        (new / still / solved)
```

**The rules for alarms.** Why do people stop reading alarms? Because they come every fifteen minutes, because nobody needs to do anything about them, and because nobody hears when it is over. So:

| Rule | In our set |
|---|---|
| an alarm means: a person must do something | the rest goes into the morning report |
| once when it begins | `NEW` |
| again only after a day | `STILL` |
| and once when it is over | `SOLVED`, with the duration |
| a message that could not be sent is not lost | the outbox |

## Part 2. The settings, and the alarm

**Task.** One file with all the numbers, so that nobody has to look for them in scripts. And `ops-alert open NAME TEXT` / `ops-alert close NAME`, following the rules in the table.

Save this as `ops.conf`:

```bash
# file: ops.conf      All numbers of the set. Shell lines: NAME=value, no spaces round the =
SHOP="kfl-freetown"                    # the name in each message
DISK_WARN=80                           # percent, from here on it stands in the report
DISK_BAD=92                            # percent, from here on it is an alarm
MEMORY_BAD=5                           # percent still available
SECURITY_DAYS=7                        # security updates may wait this long
BACKUP_FROM="/etc /srv/shop"           # what must be saved
BACKUP_TO=/srv/backup
BACKUP_KEEP=14                         # so many are kept, whatever their age
CLEAN="/srv/export:*.csv:14:0 /srv/export:*.tmp:1:0"     # folder:pattern:older than days:keep at least
SERVICES="cron ssh"                    # must be running
SEND_TO=http://127.0.0.1:8099/message  # where messages go. The key for a real one stands in /etc/kfl-ops/secret, not here
REMIND_HOURS=24
```

Save this as `bin/ops-alert`:

```bash
#!/usr/bin/env bash
# file: bin/ops-alert
# Opens and closes alarms. A message goes out once when it begins, once a day, and once when it is over.
# Usage: ops-alert open NAME TEXT... | close NAME | say TEXT... | flush | list
set -uo pipefail
home=${OPS_HOME:-/opt/kfl-ops} state=${OPS_STATE:-/var/lib/kfl-ops}
# shellcheck source=/dev/null
. "${OPS_CONF:-/etc/kfl-ops/ops.conf}"
: "$home"
mkdir -p "$state/open" "$state/outbox"
now=$(date +%s)

long() { local s=$1; if [ "$s" -lt 120 ]; then echo "$s s"; elif [ "$s" -lt 7200 ]; then echo "$((s / 60)) min"; else echo "$((s / 3600)) h"; fi; }

send() {     # first into the outbox, then out of it. So nothing is lost if the network is down
  local file; file=$(mktemp "$state/outbox/$now.XXXXXX")
  jq -cn --arg shop "$SHOP" --arg text "$1" --arg time "$(date '+%F %T')" '{shop: $shop, time: $time, text: $text}' > "$file"
  logger -t kfl-ops -- "$1"
  flush
}
flush() {    # oldest first; stop at the first one that does not go out
  local file header=()
  if [ -r /etc/kfl-ops/secret ]; then header=(-H "@/etc/kfl-ops/secret"); fi
  for file in "$state"/outbox/*; do
    [ -e "$file" ] || return 0
    curl -fsS --max-time 10 --retry 2 "${header[@]}" -H 'Content-Type: application/json' --data-binary "@$file" "$SEND_TO" > /dev/null 2>&1 || { echo "not sent, $(find "$state/outbox" -type f | wc -l) message(s) are waiting" >&2; return 0; }
    rm -f "$file"
  done
}

what=${1:-}; shift || true
exec 9> "$state/alert.lock"; flock -w 30 9 || exit 1
case $what in
  open)
    name=${1:?name}; shift; mark=$state/open/$name
    if [ ! -e "$mark" ]; then echo "$now $now" > "$mark"; send "NEW $name: $*"
    else
      read -r since last < "$mark"
      if [ $((now - last)) -ge $((REMIND_HOURS * 3600)) ]; then echo "$since $now" > "$mark"; send "STILL $name, for $(long $((now - since))): $*"; fi
    fi ;;
  close)
    name=${1:?name}; mark=$state/open/$name
    if [ -e "$mark" ]; then read -r since _ < "$mark"; rm "$mark"; send "SOLVED $name after $(long $((now - since)))"; fi ;;
  say) send "$*" ;;
  flush) flush ;;
  list) for mark in "$state"/open/*; do [ -e "$mark" ] || break; read -r since _ < "$mark"; echo "$(basename "$mark"), for $(long $((now - since)))"; done ;;
  *) sed -n '4s/^# //p' "$0" >&2; exit 2 ;;
esac
```

Where do the messages go? At work to the address of a chat program or an SMS service. All of them take a small text over HTTP, this is called a *webhook*. To practise you do not need any of them. Here is a phone made of twenty lines:

Save this as `tests/phone.py`:

```python
#!/usr/bin/env python3
# file: tests/phone.py      A phone for practice: takes messages at /message and writes them down.  Usage: phone.py PORT FILE
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer


class Phone(BaseHTTPRequestHandler):
    def do_POST(self):
        size = int(self.headers.get("Content-Length", 0))
        try:
            message = json.loads(self.rfile.read(min(size, 10_000)))
            line = f"{message['time'][11:]} [{message['shop']}] {message['text']}"
        except (ValueError, KeyError, TypeError):
            self.send_response(400)
        else:
            with open(sys.argv[2], "a") as book:
                book.write(line + "\n")
            self.send_response(200)
        self.end_headers()

    def log_message(self, *_):
        pass


HTTPServer(("127.0.0.1", int(sys.argv[1])), Phone).serve_forever()
```

Try the alarm alone, in a folder of its own, before anything else is built on it:

```console
$ shellcheck bin/ops-alert && chmod +x bin/ops-alert; export OPS_CONF=$PWD/ops.conf OPS_STATE=/tmp/ops-try; python3 tests/phone.py 8099 /tmp/phone.txt & sleep 1
[1] 583
$ bin/ops-alert open disk "/ is 95% full"; bin/ops-alert open disk "/ is 95% full"; bin/ops-alert open disk "/ is 96% full"; sleep 2; bin/ops-alert list; bin/ops-alert close disk; bin/ops-alert close disk; cat /tmp/phone.txt
disk, for 2 s
17:34:17 [kfl-freetown] NEW disk: / is 95% full
17:34:19 [kfl-freetown] SOLVED disk after 2 s
$ bin/ops-alert open disk "/ is 95% full"; day=$(( $(date +%s) - 90000 )); echo "$day $day" > /tmp/ops-try/open/disk; bin/ops-alert open disk "/ is 97% full"; tail -1 /tmp/phone.txt
17:34:19 [kfl-freetown] STILL disk, for 25 h: / is 97% full
```

Three faults, one message. After a day a reminder. Now the network fails, and comes back:

```console
$ pkill -f tests/phone.py; bin/ops-alert open backup "no backup"; bin/ops-alert open web "no answer"
not sent, 1 message(s) are waiting
not sent, 2 message(s) are waiting
$ python3 tests/phone.py 8099 /tmp/phone.txt & sleep 1; bin/ops-alert flush; tail -2 /tmp/phone.txt; ls /tmp/ops-try/outbox | wc -l
[1] 678
17:34:19 [kfl-freetown] NEW backup: no backup
17:34:19 [kfl-freetown] NEW web: no answer
0
```

Nothing was lost. Look at how it is done: `send` writes the message **first** into the outbox and then tries. If the power fails in between, it is still there.

**The key.** A real webhook needs a secret in the header. It does not stand in `ops.conf`, because that goes into Git. It stands in `/etc/kfl-ops/secret`, which only root can read, and `curl -H @file` reads it from there. So it never appears in the list of processes either, as it would with `-H "Authorization: ..."`.

## Part 3. The runner and the examiner

**Task.** `ops-run NAME` runs one job with its time limit, keeps the book, and opens or closes the alarm. `ops-status` reads all the cards and all the books, and says who is late.

Save this as `bin/ops-run`:

```bash
#!/usr/bin/env bash
# file: bin/ops-run
# Runs one job: time limit, lock, book, alarm.   Usage: ops-run NAME
set -uo pipefail
home=${OPS_HOME:-/opt/kfl-ops} state=${OPS_STATE:-/var/lib/kfl-ops} conf=${OPS_CONF:-/etc/kfl-ops/ops.conf}
name=${1:?"usage: ops-run NAME"} job=$home/jobs/$1 book=$state/book/$1
[[ $name =~ ^[a-z][a-z-]*$ && -x $job ]] || { echo "ops-run: there is no job '$name' in $home/jobs" >&2; exit 2; }
card() { sed -n "s/^# $1:[[:space:]]*//p" "$job" | head -1; }
mkdir -p "$book"
exec 8> "$book/lock"; flock -n 8 || { echo "ops-run: $name is still running" >&2; exit 75; }

set -a; . "$conf"; set +a                   # the job sees all settings
export OPS_HOME=$home OPS_STATE=$state OPS_CONF=$conf
limit=$(systemd-analyze timespan "$(card limit)" | sed -n 's/^ *μs: *//p')
begin=$(date +%s)
timeout -k 10 "$((limit / 1000000))" "$job" 8>&- > "$book/output.new" 2>&1; status=$?
seconds=$(( $(date +%s) - begin ))
if [ "$status" = 124 ]; then echo "stopped: longer than $(card limit)" >> "$book/output.new"; fi
cat "$book/output.new"; mv "$book/output.new" "$book/output"
echo "$begin $seconds $status" > "$book/last.new" && mv "$book/last.new" "$book/last"
echo "$(date -d "@$begin" '+%F %T') $seconds $status" >> "$book/history"
tail -n 500 "$book/history" > "$book/history.new" && mv "$book/history.new" "$book/history"

if [ "$status" = 0 ]; then cp "$book/last" "$book/good"; "$home/bin/ops-alert" close "$name"
else "$home/bin/ops-alert" open "$name" "$(grep -E '^(BAD|stopped)|: ' "$book/output" | head -3 | paste -sd';' | tr -s ' ' | cut -c1-200)"; fi
exit "$status"
```

Save this as `bin/ops-status`:

```bash
#!/usr/bin/env bash
# file: bin/ops-status
# Compares the cards of all jobs with their books.   Usage: ops-status [--short]
# Exit status: 0 all in time, 1 somebody is late
set -uo pipefail
home=${OPS_HOME:-/opt/kfl-ops} state=${OPS_STATE:-/var/lib/kfl-ops} now=$(date +%s) late_ones=0 all=0
for job in "$home"/jobs/*; do
  name=$(basename "$job"); all=$((all + 1))
  late=$(sed -n 's/^# late:[[:space:]]*//p' "$job" | head -1)
  # A new job is not late at once: until the first success we count from the day on which it was installed.
  if [ -s "$state/book/$name/good" ]; then read -r good _ < "$state/book/$name/good"; else good=$(stat -c %Y "$job"); fi
  last=never; if [ -s "$state/book/$name/last" ]; then read -r t s r < "$state/book/$name/last"; last="$(date -d "@$t" '+%d %b %H:%M'), $s s, status $r"; fi
  if [ $((now - good)) -gt $((late * 3600)) ]; then mark=LATE; late_ones=$((late_ones + 1)); else mark=ok; fi
  if [ "${1:-}" != --short ] || [ "$mark" = LATE ]; then printf '%-5s %-13s no success for %3d h (allowed %d), last run: %s\n' "$mark" "$name" "$(((now - good) / 3600))" "$late" "$last"; fi
done
[ "$all" -gt 0 ] || { echo "LATE  no job at all is installed"; exit 1; }
[ "$late_ones" = 0 ]
```

```console
$ shellcheck -e SC1090,SC2034 bin/ops-run bin/ops-status && chmod +x bin/*; export OPS_HOME=$PWD
$ printf '#!/bin/sh\n# about: a trial\n# when: *:0/5\n# limit: 2s\n# late: 1\necho "SHOP is $SHOP"; sleep "${NAP:-0}"; [ ! -e /tmp/broken ] || { echo "BAD   the file /tmp/broken is there"; exit 1; }\n' > jobs/trial; chmod +x jobs/trial
$ bin/ops-run trial; touch /tmp/broken; bin/ops-run trial; bin/ops-run trial; rm /tmp/broken; bin/ops-run trial; tail -2 /tmp/phone.txt
SHOP is kfl-freetown
SHOP is kfl-freetown
BAD   the file /tmp/broken is there
SHOP is kfl-freetown
BAD   the file /tmp/broken is there
SHOP is kfl-freetown
17:34:20 [kfl-freetown] NEW trial: BAD the file /tmp/broken is there
17:34:20 [kfl-freetown] SOLVED trial after 0 s
$ NAP=30 bin/ops-run trial   # fails
SHOP is kfl-freetown
stopped: longer than 2s
$ bin/ops-status; cat /tmp/ops-try/book/trial/history; rm jobs/trial; rm -r /tmp/ops-try/book/trial
ok    trial         no success for   0 h (allowed 1), last run: 31 Dec 17:34, 2 s, status 124
2026-12-31 17:34:20 0 0
2026-12-31 17:34:20 0 1
2026-12-31 17:34:20 0 1
2026-12-31 17:34:20 0 0
2026-12-31 17:34:20 2 124
```

A fault, twice in a row, then repaired: two messages. And a job that hangs is stopped after two seconds.

## Part 4. The seven jobs

**Task.** Write them one after the other. A job says `ok`, `look` or `BAD` at the beginning of a line, and ends with 1 only for `BAD`.

Save this as `jobs/health`:

```bash
#!/usr/bin/env bash
# file: jobs/health
# about: Is the machine healthy?
# when:  *:0/15
# limit: 2min
# late:  1
set -uo pipefail
bad=0
ok()   { echo "ok    $*"; }
look() { echo "look  $*"; }
BAD()  { echo "BAD   $*"; bad=1; }
judge() { if [ "$1" -ge "$DISK_BAD" ]; then BAD "$2 is $1% full"; elif [ "$1" -ge "$DISK_WARN" ]; then look "$2 is $1% full"; else ok "$2 is $1% full"; fi; }

while read -r used where; do judge "${used%\%}" "$where"; done < <(df -l --output=pcent,target -x tmpfs -x devtmpfs -x squashfs -x overlay -x efivarfs | tail -n +2)
while read -r used where; do case $used in -) ;; *) if [ "${used%\%}" -ge "$DISK_WARN" ]; then judge "${used%\%}" "the list of files on $where"; fi ;; esac; done < <(df -l --output=ipcent,target -x tmpfs -x devtmpfs -x squashfs -x overlay -x efivarfs | tail -n +2)

free=$(awk '/^MemTotal/ {t = $2} /^MemAvailable/ {a = $2} END {printf "%d", a * 100 / t}' /proc/meminfo)
if [ "$free" -lt "$MEMORY_BAD" ]; then BAD "only $free% of the memory is free"; else ok "$free% of the memory is free"; fi

read -r _ load _ < /proc/loadavg
if awk -v l="$load" -v c="$(nproc)" 'BEGIN {exit !(l > 4 * c)}'; then BAD "the load is $load with $(nproc) processors"; else ok "the load is $load"; fi

for s in $SERVICES; do if systemctl is-active -q "$s" || systemctl is-active -q "$s.socket"; then ok "$s is running"; else BAD "$s is not running"; fi; done
# Our own jobs have alarms of their own, so they are left out here. Otherwise each fault would be told twice.
failed=$(systemctl list-units --state=failed --plain --no-legend | awk '{print $1}' | grep -v '^kfl-ops-' | paste -sd' ')
if [ -n "$failed" ]; then BAD "failed: $failed"; else ok "no failed service"; fi
exit $bad
```

Save this as `jobs/cleanup`:

```bash
#!/usr/bin/env bash
# file: jobs/cleanup
# about: Deletes old files, by the rules in CLEAN
# when:  *-*-* 03:30
# limit: 30min
# late:  26
set -uo pipefail
bad=0
IFS=' ' read -r -a rules <<< "$CLEAN"
for rule in "${rules[@]}"; do
  IFS=: read -r dir pattern days keep <<< "$rule"
  real=$(realpath -e -- "$dir" 2> /dev/null) || { echo "BAD   $dir does not exist"; bad=1; continue; }
  case $real in /srv/?*|/var/log/?*|/tmp/?*) ;; *) echo "BAD   $dir is not a place for cleaning"; bad=1; continue ;; esac
  n=0
  while IFS= read -r -d '' file; do rm -f -- "$file" && n=$((n + 1)); done < <(
    find "$real" -maxdepth 1 -type f -name "$pattern" -printf '%T@ %p\0' | sort -z -rn | tail -z -n "+$((keep + 1))" |
      awk -v RS='\0' -v ORS='\0' -v limit="$(( $(date +%s) - days * 86400 ))" '$1 < limit {sub(/^[^ ]+ /, ""); print}')
  echo "ok    $dir $pattern: $n deleted"
done
exit $bad
```

Save this as `jobs/updates`:

```bash
#!/usr/bin/env bash
# file: jobs/updates
# about: Which updates are waiting, and for how long?
# when:  *-*-* 05:00
# limit: 15min
# late:  50
set -uo pipefail
apt-get update -qq > /dev/null 2>&1 || { echo "BAD   the list of packages cannot be fetched"; exit 1; }
list=$(apt-get -s -o Debug::NoLocking=true dist-upgrade | awk '/^Inst / {print $2, ($0 ~ /-security/ ? "security" : "other")}')
security=$(grep -c ' security$' <<< "$list"); other=$(grep -c ' other$' <<< "$list")
mark=$OPS_STATE/security-since
if [ "$security" = 0 ]; then rm -f "$mark"; else [ -e "$mark" ] || touch "$mark"; fi
days=0; if [ -e "$mark" ]; then days=$(( ($(date +%s) - $(stat -c %Y "$mark")) / 86400 )); fi
if [ -e /run/reboot-required ]; then echo "look  a restart is needed"; fi
if [ "$days" -ge "$SECURITY_DAYS" ]; then echo "BAD   $security security updates have been waiting for $days days"; exit 1; fi
if [ "$security" -gt 0 ]; then echo "look  $security security updates, $other others"; else echo "ok    no security updates, $other others"; fi
```

Save this as `jobs/backup`:

```bash
#!/usr/bin/env bash
# file: jobs/backup
# about: Saves BACKUP_FROM, and checks the archive before it counts
# when:  *-*-* 02:00
# limit: 2h
# late:  26
set -euo pipefail
umask 077
IFS=' ' read -r -a from <<< "$BACKUP_FROM"
for d in "${from[@]}"; do [ -d "$d" ] || { echo "BAD   $d does not exist, so nothing is saved"; exit 1; }; done
[ -d "$BACKUP_TO" ] || { echo "BAD   the place for the backup, $BACKUP_TO, does not exist. Is the disk mounted?"; exit 1; }
rm -f "$BACKUP_TO"/*.new                                             # left over from a power cut
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
target=$BACKUP_TO/$SHOP-$(date +%Y-%m-%d_%H%M%S).tar.gz
# A list with the checksum of each file goes into the archive, so that it can be examined anywhere and at any time.
find "${from[@]}" -type f -print0 | sort -z | xargs -0 -r sha256sum > "$work/CHECKSUMS"
files=$(wc -l < "$work/CHECKSUMS")
[ "$files" -gt 0 ] || { echo "BAD   there is not one file in $BACKUP_FROM"; exit 1; }
status=0; tar -czf "$target.new" -C "$work" CHECKSUMS -C / "${from[@]#/}" || status=$?
[ "$status" -le 1 ] || { echo "BAD   tar ended with $status"; exit 1; }     # 1 means: a file changed while it was read
# Does it come out again? And is it about as large as the last one?
inside=$(tar -tzf "$target.new" | grep -vc '/$')
[ "$inside" -ge "$files" ] || { echo "BAD   only $inside of $files files are in the archive"; exit 1; }
before=$(find "$BACKUP_TO" -name "$SHOP-*.tar.gz" -printf '%T@ %s\n' | sort -n | tail -1 | cut -d' ' -f2); size=$(stat -c %s "$target.new")
if [ -n "$before" ] && [ $((size * 2)) -lt "$before" ]; then echo "BAD   $size bytes, the last one had $before. Has something disappeared? It is kept as $target.small"; mv "$target.new" "$target.small"; exit 1; fi
mv "$target.new" "$target"
find "$BACKUP_TO" -name "$SHOP-*.tar.gz" -printf '%T@ %p\0' | sort -z -rn | tail -z -n "+$((BACKUP_KEEP + 1))" | cut -z -d' ' -f2- | xargs -0 -r rm --
echo "ok    $files files, $(numfmt --to=iec "$size"), $(find "$BACKUP_TO" -name "$SHOP-*.tar.gz" | wc -l) backups kept"
```

Save this as `jobs/restore-test`:

```bash
#!/usr/bin/env bash
# file: jobs/restore-test
# about: Unpacks the newest backup and compares each file with its checksum
# when:  Sun *-*-* 04:30
# limit: 3h
# late:  200
set -euo pipefail
umask 077
newest=$(find "$BACKUP_TO" -name "$SHOP-*.tar.gz" -printf '%T@ %p\n' | sort -n | tail -1 | cut -d' ' -f2-)
[ -n "$newest" ] || { echo "BAD   there is no backup"; exit 1; }
room=$(mktemp -d /var/tmp/restore.XXXXXX); trap 'rm -rf "$room"' EXIT
tar -xzf "$newest" -C "$room" --no-same-owner
cd "$room"
if ! sed 's|^\([0-9a-f]*\)  /|\1  ./|' CHECKSUMS | sha256sum -c --quiet > wrong 2>&1; then echo "BAD   $(grep -c FAILED wrong) files differ in $(basename "$newest"): $(head -1 wrong)"; exit 1; fi
echo "ok    $(wc -l < CHECKSUMS) files of $(basename "$newest") came back as they were"
```

Save this as `jobs/watch`:

```bash
#!/usr/bin/env bash
# file: jobs/watch
# about: Is another job late? And are there messages waiting?
# when:  *:7/20
# limit: 2min
# late:  1
set -uo pipefail
"$OPS_HOME/bin/ops-alert" flush
bad=0
late=$("$OPS_HOME/bin/ops-status" --short) || true          # it ends with 1 if somebody is late. That is an answer and not a fault
for job in "$OPS_HOME"/jobs/*; do
  name=$(basename "$job")
  if line=$(grep -E "^LATE +$name " <<< "$late"); then "$OPS_HOME/bin/ops-alert" open "$name-late" "$line"; bad=$((bad + 1))
  else "$OPS_HOME/bin/ops-alert" close "$name-late"; fi
done
echo "ok    $bad job(s) late"
# For the other machine that watches this one: a sign of life, at least every 20 minutes.
echo "$(date +%s) $bad" > "$OPS_STATE/alive.new" && mv "$OPS_STATE/alive.new" "$OPS_STATE/alive" && chmod 644 "$OPS_STATE/alive"
```

Save this as `jobs/morning`:

```bash
#!/usr/bin/env bash
# file: jobs/morning
# about: Ten lines for breakfast. Comes each day, also when all is well
# when:  *-*-* 06:45
# limit: 5min
# late:  26
set -uo pipefail
says() { head -40 "$OPS_STATE/book/$1/output" 2> /dev/null; }
open=$("$OPS_HOME/bin/ops-alert" list)
looks=$(for j in "$OPS_HOME"/jobs/*; do says "$(basename "$j")" | grep '^look' | sed 's/^look *//'; done)
{
  if [ -z "$open" ]; then echo "GOOD MORNING, all is well"; else echo "NEEDS YOU: $(wc -l <<< "$open") open"; sed 's/^/ ! /' <<< "$open"; fi
  if [ -n "$looks" ]; then echo "When you have time:"; head -3 <<< "$looks" | sed 's/^/ - /'; fi
  echo "Backup: $(says backup | tail -1 | cut -c7-)"
  echo "Restore test: $(says restore-test | tail -1 | cut -c7-)"
  echo "Fullest disk: $(df -l --output=pcent,target -x tmpfs -x devtmpfs -x overlay -x efivarfs | tail -n +2 | sort -rn | head -1 | xargs)"
  echo "Up since $(uptime -s), $("$OPS_HOME/bin/ops-status" --short | grep -c LATE) of $(find "$OPS_HOME/jobs" -type f | wc -l) jobs late"
} > "$OPS_STATE/morning.txt"
"$OPS_HOME/bin/ops-alert" say "$(cat "$OPS_STATE/morning.txt")"
cat "$OPS_STATE/morning.txt"
```

```console
$ chmod +x jobs/*; shellcheck -e SC2153,SC2154,SC2001 jobs/* && ls jobs
backup  cleanup  health  morning  restore-test  updates  watch
```

Now each one by itself. First the world that it works on:

```console
$ sudo install -d -o "$USER" /srv/shop /srv/export /srv/backup; for i in $(seq 40); do head -c 3000 /dev/urandom | base64 > /srv/shop/order-$i.txt; done; cp /srv/shop/order-1.txt "/srv/shop/price list.txt"
$ touch -d '20 days ago' /srv/export/{old,older}.csv "/srv/export/very old.csv"; touch /srv/export/new.csv
$ sed 's|BACKUP_FROM=.*|BACKUP_FROM=/srv/shop|' ops.conf > /tmp/try.conf; export OPS_CONF=/tmp/try.conf
$ for j in health cleanup backup restore-test watch morning; do echo "== $j"; bin/ops-run $j; done
== health
ok    / is 35% full
ok    42% of the memory is free
ok    the load is 2.84
ok    cron is running
ok    ssh is running
ok    no failed service
== cleanup
ok    /srv/export *.csv: 3 deleted
ok    /srv/export *.tmp: 0 deleted
== backup
ok    41 files, 124K, 1 backups kept
== restore-test
ok    41 files of kfl-freetown-2026-12-31_173423.tar.gz came back as they were
== watch
ok    0 job(s) late
== morning
NEEDS YOU: 3 open
 ! disk, for 25 h
 ! trial, for 1 s
 ! web, for 4 s
Backup: 41 files, 124K, 1 backups kept
Restore test: 41 files of kfl-freetown-2026-12-31_173423.tar.gz came back as they were
Fullest disk: 35% /
Up since 2026-12-31 10:03:50, 0 of 7 jobs late
```

The morning report names three open alarms: `disk`, `trial` and `web`. They are left over from our trials, and nobody has closed them. So it is right.

The updates need the rights of root. Later they will have them. And now **one attack on each of the two most important jobs**, before we believe them:

```console
$ mkdir /tmp/aside; mv /srv/shop/order-* /tmp/aside/; bin/ops-run backup; mv /tmp/aside/* /srv/shop/; sleep 1; bin/ops-run backup
BAD   3387 bytes, the last one had 126356. Has something disappeared? It is kept as /srv/backup/kfl-freetown-2026-12-31_173424.tar.gz.small
ok    41 files, 124K, 2 backups kept
$ f=$(ls -t /srv/backup/*.tar.gz | head -1); d=$(mktemp -d); tar -xzf "$f" -C "$d"; echo "1 Leone" >> "$d/srv/shop/order-7.txt"; sleep 1; tar -czf "/srv/backup/kfl-freetown-forged.tar.gz" -C "$d" CHECKSUMS srv; bin/ops-run restore-test; rm /srv/backup/*forged*; bin/ops-run restore-test
BAD   1 files differ in kfl-freetown-forged.tar.gz: ./srv/shop/order-7.txt: FAILED
ok    41 files of kfl-freetown-2026-12-31_173425.tar.gz came back as they were
```

The first: 41 files became one, the archive is in perfect order, `tar` is content, and only the comparison with yesterday notices it. The second: one single changed line in one of 41 files.

**Try it yourself.** Write an eighth job, `certificates`: it warns when a certificate in `/etc/ssl/kfl/*.crt` runs out in less than 21 days, and it is `BAD` below 7 days. *Hint: `openssl x509 -checkend SECONDS -noout -in FILE`.*

**One good answer:**

Save this as `jobs/certificates`:

```bash
#!/usr/bin/env bash
# file: jobs/certificates
# about: Does a certificate run out soon?
# when:  *-*-* 05:20
# limit: 5min
# late:  50
set -uo pipefail
shopt -s nullglob
bad=0 n=0
for f in "${CERTIFICATES:-/etc/ssl/kfl}"/*.crt; do
  n=$((n + 1)); end=$(openssl x509 -enddate -noout -in "$f" 2> /dev/null | cut -d= -f2)
  if [ -z "$end" ]; then echo "BAD   $f is not a certificate"; bad=1; continue; fi
  if ! openssl x509 -checkend $((7 * 86400)) -noout -in "$f" > /dev/null; then echo "BAD   $f ends on $end"; bad=1
  elif ! openssl x509 -checkend $((21 * 86400)) -noout -in "$f" > /dev/null; then echo "look  $f ends on $end"
  else echo "ok    $f ends on $end"; fi
done
[ "$n" -gt 0 ] || echo "ok    no certificate on this machine"
exit $bad
```

```console
$ chmod +x jobs/certificates; shellcheck jobs/certificates; mkdir /tmp/crt; for d in 3 15 90; do openssl req -x509 -newkey rsa:2048 -nodes -days $d -subj "/CN=shop$d" -keyout /tmp/crt/$d.key -out /tmp/crt/shop$d.crt 2> /dev/null; done
$ CERTIFICATES=/tmp/crt jobs/certificates   # fails
look  /tmp/crt/shop15.crt ends on Jan 15 17:34:27 2027 GMT
BAD   /tmp/crt/shop3.crt ends on Jan  3 17:34:26 2027 GMT
ok    /tmp/crt/shop90.crt ends on Mar 31 17:34:27 2027 GMT
```

One new file, and nothing else was changed. That is the advantage of the cards.

## Part 5. Install it with one command

**Task.** `install.sh` checks all the cards, copies everything to its place, makes a service and a timer for each job, removes jobs that are no longer there, and does nothing on the second run. `install.sh --remove` takes everything away again, but not the backups and not the settings.

Save this as `install.sh`:

```bash
#!/usr/bin/env bash
# file: install.sh
# Installs the set, brings it up to date, or removes it.   Usage: sudo ./install.sh [--check | --remove]
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
goal=/opt/kfl-ops conf=/etc/kfl-ops/ops.conf units=/etc/systemd/system
stop() { echo "install.sh: $*" >&2; exit 1; }
card() { sed -n "s/^# $2:[[:space:]]*//p" "$1" | head -1; }

if [ "${1:-}" = --remove ]; then
  [ "$(id -u)" = 0 ] || stop "please run with sudo"
  for t in "$units"/kfl-ops-*.timer; do [ -e "$t" ] || continue; systemctl disable -q --now "$(basename "$t")"; done
  rm -f "$units"/kfl-ops-*; rm -rf "$goal"; systemctl daemon-reload
  echo "removed. Still there: $conf, /var/lib/kfl-ops, and all backups"; exit 0
fi

# 1. Check all cards before anything is touched
mistakes=0; wrong() { echo "$1: $2" >&2; mistakes=$((mistakes + 1)); }
for j in "$here"/jobs/*; do
  n=$(basename "$j")
  [[ $n =~ ^[a-z][a-z-]*$ ]] || wrong "$n" "small letters and dashes only"
  bash -n "$j" 2> /dev/null || wrong "$n" "is not a correct script"
  [ -n "$(card "$j" about)" ] || wrong "$n" "the card has no line 'about'"
  systemd-analyze calendar "$(card "$j" when)" > /dev/null 2>&1 || wrong "$n" "when: '$(card "$j" when)' is no schedule"
  systemd-analyze timespan "$(card "$j" limit)" > /dev/null 2>&1 || wrong "$n" "limit: '$(card "$j" limit)' is no time"
  [[ $(card "$j" late) =~ ^[1-9][0-9]*$ ]] || wrong "$n" "late: '$(card "$j" late)' is no number of hours"
done
( set -e; . "$here/ops.conf"; : "${SHOP:?} ${BACKUP_TO:?} ${SEND_TO:?}" ) || wrong ops.conf "a setting is missing"
[ "$mistakes" = 0 ] || stop "$mistakes mistake(s), nothing was changed"
if [ "${1:-}" = --check ]; then echo "$(find "$here/jobs" -type f | wc -l) cards are good"; exit 0; fi
[ $# = 0 ] || stop "usage: sudo ./install.sh [--check | --remove]"
[ "$(id -u)" = 0 ] || stop "please run with sudo"

# 2. Programs, settings, units. Only what is different is written.
changes=0
put() { if ! cmp -s "$2" "$3"; then install -D -m "$1" "$2" "$3"; echo "wrote $3"; changes=$((changes + 1)); return 0; fi; return 1; }
for f in "$here"/bin/* "$here"/jobs/*; do put 755 "$f" "$goal/${f#"$here"/}" || true; done
if [ ! -e "$conf" ]; then put 644 "$here/ops.conf" "$conf" || true; elif ! cmp -s "$here/ops.conf" "$conf"; then echo "kept  $conf, it differs from ours"; fi
install -d -m 755 /var/lib/kfl-ops
new=$(mktemp -d); trap 'rm -rf "$new"' EXIT; timers=()
for j in "$here"/jobs/*; do
  n=$(basename "$j"); u=kfl-ops-$n
  printf '%s\n' '[Unit]' "Description=$(card "$j" about)" '[Service]' 'Type=oneshot' "ExecStart=$goal/bin/ops-run $n" 'Nice=10' 'IOSchedulingClass=idle' > "$new/$u.service"
  printf '%s\n' '[Unit]' "Description=Clock: $n" '[Timer]' "OnCalendar=$(card "$j" when)" 'Persistent=true' 'AccuracySec=10s' '[Install]' 'WantedBy=timers.target' > "$new/$u.timer"
  put 644 "$new/$u.service" "$units/$u.service" || true
  if put 644 "$new/$u.timer" "$units/$u.timer"; then timers+=("$u.timer"); fi
done
for old in "$goal"/jobs/*; do
  n=$(basename "$old"); [ ! -e "$here/jobs/$n" ] || continue
  systemctl disable -q --now "kfl-ops-$n.timer"; rm -f "$units/kfl-ops-$n".*  "$old"; echo "removed $n"; changes=$((changes + 1))
done
if [ "$changes" -gt 0 ]; then systemctl daemon-reload; fi
if [ "${#timers[@]}" -gt 0 ]; then systemctl enable -q "${timers[@]}"; systemctl restart "${timers[@]}"; fi
echo "$(find "$goal/jobs" -type f | wc -l) jobs, $changes change(s)"
```

```console
$ shellcheck -e SC1090,SC1091 install.sh && chmod +x install.sh; unset OPS_CONF OPS_HOME OPS_STATE; ./install.sh --check
8 cards are good
$ cp jobs/health jobs/Bad_One; sed -i 's/^# when:.*/# when: sometimes/' jobs/Bad_One; ./install.sh --check; rm jobs/Bad_One
Bad_One: small letters and dashes only
Bad_One: when: 'sometimes' is no schedule
install.sh: 2 mistake(s), nothing was changed
$ sudo ./install.sh | tail -4; sudo ./install.sh; systemctl list-timers 'kfl-ops-*' --no-pager --no-legend | awk '{print $1, $2, $3, $(NF-1)}'
wrote /etc/systemd/system/kfl-ops-updates.timer
wrote /etc/systemd/system/kfl-ops-watch.service
wrote /etc/systemd/system/kfl-ops-watch.timer
8 jobs, 28 change(s)
8 jobs, 0 change(s)
Thu 2026-12-31 17:45:00 kfl-ops-health.timer
Thu 2026-12-31 17:47:00 kfl-ops-watch.timer
Fri 2027-01-01 02:00:00 kfl-ops-backup.timer
Fri 2027-01-01 03:30:00 kfl-ops-cleanup.timer
Fri 2027-01-01 05:00:00 kfl-ops-updates.timer
Fri 2027-01-01 05:20:00 kfl-ops-certificates.timer
Fri 2027-01-01 06:45:00 kfl-ops-morning.timer
Sun 2027-01-03 04:30:00 kfl-ops-restore-test.timer
$ for j in health cleanup updates certificates backup restore-test watch morning; do sudo systemctl start kfl-ops-$j || echo "$j failed"; done; /opt/kfl-ops/bin/ops-status
ok    backup        no success for   0 h (allowed 26), last run: 31 Dec 17:34, 0 s, status 0
ok    certificates  no success for   0 h (allowed 50), last run: 31 Dec 17:34, 0 s, status 0
ok    cleanup       no success for   0 h (allowed 26), last run: 31 Dec 17:34, 0 s, status 0
ok    health        no success for   0 h (allowed 1), last run: 31 Dec 17:34, 0 s, status 0
ok    morning       no success for   0 h (allowed 26), last run: 31 Dec 17:34, 0 s, status 0
ok    restore-test  no success for   0 h (allowed 200), last run: 31 Dec 17:34, 1 s, status 0
ok    updates       no success for   0 h (allowed 50), last run: 31 Dec 17:34, 5 s, status 0
ok    watch         no success for   0 h (allowed 1), last run: 31 Dec 17:34, 0 s, status 0
$ sudo cat /var/lib/kfl-ops/morning.txt
GOOD MORNING, all is well
When you have time:
 - 132 security updates, 86 others
Backup: 392 files, 478K, 3 backups kept
Restore test: 392 files of kfl-freetown-2026-12-31_173434.tar.gz came back as they were
Fullest disk: 35% /
Up since 2026-12-31 10:03:50, 0 of 8 jobs late
```

There is your breakfast. Read it with Sorie's eyes: does he know within ten seconds whether he must do something?

## Part 6. The day of the disasters

You believe that it works. Now prove it. For each of the six disasters write down **before** you begin which message you expect.

Save this as `tests/disasters.sh`:

```bash
#!/usr/bin/env bash
# file: tests/disasters.sh
# Breaks six things on purpose and looks whether the phone rings.  Usage: sudo tests/disasters.sh PHONE-FILE     ONLY on a practice machine!
set -uo pipefail
phone=${1:?"the file of the phone"} good=0 bad=0
run()  { systemctl start "kfl-ops-$1" 2> /dev/null; }
new()  { tail -n "+$((seen + 1))" "$phone"; }
scene() { seen=$(wc -l < "$phone"); echo; echo "--- $1"; }
expect() { if new | grep -E -- "$1" > /dev/null; then echo "good  the phone said: $(new | grep -E -- "$1" | tail -1 | cut -d' ' -f3- | cut -c1-110)"; good=$((good + 1)); else echo "BAD   no message like '$1'"; new | sed 's/^/        /'; bad=$((bad + 1)); fi; }
quiet()  { if [ "$(new | wc -l)" = "$1" ]; then echo "good  $1 message(s), not more"; good=$((good + 1)); else echo "BAD   $(new | wc -l) messages instead of $1"; bad=$((bad + 1)); fi; }

scene "1. A service dies, and nobody comes for three rounds"
systemctl stop cron; run health; run health; run health
expect 'NEW health: BAD +cron is not running'; quiet 1
systemctl start cron; run health; expect 'SOLVED health'

scene "2. The disk of the backup is not mounted"
mv /srv/backup /srv/backup.away; run backup; expect 'NEW backup: BAD .*Is the disk mounted'
mv /srv/backup.away /srv/backup; run backup; expect 'SOLVED backup'

scene "3. Somebody switches a clock off"
systemctl stop kfl-ops-backup.timer
old=$(( $(date +%s) - 30 * 3600 )); cp /var/lib/kfl-ops/book/backup/good /tmp/good.kept; echo "$old 5 0" > /var/lib/kfl-ops/book/backup/good
run watch; expect 'NEW backup-late: LATE +backup'
systemctl start kfl-ops-backup.timer; cp /tmp/good.kept /var/lib/kfl-ops/book/backup/good; run watch; expect 'SOLVED backup-late'

scene "4. A job hangs"
cp /opt/kfl-ops/jobs/cleanup /tmp/cleanup.kept
sed -i 's/^# limit:.*/# limit: 2s/; s/^bad=0$/bad=0; sleep 600/' /opt/kfl-ops/jobs/cleanup; run cleanup
expect 'NEW cleanup: stopped: longer than 2s'
cp /tmp/cleanup.kept /opt/kfl-ops/jobs/cleanup; run cleanup; expect 'SOLVED cleanup'

scene "5. The disk runs full"
cp /etc/kfl-ops/ops.conf /tmp/conf.kept; sed -i 's/^DISK_BAD=.*/DISK_BAD=1/; s/^DISK_WARN=.*/DISK_WARN=1/' /etc/kfl-ops/ops.conf      # we move the limit, not the disk
run health; expect 'NEW health: BAD +/.* full'
cp /tmp/conf.kept /etc/kfl-ops/ops.conf; run health; expect 'SOLVED health'

scene "6. The phone network is down while a service dies"
pkill -f tests/phone.py; systemctl stop cron; run health; systemctl start cron; run health
python3 "$(dirname "$0")/phone.py" 8099 "$phone" > /dev/null 2>&1 &
sleep 1; run watch; expect 'NEW health'; expect 'SOLVED health'

echo; echo "$good good, $bad bad"; [ "$bad" = 0 ]
```

```console
$ shellcheck tests/disasters.sh; sudo bash tests/disasters.sh /tmp/phone.txt

--- 1. A service dies, and nobody comes for three rounds
good  the phone said: NEW health: BAD cron is not running
good  1 message(s), not more
good  the phone said: SOLVED health after 0 s

--- 2. The disk of the backup is not mounted
good  the phone said: NEW backup: BAD the place for the backup, /srv/backup, does not exist. Is the disk mounted?
good  the phone said: SOLVED backup after 1 s

--- 3. Somebody switches a clock off
good  the phone said: NEW backup-late: LATE  backup        no success for  30 h (allowed 26), last run: 31 Dec 17:34, 0 s, status 0
good  the phone said: SOLVED backup-late after 0 s

--- 4. A job hangs
good  the phone said: NEW cleanup: stopped: longer than 2s
good  the phone said: SOLVED cleanup after 1 s

--- 5. The disk runs full
good  the phone said: NEW health: BAD / is 35% full;BAD the list of files on / is 4% full
good  the phone said: SOLVED health after 0 s

--- 6. The phone network is down while a service dies
good  the phone said: NEW health: BAD cron is not running
good  the phone said: SOLVED health after 0 s

13 good, 0 bad
```

**This rehearsal has already paid for itself.** When I ran it for the first time, scene 3 failed. In `watch` stood `if line=$(ops-status --short | grep ...)`. But `ops-status` ends with 1 when somebody is late, and with `pipefail` this 1 counts for the whole line. So the alarm was left out **exactly when a job was late**, and never otherwise. `shellcheck` was content, all jobs were green, and I had read the line three times. Only breaking it on purpose showed it.

**One disaster is missing, and it is the biggest one:** the whole machine is dead. Or somebody has run `install.sh --remove`. A dead machine sends no messages. That is why the job `watch` writes the file `alive`, and **another** machine reads it:

Save this as `bin/ops-partner`:

```bash
#!/usr/bin/env bash
# file: bin/ops-partner
# Runs on ANOTHER machine: is the first one alive?   Usage: ops-partner NAME URL [MAX-MINUTES]
set -uo pipefail
name=${1:?name} url=${2:?url} max=${3:-45}
if ! answer=$(curl -fsS --max-time 10 --retry 3 --retry-delay 2 --retry-connrefused "$url" 2>&1); then echo "BAD   $name does not answer: ${answer##*$'\n'}"; exit 1; fi
if ! read -r time late <<< "$answer" || ! [[ $time =~ ^[0-9]+$ && $late =~ ^[0-9]+$ ]]; then echo "BAD   $name answers nonsense"; exit 1; fi
age=$(( ($(date +%s) - time) / 60 ))
if [ "$age" -gt "$max" ]; then echo "BAD   $name answers, but its last sign of life is $age minutes old"; exit 1; fi
echo "ok    $name is alive ($age min), $late job(s) late"
```

```console
$ shellcheck bin/ops-partner; chmod +x bin/ops-partner; mkdir /tmp/public; cp /var/lib/kfl-ops/alive /tmp/public/; python3 -m http.server 8098 --bind 127.0.0.1 --directory /tmp/public > /dev/null 2>&1 & sleep 1
[1] 4514
$ bin/ops-partner freetown http://127.0.0.1:8098/alive
ok    freetown is alive (0 min), 0 job(s) late
$ echo "$(( $(date +%s) - 7200 )) 0" > /tmp/public/alive; bin/ops-partner freetown http://127.0.0.1:8098/alive; echo "<html>welcome</html>" > /tmp/public/alive; bin/ops-partner freetown http://127.0.0.1:8098/alive; pkill -f 'http.server 8098'; bin/ops-partner freetown http://127.0.0.1:8098/alive   # fails
BAD   freetown answers, but its last sign of life is 120 minutes old
BAD   freetown answers nonsense
BAD   freetown does not answer: curl: (7) Failed to connect to 127.0.0.1 port 8098 after 0 ms: Couldn't connect to server
```

Three kinds of death: silent, frozen, and "somebody else lives there now". On the partner it becomes a job with a card, and the partner is watched by the first machine in the same way. Two people who look after each other in deep water.

Write into `DISASTERS.md` for each of the seven: what you expected, which message came, and **how long it takes in real life until somebody knows**. Calculate it from the cards. For the service it is at most 15 minutes. For the backup clock it is the 26 hours of `late` minus the time since the last run, and then up to 20 minutes for `watch`.

## Part 7, on your own: the shop in Bo

Sorie is satisfied. "And now for Bo," he says. "It will be a little different there."

> **The shop in Bo**
>
> - The machine is switched off every evening at about half past six, and switched on at about eight in the morning. On Sundays it is off.
> - The power fails several times a week, for minutes or for hours, without warning.
> - The connection is a mobile stick. It costs money by the megabyte, and in the afternoon it is often gone.
> - Hawa runs the shop. She is excellent with customers and does not want to know anything about computers. But she sits next to it all day.
> - The second disk is a USB disk. Hawa's nephew sometimes pulls it out to charge his phone.

Design the set for Bo, using what you have. Hand in

1. `DECISIONS.md`: for each of the points above, what goes wrong with the set from Freetown, and what you change. At least eight decisions, each with a reason and with what it costs.
2. `bo/`: your changed `ops.conf`, the changed cards, and **at least two new jobs**
3. a test for each new job, the bad cases first
4. an answer to the hardest question: Hawa is there, and Sorie is 230 km away. **Who should hear what?**

Plan five hours. There is not one right answer. But there are wrong ones.

## Solution

**The decisions.** Compare the reasons, not the numbers.

| Point | What goes wrong with the Freetown set | Decision for Bo |
|---|---|---|
| off at night | `backup` at 2:00 never runs in time. `Persistent=true` makes up for it at 8:00, together with everything else, when Hawa opens the shop | `backup` at 12:30 and 17:30, everything else spread over the day. `Persistent` stays, for safety |
| off on Sundays | `restore-test` on Sunday is always late; `late: 26` gives an alarm every Monday morning | restore test on Wednesday. `late` for daily jobs 66 hours (Saturday 17:30 to Monday 11:30). Cost: a fault on Friday evening is noticed later |
| power cuts | half files. The lists of open alarms and the books may be damaged | everything is written beside and renamed, that is already so. New: `sync` after the backup, and `sweep` at each start |
| expensive line | `updates` fetches lists each night (about 30 MB) | once a week. Only the names of security updates go into the report |
| line gone in the afternoon | messages wait | the outbox is already there. The morning report goes out at 9:00, when the line is good, and is shorter |
| nobody technical there | Hawa cannot do anything with `BAD /srv/backup does not exist` | **a page for Hawa** with one colour and one sentence that says what she can do |
| the nephew and the disk | alarm to Sorie, who cannot do anything at 230 km | that is a matter for **Hawa**: "Please put the black disk back in." Sorie hears of it only after a day |
| one place for everything | fire, theft: machine and disk are both gone | once a week the smallest part, the sales, goes over the line at night prices, encrypted. Cost: about 2 MB each week |

**The two new jobs.** The first one makes the page for Hawa. It translates:

Save this as `bo/light`:

```bash
#!/usr/bin/env bash
# file: bo/light
# about: One colour and one sentence for the person in the shop
# when:  *:0/5
# limit: 1min
# late:  66
set -uo pipefail
page=${LIGHT_PAGE:-/srv/www/light.html}
open=$(ls "$OPS_STATE/open" 2> /dev/null)
colour=green text="Everything is fine. You do not have to do anything."
call="Please call Sorie: 076 000 000"
# From harmless to serious: the last one that is true wins.
if [ -n "$open" ]; then colour=yellow text="A small problem. Sorie knows about it. You can go on working."; fi
if [ ! -d "$BACKUP_TO" ] || { [ -n "${BACKUP_DISK:-}" ] && ! findmnt -rn "$BACKUP_DISK" > /dev/null; }; then colour=yellow text="The black disk is not connected. Please plug it in again. This page will turn green within half an hour."; fi
full=$(df --output=pcent "${SALES:-/srv/shop}" 2> /dev/null | tail -1 | tr -dc 0-9)
if [ "${full:-100}" -ge "$DISK_BAD" ]; then colour=red text="The computer is almost full. Do not install or copy anything. $call"; fi
if ! systemctl is-active -q "${SHOP_SERVICE:-cron}"; then colour=red text="The sales program is not running. Write the sales on paper. $call"; fi
case $colour in green) sign="&#10003;" back="#1b7a4b" ;; yellow) sign="!" back="#8a5a00" ;; red) sign="&#10007;" back="#a3231f" ;; esac
cat > "$page.new" << END
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="refresh" content="60"><title>$SHOP: $colour</title>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:$back;color:#fff;font:28px/1.4 sans-serif;text-align:center}b{font-size:160px;display:block}</style></head>
<body><main><b>$sign</b><p>$text</p><small>$(date '+%A, %H:%M')</small></main></body></html>
END
mv "$page.new" "$page"; echo "ok    $colour: $text"
```

The sign and the sentence are there because not everybody can tell the colours apart. And the time at the bottom shows Hawa whether the page is still alive.

The second one tidies up after a power cut:

Save this as `bo/sweep`:

```bash
#!/usr/bin/env bash
# file: bo/sweep
# about: After a start: was the power cut? Sweep up what was left half done
# when:  *:0/30
# limit: 10min
# late:  66
set -uo pipefail
boot=$(cat "${BOOT_ID:-/proc/sys/kernel/random/boot_id}") mark=$OPS_STATE/last-boot
if [ "$(cat "$mark" 2> /dev/null)" = "$boot" ]; then echo "ok    still the same start"; exit 0; fi
n=0
while IFS= read -r -d '' f; do rm -f -- "$f"; n=$((n + 1)); done < <(find "$BACKUP_TO" "$OPS_STATE" -name '*.new' -mmin "+${SWEEP_MINUTES:-120}" -print0 2> /dev/null)
while IFS= read -r -d '' f; do rm -rf -- "$f"; n=$((n + 1)); done < <(find /var/tmp -maxdepth 1 -name 'restore.*' -mmin "+${SWEEP_MINUTES:-120}" -print0)
# A message that is empty after a power cut would block the outbox for ever.
while IFS= read -r -d '' f; do if ! jq -e .text "$f" > /dev/null 2>&1; then rm -f -- "$f"; n=$((n + 1)); fi; done < <(find "$OPS_STATE/outbox" -type f -print0 2> /dev/null)
newest=$(find "$BACKUP_TO" -name '*.tar.gz' -printf '%T@ %p\n' 2> /dev/null | sort -n | tail -1 | cut -d' ' -f2-)
if [ -n "$newest" ] && ! gzip -t "$newest" 2> /dev/null; then mv "$newest" "$newest.damaged"; echo "look  the newest backup was damaged and is set aside, a new one will be made"; systemctl start --no-block kfl-ops-backup 2> /dev/null; fi
echo "$boot" > "$mark"; echo "ok    a new start, $n half finished thing(s) swept up"
```

Save this as `tests/test-bo.sh`:

```bash
#!/usr/bin/env bash
# file: tests/test-bo.sh
set -uo pipefail
cd "$(dirname "$0")/.." || exit
good=0 bad=0
fresh() { d=$(mktemp -d); mkdir -p "$d"/{open,outbox,backup,shop}; export OPS_STATE=$d BACKUP_TO=$d/backup SALES=$d/shop LIGHT_PAGE=$d/light.html SHOP=kfl-bo DISK_BAD=101 SHOP_SERVICE=cron; unset BACKUP_DISK; }
check() { if [ "$2" = "$3" ]; then echo "good  $1"; good=$((good + 1)); else echo "BAD   $1: wanted '$3', got '$2'"; bad=$((bad + 1)); fi; rm -rf "$d"; }
colour() { bash bo/light | awk '{print $2}'; }
fresh; check "all is well: green" "$(colour)" green:
fresh; touch "$d/open/updates"; check "an open alarm: yellow" "$(colour)" yellow:
fresh; rm -r "$d/backup"; check "disk pulled out: a sentence that Hawa understands" "$(bash bo/light | grep -c 'plug it in again')" 1
fresh; rm -r "$d/backup"; export SHOP_SERVICE=no-such; check "disk AND sales program: the worse one wins" "$(colour)" red:
fresh; export DISK_BAD=0; check "full: red" "$(colour)" red:
fresh; bash bo/light > /dev/null; check "the page has a sign, not only a colour" "$(grep -c '#10003' "$d/light.html")" 1
export SWEEP_MINUTES=0
fresh; touch "$d/backup/x.tar.gz.new" "$d/outbox/1"; sleep 0.1; bash bo/sweep > /dev/null; check "half files and empty messages are gone" "$(find "$d/backup" "$d/outbox" -type f | wc -l)" 0
fresh; echo '{"text":"hello"}' > "$d/outbox/1"; bash bo/sweep > /dev/null; check "a good message stays" "$(ls "$d/outbox")" 1
fresh; echo "cut off" > "$d/backup/a.tar.gz"; bash bo/sweep > /dev/null; check "a damaged backup is set aside, not deleted" "$(ls "$d/backup")" a.tar.gz.damaged
fresh; bash bo/sweep > /dev/null; check "only once for each start" "$(bash bo/sweep)" "ok    still the same start"
echo "----"; echo "$good good, $bad bad"; [ "$bad" = 0 ]
```

```console
$ chmod +x bo/*; shellcheck -e SC2153,SC2154 bo/light bo/sweep tests/test-bo.sh; bash tests/test-bo.sh
good  all is well: green
good  an open alarm: yellow
good  disk pulled out: a sentence that Hawa understands
good  disk AND sales program: the worse one wins
good  full: red
good  the page has a sign, not only a colour
good  half files and empty messages are gone
good  a good message stays
good  a damaged backup is set aside, not deleted
good  only once for each start
----
10 good, 0 bad
```

And the changed cards and numbers:

```console
$ sed 's/^SHOP="[^"]*"/SHOP="kfl-bo"/; s/^BACKUP_KEEP=14/BACKUP_KEEP=30/; s/^SECURITY_DAYS=7 /SECURITY_DAYS=21/' ops.conf > bo/ops.conf; diff ops.conf bo/ops.conf   # differs
2c2
< SHOP="kfl-freetown"                    # the name in each message
---
> SHOP="kfl-bo"                    # the name in each message
6c6
< SECURITY_DAYS=7                        # security updates may wait this long
---
> SECURITY_DAYS=21                       # security updates may wait this long
9c9
< BACKUP_KEEP=14                         # so many are kept, whatever their age
---
> BACKUP_KEEP=30                         # so many are kept, whatever their age
$ card() { sed -i "s|^# when: .*|# when:  $2|; s|^# late: .*|# late:  $3|" "$1"; }; mkdir /tmp/bo; cp -r bin jobs install.sh /tmp/bo/; cp bo/light bo/sweep /tmp/bo/jobs/; cp bo/ops.conf /tmp/bo/
$ cd /tmp/bo && card jobs/backup 'Mon..Sat 12,17:30' 66; card jobs/restore-test 'Wed 10:30' 220; card jobs/updates 'Tue 10:00' 220; card jobs/morning 'Mon..Sat 09:00' 66; card jobs/cleanup 'Mon..Sat 11:30' 66; card jobs/certificates 'Mon..Sat 11:00' 66; ./install.sh --check; cd - > /dev/null
10 cards are good
$ systemd-analyze calendar "Mon..Sat 12,17:30" --iterations=3 --base-time="2027-01-02 13:00" | grep -E 'elapse|Iter'
    Next elapse: Sat 2027-01-02 17:30:00 UTC
   Iteration #2: Mon 2027-01-04 12:30:00 UTC
   Iteration #3: Mon 2027-01-04 17:30:00 UTC
```

**The hardest question.** The one who can do something should hear about it, in words that say **what to do**. The disk that was pulled out: Hawa, at once. The failed backup: Sorie. The sales program: both, but with different sentences: Hawa hears "write on paper", Sorie hears the name of the service. And nobody hears anything that he can neither repair nor needs to know.

## Hand in

```console
$ sudo ./install.sh --remove; ls /srv/backup | wc -l; sudo pkill -f tests/phone.py; sudo rm -rf /tmp/ops-try /tmp/try.conf /tmp/crt /tmp/public /tmp/bo /tmp/phone.txt /tmp/aside; sudo rm -rf /var/lib/kfl-ops /etc/kfl-ops
removed. Still there: /etc/kfl-ops/ops.conf, /var/lib/kfl-ops, and all backups
5
$ printf '%s\n' '# A server that looks after itself' '' '```bash' './install.sh --check      # are all cards good?' 'sudo ./install.sh         # install or bring up to date' 'sudo ./install.sh --remove' '```' '' '| Job | About | When | Late after |' '|---|---|---|---|' > README.md
$ for j in jobs/*; do echo "| $(basename $j) | $(sed -n 's/^# about: *//p' $j) | $(sed -n 's/^# when: *//p' $j) | $(sed -n 's/^# late: *//p' $j) h |"; done >> README.md; tail -8 README.md
| backup | Saves BACKUP_FROM, and checks the archive before it counts | *-*-* 02:00 | 26 h |
| certificates | Does a certificate run out soon? | *-*-* 05:20 | 50 h |
| cleanup | Deletes old files, by the rules in CLEAN | *-*-* 03:30 | 26 h |
| health | Is the machine healthy? | *:0/15 | 1 h |
| morning | Ten lines for breakfast. Comes each day, also when all is well | *-*-* 06:45 | 26 h |
| restore-test | Unpacks the newest backup and compares each file with its checksum | Sun *-*-* 04:30 | 200 h |
| updates | Which updates are waiting, and for how long? | *-*-* 05:00 | 50 h |
| watch | Is another job late? And are there messages waiting? | *:7/20 | 1 h |
$ printf '%s\n' '/etc/kfl-ops/secret' 'secret' > .gitignore; git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"; git add -A && git commit -qm "Ops: a server that looks after itself, and the shop in Bo" && git ls-files
.gitignore
README.md
bin/ops-alert
bin/ops-partner
bin/ops-run
bin/ops-status
bo/light
bo/ops.conf
bo/sweep
install.sh
jobs/backup
jobs/certificates
jobs/cleanup
jobs/health
jobs/morning
jobs/restore-test
jobs/updates
jobs/watch
ops.conf
tests/disasters.sh
tests/phone.py
tests/test-bo.sh
```

The table in the README was made from the cards. So it is never out of date. Add `DISASTERS.md` and `DECISIONS.md`, both in your own words. This is piece 21 of your portfolio.

**Will you pass?**

| Question | Points |
|---|---|
| Does `disasters.sh` ring the phone for all six, and only once each? | 25 |
| Does `install.sh` refuse a bad card before it changes anything, and does the second run change nothing? | 15 |
| Do backup and restore test find an emptied folder and a changed file? | 20 |
| `DISASTERS.md`: with a calculated time until somebody knows, also for the dead machine? | 15 |
| Bo: eight decisions with reason and cost, two tested jobs, and the right people hear the right thing? | 25 |

## Common mistakes

| You see | Why | Do |
|---|---|---|
| the phone rings every 15 minutes | the alarm has no memory | `open` and `close`, as in part 2 |
| the phone never rings, and all is well | is all well? | the morning report comes each day |
| all jobs start together after switching on | `Persistent=true` | `RandomizedDelaySec=`, or spread the times |
| the backup is green and empty | only the status was looked at | count, compare with the last one, restore |
| after a change the old job still runs | the file in `/opt` was not updated | `sudo ./install.sh` again |
| the settings are lost after an update | the installer overwrote them | ours keeps them and says so |
| the secret is in Git | it stood in the settings | `/etc/kfl-ops/secret`, and change it at once |

## Go deeper

**Table or cards?** With a table you see everything on one page. With cards, what belongs together stays together, and a new job is one file. Big systems work with cards (Kubernetes, GitHub Actions) and **make** the table from them, as we did for the README.

**When do you take something ready-made?** From about ten servers on you will want one place where all of them can be seen: Prometheus with Alertmanager, Zabbix, Checkmk, or a service such as Healthchecks. All of them know the ideas of this lesson under other names: *grouping* (only once), *resolved* (it is over), *absent()* (silence is an alarm). After this project you will understand their manuals quickly.

**What does an alarm cost?** Google's engineers have a rule of thumb: a person can handle about two real incidents per shift well. If there are more, it is not the person who must become faster. The number of alarms must go down, by repairing the causes.

## Check yourself

1. Why does an alarm have `NEW`, `STILL` and `SOLVED`?
2. What happens to a message while the network is down?
3. Why is the size of a backup compared with the last one?
4. What does the restore test find that the backup job itself cannot find?
5. Who notices that the whole machine is dead?
6. Why does the morning report also come when all is well?
7. Why does `install.sh` not overwrite the settings?
8. The nephew has pulled out the disk. Who should hear about it, and how?

**Answers.** 1: so that people go on reading them (part 1). 2: it waits in the outbox (part 2). 3: an emptied folder makes a perfect small archive (part 4). 4: damage after the backup was made, and files that do not come out as they were (part 4). 5: only another machine (part 6). 6: so that its absence is a message (ticket). 7: somebody adapted them to this machine (part 5). 8: Hawa, in a sentence that says what she can do (part 7).

## Quick reference

| I want | Way |
|---|---|
| a new job | one file in `jobs/` with a card, `sudo ./install.sh` |
| run a job now | `sudo systemctl start kfl-ops-NAME` |
| who is late? | `/opt/kfl-ops/bin/ops-status` |
| open alarms | `sudo /opt/kfl-ops/bin/ops-alert list` |
| what did a job say? | `/var/lib/kfl-ops/book/NAME/output`, `history` |
| other numbers | `/etc/kfl-ops/ops.conf` |

## Workplace note

When you show this at work, do not begin with the scripts. Begin with the ten lines of the morning report, on a phone. Then stop a service in front of everybody, and wait. When the phone on the table buzzes, and a minute later it says SOLVED, you do not need to explain anything any more.

And then there is one sentence that you should say, because it is what makes you a professional: "**Here is the list of what it does not notice.**" You will find that people trust you more, not less.
