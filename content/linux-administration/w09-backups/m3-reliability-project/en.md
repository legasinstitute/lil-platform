---
id: m3-reliability-project
lang: en
title: "Project: the game day"
minutes: 720
outcomes:
  - "Deliver backup and recovery for a service with files, a database and settings, from the agreement to the proof."
  - "Let a vault fetch the backups by itself, so that the server has no key to it."
  - "Notice four quiet faults of a backup: too old, too small, suddenly too large, not readable."
  - "Play six disasters from sealed cards against the clock, and compare the result with what was agreed."
  - "Write a proof of recoverability that an auditor accepts, with the gaps named."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** Game day, Thursday, nine o'clock

You have learnt how to save, and how to bring back. On Thursday we will find out whether it is true.

The help desk of KFL is yours: a small service in which the shops report faults, with photos. You make it recoverable. On Thursday I will come with six sealed envelopes. In each one there is a disaster. I open one, do what it says, and start the stopwatch. You do not know which one it is, and I will not help you.

At the end I want a paper that I can lay before the board and the insurance company. It must say what we can do, **measured**, and what we cannot do.

If something goes wrong on Thursday: excellent. That is what Thursday is for.

## Before you begin

You need lessons 1 and 2 of this chapter. Twelve hours in seven parts, one per sitting. As always in projects: read the task of the part, try for half an hour, then compare.

```console
$ mkdir -p ~/lil/linux/w09/gameday/{repo,cards} && cd ~/lil/linux/w09/gameday
$ sudo apt-get update > /dev/null; sudo apt-get install -y restic sqlite3 rsync jq curl systemd-container mmdebstrap nftables openssh-client shellcheck > /dev/null 2>&1; restic version | cut -d' ' -f1-2; sqlite3 --version | cut -d' ' -f1
restic 0.16.4
3.45.1
$ sudo test -d /var/lib/machines/fresh || sudo mmdebstrap --variant=apt --components=main,universe --include=systemd,systemd-sysv,dbus,libpam-systemd,ca-certificates,apt-utils noble /var/lib/machines/fresh 2> /tmp/fresh.log; sudo ls /var/lib/machines
fresh
```

`fresh.sh` once more, unchanged:

Save this as `fresh.sh`:

```bash
#!/usr/bin/env bash
# file: fresh.sh
# A fresh Ubuntu for tests, inside this machine, with an address of its own.
# Usage: sudo bash fresh.sh new NAME [FOLDER]    a new empty machine; FOLDER is visible inside as /repo (read only)
#        sudo bash fresh.sh run NAME COMMAND...  do something in it, as root
#        sudo bash fresh.sh address NAME         its address, for curl and ssh
#        sudo bash fresh.sh restart NAME         restart it
#        sudo bash fresh.sh end NAME             switch it off and throw it away
set -euo pipefail
base=/var/lib/machines
number() { cat "$base/$1.number"; }
wait_for() {                                   # until its systemd says that everything has been started
  local state
  for _ in $(seq 120); do
    state=$(systemd-run -q -M "$1" --pipe --wait --collect systemctl is-system-running 2> /dev/null || true)
    case $state in running|degraded) return 0 ;; esac
    sleep 1
  done
  echo "the machine $1 does not come up: journalctl -u test-$1" >&2; return 1
}
cable() {                                      # a cable from this machine to the new one, and a way out to the internet
  local n; n=$(number "$1")
  ip netns add "kfl-$1"
  ip link add "kfl$n" type veth peer name eth0 netns "kfl-$1"
  ip addr add "10.20.$n.1/24" dev "kfl$n"; ip link set "kfl$n" up
  ip netns exec "kfl-$1" sh -c "ip link set lo up; ip addr add 10.20.$n.2/24 dev eth0; ip link set eth0 up; ip route add default via 10.20.$n.1"
  [ "$(cat /proc/sys/net/ipv4/ip_forward)" = 1 ] || sysctl -qw net.ipv4.ip_forward=1
  nft 'add table ip kfl_fresh; flush table ip kfl_fresh; add chain ip kfl_fresh out { type nat hook postrouting priority 100; }; add rule ip kfl_fresh out ip saddr 10.20.128.0/17 oifname != "kfl*" masquerade'
}
start() {
  local args=()
  if [ -f "$base/$1.folder" ]; then args+=(--bind-ro="$(cat "$base/$1.folder"):/repo"); fi
  systemctl reset-failed "test-$1" 2> /dev/null || true
  cable "$1"
  systemd-run -q --unit="test-$1" -p KillMode=mixed -p Delegate=yes \
    systemd-nspawn -q --keep-unit --boot --machine="$1" --directory="$base/$1" --resolv-conf=off --timezone=off \
    --network-namespace-path="/run/netns/kfl-$1" --capability=CAP_NET_ADMIN "${args[@]}"
  wait_for "$1"
}
off() { systemctl stop "test-$1" 2> /dev/null || true; ip netns del "kfl-$1" 2> /dev/null || true; }
[ $# -ge 2 ] || { sed -n '3,9s/^# //p' "$0"; exit 2; }
what=$1 name=$2; shift 2
case $what in
  new)
    if [ -d "$base/$name" ]; then echo "$name exists already" >&2; exit 1; fi
    cp -a --reflink=auto "$base/fresh" "$base/$name"
    for n in $(seq 200 250); do grep -qsx "$n" "$base"/*.number || break; done; echo "$n" > "$base/$name.number"
    if [ $# -gt 0 ]; then readlink -f "$1" > "$base/$name.folder"; fi
    echo "$name" > "$base/$name/etc/hostname"; printf '127.0.0.1 localhost\n127.0.1.1 %s\n' "$name" > "$base/$name/etc/hosts"
    dns=/run/systemd/resolve/resolv.conf; [ -f $dns ] || dns=/etc/resolv.conf
    rm -f "$base/$name/etc/resolv.conf"; cp -L "$dns" "$base/$name/etc/resolv.conf"
    start "$name"; echo "$name is ready" ;;
  run)     systemd-run -q -M "$name" --pipe --wait --collect --setenv=TERM=dumb -- "$@" ;;
  address) echo "10.20.$(number "$name").2" ;;
  restart) off "$name"; start "$name"; echo "$name was restarted" ;;
  end)     off "$name"; rm -rf --one-file-system "${base:?}/${name:?}" "$base/$name.folder" "$base/$name.number"; echo "$name is gone" ;;
  *) echo "unknown: $what" >&2; exit 2 ;;
esac
```

This time we take **restic** instead of Borg. The ideas are the same (pieces that are saved once, encryption, snapshots), the commands differ. Whoever knows two tools understands the idea. Whoever knows one knows a tool.

## Part 1. The agreement

