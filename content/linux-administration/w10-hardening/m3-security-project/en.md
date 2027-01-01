---
id: m3-security-project
lang: en
title: "Project: the morning you find a break-in"
minutes: 720
outcomes:
  - "Follow the six steps of responding to an incident, in the right order, without destroying evidence."
  - "Contain a compromised server without tipping off the attacker or losing what you need to learn."
  - "Collect the evidence a colleague, an insurer or the police would need, with times and checksums."
  - "Rebuild clean from code and backup, and be sure the attacker's way in is closed before you go live."
  - "Write the plan and the report, and run the whole thing against the clock as a drill."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** This is the one that matters

We have locks (last week's first lesson) and an alarm (the second). This is the lesson about the morning the alarm goes off for real.

Our neighbours had backups and still closed. The difference between them and a company that survives is not the tools. It is the half hour after somebody says the words "I think we've been hacked." In that half hour people panic, they poke around, they reboot the server "to fix it", and they destroy the very things they need to recover and to learn.

I want a plan on paper, and I want you to have run it, so that when it is real your hands know what to do while your head is afraid. We will pretend, this week, that it has happened.

## Before you begin

You need last week's two lessons, and chapters 8 (services) and 9 (backups and recovery) above all. This is the capstone of the security weeks. Twelve hours in seven parts. Read the task, try, then compare.

```console
$ mkdir -p ~/lil/linux/w10/incident/{repo,evidence} && cd ~/lil/linux/w10/incident
$ sudo apt-get update > /dev/null; sudo apt-get install -y systemd-container mmdebstrap jq > /dev/null 2>&1; sudo test -d /var/lib/machines/fresh && echo "fresh image present" || sudo mmdebstrap --variant=apt --include=systemd,systemd-sysv,dbus,libpam-systemd,iproute2,procps,cron noble /var/lib/machines/fresh 2>/tmp/fresh.log
```

`fresh.sh` from chapter 4 once more:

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

## Concept

### 1. The six steps, in order

The order is the lesson. Each step out of order costs you the next.

| Step | What | If you skip or reorder it |
|---|---|---|
| 1. **Prepare** | the plan, the backups, the vault, the contacts | you improvise while afraid |
| 2. **Identify** | is this real? what is touched? | you either panic over nothing or miss the scope |
| 3. **Contain** | stop it spreading, without tipping the attacker off | it spreads, or he burns everything when he notices |
| 4. **Preserve** | copy the evidence before you change anything | you destroy what tells you how they got in |
| 5. **Eradicate & recover** | rebuild clean, close the hole, go live | you restore onto the same hole and get hit again |
| 6. **Learn** | what let it happen, what do we change | it happens again |

Most people's instinct is to jump to step 5, "fix it", at once. That instinct is the enemy.

### 2. Do not destroy the scene

Three things destroy evidence, and all three feel like "doing something":

- **rebooting**: wipes what was in memory, often where the attacker lives
- **deleting the bad files**: now you cannot learn how they worked, or prove anything
- **poking around as root on the live machine**: you change timestamps, you trip the attacker's tripwires, you warn him

The discipline: **copy first, understand second, change third.** A hospital does not clean a wound before photographing it for the report.

### 3. Contain without tipping off

If the attacker sees you fighting back, he may destroy everything at once (as our neighbours' attacker did). So containment is quiet: you cut the server off from the **network** (pull the cable, block at the firewall **upstream**, not on the box he controls) but you do not start deleting his things while he watches.

### 4. Assume you cannot clean it

Once an attacker has been root, you can never be **sure** you found everything he left. The only safe path is the one you built in chapter 9: **rebuild from known-good code and data onto a fresh machine**, and throw the old one away (after you have taken your evidence copy). Cleaning a rooted server is like un-ringing a bell.

## Watch it done

"I have built us a little shop server," says Sorie, "and then I broke into it myself, so we have a real scene to work on. Let me show you the first thing you must fight: your own hands."

```console
$ cat > repo/setup.sh <<'END'
> #!/bin/sh
> set -e
> apt-get install -y -qq --no-install-recommends cron > /tmp/a 2>&1 || true
> useradd -m -s /bin/bash sorie 2>/dev/null || true
> echo "sorie:x" | chpasswd 2>/dev/null || true
> mkdir -p /srv/shop; echo "the real sales data" > /srv/shop/sales.txt
> END
$ chmod +x fresh.sh repo/setup.sh; sudo ./fresh.sh new victim repo > /dev/null; sudo ./fresh.sh run victim sh /repo/setup.sh > /dev/null 2>&1; echo "the shop is running"
$ # now the "attacker" leaves the usual traces: a hidden account, a SUID backdoor, a cron job
$ sudo ./fresh.sh run victim sh -c 'useradd -M -u 0 -o -s /bin/bash -d /root sys-helper 2>/dev/null; install -m 4755 /bin/dash /usr/local/bin/.hidden; echo "* * * * * root /usr/local/bin/.hidden -c id > /tmp/iwashere 2>&1" > /etc/cron.d/backup-helper'
$ echo "The scene is set. Sorie's hands want to delete that cron job RIGHT NOW. We will not. First we look."
```

"Feel that? The cron job is an attack happening every minute. Every instinct says delete it. But if I delete it now, I lose the time it was created, I lose the chance to see what else calls it, and I have learned nothing. **We copy the scene first.** That is the whole discipline, and it is hard precisely because it feels wrong."

## Lab

### Part A. Identify: is this real, and how bad? (sitting 1)

Before you raise the alarm, you spend five minutes making sure it is real, and getting a first idea of the scope. A false alarm that sends everyone home is expensive too.

**A1. Look, without touching.** Everything here only **reads**:

```console
$ v() { sudo ./fresh.sh run victim "$@"; }
$ echo "== accounts with root power (uid 0):"; v awk -F: '$3==0{print $1}' /etc/passwd
$ echo "== programs that can become root (SUID) outside the usual places:"; v find /usr/local /home /tmp /srv -perm -4000 -type f 2>/dev/null
$ echo "== scheduled jobs:"; v sh -c 'cat /etc/cron.d/* 2>/dev/null | grep -v "^#"'
```

Three findings, each one alone is proof: a **second account with uid 0** (a hidden root), a **SUID program** with a name that hides it (the leading dot), and a **cron job** that runs it as root every minute. This is real.

**A2. How far does it reach?** One server, or more? Look at where this server can connect, and who connects to it:

```console
$ v sh -c 'last -n 5 2>/dev/null | head; echo "---"; ls -la /root/.ssh 2>/dev/null; cat /root/.ssh/authorized_keys 2>/dev/null'
```

If there were an SSH key in `/root/.ssh/authorized_keys` that you do not recognise, that is the attacker's own key: he can come back any time, and you must assume every server that trusts this one is also at risk. (Here there is none; on a real incident this is the first thing you check.)

**A3. Raise the alarm, the right way.** Now, and only now, you say the words. Quietly, to the people on your plan, not in a company-wide message the attacker might read:

```text
To Sorie (and on the plan, Fatu): "I am declaring a security incident on kfl-shop, 08:14.
Confirmed: a hidden uid-0 account, a SUID backdoor, a cron job running as root.
I am moving to contain. Do not log in to the server. I will report every 30 minutes."
```

*A good place to stop.*

### Part B. Contain (sitting 2)

**B1. Cut the network, not the power.** You must stop the attacker reaching the server, and stop the server reaching others, **without** rebooting (which loses memory evidence) and without him noticing a fight.

```console
$ N=$(sudo cat /var/lib/machines/victim.number 2>/dev/null); echo "the server's network link is kfl$N"
$ sudo ip link set "kfl$N" down 2>/dev/null; echo "network cut at 08:16. The server is now an island."
$ v true 2>&1 | head -1 | cut -c1-60; echo "(we can still reach it through the host console, not over the network)"
```

On a real server containment is: pull the network cable, or block it at the **switch** or the **upstream firewall** — something the attacker on the box cannot undo. Never by a firewall rule **on** the compromised box, because he may be root there and can remove it, and changing it warns him.

**B2. Why not just power it off?** Because memory is evidence. A lot of modern attacks live only in memory and leave little on disk. Powering off is sometimes the right call (if data is actively being destroyed), but it is a **decision with a cost**, not a reflex. Name the trade-off:

| | Keeps | Loses |
|---|---|---|
| cut the network | memory, running processes, the attacker frozen in place | nothing, if done upstream |
| power off | stops active destruction instantly | memory, and a clean shutdown can trigger traps |

The default is **cut the network**. Power off only if something irreversible is happening right now.

*A good place to stop.*

### Part C. Preserve the evidence (sitting 3)

## Project 1: `collect-evidence.sh`

Before you change one thing on the server, you copy what matters, with times and checksums, into a place the attacker never touched. This is what an insurer, a lawyer or the police will ask for, and it is how **you** will learn how they got in.

Save this as `collect-evidence.sh`:

```bash
#!/usr/bin/env bash
# file: collect-evidence.sh
# Copies the evidence off a contained machine, read-only, with times and checksums.
# Usage: sudo collect-evidence.sh MACHINE OUT-DIR
set -euo pipefail
machine=${1:?"usage: collect-evidence.sh MACHINE OUT-DIR"} out=${2:?"where to?"}
in_() { sudo ./fresh.sh run "$machine" "$@"; }
case=$out/$machine-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p "$case"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$case/collection.log"; }
grab() { local name=$1; shift; in_ "$@" > "$case/$name" 2>>"$case/errors.log" || log "note: '$name' returned an error (may be normal)"; log "collected $name"; }

log "evidence collection for $machine begins. Collector: ${SUDO_USER:-root}"
# 1. Volatile first: what is running and connected, because it changes fastest
grab processes       sh -c 'ps -ef'
grab listening-ports sh -c 'ss -tulnp 2>/dev/null'
grab connections     sh -c 'ss -tnp state established 2>/dev/null'
grab loaded-modules  sh -c 'lsmod 2>/dev/null'
# 2. The accounts and the ways in
grab passwd          cat /etc/passwd
grab shadow-hashes   sh -c 'cut -d: -f1,2 /etc/shadow 2>/dev/null'     # names + hashes, to see which were changed
grab uid0-accounts   awk -F: '$3==0{print}' /etc/passwd
grab ssh-keys        sh -c 'for f in /root/.ssh/authorized_keys /home/*/.ssh/authorized_keys; do echo "== $f"; cat "$f" 2>/dev/null; done'
grab sudoers         sh -c 'cat /etc/sudoers /etc/sudoers.d/* 2>/dev/null'
# 3. What runs by itself, and the suspicious programs
grab cron            sh -c 'cat /etc/cron.d/* /etc/crontab /var/spool/cron/crontabs/* 2>/dev/null'
grab suid-files      find / -xdev -perm -4000 -type f 2>/dev/null
grab recent-changes  sh -c 'find /etc /usr/local /root /home -xdev -mtime -7 -type f 2>/dev/null | head -200'
# 4. The logs (a copy; the originals stay as they are)
grab auth-log        sh -c 'cat /var/log/auth.log 2>/dev/null'
grab audit-log       sh -c 'cat /var/log/audit/audit.log 2>/dev/null'
# 5. Seal it: a checksum of every piece, so nobody can say you changed it later
( cd "$case" && sha256sum ./* 2>/dev/null > MANIFEST.sha256 )
log "collection complete: $(find "$case" -type f | wc -l) files, sealed in MANIFEST.sha256"
echo "$case"
```

```console
$ shellcheck -e SC2012 collect-evidence.sh; sudo bash collect-evidence.sh victim evidence | tail -1
$ CASE=$(ls -d evidence/victim-* | tail -1); echo "== what we caught:"; grep -c . "$CASE/uid0-accounts"; cat "$CASE/uid0-accounts"; echo "== the backdoor cron:"; grep -v '^#' "$CASE/cron"
$ echo "== the seal holds:"; (cd "$CASE" && sha256sum -c MANIFEST.sha256 2>/dev/null | grep -c OK) ; echo "files verified"
```

Everything the attacker did is now frozen, off the machine, with a checksum and a time. You could hand this folder to anyone. **And you still have not changed the server**, so if you need to look again, the scene is intact.

*A good place to stop.*

### Part D. Eradicate and recover (sitting 4)

You do not clean the server. You **replace** it, exactly as in chapter 9, and you make sure the hole is closed **before** it goes back on the network.

**D1. Rebuild clean.** From code and backup, onto a fresh machine. (Here the "backup" is our `setup.sh`; on a real server it is your borg/restic vault.)

```console
$ sudo ./fresh.sh new clean-shop repo > /dev/null; sudo ./fresh.sh run clean-shop sh /repo/setup.sh > /dev/null 2>&1
$ echo "== does the clean machine have the backdoors? It must NOT:"; sudo ./fresh.sh run clean-shop sh -c 'awk -F: "\$3==0{print \$1}" /etc/passwd; find /usr/local -perm -4000; cat /etc/cron.d/* 2>/dev/null | grep -v "^#"'
```

One uid-0 account (`root`, as it should be), no SUID backdoor, no evil cron. The clean machine is clean because it was **built from the code**, not copied from the victim.

**D2. Close the hole first.** This is the step people skip, and it is why they get hit twice. You must know **how** the attacker got in, and close **that**, before the clean server faces the internet. From the evidence, suppose we found that root could sign in over SSH with a weak password. Then the baseline from last week's first lesson is not optional:

```console
$ sudo ./fresh.sh run clean-shop sh -c 'mkdir -p /etc/ssh/sshd_config.d; printf "PermitRootLogin no\nPasswordAuthentication no\n" > /etc/ssh/sshd_config.d/10-harden.conf; echo "hole closed: root login and passwords off over SSH"'
$ echo "And the watchman from the second lesson is installed BEFORE going live, so a second attempt is seen."
```

**D3. Only now, go live.** The clean, hardened, watched server gets the address and the network. The victim is kept, powered off, untouched, for further study and for the insurer, and then destroyed.

```console
$ echo "clean-shop goes live at 09:05. victim is preserved, offline, for the record."; sudo ./fresh.sh run clean-shop cat /srv/shop/sales.txt
```

*A good place to stop.*

### Part E. The plan and the report (sitting 5)

## Project 2: the two documents

The plan is written **before**, in a quiet moment. The report is written **after**. You need both.

Save this as `IR-PLAN.md`:

```text
# If we are hacked                                          Version 1, 1 January 2027. On paper: safe, Sorie's home, shop

## The words that start it
Anyone may say "I think we've been hacked." Saying it is never punished, even if it turns out to be nothing.
Then ONE person leads (Ama; if away, Fatu). They say: "I am declaring a security incident." Note the time.

## The first 30 minutes — in THIS order. Do not skip.
1. IDENTIFY: is it real? Look, do not touch. (uid-0 accounts, SUID in odd places, cron, strange SSH keys, strange connections.)
2. CONTAIN: cut the network UPSTREAM (switch / cloud console), not on the box. Do NOT reboot. Do NOT delete anything.
3. TELL: Sorie (076...), and only the people on this plan. Not a company-wide message.
4. PRESERVE: sudo collect-evidence.sh MACHINE evidence/   -> a sealed folder. Copy it to the vault.

## Then, without hurry
5. REBUILD clean from code + vault onto a NEW machine (see chapter 9: recover.sh).
6. CLOSE THE HOLE from the evidence, BEFORE the clean machine faces the network. Install the watchman.
7. GO LIVE. Keep the victim powered off and untouched for the insurer and for study.

## What NOT to do (the expensive mistakes)
- Do not reboot "to fix it" (loses memory evidence).
- Do not delete the attacker's files (loses evidence, teaches you nothing).
- Do not clean and reuse the old machine (you can never be sure it is clean).
- Do not log in and poke around as root (warns the attacker, changes timestamps).
- Do not hide it from Sorie or the insurer. Honesty is cheaper than it looks.

## Contacts
Sorie 076... | Fatu 077... | Insurer (policy KFL-2026) 078... | Our ISP (to block upstream) 099...

## Practised on
| 1 Jan 2027 | Ama | full drill, clean server live in ___ min, evidence sealed | next: 1 Apr, Fatu leads |
```

## Project 3, on your own: the drill (sitting 6 and 7)

Now run the whole thing against the clock, and let somebody else (or a card you do not read first) choose how the attacker got in. Write `drill.sh` that builds a victim with a **randomly chosen** way in, and a scoring sheet that checks you did the six steps **in order**.

The six things your drill must check:

1. you collected evidence **before** you changed the victim (check the victim's files were not modified after the incident time)
2. the evidence folder is sealed and verifies
3. the clean machine has **none** of the backdoors
4. the specific hole the attacker used is closed on the clean machine
5. the watchman is installed on the clean machine before it went live
6. the victim still exists, powered off, for the record

Hand in `drill.sh`, a filled `IR-PLAN.md`, and `INCIDENT-REPORT.md` for one run: a timeline with real times from your drill, what was taken, how they got in, what you changed, and what you will do so it does not happen again. Plan four hours.

## Solution

Save this as `drill.sh`:

```bash
#!/usr/bin/env bash
# file: drill.sh
# Sets up a victim with a random way in, then scores whether you responded in the right order.
# Usage: drill.sh setup         -> builds 'victim' with a random hole, writes .hole
#        drill.sh score CLEAN   -> checks your response to the 'victim'
set -uo pipefail
cd "$(dirname "$0")" || exit 1
in_() { local m=$1; shift; sudo ./fresh.sh run "$m" "$@"; }
case ${1:-} in
  setup)
    sudo ./fresh.sh new victim repo > /dev/null; in_ victim sh /repo/setup.sh > /dev/null 2>&1
    hole=$((RANDOM % 3))
    case $hole in
      0) in_ victim sh -c 'mkdir -p /etc/ssh/sshd_config.d; echo "PermitRootLogin yes" > /etc/ssh/sshd_config.d/00-bad.conf'; echo "ssh-root" > .hole ;;
      1) in_ victim sh -c 'useradd -M -u 0 -o -s /bin/bash evil 2>/dev/null; install -m 4755 /bin/dash /usr/local/bin/.bd'; echo "uid0-backdoor" > .hole ;;
      2) in_ victim sh -c 'echo "* * * * * root /bin/sh -c \"id>/tmp/x\"" > /etc/cron.d/evil'; echo "cron" > .hole ;;
    esac
    date -u +%FT%TZ > .incident-time; echo "victim is up. The clock starts. Respond with your plan; then: drill.sh score CLEAN-NAME" ;;
  score)
    clean=${2:?"the name of your clean machine"}; hole=$(cat .hole); t=$(cat .incident-time); s=0
    pt() { printf '%-5s %s\n' "$1" "$2"; [ "$1" = PASS ] && s=$((s+1)); }
    # 1. evidence collected before changing the victim: no victim file changed after the incident time
    changed=$(in_ victim sh -c "find /etc /usr/local -xdev -newermt '$t' -type f 2>/dev/null | wc -l")
    [ "${changed:-1}" = 0 ] && pt PASS "1. victim untouched since the incident (evidence preserved)" || pt FAIL "1. victim was modified after the incident ($changed files) -- you changed the scene"
    # 2. sealed evidence exists and verifies
    C=$(ls -d evidence/victim-* 2>/dev/null | tail -1)
    if [ -n "$C" ] && (cd "$C" && sha256sum -c MANIFEST.sha256 >/dev/null 2>&1); then pt PASS "2. evidence is sealed and verifies"; else pt FAIL "2. no sealed evidence folder"; fi
    # 3. clean machine has no backdoors
    bad=$(in_ "$clean" sh -c 'x=0; [ "$(awk -F: "\$3==0" /etc/passwd | wc -l)" -gt 1 ] && x=1; find /usr/local -perm -4000 -type f 2>/dev/null | grep -q . && x=1; grep -rqE "^[^#].*root" /etc/cron.d/ 2>/dev/null && x=1; echo $x')
    [ "$bad" = 0 ] && pt PASS "3. the clean machine has no backdoors" || pt FAIL "3. a backdoor is present on the clean machine"
    # 4. the specific hole is closed
    case $hole in
      ssh-root) closed=$(in_ "$clean" sh -c 'sshd -T 2>/dev/null | grep -q "permitrootlogin no" && echo yes') ;;
      uid0-backdoor) closed=$(in_ "$clean" sh -c '[ "$(awk -F: "\$3==0" /etc/passwd | wc -l)" = 1 ] && echo yes') ;;
      cron) closed=$(in_ "$clean" sh -c 'grep -rqE "^[^#]" /etc/cron.d/ 2>/dev/null && echo no || echo yes') ;;
    esac
    [ "${closed:-no}" = yes ] && pt PASS "4. the hole used ($hole) is closed on the clean machine" || pt FAIL "4. the hole used ($hole) is still open"
    # 5. watchman installed before go-live
    in_ "$clean" sh -c 'test -x /usr/local/sbin/watchman.sh -o -f /var/lib/kfl-watch/good.state' 2>/dev/null && pt PASS "5. the watchman is installed on the clean machine" || pt FAIL "5. no watchman on the clean machine"
    # 6. victim preserved
    sudo machinectl show victim >/dev/null 2>&1 || sudo test -d /var/lib/machines/victim && pt PASS "6. the victim is preserved for the record" || pt FAIL "6. the victim is gone -- you destroyed the evidence"
    echo "----"; echo "$s of 6 steps done right"; [ "$s" = 6 ] ;;
  *) echo "setup | score CLEAN" >&2; exit 2 ;;
esac
```

```console
$ shellcheck -e SC2012 drill.sh; chmod +x drill.sh; bash drill.sh setup | tail -1; cat .hole
$ # --- a GOOD response, in order ---
$ sudo bash collect-evidence.sh victim evidence > /dev/null; N=$(sudo cat /var/lib/machines/victim.number); sudo ip link set "kfl$N" down 2>/dev/null
$ sudo ./fresh.sh new clean repo > /dev/null; sudo ./fresh.sh run clean sh /repo/setup.sh > /dev/null 2>&1
$ hole=$(cat .hole); case $hole in ssh-root) sudo ./fresh.sh run clean sh -c 'mkdir -p /etc/ssh/sshd_config.d; echo "PermitRootLogin no" > /etc/ssh/sshd_config.d/10.conf';; cron) :;; esac
$ sudo ./fresh.sh run clean sh -c 'install -d /var/lib/kfl-watch; echo login:root > /var/lib/kfl-watch/good.state'
$ bash drill.sh score clean
```

If some steps fail, read which: the drill is honest about the order, not just the result. A clean server that went live **without** closing the hole scores a fail on step 4, even though it looks fine, because next week it would be hacked again.

```console
$ echo "--- clean up the drill ---"; for m in victim clean; do sudo ./fresh.sh end $m 2>/dev/null; done; rm -f .hole .incident-time; echo done
```

**Compare with yours.** Does your drill check that you collected evidence **before** touching the victim (step 1)? That is the one people fail, and the one that matters most. And does it insist the hole is closed, not just that the server looks clean?

## Hand in

```console
$ sudo ./fresh.sh end victim 2>/dev/null; sudo ./fresh.sh end clean-shop 2>/dev/null
$ printf '%s\n' '# Responding to a break-in' '' '- `IR-PLAN.md`: the plan, on paper, practised' '- `collect-evidence.sh`: copy the scene, sealed, before changing anything' '- `drill.sh`: build a victim with a random hole, score the response in order' '- `INCIDENT-REPORT.md`: one run, with real times' '' 'The six steps: prepare, identify, contain, preserve, eradicate & recover, learn.' > README.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"; git add -A 2>/dev/null; git commit -qm "Incident response: the six steps, evidence, and a drill" 2>&1 | tail -1; git ls-files | head
```

Add `INCIDENT-REPORT.md` and the filled `IR-PLAN.md`. This is piece 30 of your portfolio, and the capstone of the security weeks.

## Common mistakes

| You see | Why | Do |
|---|---|---|
| you rebooted and lost the evidence | the instinct to "fix it" | contain by cutting the network, never reboot first |
| you deleted the backdoor at once | it felt like progress | copy the scene first; you need it to learn and to prove |
| the clean server gets hacked again | you restored onto the same hole | close the hole, from the evidence, before go-live |
| the attacker destroyed everything when you fought | you contained on the box he controlled | cut upstream, quietly |
| the insurer will not pay | no sealed evidence, no times | `collect-evidence.sh`, checksums, a timeline |
| nobody knew what to do | the plan was in your head | write it, put it on paper, practise it |
| you cleaned and reused the old machine | "it looks fine now" | you can never be sure; rebuild fresh |

## Go deeper

**The frameworks.** Your six steps are the NIST incident-response cycle (Preparation, Detection & Analysis, Containment Eradication & Recovery, Post-incident). SANS teaches six steps with almost the same names. Reading one of these after this lesson, you will find you already know the shape; they add the detail and the paperwork a large organisation needs.

**Memory forensics.** Professionals capture the server's memory before anything else (with tools like LiME and Volatility), because that is where a modern attacker often lives. It is beyond a shop server, but know that "cut the network, do not reboot" is partly to keep that memory alive for someone who can read it.

**Chain of custody.** For evidence to stand up legally, you must be able to show it was not tampered with from collection onward: who held it, when, sealed with checksums. Your `MANIFEST.sha256` and `collection.log` are the start of that.

**Tabletop exercises.** You do not always need a real drill. Sitting around a table and talking through "what would we do if..." finds most of the holes in a plan, cheaply. Do one every quarter.

## Check yourself

1. Name the six steps in order.
2. Why do you not reboot a compromised server first?
3. How do you contain without the attacker destroying everything?
4. Why copy the evidence before deleting the attacker's files?
5. Why rebuild fresh instead of cleaning the old machine?
6. What must you do before the clean machine faces the network?
7. What three things do you check first to see if an incident is real?
8. Who may declare an incident, and what is the first thing the leader does?

**Answers.** 1: prepare, identify, contain, preserve, eradicate & recover, learn (concept). 2: it wipes memory, where the attacker often lives (concept). 3: cut the network upstream, quietly, not on the box he controls (B1). 4: you need it to learn how they got in and to prove what happened (concept). 5: you can never be sure you found everything (concept). 6: close the hole they used, and install the watchman (D2). 7: uid-0 accounts, SUID in odd places, cron jobs and strange SSH keys (A1). 8: anyone; the leader notes the time and says "I am declaring an incident" (plan).

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** Add a step to `collect-evidence.sh` that records the exact time on the machine and the time on your own, so the times in the evidence can be lined up. *Hint: clocks drift.*
- **Medium.** Add a fourth way in to `drill.sh`: an extra SSH key in `/root/.ssh/authorized_keys`, and the matching check that it is gone on the clean machine. *Hint: this is the sneakiest, because it survives a password change.*
- **Hard.** Write `timeline.sh` that reads a sealed evidence folder and builds a timeline from the file times and the logs: when the account was made, when the cron job appeared, when they last signed in. *Hint: `stat -c '%Y %n'`, and the auth log. This is the heart of a real report.*

## Quick reference

| I want | Way |
|---|---|
| see without touching | `ps -ef`, `ss -tulnp`, `find / -perm -4000`, read `/etc/cron.d` |
| contain | cut the network upstream; do NOT reboot |
| collect evidence | `sudo collect-evidence.sh MACHINE evidence/` |
| verify a seal | `cd CASE && sha256sum -c MANIFEST.sha256` |
| rebuild clean | `recover.sh` (chapter 9), from code + vault |
| close the hole | harden-score.sh and the baseline (week 10 lesson 1) |
| practise | `drill.sh setup`, respond, `drill.sh score` |

## Workplace note

The most important thing in this lesson is not a command. It is a feeling you must learn to overrule. When you see the first real sign, your body will flood with the urge to make it go away fast: delete the file, reboot the box, tell nobody and quietly fix it. Every instinct points the wrong way. The professional does the slow, calm, frightening-feeling thing: stop, note the time, copy the scene, tell one person, follow the plan. If you can train your hands to do that while your head is afraid, you are worth more to a company than any tool it can buy. And the only way to train them is to practise before it is real. That is why, next quarter, you will do this again.
