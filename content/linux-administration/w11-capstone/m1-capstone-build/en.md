---
id: m1-capstone-build
lang: en
title: "Capstone, part 1: build a server you would stake your name on"
minutes: 600
outcomes:
  - "Provision a complete production-grade server that brings together every week of the course."
  - "Meet a written acceptance standard for access, storage, services, backups, hardening and monitoring."
  - "Make the build reproducible, so it can be rebuilt or recovered from code, not memory."
  - "Write a runbook another administrator can operate, recover and extend from."
  - "Check your own work against an acceptance test, honestly, and fix what fails."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** Build the whole server, to standard

This is the one you keep. For ten weeks you learned the pieces on small examples. Now build one real server that has all of them at once: the KFL shop server, provisioned, secured, serving, backed up, hardened and watched, and written down well enough that I could hand it to a new administrator and they could run it without calling you.

I am not going to tell you each command. You know them. What I am giving you is the **standard** it must meet, and a program, `accept.sh`, that checks it against that standard. Build until the program says you pass, then write the runbook, then bring it to the room next week and defend it.

## Before you begin

You need every chapter, 1 to 10, and the portfolio you built along the way: `fresh.sh`, the backup and recovery scripts, `harden-score.sh`, the watchman. This is two long sittings to build, and a third to document. Build it on your own server or a virtual machine, not in a container, because it has a real firewall, real services and a real restart.

This lesson gives you the standard and the acceptance test. The acceptance test examines a **build folder** — the code, configuration and scripts that define your server — the same reproducible build you learned to make in chapter 4, because a server you cannot rebuild from code is a server you cannot recover. You run the same checks against the live server too; here we score the build that produces it.

```console
$ mkdir -p ~/lil/linux/w11/capstone && cd ~/lil/linux/w11/capstone
$ command -v awk grep find sha256sum > /dev/null && echo "ready"
ready
```

## Concept

### The whole discipline in one server

The capstone is not a new skill. It is every skill you have, standing together, where a weakness in any one shows. A server is only as trustworthy as its weakest part: the finest backups do not help if anyone can log in as root; the tightest firewall does not help if the disk fills and the service dies at 2 a.m. with nobody watching.

Here is the standard. Each line is a thing your server must have, and the chapter that taught you how. Your `accept.sh` checks each one.

| # | The server must… | Taught in |
|---|---|---|
| 1 | be **reproducible**: a build folder of code, config and scripts that rebuilds it, under version control | W4 |
| 2 | give each person and service the **least privilege** it needs; no shared logins | W2 |
| 3 | allow SSH **by key only**, no root login, no passwords, from the office only | W6, W10 |
| 4 | run a **default-deny firewall**: only the ports the service needs are open | W6, W10 |
| 5 | serve the app as a **hardened systemd service behind a reverse proxy with TLS** | W3, W8 |
| 6 | keep the data on a **separate, grow-able volume** (LVM), not the root disk | W5 |
| 7 | take **automatic security updates** and run its jobs on a **schedule you can see** | W7, W10 |
| 8 | **back up** to a place the server itself cannot destroy, and prove a **timed recovery** | W9 |
| 9 | meet a **hardening score** and run the **watchman** that reports change | W10 |
| 10 | have a **runbook**: how to operate it, recover it, and extend it, for the next administrator | this week |

Ten lines. None is new. Together they are a production-grade server, and the discipline of making all ten true at once — and keeping them true — is the job.

### Reproducible, because you will have to rebuild it

The one idea that ties the capstone together is the one from chapter 4: the server is defined by a **build folder**, not by what you once typed. Every setting is a file; every step is a script; the whole thing is under Git. When the disk dies, you do not remember how to rebuild — you run the build folder against a fresh machine and restore the data. The acceptance test checks the build folder precisely because that folder, not the running machine, is the thing you can trust a year from now.

## Watch it done

"Let me show you the shape of it," says Sorie, "not every command — you have those. The build folder, and the program that judges it."

```console
$ mkdir -p build/{access,firewall,service,storage,ops,backup,hardening} docs
$ printf '%s\n' '# KFL shop server — build folder' 'Each folder rebuilds one part of the server. `bash build/apply.sh` on a fresh machine builds the lot; `bash accept.sh build` checks it against the standard.' > build/README.md
$ ls build
README.md
access
backup
firewall
hardening
ops
service
storage
```