**Task.** Before any technology there is a conversation. Lead it with the head of the help desk, and write down what you agreed. Take the answers that she gives you here:

> "We get about 40 reports a day. If the desk is closed for half a day, people telephone, that is annoying but possible. A lost report is bad: the shop believes that somebody is coming, and nobody comes. The photos? Nice to have. Oh, and the reports of the last three years, the ministry wants to see them now and then."

Save this as `AGREEMENT.md`:

```text
# What we agreed for the help desk                                  Between: Mrs Conteh (help desk) and Ama Kamara (IT)

| What | At most lost (RPO) | At most closed (RTO) | How long kept | Her words |
|---|---|---|---|---|
| reports (database) | 15 minutes | 4 hours | 3 years | "A lost report is bad" |
| photos | 1 day | 1 day after the desk is open again | 1 year | "Nice to have" |
| settings, keys | 1 day | with the desk | 1 year | (she does not know them. We do) |

Not agreed, and she knows it: reports from the last 15 minutes before a disaster can be lost.
The shops get a number for each report. If a number is unknown afterwards, they report again.
```

Three things to look at: there are **different** numbers for different data. "Three years" means that you cannot simply keep the last 30 backups. And the last two lines are the most honest part: what does **not** work is written down as well, and **she knows it**.

## Part 2. The service

It belongs to somebody else, and you make it recoverable. So first the question from the beginning of the chapter: what is there that can never be made again?

Save this as `repo/desk.py`:

```python
#!/usr/bin/env python3
# file: repo/desk.py      The help desk: reports in SQLite, photos as files.   Settings: /etc/desk/desk.json
import json
import os
import re
import sqlite3
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

conf = json.load(open("/etc/desk/desk.json"))
db = sqlite3.connect(conf["data"] + "/desk.db", isolation_level=None)
db.execute("PRAGMA journal_mode=WAL")
db.execute("CREATE TABLE IF NOT EXISTS report (id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT DEFAULT CURRENT_TIMESTAMP, shop TEXT NOT NULL, what TEXT NOT NULL, photo TEXT)")
os.makedirs(conf["data"] + "/photos", exist_ok=True)


class Desk(BaseHTTPRequestHandler):
    def answer(self, code, body):
        data = (json.dumps(body) + "\n").encode()
        self.send_response(code)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/health":
            n, last = db.execute("SELECT count(*), max(id) FROM report").fetchone()
            return self.answer(200, {"name": conf["name"], "reports": n, "last": last})
        if m := re.fullmatch(r"/report/(\d+)", self.path):
            row = db.execute("SELECT id, shop, what, photo FROM report WHERE id = ?", (m[1],)).fetchone()
            if row:
                there = bool(row[3]) and os.path.exists(f"{conf['data']}/photos/{row[3]}")
                return self.answer(200, {"id": row[0], "shop": row[1], "what": row[2], "photo": there})
        self.answer(404, {"error": "not here"})

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query))
        body = self.rfile.read(min(size, 5_000_000))
        if self.headers.get("X-Key") != conf["key"]:
            return self.answer(403, {"error": "wrong key"})
        number = db.execute("INSERT INTO report (shop, what) VALUES (?, ?)", (q.get("shop", "?"), q.get("what", "?"))).lastrowid
        if body:
            with open(f"{conf['data']}/photos/{number}.jpg", "wb") as f:
                f.write(body)
            db.execute("UPDATE report SET photo = ? WHERE id = ?", (f"{number}.jpg", number))
        self.answer(200, {"number": number})

    def log_message(self, *_):
        pass


HTTPServer(("0.0.0.0", conf["port"]), Desk).serve_forever()
```

**Your inventory.** Read the program and fill in the table before you look:

| What | Where | Basket (lesson 1) |
|---|---|---|
| reports | `/srv/desk/desk.db` **and** `desk.db-wal`, `desk.db-shm` | can never be made again |
| photos | `/srv/desk/photos/` | can never be made again |
| settings and the key of the shops | `/etc/desk/desk.json` | with a lot of work: 40 shops would need a new key |
| the program, the service | `repo/` | in Git |
| the timer and the settings of the backup itself | `repo/`, `/etc/desk-backup/` | the passphrase is **not** in Git |

Did you find `desk.db-wal`? SQLite writes new reports there first, and carries them over later. If you copy only `desk.db`, **the newest reports are missing**, and nothing warns you.

Save this as `repo/setup.sh`:

```bash
#!/usr/bin/env bash
# file: repo/setup.sh      Makes an empty Ubuntu into the help desk. Runs inside the new machine.   Usage: setup.sh NAME
set -euo pipefail
name=${1:?name}
apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends python3 sqlite3 restic rsync openssh-server jq curl > /tmp/apt.txt 2>&1 || { tail -3 /tmp/apt.txt; exit 1; }
id desk > /dev/null 2>&1 || useradd --system --no-create-home desk
install -d -m 750 -o desk -g desk /srv/desk; install -d -m 755 /etc/desk /opt/desk; install -d -m 700 /etc/desk-backup /srv/backup
install -m 644 /repo/desk.py /opt/desk/; install -m 755 /repo/desk-backup /usr/local/sbin/
if [ ! -s /etc/desk/desk.json ]; then      # only on the very first machine. Later it comes from the backup
  jq -n --arg name "$name" --arg key "$(head -c 18 /dev/urandom | base64)" '{name: $name, port: 8200, data: "/srv/desk", key: $key}' > /etc/desk/desk.json; chown root:desk /etc/desk/desk.json; chmod 640 /etc/desk/desk.json; fi
printf '%s\n' '[Unit]' 'Description=Help desk' '[Service]' 'User=desk' 'ExecStart=/usr/bin/python3 /opt/desk/desk.py' 'Restart=always' 'ProtectSystem=strict' 'ReadWritePaths=/srv/desk' 'ProtectHome=yes' '[Install]' 'WantedBy=multi-user.target' > /etc/systemd/system/desk.service
printf '%s\n' '[Unit]' 'Description=Backup of the help desk' '[Service]' 'Type=oneshot' 'TimeoutStartSec=20min' 'ExecStart=/usr/local/sbin/desk-backup' > /etc/systemd/system/desk-backup.service
printf '%s\n' '[Timer]' 'OnCalendar=*:0/15' 'Persistent=true' '[Install]' 'WantedBy=timers.target' > /etc/systemd/system/desk-backup.timer
if [ -s /repo/vault.pub ]; then      # the vault may come and READ one folder, nothing else
  id fetch > /dev/null 2>&1 || useradd --create-home --shell /bin/sh fetch
  install -d -m 700 -o fetch -g fetch /home/fetch/.ssh; echo "command=\"/usr/bin/rrsync -ro /srv/backup/store\",restrict $(cat /repo/vault.pub)" > /home/fetch/.ssh/authorized_keys; chown fetch: /home/fetch/.ssh/authorized_keys; fi
systemctl daemon-reload; systemctl enable -q --now ssh
```

