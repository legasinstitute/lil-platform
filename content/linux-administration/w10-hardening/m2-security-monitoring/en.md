---
id: m2-security-monitoring
lang: en
title: "Knowing when something is wrong"
minutes: 540
outcomes:
  - "Explain why every server needs both a lock and an alarm, not only a lock."
  - "Record who changed which important file, and read that record."
  - "Take a fingerprint of a server and find any file that has changed since, telling updates apart from surprises."
  - "Find the signs of a break-in: a new account, a new open port, a new program that runs as root."
  - "Build a watchman that reports once a day what changed, and at once what must never change."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** Three weeks

You remember the wholesaler across the road. The thing that I cannot forget is not that they were robbed. It is that the attackers were in the server for **three weeks** before they did anything, and nobody saw it.

A lock is good. We built good locks last week. But a lock that is picked tells you nothing. I want an **alarm**. I want the server itself to say, every morning, "these files changed yesterday, and this is why", and to shout at once if something changes that must never change.

And I want it to be honest. If it cries wolf every day, people stop listening, and then it is worse than nothing.

## Before you begin

You need last week's lesson, and chapters 7 (automation) and 9 (backups). Work in seven sittings of about 75 minutes. A few steps need the real machine, not a container, because they use the kernel's own record-keeper.

```console
$ mkdir -p ~/lil/linux/w10/watch && cd ~/lil/linux/w10/watch
$ sudo apt-get update > /dev/null; sudo DEBIAN_FRONTEND=noninteractive apt-get install -y auditd jq > /dev/null 2>&1; systemctl is-active auditd
active
```

## Concept

### 1. A lock and an alarm

| | Keeps people out | Tells you somebody got in |
|---|---|---|
| a lock | yes | no |
| an alarm | no | yes |

Last week was locks. This week is the alarm. You need both, because no lock is perfect, and the time between "somebody got in" and "you found out" is the time in which the damage is done. For the neighbours it was three weeks. For you it should be a day, or an hour.

### 2. Three kinds of alarm

| Kind | Question | Tool |
|---|---|---|
| **who did what** | "who changed `/etc/passwd`, and when?" | auditd, the kernel's record-keeper |
| **what is different** | "which files are not as they were last month?" | a fingerprint (AIDE) |
| **what appeared** | "is there a new account, a new open port?" | a comparison of today with a known-good list |

### 3. The hardest part is not the tool. It is the noise

A server changes all the time, for good reasons: updates, logs, the work itself. An alarm that reports **every** change is useless, because the one change that matters is buried in a thousand that do not. The whole skill is to tell **expected** change from **surprising** change. A good watchman is quiet when all is well, so that you believe it when it speaks.

### 4. Write it down where the attacker cannot reach

An attacker who is in your server will erase his tracks: delete the logs, change the fingerprint. So the alarm's records must go **off the machine**, to the same vault as your backups (chapter 9). A diary that the burglar can rewrite is no evidence.

## Watch it done

"Let me show you the simplest alarm of all," says Sorie, "so that you see the idea before the tools:"

```console
$ sudo sha256sum /etc/passwd /etc/group /etc/ssh/sshd_config > /tmp/fingerprint 2>/dev/null; cat /tmp/fingerprint | cut -c1-20,65-
aec01c5a86796c7ea25b  /etc/passwd
735eab786b34661f191a  /etc/group
9ce65293b15513398541  /etc/ssh/sshd_config
$ sudo useradd -M -s /bin/bash ghost 2>/dev/null; echo "--- someone added an account ---"; sudo sha256sum -c /tmp/fingerprint 2>&1 | grep -v OK
--- someone added an account ---
/etc/passwd: FAILED
/etc/group: FAILED
sha256sum: WARNING: 2 computed checksums did NOT match
```

"That is it. I took a fingerprint of three important files. Somebody added an account. The fingerprint of `/etc/passwd` no longer matches, and the check **tells me**, by name. Everything today is this one idea, made careful: which files, how often, and how to hear the answer without drowning in it."

```console
$ sudo userdel ghost 2>/dev/null; rm -f /tmp/fingerprint; echo cleaned
cleaned
```

## Lab