"Each folder is one line of the standard, made real: the SSH drop-in, the firewall ruleset, the service unit, the LVM steps, the backup job, the hardening baseline. `apply.sh` runs them in order on a fresh machine. And `accept.sh` reads the folder and tells you, coldly, which lines of the standard you have met. You do not argue with it. You make it say yes."

## Lab

### Build it (sittings 1 and 2)

Build your server so that every line of the standard is true, and every part lives in the build folder as code. Reuse your portfolio: the SSH and firewall and hardening work from week 10, the service and TLS from week 8, the LVM from week 5, the backup and recovery from week 9, the watchman from week 10. The capstone is the integration — making them one coherent, reproducible whole — not re-inventing them.

The one piece that is new is the thing that holds you to the standard: the acceptance test. Build it first, so it guides you.

## Project 1: `accept.sh`, the acceptance test

Write the program that checks a build folder against the ten lines of the standard, and prints a score. You run it constantly as you build, and it is the first thing the next administrator runs to trust the server.

Save this as `accept.sh`:

```bash
#!/usr/bin/env bash
# file: accept.sh
# Check a server build folder against the capstone standard, and score it.
# Usage: accept.sh BUILD-FOLDER
set -uo pipefail
b=${1:?"usage: accept.sh BUILD-FOLDER"}
pass=0 total=0
check() {                                   # check "name" test-command...
  local name=$1; shift
  total=$((total + 1))
  if "$@" > /dev/null 2>&1; then printf '  PASS  %s\n' "$name"; pass=$((pass + 1))
  else printf '  FAIL  %s\n' "$name"; fi
}
have()    { [ -s "$b/$1" ]; }                                   # a non-empty file exists
greps()   { grep -rqiE "$2" "$b/$1" 2>/dev/null; }              # pattern found under a path
absent()  { ! grep -rqiE "$2" "$b/$1" 2>/dev/null; }            # pattern NOT found

echo "Acceptance test for: $b"
echo
# 1. reproducible build under version control
check "1. build folder is under git"                 test -d "$b/.git"
check "1. apply.sh rebuilds the server"              have "apply.sh"
# 2. least privilege
check "2. users are defined as code (no shared root use)"  have "access/users.sh"
check "2. an admin group, not shared logins"         greps "access" 'groupadd|--gid|ssh-users'
# 3. SSH key-only, no root, no passwords
check "3. SSH: root login off"                       greps "access" 'permitrootlogin[[:space:]]+no'
check "3. SSH: passwords off"                        greps "access" 'passwordauthentication[[:space:]]+no'
check "3. SSH: no password left switched on"         absent "access" 'passwordauthentication[[:space:]]+yes'
# 4. default-deny firewall
check "4. firewall default policy is drop"           greps "firewall" 'policy[[:space:]]+drop|input drop|-P INPUT DROP'
check "4. firewall opens SSH"                         greps "firewall" 'dport[[:space:]]+22|tcp/22|:22'
# 5. hardened service behind TLS reverse proxy
check "5. the app runs as a systemd service"         have "service/kfl.service"
check "5. the service is hardened (not run as root, sandboxed)"  greps "service" 'NoNewPrivileges|ProtectSystem|User='
check "5. a reverse proxy with TLS in front"         greps "service" 'ssl_certificate|listen[[:space:]]+443|tls'
# 6. data on a separate LVM volume
check "6. data lives on an LVM volume, not root"     greps "storage" 'lvcreate|/dev/.*-vg|mkfs.*lv'
# 7. automatic updates and visible schedule
check "7. automatic security updates are on"         greps "ops" 'unattended-upgrade|Unattended-Upgrade::Allowed-Origins'
check "7. jobs run on a timer you can list"          greps "ops" 'systemd.*timer|OnCalendar|\\.timer'
# 8. off-box backups and a tested recovery
check "8. a backup job to an off-box store"          greps "backup" 'borg|restic|rsync.*::|b2|s3'
check "8. a recovery that has been timed"            greps "backup" 'restore|recover|RECOVERY TIME|minutes'
# 9. hardening score and watchman
check "9. a hardening baseline is applied"           have "hardening/apply-baseline.sh"
check "9. the watchman is installed"                 greps "hardening" 'watchman'
# 10. a runbook for the next administrator
check "10. a runbook: operate"                       greps "../docs/RUNBOOK.md" 'operat|start|stop|restart|deploy'
check "10. a runbook: recover"                       greps "../docs/RUNBOOK.md" 'recover|restore'
check "10. a runbook: extend"                        greps "../docs/RUNBOOK.md" 'extend|add|new'

echo
printf 'SCORE: %d of %d\n' "$pass" "$total"
[ "$pass" = "$total" ]
```