## Part 3. Two stores, and who holds the key?

**Task.** Every 15 minutes a backup. The reports must be consistent. And even an attacker who is root on the server must not be able to destroy the copy in the vault.

In lesson 1 the server **pushed**, through a door that only takes. This time the vault **fetches**. For that we use a property of restic: all of its files have their checksum as their name, and **are never changed**, only added or deleted. So the vault says: "Give me what I do not have yet. I never overwrite anything, and I never delete anything because it is missing with you."

```text
   help desk                                      vault (your machine)
   desk-backup --> /srv/backup/store   <--------  fetch.sh:  rsync --ignore-existing, never --delete
                   (restic, encrypted)  the vault has a key to ONE folder, and may only read
```

Save this as `repo/desk-backup`:

```bash
#!/usr/bin/env bash
# file: repo/desk-backup
# Saves the help desk into /srv/backup/store.   Exit status: 0 there is a new, checked backup; 1 there is not
set -euo pipefail
export RESTIC_REPOSITORY=/srv/backup/store RESTIC_PASSWORD_FILE=/etc/desk-backup/passphrase RESTIC_CACHE_DIR=/var/cache/restic
exec 9> /run/desk-backup.lock; flock -n 9 || { echo "still running" >&2; exit 1; }
work=/srv/backup/work; install -d -m 700 "$work"
umask 027
[ -e /srv/backup/store/config ] || { restic init > /dev/null; echo "new store"; }
# Ask the database, do not copy it: .backup gives one consistent file, with everything that is still in desk.db-wal
sqlite3 /srv/desk/desk.db ".timeout 5000" ".backup $work/desk.db"
[ "$(sqlite3 "$work/desk.db" 'PRAGMA integrity_check')" = ok ] || { echo "the copy of the database is damaged" >&2; exit 1; }
n=$(sqlite3 "$work/desk.db" 'SELECT count(*) FROM report'); before=$(cat /srv/backup/reports 2> /dev/null || echo 0)
# Reports are never deleted. If there are fewer than last time, something has happened, and a person must look
if [ "$n" -lt "$before" ] && [ ! -e /srv/backup/fewer-is-right ]; then echo "only $n reports, last time $before. I do NOT save that as if it were normal" >&2; tag=suspicious; else tag=normal; fi
restic backup --quiet --tag "$tag" "$work/desk.db" /srv/desk/photos /etc/desk
[ "$tag" = normal ] || exit 1
echo "$n" > /srv/backup/reports
restic forget --quiet --tag normal --keep-last 96 --keep-daily 31 --keep-monthly 36 --prune
chgrp -R fetch /srv/backup/store 2> /dev/null && chmod -R g+rX /srv/backup/store && chgrp fetch /srv/backup && chmod 750 /srv/backup || true
echo "saved: $n reports, $(find /srv/desk/photos -type f | wc -l) photos"
```

Look at the line with `tag`. If somebody has deleted reports, the script saves the state **all the same**, because it could be needed for the investigation. But it marks it, does not count it as success, and does not tidy up. So a suspicious backup can never push a good one out.

`--keep-last 96` is one day of quarter-hours, `--keep-daily 31` a month, `--keep-monthly 36` three years. That is the agreement, as a line of code.

And the side of the vault:

Save this as `fetch.sh`:

```bash
#!/usr/bin/env bash
# file: fetch.sh      Runs in the vault: fetches what is new, and examines it.   Usage: fetch.sh ADDRESS
# Exit status: 0 good; 1 look at it; the last good state always stays
set -uo pipefail
cd "$(dirname "$0")" || exit; from=${1:?address}; store=vault/store; mkdir -p "$store"; bad=0
export RESTIC_REPOSITORY=$store RESTIC_PASSWORD_FILE=secrets/passphrase
size() { du -sk "$store" | cut -f1; }
was=$(size); snaps=$(find "$store/snapshots" -type f 2> /dev/null | wc -l)
far="ssh -i secrets/vault -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no -o LogLevel=ERROR -o ConnectTimeout=5"
# Is it still the same store? A new one has another key inside. Mixed together, neither of the two could be read any more
if [ -e "$store/config" ] && rsync -t -e "$far" "fetch@$from:/config" vault/config-there 2> /dev/null && ! cmp -s vault/config-there "$store/config"; then
  echo "BAD   over there somebody has started ANOTHER store. I take nothing. Ours is untouched"; exit 1; fi
# --ignore-existing: never overwrite. No --delete: what is missing over there stays here.  locks: they belong to the server
rsync -rt --ignore-existing --exclude=/locks -e "$far" "fetch@$from:/" "$store/" || { echo "BAD   nothing could be fetched"; bad=1; }
grown=$(( $(size) - was )); mkdir -p "$store/locks"
echo "$(date '+%F %T') $grown $(find "$store/snapshots" -type f | wc -l)" >> vault/book
ok() { echo "ok    $*"; }; no() { echo "BAD   $*"; bad=1; }

# 1. too old?
last=$(restic snapshots --no-lock --json --tag normal --latest 1 2> /dev/null | jq -r 'max_by(.time).time // empty')
if [ -z "$last" ]; then no "there is no good backup at all"; else age=$(( ($(date +%s) - $(date -d "$last" +%s)) / 60 ))
  if [ "$age" -gt "${MAX_AGE:-35}" ]; then no "the newest good backup is $age minutes old"; else ok "the newest good backup is $age minutes old"; fi; fi
# 2. suddenly much larger? Encrypted files cannot be put together, all of them are new: the early warning of an attack
usual=$(head -n -1 vault/book | tail -20 | awk '{print $3 + 0 ? $3 : 0}' | sort -n | awk '{a[NR] = $1} END {print a[int((NR + 1) / 2)] + 0}')
if [ "$snaps" -gt 2 ] && [ "$grown" -gt $(( (usual + 500) * 10 )) ]; then no "$grown KB are new, usually it is $usual KB. Has somebody encrypted the files?"; else ok "$grown KB are new"; fi
# 3. somebody marked something as suspicious?
s=$(restic snapshots --no-lock --json --tag suspicious 2> /dev/null | jq length); if [ "${s:-0}" -gt 0 ]; then no "$s backup(s) are marked as suspicious"; fi
# 4. can it be read? Each time another tenth, so after some time everything has been read
if restic check --no-lock --read-data-subset=10% > vault/check.txt 2>&1; then ok "a random tenth was read and is right"; else no "the store is damaged: $(grep -m1 -iE 'error|mismatch|missing' vault/check.txt | cut -c1-90)"; fi
exit $bad
```