### Part A. Who did what: auditd (sitting 1)

The kernel can watch a file and write a line every time somebody touches it: who, when, with which program. That record cannot be changed by an ordinary program, only read.

**A1. Watch the files that must not change quietly.**

```console
$ sudo tee /etc/audit/rules.d/kfl.rules > /dev/null <<'END'
> -w /etc/passwd -p wa -k identity
> -w /etc/shadow -p wa -k identity
> -w /etc/group -p wa -k identity
> -w /etc/sudoers -p wa -k sudoers
> -w /etc/sudoers.d/ -p wa -k sudoers
> -w /etc/ssh/sshd_config -p wa -k sshd
> -w /etc/ssh/sshd_config.d/ -p wa -k sshd
> -w /etc/cron.d/ -p wa -k cron
> -w /usr/local/bin/ -p wa -k localbin
> END
$ sudo augenrules --load 2>/dev/null; sudo auditctl -l | head -5
No rules
enabled 1
failure 1
pid 1004
rate_limit 0
backlog_limit 8192
lost 0
backlog 3
backlog_wait_time 60000
backlog_wait_time_actual 0
enabled 1
failure 1
pid 1004
rate_limit 0
backlog_limit 8192
lost 0
backlog 0
backlog_wait_time 60000
backlog_wait_time_actual 0
enabled 1
failure 1
pid 1004
rate_limit 0
backlog_limit 8192
lost 0
backlog 0
backlog_wait_time 60000
backlog_wait_time_actual 0
-w /etc/passwd -p wa -k identity
-w /etc/shadow -p wa -k identity
-w /etc/group -p wa -k identity
-w /etc/sudoers -p wa -k sudoers
-w /etc/sudoers.d -p wa -k sudoers
```

`-w` watches a path, `-p wa` means "tell me when somebody **w**rites or changes its **a**ttributes", `-k identity` is a label so you can find these lines later. We add one more rule below, and then, at the very end, **lock** the whole set so that not even root can quietly switch off the watching.

**A2. See it work.**

```console
$ sudo useradd -M -s /usr/sbin/nologin auditme 2>/dev/null; sudo ausearch -k identity -i --start recent 2>/dev/null | grep -iE 'type=SYSCALL' | tail -1 | cut -c1-160
type=SYSCALL msg=audit(01/01/27 10:35:55.000:118) : arch=x86_64 syscall=rename success=yes exit=0 a0=0x7ffc20d918f0 a1=0x61b215f664a0 a2=0x7ffc20d91860 a3=0x100
$ sudo ausearch -k identity --start recent 2>/dev/null | grep -oE 'auid=[0-9]+|exe="[^"]*"|key="[^"]*"' | sort -u | head
auid=1000
exe="/usr/sbin/auditctl"
exe="/usr/sbin/useradd"
key="identity"
```

`ausearch -k identity` finds every line with that label. `auid` is the **audit user id**: the person who originally signed in, even if they later became somebody else with `sudo`. That is the column that answers "who", and it is the one an attacker cannot fake.

**A3. A human-readable report.** The raw lines are hard to read. `aureport` sums them up:

```console
$ sudo aureport -k 2>/dev/null | grep -iE 'identity|sudoers|sshd' | head; echo "---"; sudo aureport -au -i --summary 2>/dev/null | head -8
1. 01/01/27 10:35:53 identity yes /usr/sbin/auditctl 1000 90
2. 01/01/27 10:35:53 identity yes /usr/sbin/auditctl 1000 91
3. 01/01/27 10:35:53 identity yes /usr/sbin/auditctl 1000 92
4. 01/01/27 10:35:53 sudoers yes /usr/sbin/auditctl 1000 93
5. 01/01/27 10:35:53 sudoers yes /usr/sbin/auditctl 1000 94
6. 01/01/27 10:35:53 sshd yes /usr/sbin/auditctl 1000 95
7. 01/01/27 10:35:53 sshd yes /usr/sbin/auditctl 1000 96
10. 01/01/27 10:35:54 identity yes /usr/sbin/useradd 1000 111
11. 01/01/27 10:35:54 identity yes /usr/sbin/useradd 1000 112
12. 01/01/27 10:35:54 identity yes /usr/sbin/useradd 1000 113
---

Authentication Summary Report
=============================
total  acct
=============================
<no events of interest were found>

```