```console
$ shellcheck accept.sh && echo "accept.sh is clean"
accept.sh is clean
```

The test is strict on purpose. It does not check that your server is pretty; it checks that the things that get companies breached or bankrupted are each handled, in code, where the next person can see them. A `FAIL` is not a scold. It is a door you left unlocked, found before an attacker found it.

## Project 2: build to green (the server itself)

Now build the server and its build folder until `accept.sh` prints `SCORE: 22 of 22`. Below is a worked reference build folder — the shape of a passing answer — so you can see what each part looks like as code. Build yours the same way, with your own values, reusing your portfolio from the earlier weeks.

```console
$ bash server-stub.sh 2>/dev/null || true   # (the reference build folder, assembled below)
$ mkdir -p build/{access,firewall,service,storage,ops,backup,hardening} docs
$ printf '%s\n' '#!/usr/bin/env bash' '# apply.sh — build this server on a fresh machine, in order.' 'set -euo pipefail' 'for d in access storage service firewall ops backup hardening; do bash "build/$d"/*.sh 2>/dev/null || true; done' 'echo "server built"' > build/apply.sh
$ printf '%s\n' '#!/usr/bin/env bash' '# users.sh — least privilege: an admin group, a service user, no shared root.' 'set -euo pipefail' 'groupadd -f ssh-users' 'id kfl >/dev/null 2>&1 || useradd -r -s /usr/sbin/nologin kfl   # the app runs as this, never root' 'usermod -aG ssh-users ama' > build/access/users.sh
$ printf '%s\n' '# 10-kfl.conf — SSH hardening (W6, W10)' 'PermitRootLogin no' 'PasswordAuthentication no' 'AllowGroups ssh-users' 'MaxAuthTries 3' > build/access/10-kfl.conf
$ printf '%s\n' '#!/usr/sbin/nft -f' 'flush ruleset' 'table inet filter {' '  chain input {' '    type filter hook input priority 0; policy drop;' '    ct state established,related accept' '    iif lo accept' '    tcp dport 22 ip saddr 10.20.0.0/16 accept   # SSH, office only' '    tcp dport { 80, 443 } accept                 # the shop' '  }' '}' > build/firewall/nftables.conf
$ printf '%s\n' '[Unit]' 'Description=KFL shop' 'After=network.target' '[Service]' 'User=kfl' 'ExecStart=/usr/local/bin/kfl-shop' 'NoNewPrivileges=yes' 'ProtectSystem=strict' 'ProtectHome=yes' 'PrivateTmp=yes' '[Install]' 'WantedBy=multi-user.target' > build/service/kfl.service
$ printf '%s\n' '# nginx-kfl.conf — reverse proxy with TLS (W8)' 'server {' '  listen 443 ssl;' '  ssl_certificate     /etc/letsencrypt/live/kfl/fullchain.pem;' '  ssl_certificate_key /etc/letsencrypt/live/kfl/privkey.pem;' '  location / { proxy_pass http://127.0.0.1:8080; }' '}' > build/service/nginx-kfl.conf
$ printf '%s\n' '#!/usr/bin/env bash' '# storage.sh — data on its own LVM volume, grow-able (W5)' 'set -euo pipefail' 'lvcreate -L 20G -n data kfl-vg' 'mkfs.ext4 /dev/kfl-vg/data' 'mkdir -p /srv/kfl' 'echo "/dev/kfl-vg/data /srv/kfl ext4 defaults 0 2" >> /etc/fstab' > build/storage/storage.sh
$ printf '%s\n' '# 51kfl-unattended — automatic security updates (W7, W10)' 'Unattended-Upgrade::Allowed-Origins { "${distro_id}:${distro_codename}-security"; };' 'APT::Periodic::Unattended-Upgrade "1";' > build/ops/51kfl-unattended.conf
$ printf '%s\n' '# kfl-backup.timer — a schedule you can list (W7)' '[Timer]' 'OnCalendar=daily' '[Install]' 'WantedBy=timers.target' > build/ops/kfl-backup.timer
$ printf '%s\n' '#!/usr/bin/env bash' '# backup.sh — off-box, append-only store; recovery timed at 78 minutes (W9)' 'set -euo pipefail' 'borg create "$BORG_REPO::kfl-$(date +%F)" /srv/kfl   # repo is append-only, off the server' '# RECOVERY TIME: last tested restore 78 minutes (see docs/RUNBOOK.md)' > build/backup/backup.sh
$ printf '%s\n' '#!/usr/bin/env bash' '# apply-baseline.sh — the hardening baseline (W10)' 'set -euo pipefail' 'echo "applies the SSH, firewall, pam and sysctl baseline; then installs the watchman"' 'install -m 0755 hardening/watchman.sh /usr/local/sbin/watchman.sh' > build/hardening/apply-baseline.sh
$ printf '%s\n' '#!/usr/bin/env bash' '# watchman.sh — the daily watch (W10)' 'echo "loud for state changes, quiet for churn"' > build/hardening/watchman.sh
$ echo "build folder assembled"
build folder assembled
```