```console
$ shellcheck -e SC2015 fresh.sh repo/setup.sh repo/desk-backup fetch.sh; chmod +x ./*.sh; mkdir -m 700 secrets; (umask 077; openssl rand -base64 24 > secrets/passphrase); ssh-keygen -q -t ed25519 -N '' -C vault -f secrets/vault; cp secrets/vault.pub repo/
$ in_() { local m=$1; shift; sudo ./fresh.sh run "$m" "$@"; }; sudo ./fresh.sh new desk1 repo > /dev/null; in_ desk1 bash /repo/setup.sh desk; in_ desk1 sh -c 'umask 077; cat > /etc/desk-backup/passphrase' < secrets/passphrase; in_ desk1 systemctl enable -q --now desk desk-backup.timer; sudo ./fresh.sh address desk1 > address; sleep 1; curl -s "http://$(cat address):8200/health"
{"name": "desk", "reports": 0, "last": null}
```

Three hundred old reports with photos, the first backup, and the first visit of the vault:

```console
$ key() { in_ "$(cat current)" jq -r .key /etc/desk/desk.json; }; echo desk1 > current; K=$(key); for i in $(seq 300); do head -c $((RANDOM % 3000 + 500)) /dev/urandom | curl -s -o /dev/null -H "X-Key: $K" --data-binary @- "http://$(cat address):8200/?shop=Bo&what=fault-$i"; done; curl -s "http://$(cat address):8200/health"
{"name": "desk", "reports": 300, "last": 300}
$ in_ desk1 systemctl start desk-backup; in_ desk1 journalctl -u desk-backup -o cat --no-pager | grep -E 'saved|store'; ./fetch.sh "$(cat address)"
new store
saved: 300 reports, 300 photos
ok    the newest good backup is 0 minutes old
ok    1692 KB are new
ok    a random tenth was read and is right
```

**Does the lock hold?** The vault may only read, and only this folder:

```console
$ S="ssh -i secrets/vault -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no -o LogLevel=ERROR"; $S "fetch@$(cat address)" 'cat /etc/passwd' 2>&1 | head -1 | cut -c1-90; rsync -e "$S" address "fetch@$(cat address):/" 2>&1 | head -1 | cut -c1-90
/usr/bin/rrsync error: SSH_ORIGINAL_COMMAND does not run rsync
/usr/bin/rrsync error: sending to read-only server is not allowed
```

## Part 4. The desk is open

For the game day somebody must work at the desk, and **remember what was promised to him**, as in lesson 2:

Save this as `shops.sh`:

```bash
#!/usr/bin/env bash
# file: shops.sh      The shops report faults, and keep the numbers.   Usage: shops.sh start | stop | check
set -uo pipefail
cd "$(dirname "$0")" || exit
case ${1:-} in
  start) rm -f STOP numbers.txt; : > numbers.txt; key=$(cat secrets/shopkey)
    (n=0; while [ ! -e STOP ]; do n=$((n + 1))
       r=$(echo "photo $n" | curl -s --max-time 2 -H "X-Key: $key" --data-binary @- "http://$(cat address):8200/?shop=Kono&what=live-$n" | jq -r '.number // empty' 2> /dev/null)
       echo "${r:-x} live-$n $(date +%s)" >> numbers.txt; sleep 0.5; done) > /dev/null 2>&1 & echo "the shops are reporting" ;;
  stop) touch STOP; sleep 2 ;;
  check)     # each promised number: is it there, and is it still the SAME report?
    good=0 lost=0 wrong=0
    while read -r number what _; do [ "$number" != x ] || continue
      got=$(curl -s --max-time 5 "http://$(cat address):8200/report/$number" | jq -r '.what // empty')
      if [ "$got" = "$what" ]; then good=$((good + 1)); elif [ -z "$got" ]; then lost=$((lost + 1)); else wrong=$((wrong + 1)); fi
    done < numbers.txt
    closed=$(awk '$1 == "x" {if (!a) a = $3; next} a {if ($3 - a > m) m = $3 - a; a = 0} END {print m + 0}' numbers.txt)
    first=$(awk '$1 == "x" {print $3; exit}' numbers.txt); echo "$good reports are there, $lost are lost, $wrong numbers now belong to somebody else; closed for $closed s${first:+}" ;;
  *) echo "start | stop | check" >&2; exit 2 ;;
esac
```

"Numbers now belong to somebody else": what is that? If report 312 is lost and the restored desk hands out number 312 again, two shops have the same number for two different faults. **That is worse than a lost report**, because nobody notices it. The solution comes in part 5. Think about it beforehand.

## Part 5. The recovery

**Task.** `recover.sh`, as in lesson 2, but for this service. With one difference: here you choose **what** is to be brought back.

Save this as `recover.sh`:

```bash
#!/usr/bin/env bash
# file: recover.sh
# Usage: recover.sh machine NEW-NAME [SNAPSHOT]     a new machine from code and vault
#        recover.sh reports [SNAPSHOT]              only bring back missing or changed reports, the desk stays open
#        recover.sh photos [SNAPSHOT]               only missing or changed photos
#        recover.sh list                            which snapshots are there?
set -euo pipefail
cd "$(dirname "$0")"; what=${1:-list} start=$(date +%s)
export RESTIC_REPOSITORY=${STORE:-vault/store} RESTIC_PASSWORD_FILE=secrets/passphrase
in_() { local m=$1; shift; sudo ./fresh.sh run "$m" "$@"; }
room=$(mktemp -d /var/tmp/recover.XXXXXX); trap 'sudo rm -rf "$room"' EXIT
pick() { if [ -n "${1:-}" ]; then echo "$1"; else restic snapshots --no-lock --json --tag normal | jq -r 'max_by(.time).short_id'; fi; }
unpack() { restic restore --no-lock --quiet "$1" --target "$room" "${@:2}" 2>&1 | grep -vE 'Summary|Lchown|ignoring|Fatal: There were|^$' || true; }
case $what in
  list) restic snapshots --no-lock --json | jq -r '.[] | "\(.short_id)  \(.time[0:19])  \(.tags[0])"' ;;
  machine)
    new=${2:?name}; id=$(pick "${3:-}"); old=$(cat address)
    if curl -s -o /dev/null --max-time 3 "http://$old:8200/health" && [ "${SURE:-}" != yes ]; then echo "the old one still answers at $old. SURE=yes, if that is right" >&2; exit 1; fi
    unpack "$id"; db=$room/srv/backup/work/desk.db; [ "$(sqlite3 "$db" 'PRAGMA integrity_check')" = ok ] || { echo "the database in $id is damaged" >&2; exit 1; }
    # Numbers that were promised after the backup must not be given to somebody else: leave a gap of 1000
    sqlite3 "$db" "UPDATE sqlite_sequence SET seq = seq + 1000 WHERE name = 'report'"
    sudo ./fresh.sh new "$new" repo > /dev/null; in_ "$new" bash /repo/setup.sh "$new"
    sudo tar -C "$room" -c srv/backup/work/desk.db srv/desk/photos etc/desk | in_ "$new" tar -x -C / --no-same-owner
    in_ "$new" sh -c 'rm -f /srv/desk/desk.db*; mv /srv/backup/work/desk.db /srv/desk/; chown -R desk:desk /srv/desk; chown root:desk /etc/desk /etc/desk/desk.json; chmod 755 /etc/desk; chmod 640 /etc/desk/desk.json; umask 077; cat > /etc/desk-backup/passphrase' < secrets/passphrase
    # The new machine goes on with the OLD store. Otherwise it would begin one of its own, and three years of history would end here
    sudo tar -C "$RESTIC_REPOSITORY" --exclude=./locks -c . | in_ "$new" sh -c 'mkdir -p -m 700 /srv/backup/store/locks; tar -x -C /srv/backup/store --no-same-owner'
    in_ "$new" systemctl enable -q --now desk; address=$(sudo ./fresh.sh address "$new"); sleep 1
    n=$(curl -s --retry 10 --retry-connrefused --retry-delay 1 "http://$address:8200/health" | jq .reports); [ "${n:-0}" -ge "$(sqlite3 "$db" 'SELECT count(*) FROM report')" ] || { echo "the new one has only ${n:-no} reports. NOT switched over" >&2; exit 1; }
    echo "$address" > address; echo "$new" > current; in_ "$new" systemctl enable -q --now desk-backup.timer
    echo "$new works with $n reports from snapshot $id, after $(( $(date +%s) - start )) s" ;;
  reports)
    id=$(pick "${2:-}"); unpack "$id" --include /srv/backup/work/desk.db; now=$(cat current)
    in_ "$now" sh -c 'cat > /srv/desk/from-backup.db; chown desk:desk /srv/desk/from-backup.db' < "$room/srv/backup/work/desk.db"
    in_ "$now" runuser -u desk -- sqlite3 /srv/desk/desk.db ".timeout 5000" "ATTACH '/srv/desk/from-backup.db' AS b; BEGIN IMMEDIATE;
      SELECT 'missing: ' || count(*) FROM b.report WHERE id NOT IN (SELECT id FROM main.report); SELECT 'changed: ' || count(*) FROM b.report o JOIN main.report n USING (id) WHERE o.what <> n.what OR o.shop <> n.shop;
      INSERT OR REPLACE INTO main.report SELECT o.* FROM b.report o LEFT JOIN main.report n USING (id) WHERE n.id IS NULL OR o.what <> n.what OR o.shop <> n.shop; COMMIT;"
    in_ "$now" rm /srv/desk/from-backup.db; echo "reports from $id are back, after $(( $(date +%s) - start )) s" ;;
  photos)
    id=$(pick "${2:-}"); unpack "$id" --include /srv/desk/photos; now=$(cat current)
    sudo tar -C "$room/srv/desk/photos" -c . | in_ "$now" sh -c 'rm -rf /srv/desk/back; mkdir /srv/desk/back; tar -x -C /srv/desk/back --no-same-owner; rsync -rc --out-format=%n /srv/desk/back/ /srv/desk/photos/ | grep -c jpg; rm -rf /srv/desk/back; chown -R desk:desk /srv/desk/photos' | sed 's/$/ photos were missing or changed/'
    echo "photos from $id are back, after $(( $(date +%s) - start )) s" ;;
  *) sed -n '3,6s/^# //p' "$0" >&2; exit 2 ;;
esac
```

**The gap of 1000.** After the recovery the numbers jump from 340 to 1341. That looks strange, and it is on purpose: no number that was promised in the last minutes can now mean something else. If somebody asks for report 352, he gets an honest "not here", and reports again. Such a small line can only be thought of by somebody who has asked himself: **what does the person on the other side hold in his hand?**

**The store moves, too.** I had forgotten that at first. The first card was solved in 20 seconds, everybody was happy, and the new machine began a store of its own at its first backup. The vault fetched it into the same folder. From then on **nothing could be read any more**: two stores with two keys, mixed together. Card 2 failed, and with it every card after that. Only the second disaster showed what I had done wrong in repairing the first one. So now the new machine gets the old store from the vault, and `fetch.sh` compares the file `config` before it takes anything. (In real life your vault keeps a copy of its own store as well.)

```console
$ shellcheck -e SC2024 shops.sh recover.sh; chmod +x shops.sh recover.sh; (umask 077; key > secrets/shopkey); ./recover.sh list
2a858d4b  2026-12-31T19:10:58  normal
```

## Part 6. The six envelopes

Print them out, put them into envelopes, and let somebody else open them. If you are alone, let the machine choose. **Do not read the cards while you work.** (Today you may, because you have to save them.)

Save this as `cards/play.sh`:

```bash
#!/usr/bin/env bash
# file: cards/play.sh      Plays one disaster.   Usage: cards/play.sh NUMBER | random        ONLY on the practice desk
set -uo pipefail
cd "$(dirname "$0")/.." || exit; m=$(cat current); in_() { sudo ./fresh.sh run "$m" "$@" > /dev/null 2>&1; }
card=${1:?number}; [ "$card" != random ] || card=$((RANDOM % 6 + 1))
case $card in
  1) sudo ./fresh.sh end "$m" > /dev/null ;;                                                                                     # the machine is gone
  2) in_ sh -c 'cd /srv/desk/photos && ls | shuf -n 40 | xargs rm' ;;                                # somebody tidied up
  3) in_ runuser -u desk -- sqlite3 /srv/desk/desk.db ".timeout 5000" "UPDATE report SET what = 'done', shop = 'all' WHERE id <= 300" ;;   # the forgotten WHERE
  4) in_ sh -c 'systemctl stop desk-backup.timer; head -c 20000 /dev/urandom > /srv/desk/desk.db; rm -f /srv/desk/desk.db-*; systemctl restart desk' ;;   # the disk writes rubbish
  5) in_ sh -c 'systemctl stop desk; rm -rf /srv/backup/store/snapshots/* /srv/backup/store/data/*; for f in /srv/desk/photos/* /srv/desk/desk.db; do openssl enc -aes-256-ctr -pbkdf2 -pass pass:evil -in "$f" -out "$f.locked"; rm "$f"; done' ;;   # the attacker, and he knows the store
  6) in_ sh -c 'echo wrong > /etc/desk-backup/passphrase; systemctl start desk-backup' ;;                                        # nothing is broken. Yet
  *) echo "1 to 6, or random" >&2; exit 2 ;;
esac
date +%s > cards/started; echo "It has happened. The clock is running."
```