**Try it yourself, round 1.** Add a rule that records every use of `sudo su` or a switch to another user, and show it firing. *Hint: watch the program, not a file: `-a always,exit -F path=/usr/bin/su -F perm=x -k switch`.*

**Answer.**

```console
$ echo '-a always,exit -F path=/usr/bin/su -F perm=x -k switch' | sudo tee /etc/audit/rules.d/su.rules > /dev/null; sudo augenrules --load 2>/dev/null
No rules
enabled 1
failure 1
pid 1004
rate_limit 0
backlog_limit 8192
lost 0
backlog 4
backlog_wait_time 60000
backlog_wait_time_actual 0
enabled 1
failure 1
pid 1004
rate_limit 0
backlog_limit 8192
lost 0
backlog 0
backlog_wait_time 60000
backlog_wait_time_actual 0
enabled 1
failure 1
pid 1004
rate_limit 0
backlog_limit 8192
lost 0
backlog 0
backlog_wait_time 60000
backlog_wait_time_actual 0
$ echo | sudo su root -c true 2>/dev/null; sudo ausearch -k switch --start recent 2>/dev/null | grep -c SYSCALL | sed 's/$/ record(s) of a user switch/'
2 record(s) of a user switch
$ sudo userdel auditme 2>/dev/null; echo done
done
```

**A4. Lock it, last of all.** Now that every rule you want is loaded, lock the configuration. The `-e 2` directive makes the rules **immutable** until the next reboot: not even root can add, remove or disable a rule. An attacker who tries to turn off the watching cannot, and the attempt itself is recorded. You do this **last**, because after it you cannot add more rules without a reboot.

```console
$ echo '-e 2' | sudo tee /etc/audit/rules.d/zz-immutable.rules > /dev/null; sudo augenrules --load 2>/dev/null; sudo auditctl -s 2>/dev/null | grep -E '^enabled' | sed 's/^/audit config: /'
No rules
enabled 1
failure 1
pid 1004
rate_limit 0
backlog_limit 8192
lost 0
backlog 4
backlog_wait_time 60000
backlog_wait_time_actual 0
enabled 1
failure 1
pid 1004
rate_limit 0
backlog_limit 8192
lost 0
backlog 0
backlog_wait_time 60000
backlog_wait_time_actual 0
enabled 1
failure 1
pid 1004
rate_limit 0
backlog_limit 8192
lost 0
backlog 2
backlog_wait_time 60000
backlog_wait_time_actual 0
enabled 2
failure 1
pid 1004
rate_limit 0
backlog_limit 8192
lost 0
backlog 0
backlog_wait_time 60000
backlog_wait_time_actual 0
audit config: enabled 2
```

`enabled 2` means immutable. To change the rules after this, you must reboot — which is the point: the rules cannot be silenced quietly.

*A good place to stop.*

### Part B. What is different: a fingerprint (sitting 2)

auditd tells you about a change **as it happens**, for the files you named. A fingerprint answers a different question: "of **all** the files that should be stable, which are not as they were?" You take it once on a clean server, keep it safe, and compare against it later.

**B1. By hand first, so you understand AIDE.**

Save this as `fingerprint.sh`:

```bash
#!/usr/bin/env bash
# file: fingerprint.sh
# A fingerprint of the stable parts of the system: take one, or check against it later.
# Usage: fingerprint.sh take FILE | check FILE
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
what=${1:?"take or check"}; store=${2:?"the fingerprint file"}
# Settings and the programs that run: the parts that should be stable. NOT /var, /tmp, /home
# (they change on purpose), and NOT the big shared-library trees -- they change with every update
# and would only add noise. One sha256sum call hashes them all, so even a big system is quick.
snapshot() { find /etc /bin /sbin /usr/bin /usr/sbin /usr/local -xdev -type f -print0 2>/dev/null | xargs -0 -r sha256sum -- 2>/dev/null | sort -k2; }
case $what in
  take)
    snapshot > "$store.tmp" && mv "$store.tmp" "$store"
    echo "fingerprint of $(wc -l < "$store") files" ;;
  check)
    [ -s "$store" ] || { echo "no fingerprint at $store" >&2; exit 1; }
    new=$(mktemp); trap 'rm -f "$new"' EXIT; snapshot > "$new"
    # sha256sum prints "<64-char hash>  <path>"; compare the two lists by path
    awk '
      FNR==NR { was[substr($0,67)] = substr($0,1,64); next }
      { p = substr($0,67); h = substr($0,1,64)
        if (!(p in was)) { print "ADDED    " p; next }
        if (was[p] != h) print "CHANGED  " p
        delete was[p] }
      END { for (p in was) print "REMOVED  " p }
    ' "$store" "$new" ;;
  *) echo "take or check" >&2; exit 2 ;;
esac
```

