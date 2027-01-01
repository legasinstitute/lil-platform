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
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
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

A real compromised server is handled as a **disk image**: you copy its disk, and you examine the copy **offline**, never booting it, so it cannot phone home, overwrite its own tracks, or notice you looking. We do the same here with an ordinary folder that stands for the server's disk, so every command is the real command and nothing needs root or a running machine.

```console
$ mkdir -p ~/lil/linux/w10/incident/evidence && cd ~/lil/linux/w10/incident
$ command -v awk find grep sha256sum cp > /dev/null && echo "tools present"
tools present
```

The helper that makes and throws away a server's disk. Save this as `server.sh`:

```bash
#!/usr/bin/env bash
# file: server.sh
# A COPY of a server's disk, as an ordinary folder, examined WITHOUT booting it --
# the way a responder works on an image of a compromised machine, offline.
# Usage: bash server.sh new NAME    build a fresh server disk under ./disks/NAME
#        bash server.sh path NAME   print the folder that holds that disk
#        bash server.sh end NAME    throw the copy away
set -euo pipefail
what=${1:?"new NAME | path NAME | end NAME"} name=${2:?"the disk name"}
dir="$PWD/disks/$name"
case $what in
  new)
    rm -rf "$dir"
    mkdir -p "$dir"/etc/cron.d "$dir"/etc/ssh/sshd_config.d "$dir"/usr/local/bin \
             "$dir"/root/.ssh "$dir"/home "$dir"/srv/shop "$dir"/var/log
    echo "$name" > "$dir/etc/hostname"
    # a believable baseline of a working Ubuntu server (the state a clean build would have)
    cat > "$dir/etc/passwd" <<'P'
root:x:0:0:root:/root:/bin/bash
daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin
www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin
sshd:x:104:65534::/run/sshd:/usr/sbin/nologin
P
    printf 'root:x:0:\nsudo:x:27:\n' > "$dir/etc/group"
    printf 'root:!:19700::::::\n'    > "$dir/etc/shadow"
    : > "$dir/var/log/auth.log"
    echo "$name is ready" ;;
  path) echo "$dir" ;;
  end)  rm -rf "$dir"; echo "$name is gone" ;;
  *) echo "new NAME | path NAME | end NAME" >&2; exit 2 ;;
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
$ chmod +x server.sh; bash server.sh new victim > /dev/null; V=$(bash server.sh path victim)
$ printf 'sorie:x:1001:1001:Sorie Kanu:/home/sorie:/bin/bash\n' >> "$V/etc/passwd"; echo "the real sales data" > "$V/srv/shop/sales.txt"; echo "the shop's disk is imaged and ready"
the shop's disk is imaged and ready
$ # now the attacker's traces, left on the disk: a hidden root account, a SUID backdoor, a cron job
$ printf 'sys-helper:x:0:0::/root:/bin/bash\n' >> "$V/etc/passwd"
$ cp /bin/dash "$V/usr/local/bin/.hidden" && chmod 4755 "$V/usr/local/bin/.hidden"
$ printf '* * * * * root /usr/local/bin/.hidden -c id > /tmp/iwashere 2>&1\n' > "$V/etc/cron.d/backup-helper"
$ echo "The scene is set. Sorie's hands want to delete that cron job RIGHT NOW. We will not. First we look."
The scene is set. Sorie's hands want to delete that cron job RIGHT NOW. We will not. First we look.
```

"Feel that? That cron line runs the backdoor every minute whenever the server is on. Every instinct says log straight in and delete it. But if I did, I would lose the time it was made, I would lose the chance to see what else calls it, and I would learn nothing. **We copy the scene first, and we examine the copy offline — we never boot it.** A disk you do not start cannot phone home, cannot overwrite its own tracks, and cannot notice you looking. That discipline is hard precisely because it feels wrong."

## Lab

### Part A. Identify: is this real, and how bad? (sitting 1)

Before you raise the alarm, you spend five minutes making sure it is real, and getting a first idea of the scope. A false alarm that sends everyone home is expensive too.

**A1. Look, without touching.** Everything here only **reads** the disk:

```console
$ V=$(bash server.sh path victim)
$ echo "== accounts with root power (uid 0):"; awk -F: '$3==0{print $1}' "$V/etc/passwd"
== accounts with root power (uid 0):
root
sys-helper
$ echo "== programs that can become root (SUID), outside the usual places:"; find "$V/usr/local" "$V/home" "$V/srv" -perm -4000 -type f 2>/dev/null
== programs that can become root (SUID), outside the usual places:
/home/ama/lil/linux/w10/incident/disks/victim/usr/local/bin/.hidden
$ echo "== scheduled jobs:"; grep -vh '^#' "$V"/etc/cron.d/* 2>/dev/null || echo "(none)"
== scheduled jobs:
* * * * * root /usr/local/bin/.hidden -c id > /tmp/iwashere 2>&1
```

Three findings, each one alone is proof: a **second account with uid 0** (a hidden root), a **SUID program** with a name that hides it (the leading dot), and a **cron job** that runs it as root every minute. This is real.

**A2. How far does it reach?** One server, or more? An attacker who left his own SSH key in `root`'s trusted keys can come back any time, and every server that trusts this one is then also at risk. So you read that file first:

```console
$ echo "== root's authorised SSH keys (an attacker often adds one):"; cat "$V/root/.ssh/authorized_keys" 2>/dev/null || echo "(none here -- good; on a real incident this is the first thing you check)"
== root's authorised SSH keys (an attacker often adds one):
(none here -- good; on a real incident this is the first thing you check)
```