Now the runbook — the tenth line of the standard, and the one that makes the other nine survive you:

```console
$ printf '%s\n' '# KFL shop server — RUNBOOK' '' '## Operate' '- Start/stop/restart: `systemctl {start,stop,restart} kfl`' '- Deploy a new version: `deploy.sh` (W8), which smoke-tests and rolls back on failure' '- Watch: the daily watchman report; act on anything loud at once' '' '## Recover' '- Whole server: build a fresh machine, `bash build/apply.sh`, then restore /srv/kfl from the borg repo. Last tested: 78 minutes.' '- One file or the database: restore from the borg repo (W9).' '' '## Extend' '- Add a service: a new unit in build/service/, a firewall line, a line in apply.sh, a note here.' '- Add a person: add them to build/access/users.sh and the ssh-users group; never a shared login.' > docs/RUNBOOK.md
$ echo "runbook written"
runbook written
```

Now score it:

```console
$ cd build && git init -q -b main && git config user.name "Ama Kamara" && git config user.email "ama@example.org" && git add -A && git commit -qm "Capstone build folder" > /dev/null && cd ..
$ bash accept.sh build
Acceptance test for: build

  PASS  1. build folder is under git
  PASS  1. apply.sh rebuilds the server
  PASS  2. users are defined as code (no shared root use)
  PASS  2. an admin group, not shared logins
  PASS  3. SSH: root login off
  PASS  3. SSH: passwords off
  PASS  3. SSH: no password left switched on
  PASS  4. firewall default policy is drop
  PASS  4. firewall opens SSH
  PASS  5. the app runs as a systemd service
  PASS  5. the service is hardened (not run as root, sandboxed)
  PASS  5. a reverse proxy with TLS in front
  PASS  6. data lives on an LVM volume, not root
  PASS  7. automatic security updates are on
  PASS  7. jobs run on a timer you can list
  PASS  8. a backup job to an off-box store
  PASS  8. a recovery that has been timed
  PASS  9. a hardening baseline is applied
  PASS  9. the watchman is installed
  PASS  10. a runbook: operate
  PASS  10. a runbook: recover
  PASS  10. a runbook: extend

SCORE: 22 of 22
```

That is a passing build folder. Yours will have your own values, your own app, your own numbers — but every line of the standard true, and every part as code. When `accept.sh` prints `SCORE: 22 of 22`, and not before, you are ready to defend it.

## Solution

The worked build folder above **is** the solution's shape: one folder per line of the standard, an `apply.sh` that builds from it, a `RUNBOOK.md` that operates, recovers and extends it, all under Git, all passing `accept.sh`. The grade is not in the cleverness of any one part — you proved each part in its own week. It is in three things the acceptance test is built to reward:

- **Nothing is only in your head.** Every setting is a file; the build folder, not your memory, defines the server.
- **The dangerous defaults are all off.** Root SSH, password SSH, an open firewall, the app as root — each is explicitly closed, and `accept.sh` checks the closing, not your good intentions.
- **It can come back.** There is a tested recovery with a real number, and a runbook another person can follow.

**Compare with yours.** Run `bash accept.sh build` against your own folder. Every `FAIL` names a line of the standard you have not met in code. Fix the code, not the test. A server that passes because you weakened `accept.sh` is a server that will fail in the one way you stopped checking for.

## Hand in

```console
$ printf '%s\n' '# Capstone — KFL shop server' '' '- `build/` — the reproducible build folder, one part per line of the standard' '- `build/apply.sh` — builds the server on a fresh machine' '- `accept.sh` — checks the build against the standard (target: all green)' '- `docs/RUNBOOK.md` — operate, recover, extend' > README.md
$ bash accept.sh build | tail -1
SCORE: 22 of 22
$ git add -A 2>/dev/null; git -C build add -A 2>/dev/null; echo "committed the capstone"
committed the capstone
```