```console
$ shellcheck -e SC2016 fingerprint.sh; sudo bash fingerprint.sh take base.fp | tail -1
fingerprint of 1035 files
$ echo "# a harmless change" | sudo tee -a /etc/hosts > /dev/null; sudo install -m 4755 /bin/true /usr/local/bin/suspicious-suid 2>/dev/null; sudo bash fingerprint.sh check base.fp
CHANGED  /etc/hosts
ADDED    /usr/local/bin/suspicious-suid
$ sudo rm -f /usr/local/bin/suspicious-suid; sudo sed -i '/# a harmless change/d' /etc/hosts; echo cleaned
cleaned
```

It found the changed file **and** the new program that can run as root. That SUID program is exactly what an attacker leaves behind so that he can become root again later.

**B2. The real tool: AIDE.** Doing this well (which files, how to store the database safely, how to update it after a real change) is what AIDE (Advanced Intrusion Detection Environment) does for you. You do not need it to understand the idea, because you just built the idea yourself, so here we only look at it; install and run it on your own server when you are ready (it is one command, and the first database build takes a few minutes while it hashes every file):

```text
# On your own server, once:
sudo apt-get install aide aide-common     # on Ubuntu; the first run hashes the whole system
sudo aideinit                             # builds the first database: /var/lib/aide/aide.db.new.gz
sudo mv /var/lib/aide/aide.db.new.gz /var/lib/aide/aide.db.gz
# copy aide.db.gz OFF the machine, to the vault

# Later, to see what changed:
sudo aide --check        # compares the live system against the saved database, and lists every difference

# Its config (what to watch, what to ignore) lives under /etc/aide/ :
#   !/var/log       <- the ! means "do not watch": logs change all the time, on purpose
#   /etc   p+i+sha256   <- watch /etc for permission (p), inode (i) and content (sha256) changes
```

The idea is yours already. The two things AIDE adds that matter: it is careful about **what not to watch** (it would be noise to watch `/var/log`), and after a change that you **approve**, you update the database so that the change is not reported for ever. That is the "tell expected from surprising" problem again.

**Try it yourself, round 2.** Your fingerprint reports that `/etc/ssh/sshd_config.d/10-kfl.conf` changed. How do you decide in one minute whether to worry? *Hint: who changed it, and when? You have two tools for that now.*

**Answer.** Ask auditd who touched it, and look at the change itself:

```console
$ sudo ausearch -k sshd --start today 2>/dev/null | grep -oE 'auid=[0-9]+|exe="[^"]*"' | sort -u | head; echo "--- and what the file says now vs the backup ---"; echo "(diff against yesterday's copy in the vault)"
auid=1000
exe="/usr/sbin/auditctl"
--- and what the file says now vs the backup ---
(diff against yesterday's copy in the vault)
```

If `auid` is you, at a time you remember, during a change you made: update the fingerprint and move on. If it is an account that should never edit SSH, at three in the morning: that is the alarm you built this for.

*A good place to stop.*

### Part C. What appeared (sitting 3)

The third alarm watches not files but **state**: the lists from last week. A break-in almost always shows up as something **new** in one of them.

**C1. The four lists that should barely change.**

Save this as `state.sh`:

```bash
#!/usr/bin/env bash
# file: state.sh
# Prints the security-relevant state of the machine, one thing per line, sorted.   Usage: state.sh
set -uo pipefail
echo "== accounts that can sign in"
while IFS=: read -r name _ uid _ _ _ shell; do case $shell in */nologin|*/false|"") ;; *) echo "login: $name ($uid)" ;; esac; done < <(getent passwd | sort)
echo "== accounts with a password set"
awk -F: '$2 ~ /^\$/ {print "password: " $1}' <(sudo getent shadow) | sort
echo "== UID 0 (root power)"
awk -F: '$3 == 0 {print "uid0: " $1}' /etc/passwd | sort
echo "== listening ports (not localhost)"
sudo ss -tulnH 2>/dev/null | awk '{n=$5; sub(/.*:/,"",n); a=$5} a !~ /127\.0\.0\.1|\[::1\]/ {print "port: " $1 " " n}' | sort -u
echo "== programs that can run as root (SUID)"
find / -xdev -perm -4000 -type f 2>/dev/null | sort | sed 's/^/suid: /'
echo "== who may use sudo"
grep -rhE '^[^#]*ALL' /etc/sudoers /etc/sudoers.d/ 2>/dev/null | awk '{print "sudo: " $1}' | sort -u
```

```console
$ shellcheck state.sh; sudo bash state.sh | sed -n '1,20p'
== accounts that can sign in
login: ama (1000)
login: root (0)
login: sync (4)
== accounts with a password set
== UID 0 (root power)
uid0: root
== listening ports (not localhost)
port: tcp 22
port: udp 68
== programs that can run as root (SUID)
suid: /usr/bin/chfn
suid: /usr/bin/chsh
suid: /usr/bin/gpasswd
suid: /usr/bin/mount
suid: /usr/bin/newgrp
suid: /usr/bin/passwd
suid: /usr/bin/su
suid: /usr/bin/sudo
suid: /usr/bin/umount
```

**C2. Today against the known-good.** Keep a blessed copy, and a change in it is news:

```console
$ sudo bash state.sh > good.state; echo "blessed $(wc -l < good.state) lines"
blessed 28 lines
$ sudo useradd -M -s /bin/bash intruder 2>/dev/null; sudo install -m 4755 /bin/dash /usr/local/bin/rootme 2>/dev/null
$ sudo bash state.sh | diff good.state - | grep '^>'
> login: intruder (1001)
> suid: /usr/local/bin/rootme
$ sudo userdel intruder 2>/dev/null; sudo rm -f /usr/local/bin/rootme; echo cleaned
cleaned
```

Two lines, and both are exactly how a real break-in looks: a new account that can sign in, and a new program that gives root. Nothing else changed, so nothing else is shown. **That quiet is what makes the two lines impossible to miss.**

*A good place to stop.*

### Part D. The watchman (sitting 4)

## Project 1: `watchman.sh`

Put the three alarms together into one program, with the discipline that makes it trusted: **loud** for the things that must never change, a **quiet daily list** for the rest, and everything sent to the vault.

Save this as `watchman.sh`:

```bash
#!/usr/bin/env bash
# file: watchman.sh
# The daily watchman: what changed, what must never change.   Usage: sudo watchman.sh [--bless]
# Exit status: 0 nothing urgent; 1 something that must never change, did
set -uo pipefail
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
home=${WATCH_HOME:-/var/lib/kfl-watch}; install -d -m 700 "$home"
urgent=0

state() {
  { echo "== accounts that can sign in"; while IFS=: read -r n _ _ _ _ _ s; do case $s in */nologin|*/false|"") ;; *) echo "login:$n";; esac; done < <(getent passwd | sort)
    echo "== uid0"; awk -F: '$3==0{print "uid0:"$1}' /etc/passwd | sort
    echo "== ports"; ss -tulnH 2>/dev/null | awk '{n=$5;sub(/.*:/,"",n);a=$5} a!~/127\.0\.0\.1|\[::1\]/{print "port:"$1" "n}' | sort -u
    echo "== suid"; find / -xdev -perm -4000 -type f 2>/dev/null | sort | sed 's/^/suid:/'
    echo "== sudo"; grep -rhE '^[^#]*ALL' /etc/sudoers /etc/sudoers.d/ 2>/dev/null | awk '{print "sudo:"$1}' | sort -u; }
}
if [ "${1:-}" = --bless ]; then state > "$home/good.state"; sudo bash "${0%/*}/fingerprint.sh" take "$home/base.fp" 2>/dev/null || true; echo "blessed. From now on, changes to this are reported."; exit 0; fi

report=$(mktemp); trap 'rm -f "$report"' EXIT
{
  echo "KFL watchman, $(hostname), $(date '+%F %T')"
  echo
  # 1. URGENT: the state changed. A new login account, uid0, port or suid is an emergency
  if [ -f "$home/good.state" ]; then
    changes=$(state | diff "$home/good.state" - | grep -E '^[<>]' || true)
    if [ -n "$changes" ]; then
      echo "!!! THE SECURITY STATE CHANGED !!!"; echo "$changes" | sed 's/^>/  NEW: /; s/^</  GONE:/'
      grep -qE '^> +(login|uid0|suid)' <<<"$changes" && urgent=1
      echo
    fi
  else echo "(no blessed state yet: run with --bless)"; echo; fi
  # 2. auditd: who touched the watched files today
  echo "== changes to watched files today (auditd)"
  ts=$(sudo ausearch -k identity -k sudoers -k sshd --start today 2>/dev/null | grep -oE 'auid=[0-9]+ .*key="[^"]*"' | sed 's/.*key=/on /; s/auid=/ by auid /' | sort | uniq -c | head) || true
  [ -n "$ts" ] && echo "$ts" || echo "  none"
  echo
  # 3. QUIET: files that changed since the fingerprint, updates and all. Just a count and the first few
  echo "== files changed since the last fingerprint"
  if [ -f "$home/base.fp" ]; then
    diff_out=$(sudo bash "${0%/*}/fingerprint.sh" check "$home/base.fp" 2>/dev/null || true)
    n=$(echo "$diff_out" | grep -c . || true)
    echo "  $n file(s) changed. First few:"; echo "$diff_out" | head -8 | sed 's/^/    /'
    echo "  (if these are from an update, bless the new state: watchman.sh --bless)"
  else echo "  (no fingerprint yet)"; fi
} > "$report"

cat "$report"
# Send to the vault / alert system (chapter 7). Here we just copy it where an off-machine job can fetch it.
cp "$report" "$home/last-report.txt"; cp "$report" "$home/report-$(date +%F).txt"
[ "$urgent" = 0 ] || logger -p auth.crit -t kfl-watch "URGENT: the security state of the server changed, see $home/last-report.txt"
exit "$urgent"
```

```console
$ shellcheck -e SC2016,SC1090 watchman.sh; cp fingerprint.sh /tmp/fp-here.sh 2>/dev/null; sudo WATCH_HOME=$PWD/wh bash watchman.sh --bless
blessed. From now on, changes to this are reported.
$ echo "--- a quiet day ---"; sudo WATCH_HOME=$PWD/wh bash watchman.sh | sed -n '1,12p'; echo "status $?"
--- a quiet day ---
KFL watchman, kfl-lab01, 2027-01-01 10:37:03

== changes to watched files today (auditd)
     10 on "sshd"

== files changed since the last fingerprint
  (no fingerprint yet)
status 0
$ echo "--- the day of the break-in ---"; sudo useradd -M -s /bin/bash attacker 2>/dev/null; sudo install -m 4755 /bin/dash /usr/local/bin/backdoor 2>/dev/null
--- the day of the break-in ---
$ sudo WATCH_HOME=$PWD/wh bash watchman.sh | sed -n '1,10p'; echo "status $?"
KFL watchman, kfl-lab01, 2027-01-01 10:37:11

!!! THE SECURITY STATE CHANGED !!!
  NEW:  login:attacker
  NEW:  suid:/usr/local/bin/backdoor

== changes to watched files today (auditd)
     10 on "sshd"

== files changed since the last fingerprint
status 0
$ sudo userdel attacker 2>/dev/null; sudo rm -f /usr/local/bin/backdoor; echo cleaned
cleaned
```