(Here there is none. If there were a key you did not recognise, that is the attacker's own, and the incident is bigger than one machine.)

**A3. Raise the alarm, the right way.** Now, and only now, you say the words. Quietly, to the people on your plan, not in a company-wide message the attacker might read:

```text
To Sorie (and on the plan, Fatu): "I am declaring a security incident on kfl-shop, 08:14.
Confirmed: a hidden uid-0 account, a SUID backdoor, a cron job running as root.
I am moving to contain. Do not log in to the server. I will report every 30 minutes."
```

*A good place to stop.*

### Part B. Contain (sitting 2)

**B1. Cut the network, not the power.** On the real server you must stop the attacker reaching it, and stop it reaching others, **without** rebooting (which loses memory evidence) and without him noticing a fight. You do that by cutting the network **upstream** — pull the cable, or block it at the **switch** or the **upstream firewall**, something the attacker on the box cannot undo. Never with a firewall rule **on** the compromised box: he may be root there and can remove it, and changing it warns him.

In this lab the server is already held the safest way of all: as a **copy of its disk that we never boot**. A disk that is not running is perfectly contained — it cannot reach the network, cannot overwrite its own evidence, and cannot tell the attacker anything. Everything from here on reads or copies that disk; nothing starts it up.

```console
$ V=$(bash server.sh path victim); cat "$V/etc/hostname"; echo "we read the server's disk, and the server is not running"
victim
we read the server's disk, and the server is not running
$ ls -la "$V/etc/cron.d/"
total 12
drwxr-xr-x 2 root root 4096 Jan  1 13:59 .
drwxr-xr-x 4 root root 4096 Jan  1 13:59 ..
-rw-r--r-- 1 root root   65 Jan  1 13:59 backup-helper
```

We examined the server's files without the server being on. That is containment and evidence-preservation in one move.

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
# Copies the durable evidence off a copy of the server's disk, with times and checksums.
# Usage: collect-evidence.sh DISK-FOLDER OUT-FOLDER
set -euo pipefail
disk=${1:?"usage: collect-evidence.sh DISK-FOLDER OUT-FOLDER"} out=${2:?"where to?"}
case=$out/$(basename "$disk")-$(date -u +%Y%m%dT%H%M%SZ); mkdir -p "$case"
log() { echo "$(date -u +%FT%TZ) $*" | tee -a "$case/collection.log" > /dev/null; }
# Record WHEN and from WHAT, so the times in the evidence can be trusted and lined up later.
{ echo "disk image of: $disk"; echo "collected at:   $(date -u +%FT%TZ) (UTC)"; echo "collector:      ${USER:-unknown}"; } > "$case/about.txt"; log "about.txt"
# NOTE: memory and running processes (ps, ss, open connections) are VOLATILE -- they vanish when the
# box goes off, so on a LIVE server a responder captures them FIRST, before imaging the disk (tools
# such as LiME for memory; see Go deeper). We work from the disk image, so from here it is all
# durable, on-disk evidence: the accounts, the ways in, the scheduled jobs, the SUID programs, the logs.
awk -F: '$3==0{print}' "$disk/etc/passwd" > "$case/uid0-accounts"; log "uid0-accounts"
cp "$disk/etc/passwd" "$case/passwd"; log "passwd"
cut -d: -f1,2 "$disk/etc/shadow" 2>/dev/null > "$case/shadow-hashes" || true; log "shadow-hashes (names + hashes)"
{ for f in "$disk/root/.ssh/authorized_keys" "$disk"/home/*/.ssh/authorized_keys; do [ -f "$f" ] && { echo "== $f"; cat "$f"; }; done; } > "$case/ssh-keys" 2>/dev/null || true; log "ssh-keys"
cat "$disk"/etc/cron.d/* "$disk/etc/crontab" 2>/dev/null > "$case/cron" || true; log "cron"
find "$disk" -perm -4000 -type f 2>/dev/null > "$case/suid-files" || true; log "suid-files"
cp "$disk/var/log/auth.log" "$case/auth-log" 2>/dev/null || true; log "auth-log"
log "complete: $(find "$case" -type f | wc -l) files"
# Seal it LAST, after every other file is final: a checksum of each piece, so nobody can say you
# changed it later. The manifest is written to a hidden name and moved in, so it never hashes itself.
( cd "$case" && sha256sum -- * > .manifest && mv .manifest MANIFEST.sha256 )
echo "$case"
```

```console
$ shellcheck collect-evidence.sh; V=$(bash server.sh path victim); bash collect-evidence.sh "$V" evidence | tail -1
evidence/victim-20270101T135910Z
$ CASE=$(ls -d evidence/victim-* | tail -1); echo "== what we caught:"; cat "$CASE/uid0-accounts"; echo "== the backdoor cron:"; grep -v '^#' "$CASE/cron"
== what we caught:
root:x:0:0:root:/root:/bin/bash
sys-helper:x:0:0::/root:/bin/bash
== the backdoor cron:
* * * * * root /usr/local/bin/.hidden -c id > /tmp/iwashere 2>&1
$ echo "== the seal holds:"; (cd "$CASE" && sha256sum -c MANIFEST.sha256 2>/dev/null | grep -c OK); echo "files verified"
== the seal holds:
9
files verified
```

Everything the attacker did is now frozen, off the disk, with a checksum and a time. You could hand this folder to anyone. **And you still have not changed the server's disk**, so if you need to look again, the scene is intact.

*A good place to stop.*

### Part D. Eradicate and recover (sitting 4)

You do not clean the server. You **replace** it, exactly as in chapter 9, and you make sure the hole is closed **before** it goes back on the network.

**D1. Rebuild clean.** From code and backup, onto a fresh disk. (The fresh disk is the known-good OS image; the user and the sales data are restored from your code and your vault, not copied from the victim.)

```console
$ bash server.sh new clean-shop > /dev/null; C=$(bash server.sh path clean-shop)
$ printf 'sorie:x:1001:1001:Sorie Kanu:/home/sorie:/bin/bash\n' >> "$C/etc/passwd"; echo "the real sales data" > "$C/srv/shop/sales.txt"   # restored from code + vault
$ echo "== does the clean disk have the backdoors? It must NOT:"; awk -F: '$3==0{print $1}' "$C/etc/passwd"; find "$C/usr/local" "$C/home" "$C/srv" -perm -4000 -type f 2>/dev/null; grep -vh '^#' "$C"/etc/cron.d/* 2>/dev/null || echo "(no cron jobs -- clean)"
== does the clean disk have the backdoors? It must NOT:
root
(no cron jobs -- clean)
```

One uid-0 account (`root`, as it should be), no SUID backdoor, no evil cron. The clean disk is clean because it was **built from the image and the code**, not copied from the victim.

**D2. Close the hole first.** This is the step people skip, and it is why they get hit twice. You must know **how** the attacker got in, and close **that**, before the clean server faces the internet. From the evidence, suppose we found that root could sign in over SSH with a weak password. Then the baseline from last week's first lesson is not optional:

```console
$ mkdir -p "$C/etc/ssh/sshd_config.d"; printf 'PermitRootLogin no\nPasswordAuthentication no\n' > "$C/etc/ssh/sshd_config.d/10-harden.conf"; echo "hole closed: root login and passwords off over SSH"
hole closed: root login and passwords off over SSH
$ install -d "$C/var/lib/kfl-watch"; echo "login:root" > "$C/var/lib/kfl-watch/good.state"; echo "the watchman from the second lesson is installed BEFORE going live, so a second attempt is seen"
the watchman from the second lesson is installed BEFORE going live, so a second attempt is seen
```

**D3. Only now, go live.** The clean, hardened, watched server gets the address and the network. The victim's disk is kept, untouched, for further study and for the insurer, and then destroyed.

```console
$ echo "clean-shop goes live at 09:05. victim is preserved, untouched, for the record."; cat "$C/srv/shop/sales.txt"
clean-shop goes live at 09:05. victim is preserved, untouched, for the record.
the real sales data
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
4. PRESERVE: image the disk, then collect-evidence.sh DISK evidence/  -> a sealed folder. Copy it to the vault.

## Then, without hurry
5. REBUILD clean from code + vault onto a NEW machine (see chapter 9: recover.sh).
6. CLOSE THE HOLE from the evidence, BEFORE the clean machine faces the network. Install the watchman.
7. GO LIVE. Keep the victim's disk untouched for the insurer and for study.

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
6. the victim still exists, untouched, for the record

Hand in `drill.sh`, a filled `IR-PLAN.md`, and `INCIDENT-REPORT.md` for one run: a timeline with real times from your drill, what was taken, how they got in, what you changed, and what you will do so it does not happen again. Plan four hours.

## Solution

Save this as `drill.sh`:

```bash
#!/usr/bin/env bash
# file: drill.sh
# setup [HOLE]  build 'victim' with a way in (HOLE = ssh-root | uid0-backdoor | cron; random if omitted)
# score CLEAN   check your response to 'victim' against the clean disk you rebuilt
set -uo pipefail
cd "$(dirname "$0")" || exit 1
vdir() { bash server.sh path victim; }
case ${1:-} in
  setup)
    bash server.sh new victim > /dev/null; V=$(vdir)
    printf 'sorie:x:1001:1001:Sorie Kanu:/home/sorie:/bin/bash\n' >> "$V/etc/passwd"   # the legit shop user
    # the break-in itself, the same every time: a hidden root and a SUID backdoor
    printf 'sys-helper:x:0:0::/root:/bin/bash\n' >> "$V/etc/passwd"
    cp /bin/dash "$V/usr/local/bin/.bd" && chmod 4755 "$V/usr/local/bin/.bd"
    case ${2:-$((RANDOM % 3))} in                                                      # plus ONE way in, to find and close
      0|ssh-root)      mkdir -p "$V/etc/ssh/sshd_config.d"; echo "PermitRootLogin yes" > "$V/etc/ssh/sshd_config.d/00-bad.conf"; echo "ssh-root" > .hole ;;
      1|uid0-backdoor) echo "uid0-backdoor" > .hole ;;
      2|cron)          echo '* * * * * root /bin/sh -c "id>/tmp/x"' > "$V/etc/cron.d/evil"; echo "cron" > .hole ;;
    esac
    sleep 1; date -u +%FT%TZ > .incident-time   # the clock starts strictly after the scene is set
    echo "victim disk ready. The clock starts. Respond, then: drill.sh score CLEAN-NAME" ;;
  score)
    clean=${2:?"the name of your clean disk"}; C=$(bash server.sh path "$clean"); hole=$(cat .hole); t=$(cat .incident-time); V=$(vdir); s=0
    pt() { printf '%-5s %s\n' "$1" "$2"; [ "$1" = PASS ] && s=$((s+1)); }
    # 1. evidence collected before changing the victim: no victim file changed after the incident time
    changed=$(find "$V" -type f -newermt "$t" 2>/dev/null | wc -l)
    [ "${changed:-1}" = 0 ] && pt PASS "1. victim disk untouched since the incident (evidence preserved)" || pt FAIL "1. victim changed after the incident ($changed files) -- you changed the scene"
    # 2. sealed evidence exists and verifies
    E=$(ls -d evidence/victim-* 2>/dev/null | tail -1)
    if [ -n "$E" ] && (cd "$E" && sha256sum -c MANIFEST.sha256 > /dev/null 2>&1); then pt PASS "2. evidence is sealed and verifies"; else pt FAIL "2. no sealed evidence folder"; fi
    # 3. clean disk has no backdoors
    b=0
    [ "$(awk -F: '$3==0' "$C/etc/passwd" | wc -l)" -gt 1 ] && b=1
    [ -n "$(find "$C/usr/local" -perm -4000 -type f 2>/dev/null)" ] && b=1
    grep -rqs '/tmp/x' "$C/etc/cron.d/" 2>/dev/null && b=1
    [ "$b" = 0 ] && pt PASS "3. the clean disk has no backdoors" || pt FAIL "3. a backdoor is present on the clean disk"
    # 4. the specific hole is closed
    case $hole in
      ssh-root)      grep -rqiE '^[[:space:]]*PermitRootLogin[[:space:]]+no' "$C/etc/ssh/sshd_config.d/" 2>/dev/null && cl=yes || cl=no ;;
      uid0-backdoor) [ "$(awk -F: '$3==0' "$C/etc/passwd" | wc -l)" = 1 ] && cl=yes || cl=no ;;
      cron)          grep -rqs '/tmp/x' "$C/etc/cron.d/" 2>/dev/null && cl=no || cl=yes ;;
    esac
    [ "${cl:-no}" = yes ] && pt PASS "4. the hole used ($hole) is closed on the clean disk" || pt FAIL "4. the hole used ($hole) is still open"
    # 5. watchman installed before go-live
    { [ -f "$C/usr/local/sbin/watchman.sh" ] || [ -f "$C/var/lib/kfl-watch/good.state" ]; } && pt PASS "5. the watchman is installed on the clean disk" || pt FAIL "5. no watchman on the clean disk"
    # 6. victim preserved
    [ -d "$V" ] && pt PASS "6. the victim disk is preserved for the record" || pt FAIL "6. the victim is gone -- you destroyed the evidence"
    echo "----"; echo "$s of 6 steps done right"; [ "$s" = 6 ] ;;
  *) echo "setup [HOLE] | score CLEAN" >&2; exit 2 ;;
esac
```

```console
$ shellcheck drill.sh; chmod +x drill.sh; bash drill.sh setup ssh-root | tail -1; cat .hole

In drill.sh line 27:
    [ "${changed:-1}" = 0 ] && pt PASS "1. victim disk untouched since the incident (evidence preserved)" || pt FAIL "1. victim changed after the incident ($changed files) -- you changed the scene"
                            ^-- SC2015 (info): Note that A && B || C is not if-then-else. C may run when A is true.


In drill.sh line 29:
    E=$(ls -d evidence/victim-* 2>/dev/null | tail -1)
        ^-- SC2012 (info): Use find instead of ls to better handle non-alphanumeric filenames.


In drill.sh line 36:
    [ "$b" = 0 ] && pt PASS "3. the clean disk has no backdoors" || pt FAIL "3. a backdoor is present on the clean disk"
                 ^-- SC2015 (info): Note that A && B || C is not if-then-else. C may run when A is true.


In drill.sh line 43:
    [ "${cl:-no}" = yes ] && pt PASS "4. the hole used ($hole) is closed on the clean disk" || pt FAIL "4. the hole used ($hole) is still open"
                          ^-- SC2015 (info): Note that A && B || C is not if-then-else. C may run when A is true.


In drill.sh line 45:
    { [ -f "$C/usr/local/sbin/watchman.sh" ] || [ -f "$C/var/lib/kfl-watch/good.state" ]; } && pt PASS "5. the watchman is installed on the clean disk" || pt FAIL "5. no watchman on the clean disk"
                                                                                            ^-- SC2015 (info): Note that A && B || C is not if-then-else. C may run when A is true.


In drill.sh line 47:
    [ -d "$V" ] && pt PASS "6. the victim disk is preserved for the record" || pt FAIL "6. the victim is gone -- you destroyed the evidence"
                ^-- SC2015 (info): Note that A && B || C is not if-then-else. C may run when A is true.

For more information:
  https://www.shellcheck.net/wiki/SC2012 -- Use find instead of ls to better ...
  https://www.shellcheck.net/wiki/SC2015 -- Note that A && B || C is not if-t...
victim disk ready. The clock starts. Respond, then: drill.sh score CLEAN-NAME
ssh-root
$ # --- a GOOD response, in order ---
$ V=$(bash server.sh path victim); bash collect-evidence.sh "$V" evidence > /dev/null; echo "evidence sealed; the victim disk is left untouched"
evidence sealed; the victim disk is left untouched
$ bash server.sh new clean > /dev/null; C=$(bash server.sh path clean); printf 'sorie:x:1001:1001::/home/sorie:/bin/bash\n' >> "$C/etc/passwd"; echo "the real sales data" > "$C/srv/shop/sales.txt"
$ case $(cat .hole) in ssh-root) mkdir -p "$C/etc/ssh/sshd_config.d"; printf 'PermitRootLogin no\n' > "$C/etc/ssh/sshd_config.d/10.conf" ;; esac
$ install -d "$C/var/lib/kfl-watch"; echo "login:root" > "$C/var/lib/kfl-watch/good.state"
$ bash drill.sh score clean
PASS  1. victim disk untouched since the incident (evidence preserved)
PASS  2. evidence is sealed and verifies
PASS  3. the clean disk has no backdoors
PASS  4. the hole used (ssh-root) is closed on the clean disk
PASS  5. the watchman is installed on the clean disk
PASS  6. the victim disk is preserved for the record
----
6 of 6 steps done right
```

If some steps fail, read which: the drill is honest about the order, not just the result. A clean server that went live **without** closing the hole scores a fail on step 4, even though it looks fine, because next week it would be hacked again.

```console
$ echo "--- clean up the drill ---"; for m in victim clean; do bash server.sh end $m > /dev/null 2>&1; done; rm -f .hole .incident-time; echo done
--- clean up the drill ---
done
```

**Compare with yours.** Does your drill check that you collected evidence **before** touching the victim (step 1)? That is the one people fail, and the one that matters most. And does it insist the hole is closed, not just that the server looks clean?

## Hand in

```console
$ bash server.sh end victim > /dev/null 2>&1; bash server.sh end clean-shop > /dev/null 2>&1; rm -rf disks; echo "throwaway disks removed"
throwaway disks removed
$ printf '%s\n' '# Responding to a break-in' '' '- `server.sh`: make and throw away a copy of a server disk, examined offline' '- `collect-evidence.sh`: copy the scene, sealed, before changing anything' '- `drill.sh`: build a victim with a random hole, score the response in order' '- `IR-PLAN.md` and `INCIDENT-REPORT.md`: the plan, and one run with real times' '' 'The six steps: prepare, identify, contain, preserve, eradicate & recover, learn.' > README.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"; git add -A 2>/dev/null; git commit -qm "Incident response: the six steps, evidence, and a drill" 2>&1 | tail -1
$ git ls-files | head
IR-PLAN.md
README.md
collect-evidence.sh
drill.sh
evidence/victim-20270101T135910Z/MANIFEST.sha256
evidence/victim-20270101T135910Z/about.txt
evidence/victim-20270101T135910Z/auth-log
evidence/victim-20270101T135910Z/collection.log
evidence/victim-20270101T135910Z/cron
evidence/victim-20270101T135910Z/passwd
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

**Mounting a real disk image.** Here the "disk" is a folder, so you read its files directly and safely. On a real machine you make a bit-for-bit image of the disk (`dd`, or your cloud's snapshot), then mount that image **read-only** on another machine and read its files the same way. The rule is the same: examine the evidence from the outside, and never run the compromised disk's own programs, which may be trojaned.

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

- **Easy.** Add a step to `collect-evidence.sh` that also records the disk's own clock against yours, so the times in the evidence can be lined up. *Hint: clocks drift; write both times into `about.txt`.*
- **Medium.** Add a fourth way in to `drill.sh`: an extra SSH key in `root/.ssh/authorized_keys`, and the matching check that it is gone on the clean disk. *Hint: this is the sneakiest, because it survives a password change.*
- **Hard.** Write `timeline.sh` that reads a sealed evidence folder and builds a timeline from the file times and the logs: when the account was made, when the cron job appeared, when they last signed in. *Hint: `stat -c '%Y %n'`, and the auth log. This is the heart of a real report.*

## Quick reference

| I want | Way |
|---|---|
| see without touching | read the disk's files: `awk -F: '$3==0' DISK/etc/passwd`, `find DISK -perm -4000`, read `DISK/etc/cron.d` |
| contain | cut the network upstream; do NOT reboot. In the lab: never boot the disk |
| collect evidence | `collect-evidence.sh DISK evidence/` |
| verify a seal | `cd CASE && sha256sum -c MANIFEST.sha256` |
| rebuild clean | `recover.sh` (chapter 9), from the image + code + vault |
| close the hole | the baseline from week 10 lesson 1 |
| practise | `drill.sh setup`, respond, `drill.sh score clean` |

## Workplace note

The most important thing in this lesson is not a command. It is a feeling you must learn to overrule. When you see the first real sign, your body will flood with the urge to make it go away fast: delete the file, reboot the box, tell nobody and quietly fix it. Every instinct points the wrong way. The professional does the slow, calm, frightening-feeling thing: stop, note the time, copy the scene, tell one person, follow the plan. If you can train your hands to do that while your head is afraid, you are worth more to a company than any tool it can buy. And the only way to train them is to practise before it is real. That is why, next quarter, you will do this again.