Now the first one. A fresh backup, the shops at work, card 1:

```console
$ shellcheck -e SC2016 cards/play.sh; chmod +x cards/play.sh; before() { sudo ./fresh.sh run "$(cat current)" systemctl start desk-backup; ./fetch.sh "$(cat address)" | grep -v '^ok'; ./shops.sh start; sleep "${1:-6}"; }; before; ./cards/play.sh 1
the shops are reporting
It has happened. The clock is running.
```

**What do you do?** Not start typing. Three questions first, each time:

| Question | How |
|---|---|
| 1. What do I **see**? | `curl .../health`, `systemctl status`, `fetch.sh` |
| 2. What is **still good**? Do not break that! | keep the damaged thing, do not repair it in place |
| 3. What is the **smallest** way back that helps? | photo, report, database, machine: in this order |

```console
$ curl -sS --max-time 3 "http://$(cat address):8200/health" 2>&1 | cut -c1-80; ./recover.sh machine desk2; sleep 3; ./shops.sh stop; ./shops.sh check
curl: (7) Failed to connect to 10.20.200.2 port 8200 after 3 ms: Couldn't connec
desk2 works with 302 reports from snapshot a7281a31, after 21 s
9 reports are there, 12 are lost, 0 numbers now belong to somebody else; closed for 24 s
```

The numbers that are lost were promised after the last backup. That is in the agreement: up to 15 minutes. And **none belongs to somebody else**. Card 2: somebody "tidied up". The desk goes on working, nobody notices anything, until a shop asks for its photo:

```console
$ before; ./cards/play.sh 2; sleep 2; ./recover.sh photos; ./shops.sh stop; ./shops.sh check; ./recover.sh photos | head -1
the shops are reporting
It has happened. The clock is running.
40 photos were missing or changed
photos from d8ac4c2d are back, after 1 s
18 reports are there, 0 are lost, 0 numbers now belong to somebody else; closed for 0 s
0 photos were missing or changed
```

Not one report was touched, the desk was not closed for a second. (Fewer than 40 came back? Then some of the deleted ones were taken after the last backup. For photos one day was agreed.) Card 3, the forgotten `WHERE`:

```console
$ before; ./cards/play.sh 3; sleep 2; curl -s "http://$(cat address):8200/report/7"; ./recover.sh reports; curl -s "http://$(cat address):8200/report/7"; ./shops.sh stop; ./shops.sh check
the shops are reporting
It has happened. The clock is running.
{"id": 7, "shop": "all", "what": "done", "photo": true}
missing: 0
changed: 300
reports from 7da01fbe are back, after 1 s
{"id": 7, "shop": "Bo", "what": "fault-7", "photo": true}
18 reports are there, 0 are lost, 0 numbers now belong to somebody else; closed for 0 s
```

Card 4 is nasty. The file of the database is full of rubbish, and in addition somebody has stopped the timer:

```console
$ before; ./cards/play.sh 4; sleep 3; curl -sS --max-time 3 "http://$(cat address):8200/health" 2>&1 | cut -c1-80; sudo ./fresh.sh run desk2 journalctl -u desk -o cat --no-pager | grep -m1 -i 'databaseerror'
the shops are reporting
It has happened. The clock is running.
curl: (7) Failed to connect to 10.20.200.2 port 8200 after 0 ms: Couldn't connec
sqlite3.DatabaseError: file is not a database
$ sudo ./fresh.sh run desk2 sh -c 'mkdir -p /srv/evidence; cp -a /srv/desk/desk.db /srv/evidence/'; SURE=yes ./recover.sh machine desk3; sleep 3; ./shops.sh stop; ./shops.sh check; sudo ./fresh.sh end desk2
desk3 works with 345 reports from snapshot da62224d, after 16 s
7 reports are there, 12 are lost, 0 numbers now belong to somebody else; closed for 19 s
desk2 is gone
```

Why a new machine and not only a new file? Because the disk wrote rubbish. **You do not trust a disk that has lied once.** And we kept the damaged file: perhaps somebody can still get the last reports out of it.

Card 5, the neighbours. He is root, he knows the backup, and he has destroyed the store on the server first:

```console
$ before; ./cards/play.sh 5; sleep 1; MAX_AGE=35 ./fetch.sh "$(cat address)"
the shops are reporting
It has happened. The clock is running.
ok    the newest good backup is 0 minutes old
ok    0 KB are new
ok    a random tenth was read and is right
$ ./recover.sh machine desk4; sleep 3; ./shops.sh stop; ./shops.sh check; sudo ./fresh.sh end desk3
desk4 works with 352 reports from snapshot 4b57042c, after 22 s
6 reports are there, 12 are lost, 0 numbers now belong to somebody else; closed for 32 s
desk3 is gone
```

The vault visited the server **after** the attack, and it lost nothing. It does not take a deletion with it. (And the infected machine is **not** repaired. It is taken off the network, kept for the investigation, and replaced.)

Card 6 is the quietest one. Nothing is broken, the shops notice nothing, everything is green:

```console
$ before 2; ./cards/play.sh 6; ./shops.sh stop; curl -s "http://$(cat address):8200/health"; MAX_AGE=-1 ./fetch.sh "$(cat address)" | head -1; sudo ./fresh.sh run desk4 journalctl -u desk-backup -o cat --no-pager | grep -m1 -iE 'wrong password|fatal'
the shops are reporting
It has happened. The clock is running.
{"name": "desk", "reports": 364, "last": 3364}
BAD   the newest good backup is 0 minutes old
Fatal: wrong password or no key found
```

(So that you do not have to wait for half an hour, we have told the vault here to be impatient: `MAX_AGE=-1`.) If the vault did not ask **how old** the last good backup is, you would find out about this one only with the next card 1.

```console
$ sudo ./fresh.sh run desk4 sh -c 'umask 077; cat > /etc/desk-backup/passphrase' < secrets/passphrase; sudo ./fresh.sh run desk4 systemctl start desk-backup; ./fetch.sh "$(cat address)"
ok    the newest good backup is 0 minutes old
ok    32 KB are new
ok    a random tenth was read and is right
```

**Play them again next week, with `random`, and let somebody hold the stopwatch.** On the day on which you no longer have to look up anything, you are ready.

## Part 7. The proof, and a case of your own

**The proof.** One page for the board and the insurance company:

Save this as `PROOF.md`:

```text
# Help desk: can we bring it back?                                 Tested on 31 December 2026 by Ama Kamara, witness: Sorie Kanu

| Disaster | Agreed: lost / closed | Measured: lost / closed | Met? |
|---|---|---|---|
| machine gone | 15 min / 4 h | ______ / ______ | |
| photos deleted | 1 day / 1 day | | |
| reports overwritten | 15 min / 4 h | | |
| disk damaged | 15 min / 4 h | | |
| attacker with all rights | 15 min / 4 h | | |
| backup fails in silence | noticed after at most 35 min | | |

## What this proof does NOT say
- The second machine stood in the same room. If the building burns, we first need a computer: +2 hours, or +1 day on a Sunday.
- The vault stands in Freetown, one copy. If it burns on the same day as Bo, everything is gone.
- We tested with 340 reports. With 50,000 the recovery takes longer. Estimated 10 minutes, NOT measured.
- Reports from the last 15 minutes can be lost. Mrs Conteh knows it and agreed.
- An attacker who sits in the VAULT was not tested.

Next test: 31 March 2027, by Musa Koroma, without the help of Ama Kamara.
```

The second half is the more valuable one. An insurance expert does not believe a paper without gaps.

**Your own case.** The savings club of the market women in Kenema, 600 members, keeps its book with a program on one laptop. Every Tuesday and Friday money is paid in, about 200 entries each time. The laptop belongs to the treasurer. There is a mobile phone network, no fixed line. The club has 400,000 Leones a year for "computer things".

> "Two years ago a member claimed that she had paid in and it was not in the book. We could not prove anything. We paid. Never again."

Hand in, within five hours:

1. `club/AGREEMENT.md`: RPO and RTO, **with the days of the week**. When does it hurt, when does it not?
2. `club/save.sh`: the book is a file `book.csv`, it only ever grows. Save it so that afterwards **it can be proven that nobody changed an old line**, not even the treasurer. Onto a USB stick, and as a text message to the chairwoman.
3. `club/verify.sh`: finds the first line that was changed, and tests
4. a page for the treasurer, who is 61 years old and has never seen a command line

*Hint for 2: a checksum of the whole file proves that it is unchanged. How do you prove it for each line, and that none is missing in the middle? Think of a chain. A text message has 160 characters.*

## Solution

**The agreement.** The point is the days of the week: on Tuesday at four in the afternoon, in the middle of paying in, **nothing** may be lost, because the women are standing there with the money and a receipt. On Thursday the laptop may be broken all day. So: save **at the end of each pay day before anybody goes home**, and a paper list runs along while they pay in. RPO: zero from the end of the pay day. RTO: until the next pay day, three days. That is comfortable, and it costs nothing.

**The chain.** Each line gets a seal that is calculated from the line **and the seal before it**. Whoever changes line 20 would have to calculate all the seals from 20 on anew, and the last one would be different from the one in the text message on the chairwoman's phone.

Save this as `club/save.sh`:

```bash
#!/usr/bin/env bash
# file: club/save.sh
# Seals the book, saves it onto the stick, and prints the text message for the chairwoman.   Usage: save.sh BOOK STICK
set -euo pipefail
export LC_ALL=C.UTF-8
book=${1:?"usage: save.sh BOOK STICK"} stick=${2:?"where is the stick?"}
here=$(cd "$(dirname "$0")" && pwd)
[ -s "$book" ] || { echo "The book is empty or not there. STOP. Please call Ama." >&2; exit 1; }
[ -e "$stick/KFL-CLUB" ] || { echo "This is not the club's stick. Please plug in the blue stick." >&2; exit 1; }
old=$(find "$stick" -maxdepth 1 -name 'book-*.sealed' | sort | tail -1)
sealed=$(mktemp); trap 'rm -f "$sealed"' EXIT
seal="club" n=0
while IFS= read -r line || [ -n "$line" ]; do n=$((n + 1)); seal=$(printf '%s|%s' "$seal" "$line" | sha256sum | cut -c1-16); printf '%s %s\n' "$seal" "$line"; done < "$book" > "$sealed"
if [ -n "$old" ]; then      # everything that was sealed last time must still be there, unchanged
  lines=$(wc -l < "$old"); [ "$n" -ge "$lines" ] || { echo "There are FEWER lines than last time ($n, it was $lines). STOP. Please call Ama." >&2; exit 1; }
  if ! head -n "$lines" "$sealed" | cmp -s - "$old"; then echo "An old line was changed: $(bash "$here/verify.sh" "$book" "$old" | head -1) STOP. Please call Ama." >&2; exit 1; fi; fi
target=$stick/book-$(date +%Y%m%d-%H%M%S).sealed; cp "$sealed" "$target.part"; sync "$target.part"; cmp -s "$sealed" "$target.part" || { echo "The stick is damaged. Please take the second one." >&2; exit 1; }
mv "$target.part" "$target"
sum=$(awk -F ';' '{s += $NF} END {printf "%d", s}' "$book")
echo "Everything is saved. Please send this message to the chairwoman:"; echo; echo "CLUB $(date +%d.%m.%Y) lines $n sum $sum seal $seal"
```

Save this as `club/verify.sh`:

```bash
#!/usr/bin/env bash
# file: club/verify.sh
# Is the book still the same?   Usage: verify.sh BOOK SEALED-FILE        or: verify.sh BOOK LINES SEAL   (from a text message)
set -euo pipefail
export LC_ALL=C.UTF-8
book=${1:?book} a=${2:?"sealed file, or number of lines"} want=${3:-}
seal="club" n=0
while IFS= read -r line || [ -n "$line" ]; do
  n=$((n + 1)); seal=$(printf '%s|%s' "$seal" "$line" | sha256sum | cut -c1-16)
  if [ -n "$want" ]; then if [ "$n" = "$a" ]; then if [ "$seal" = "$want" ]; then echo "The first $n lines are exactly as they were when the message was sent."; exit 0; else echo "NOT the same: something in lines 1 to $n was changed after the message."; exit 1; fi; fi
  else then_=$(sed -n "${n}p" "$a"); [ -n "$then_" ] || break; if [ "${then_%% *}" != "$seal" ]; then echo "line $n was: '${then_#* }' and is now: '$line'."; exit 1; fi; fi
done < "$book"
if [ -n "$want" ]; then echo "NOT the same: the book has only $n lines, the message speaks of $a."; exit 1; fi
if [ "$n" -lt "$(wc -l < "$a")" ]; then echo "lines are missing at the end: $n, it was $(wc -l < "$a")."; exit 1; fi
echo "Unchanged."
```