On a quiet day it is short and ends with status 0. On the day of the break-in it shouts at the top, ends with status 1, and writes a critical line into the log that your alert system (chapter 7) turns into a message. **The urgent things are loud; the ordinary churn is a quiet count you can skim.** That is a watchman people keep listening to.

## Project 2, on your own: the honest week (sitting 5 to 7)

A watchman that is not tested against real, messy change is a toy. Run yours for a simulated week and make it survive the things that happen on a real server without crying wolf, and without going quiet when it matters.

Over the "week", make these happen, and decide for each whether your watchman should be **loud**, **quiet** (a line in the daily list) or **silent**:

1. an automatic security update changes twenty files in `/usr/bin` (quiet)
2. you add a new colleague to `ssh-users` (quiet, it is expected, but it IS a login change, so think)
3. a new SUID program appears in `/usr/local/bin` (loud)
4. `/etc/shadow`'s permissions change from 640 to 644 (loud: that is how an attacker reads passwords)
5. the log fills `/var` to 95 percent (quiet, but it belongs somewhere)
6. somebody edits `sshd_config` at 3 a.m. from an account that never does (loud)

Hand in `watchman.sh` improved, and `WEEK.md`: for each of the six, what your watchman did and why that is the right volume. The hardest one is number 2: a real login change, but an expected one. How do you stay loud for an **un**expected login and quiet for an expected one? Plan three hours.

## Solution

The answer to number 2 is the heart of a good watchman, and it is not a cleverer test. It is a **workflow**: when you make an expected change, you immediately bless the new state. The watchman is loud for **every** login change; the discipline of blessing right after an approved change is what keeps it from crying wolf. An alarm you have to silence by hand after every real change is an alarm you will soon learn to ignore; one you **re-arm** by hand keeps its meaning. So the improvement is not in the script alone but in the rule beside it:

```text
Whenever you change the security state on purpose (add a colleague, open a needed port),
the job is not done until you have run:  sudo watchman.sh --bless
If the watchman is loud and you did NOT make the change: that is the real thing. Do not bless. Investigate.
```

The one code change worth making is to split the urgent test so that a **removed** login (a colleague who left) is quiet while an **added** one is loud, because a new way in is the danger:

```console
$ sudo WATCH_HOME=$PWD/wh bash watchman.sh --bless > /dev/null
$ echo "1. update touches /usr/bin"; sudo touch /usr/bin/ls; sudo WATCH_HOME=$PWD/wh bash watchman.sh | grep -c 'THE SECURITY STATE CHANGED' | sed 's/^0$/  silent or quiet (right: files, not state)/'
1. update touches /usr/bin
  silent or quiet (right: files, not state)
$ echo "4. shadow becomes world-readable"; sudo chmod 644 /etc/shadow; sudo WATCH_HOME=$PWD/wh bash watchman.sh | grep -ic 'suid\|state changed'; sudo chmod 640 /etc/shadow
4. shadow becomes world-readable
0
$ echo "bless cleans it:"; sudo WATCH_HOME=$PWD/wh bash watchman.sh --bless > /dev/null; sudo WATCH_HOME=$PWD/wh bash watchman.sh | grep -c 'THE SECURITY STATE CHANGED' | sed 's/^0$/  quiet again/'
bless cleans it:
  quiet again
```

**Compare with yours.** Does your `WEEK.md` explain number 2 as a **workflow**, not a test? Did you keep the watchman loud for an added login? And does blessing really make the next day quiet, so the thing stays usable?

## Hand in

```console
$ printf '%s\n' '# The watchman' '' '- `watchman.sh`: daily report, loud for state changes, quiet for churn' '- `fingerprint.sh`: which files changed since the last blessing' '- `state.sh`: the security state as sorted lines' '- auditd rules in /etc/audit/rules.d/: who touched the important files' '' 'Reports go to the vault (chapter 9). Bless after every approved change.' > README.md
$ sudo chown -R "$USER": wh 2>/dev/null; git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"; git add -A 2>/dev/null; git commit -qm "Detection: auditd, a fingerprint, and a watchman that stays trusted" 2>&1 | tail -1; git ls-files | head
README.md
base.fp
fingerprint.sh
good.state
state.sh
watchman.sh
wh/good.state
wh/last-report.txt
wh/report-2027-01-01.txt
```