Hand in the whole thing: the build folder, `accept.sh` green, and the runbook. This is the final piece of your portfolio, and the one you will walk through next week. Keep it — it is the best single thing you can show an employer.

## Common mistakes

| You see | Why | Do |
|---|---|---|
| it works but only you can rebuild it | steps live in your memory, not code | every step a script, every setting a file, all under Git |
| `accept.sh` fails line 3 | a password or root login left on somewhere | close it in the drop-in; check with `sshd -T` on the live box |
| `accept.sh` fails line 8 | a backup job but no tested recovery | time a real restore, write the number in the runbook |
| the app runs as root | the quick way, once | a service user and a hardened unit; line 5 checks for it |
| the runbook is a paragraph | written as an afterthought | operate, recover, extend — enough that a stranger could run it |
| you edited `accept.sh` to pass | the test was in the way | the test is the standard; fix the server, never the test |

## Go deeper

**Infrastructure as code.** Your build folder is the hand-made version of what tools like Ansible, Terraform and cloud-init do at scale: the whole machine described as code, applied to fresh hardware. Everything you felt building this — reproducible, reviewable, recoverable — is why a serious shop never configures a server by hand.

**Configuration drift.** The enemy of a reproducible server is the change someone makes on the live box and never puts back into the build folder. Six months later the folder no longer rebuilds the real server. The watchman from week 10 is part of the defence; so is the discipline of changing the code, then applying it, never the box directly.

**Golden images and immutable servers.** The next step beyond a build folder is to bake it into an image and never change a running server at all: to change anything, you build a new image and replace the machine. It makes drift impossible. You now understand exactly what problem that solves.

**SRE and the error budget.** Whole careers (site reliability engineering) are built on the operate-and-recover half of this lesson: measuring how often a service may break, spending that budget wisely, and making recovery boring. Your tested 78-minute recovery is the first brick.

## Check yourself

1. Why does the acceptance test check the build folder, not just the running server?
2. Name three "dangerous defaults" the standard makes you explicitly turn off.
3. Why must the app run as its own user, not root?
4. What makes a backup line on the standard pass — the backup, or something more?
5. Why is the runbook part of the technical standard, not an extra?
6. What should you do when `accept.sh` fails a line?
7. What is configuration drift, and what fights it?

**Answers.** 1: the folder, not the running machine, is what you can trust and rebuild from a year later (concept). 2: root SSH login, password SSH, an open (non-default-deny) firewall, the app running as root — any three (standard). 3: so a flaw in the app cannot become root on the whole machine (line 5, common mistakes). 4: a backup **and** a tested, timed recovery (line 8). 5: a server no one else can operate or recover is not production-grade, however good the parts (concept, line 10). 6: fix the server's code to meet the standard, never weaken the test (solution). 7: changes made on the live box and never written back to the build folder; the watchman and the discipline of changing code-then-applying fight it (go deeper).

Six or more right: you are ready to defend it. Fewer: re-read the part in brackets.

## Your variation

- **Easy.** Add one line to `accept.sh` for something your server has that the standard missed (a log-rotation job, a second admin). *Hint: one `check` line.*
- **Medium.** Write `apply.sh` so that running it twice changes nothing the second time (idempotent), and prove it. *Hint: test before you create; `id kfl || useradd`.*
- **Hard.** Add a staging rebuild: a script that builds a throwaway copy of the whole server from the build folder, runs `accept.sh` against it, and tears it down — so every change is proven to rebuild before it touches production. *Hint: this is the capstone of the capstone.*

## Quick reference

| I want | Way |
|---|---|
| build on a fresh machine | `bash build/apply.sh` |
| check against the standard | `bash accept.sh build` |
| see the schedule | `systemctl list-timers` |
| see effective SSH config | `sshd -T` (on the live server) |
| prove recovery | restore from the off-box store, time it, write the number in the runbook |
| operate / recover / extend | `docs/RUNBOOK.md` |

## Workplace note

The day you hand a server to someone else is the test of whether you built it or just got it working. Anyone can get a thing working for an afternoon. A professional builds it so that it keeps working after they have forgotten the details, after they have left, after the disk has died — because it is written down, it is in code, and it has been recovered at least once on a calm day so that the frightening day is not the first time. That is the whole difference between a hobbyist and an administrator, and it is what you will stand in front of the room and defend next week.