```console
$ shellcheck club/save.sh club/verify.sh; mkdir -p /tmp/stick && touch /tmp/stick/KFL-CLUB; for i in $(seq 40); do echo "2026-12-29;member $((i % 7 + 100));$((i * 50))"; done > club/book.csv; bash club/save.sh club/book.csv /tmp/stick | tee club/message.txt; sleep 1
Everything is saved. Please send this message to the chairwoman:

CLUB 31.12.2026 lines 40 sum 41000 seal fa0f0a72a5bb0132
$ for i in 1 2 3; do echo "2027-01-01;member 10$i;500"; done >> club/book.csv; bash club/save.sh club/book.csv /tmp/stick | tail -1
CLUB 31.12.2026 lines 43 sum 42500 seal e68d08c3a258a024
$ cp club/book.csv /tmp/honest.csv; sed -i '20s/;[0-9]*$/;100/' club/book.csv; bash club/save.sh club/book.csv /tmp/stick   # fails
An old line was changed: line 20 was: '2026-12-29;member 106;1000' and is now: '2026-12-29;member 106;100'. STOP. Please call Ama.
$ read -r _ _ _ lines _ _ _ seal < <(tail -1 club/message.txt); bash club/verify.sh club/book.csv "$lines" "$seal"; bash club/verify.sh /tmp/honest.csv "$lines" "$seal"; sed '12d' /tmp/honest.csv > club/book.csv; bash club/verify.sh club/book.csv "$lines" "$seal"; cp /tmp/honest.csv club/book.csv
NOT the same: something in lines 1 to 40 was changed after the message.
The first 40 lines are exactly as they were when the message was sent.
NOT the same: something in lines 1 to 40 was changed after the message.
```

A changed amount and a line that was taken out: both are found with nothing but **one text message**. Next time somebody says "I paid in", you can prove who is right, and nobody has to believe the treasurer. **That protects her most of all.**

**The page for the treasurer** has four lines and one picture:

> 1. When the last woman has paid: plug in the **blue** stick.
> 2. Double-click on **"Save the book"**. Wait until it says **"Everything is saved"**.
> 3. Copy the message into your phone, and send it to Mrs Lahai. She answers "OK".
> 4. Pull out the stick, and give it to **Mrs Lahai**, not into your bag with the laptop.
>
> If it says **STOP**: do not touch anything any more, and call Ama, 076 000 000. You have not broken anything.

**Compare with yours.** Did you ask when it hurts? Do stick and laptop travel in the same bag? Does your seal find a line that is **missing in the middle**? And would your own grandmother understand the page?

## Hand in

```console
$ ./shops.sh stop; sudo ./fresh.sh end desk4; rm -rf vault numbers.txt STOP address current cards/started /tmp/stick /tmp/honest.csv club/message.txt; sudo ls /var/lib/machines
desk4 is gone
fresh
$ printf '%s\n' 'secrets/' 'vault/' 'numbers.txt' 'club/book.csv' > .gitignore; printf '%s\n' '# Help desk: recoverable, and proven' '' '- `AGREEMENT.md`: what was agreed, `PROOF.md`: what was measured, and the gaps' '- `repo/`: the service, its backup, the building of the machine' '- `fetch.sh`: the vault fetches, and looks for four quiet faults' '- `recover.sh`: machine, reports or photos' '- `cards/play.sh`: six disasters' '- `club/`: a book that nobody can change unnoticed' > README.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"; git add -A && git commit -qm "Game day: six disasters, measured; the savings club" && git ls-files
.gitignore
AGREEMENT.md
PROOF.md
README.md
cards/play.sh
club/save.sh
club/verify.sh
fetch.sh
fresh.sh
recover.sh
repo/desk-backup
repo/desk.py
repo/setup.sh
repo/vault.pub
shops.sh
```

Fill in `PROOF.md` with **your** numbers. This is piece 27 of your portfolio.

**Will you pass?**

| Question | Points |
|---|---|
| All six cards: played, solved by the smallest way, times noted? | 30 |
| Does the store in the vault survive card 5, and can you explain why? | 15 |
| Does the vault notice the four quiet faults, each one shown? | 15 |
| `PROOF.md`: measured numbers and at least four honest gaps? | 20 |
| Savings club: agreement with days of the week, chain, tests, a page for the treasurer? | 20 |

## Common mistakes

| You see | Why | Do |
|---|---|---|
| the newest reports are missing | only `desk.db` was copied, not the `-wal` | `.backup` |
| a number means two reports | the counter was brought back as well | leave a gap |
| the vault is empty after an attack | `rsync --delete` | never `--delete`, `--ignore-existing` |
| `repository is already locked` | an aborted run, or copied locks | `restic unlock`, `--no-lock` for reading |
| the restored files belong to nobody | user numbers differ on the new machine | set the owner after unpacking |
| "It worked in the test", and in earnest it does not | always the same person tested, always with the same card | `random`, and somebody else |

## Go deeper

**Push or fetch?** If the server pushes, an attacker on the server has a key to the vault. If the vault fetches, an attacker in the vault has a key to all servers. So the vault runs **nothing else**: no web, no mail, no users, and every update on the day it appears.

**How often to practise?** A good rule: as often as your team changes. A new colleague is a reason for a game day.

**The chain has a famous relative.** Git connects its commits in the same way, and so does every blockchain. You now know the idea without the noise: a seal over the content **and the seal before it**, and the last one with somebody else.

## Check yourself

1. Why are there different numbers in the agreement for reports and photos?
2. What does `desk-backup` do if there are suddenly fewer reports, and why does it save all the same?
3. Why does the copy in the vault survive although the server's store was emptied?
4. What are the four quiet faults?
5. Why does the counter jump by 1000 after a recovery?
6. Card 4: why a new machine and not only a new database file?
7. What is written in the second half of a good proof?
8. How does the chain find a line that was removed in the middle?

**Answers.** 1: a lost one costs differently, and so does saving (part 1). 2: marks it, reports a failure, does not tidy up; needed for the investigation (part 3). 3: the vault only takes what it does not have yet, and never deletes (part 3). 4: too old, suddenly too large, suspicious, not readable (part 3). 5: promised numbers must not mean something else (part 5). 6: a disk that wrote rubbish once will do it again (part 6). 7: what was not tested, and what can be lost (part 7). 8: each seal contains the one before it, so from there on all are different (part 7).

## Quick reference

| I want | Borg | Restic |
|---|---|---|
| new store | `borg init -e repokey-blake2 S` | `restic -r S init` |
| save | `borg create S::NAME FOLDER` | `restic -r S backup FOLDER` |
| list | `borg list S` | `restic -r S snapshots` |
| bring back | `borg extract S::NAME path` | `restic -r S restore ID --target T --include path` |
| one file to the screen | `borg extract --stdout S::NAME path` | `restic -r S dump ID path` |
| tidy up | `borg prune`, `borg compact` | `restic forget --keep-... --prune` |
| read everything | `borg check --verify-data S` | `restic check --read-data` |

## Workplace note

After the game day, invite everybody who took part, and ask three questions: What went well? What surprised us? What do we change until next time? **Nobody asks: whose fault was it?** The moment in which somebody is blamed is the last moment in which he tells you the truth. And you need the truth more than anything else, because the seventh envelope is written by life, and it does not come on a Thursday.