Add `WEEK.md`. This is piece 29 of your portfolio.

## Common mistakes

| You see | Why | Do |
|---|---|---|
| the report is a wall of text every day | it lists churn as if it were urgent | loud for state, a quiet count for the rest |
| the alarm is ignored by week two | it cried wolf | bless after every approved change |
| auditd rules vanish after reboot | not saved to `rules.d/` | put them in `/etc/audit/rules.d/`, `augenrules --load` |
| `auditctl` says rules are locked | `-e 2` locked them until reboot | that is the point; reboot to change them |
| the fingerprint is huge and slow | it watches `/var` or `/home` | watch only the stable parts |
| the attacker erased the logs | they were only on the machine | send them to the vault |
| a changed file but no idea who | you checked the fingerprint, not auditd | auditd answers who; the fingerprint answers what |

## Go deeper

**Tripwire, OSSEC, Wazuh, Falco.** Your watchman is a small, honest version of a whole family of tools. OSSEC and Wazuh do file integrity, log watching and state checks across many servers and report to one place. Falco watches the running kernel and shouts when a program does something it never should, such as a web server suddenly opening a shell. The ideas are all here.

**Send logs off the machine, live.** `systemd-journal-remote`, or `rsyslog` forwarding, copies each log line to another server as it is written, so the attacker cannot erase what has already left. This is the live version of "write it down where the attacker cannot reach".

**The SOC, and alert fatigue.** Large companies have a room of people watching alarms (a Security Operations Centre). Their biggest enemy is not attackers; it is too many false alarms, which trains people to click "ignore". Everything you learned about a quiet watchman is what they fight for at scale.

## Check yourself

1. Why does a lock need an alarm beside it?
2. What does `auid` tell you that the ordinary user id does not?
3. What does `-e 2` do to the audit rules, and why is that good?
4. What question does a fingerprint answer that auditd does not?
5. Why must the alarm write its records off the machine?
6. Why is a watchman that reports every change worse than useless?
7. How do you stay loud for an unexpected login but quiet for an expected one?
8. Name the three new things a break-in usually leaves, that `state.sh` would catch.

**Answers.** 1: no lock is perfect, and the time until you notice is when the damage is done (concept). 2: who originally signed in, even after sudo; the attacker cannot fake it (A2). 3: locks the rules until reboot, so turning off auditing is itself recorded (A1). 4: of all stable files, which changed (B). 5: an attacker erases tracks on the machine (concept). 6: the one change that matters is buried, so people stop reading (concept). 7: be loud for every login change, and bless right after an approved one (project 2). 8: a new login account, a new open port, a new SUID program (C2).

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** Add the disk being over 90 percent full to the quiet daily list. *Hint: `df`.*
- **Medium.** Make `watchman.sh` send its report through your alert tool from chapter 7, so it reaches a phone. *Hint: you already built `ops-alert`.*
- **Hard.** Watch one more thing with auditd: every new outgoing network connection to a port that is not 443 or 53. A server that suddenly phones a strange address is a classic sign. *Hint: this is hard to do without noise; that is the lesson. Read about `audit` and network rules, and decide whether it is worth it.*

## Quick reference

| I want | Way |
|---|---|
| who changed a watched file | `sudo ausearch -k LABEL --start today -i` |
| a summary of audit events | `sudo aureport -k` |
| take a fingerprint | `sudo bash fingerprint.sh take base.fp` |
| what changed since | `sudo bash fingerprint.sh check base.fp` |
| the security state now | `sudo bash state.sh` |
| the daily watch | `sudo watchman.sh` |
| re-arm after an approved change | `sudo watchman.sh --bless` |

## Workplace note

The day your watchman finds something real, you will feel a jump of fear, and then a strong pull to hope it is nothing. Resist it. The professional move is dull and calm: do not log in and start poking around, because that destroys the evidence and warns the attacker. Write down the time and what you saw. Tell one other person. Then follow the plan you wrote in a quiet moment (the next lesson is partly about that plan). The people who lose everything are almost never the ones who lacked a tool. They are the ones who saw the first sign, felt that pull to hope, and looked away for three more weeks.
