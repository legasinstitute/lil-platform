---
id: m3-system-project
lang: en
title: "Project: document and baseline a Linux system"
minutes: 480
outcomes:
  - "Produce a complete profile of a Linux system that a colleague can work from."
  - "Write the profile by hand first, then as a program."
  - "Find out what changed on a server by comparing two baselines."
  - "Use a baseline to solve a real fault, step by step."
  - "Build one more tool completely on your own, and check it against a list."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-31}
book: complete
---
## Ticket

**From:** Sorie Kanu
**Subject:** Know a system inside out

We take over a server from a company that has closed. There is no documentation and nobody to ask. Next month it must run our stock system.

Give me a document that answers any question I could ask about this machine: what it is, what it has, who can enter, what runs on it, and what "normal" looks like. Then make it repeatable, because in a month I will ask you the most important question in our work: **what has changed?**

## Before you begin

You need lessons 1 and 2. This project joins everything from them, and it has three parts:

| Part | What you build | Help |
|---|---|---|
| 1 | the baseline by hand | every command is shown |
| 2 | `baseline.sh` and `changed.sh` | built together, in steps |
| 3 | your own tool | a description and a checklist, no steps. A full solution is at the end, for afterwards |

This is on purpose: first you follow, then you build with help, then you build alone. Take a week of evenings.

```console
$ sudo systemctl start ssh
$ mkdir -p ~/lil/linux/w01/baseline
$ cd ~/lil/linux/w01/baseline
$ git init -q -b main
$ git config user.name "Ama Kamara"; git config user.email "ama@example.org"
```

## Concept

### What a baseline is

A **baseline** is a description of a system on a day when it was well. A nurse writes down your weight and blood pressure when you are healthy, so that a doctor can recognise illness later. Without it, every number is only a number. Is 70 percent of the disk a lot? If it was 20 percent last week, it is an alarm. If it has been 70 for three years, it is Tuesday.

### Six questions that describe any machine

| Question | Where the answers live | Why somebody will need it |
|---|---|---|
| 1. **What is it?** | `/etc/os-release`, `uname`, `hostnamectl` | is it still supported? Which instructions fit? |
| 2. **What does it have?** | `nproc`, `free`, `lsblk`, `df` | is it large enough for the job? |
| 3. **Who can enter?** | `/etc/passwd`, `/etc/group`, `sudo` rules | who must be removed when they leave the company? |
| 4. **What runs on it?** | `systemctl`, `ss`, timers | what stops if we switch it off? |
| 5. **What was set up differently from normal?** | `/etc`, the package system | what must we repeat on a new machine? |
| 6. **What is normal?** | load, memory, disk on a quiet day | is today different? |

### Facts, and what they mean

A page full of command output is not documentation. For each fact, write what it **means** and what somebody should **do** about it. Compare:

| Poor | Good |
|---|---|
| `Ubuntu 24.04` | Ubuntu 24.04. Standard support until 2029. Plan the upgrade in 2028. |
| `/dev/sda1 87%` | The disk is 87 percent full, mostly old logs in `/var/log/app`. Clean them before March. |
| `ssh, cron, nginx` | nginx serves the stock page on port 80. If it stops, Bo cannot sell. |

### Two kinds of facts

- **Slow facts** change only when somebody does something: users, open ports, installed packages, settings. If one changes and nobody knows why, find out at once.
- **Fast facts** change by themselves all the time: load, free memory, uptime, the numbers of processes.

If you mix them in one file, every comparison shows a hundred differences and you stop reading. **Keep them apart.** This one decision makes the tool in part 2 useful.

## Watch it done

Sorie takes over a machine. He asks the first of the six questions, and thinks aloud about what the answer means.

```console
$ . /etc/os-release; echo "$PRETTY_NAME"
Ubuntu 24.04 LTS
$ uname -srm
Linux 6.18.44-fc-v5796 x86_64
$ uptime -s
2026-12-31 10:03:50
$ apt-mark showmanual | wc -l
180
```

"Ubuntu 24.04, a version with long support until 2029. Good, there is no hurry. `x86_64`, an ordinary processor, so our programs will run. It started today, so somebody restarted it. I want to know who and why. And that number of packages was asked for by a person or an installer. That is my list of things to look through."

"I do not only collect. After each answer I ask: *so what?*"

## Lab

## Part 1. The baseline by hand

Make a document `BASELINE.md`. For every section: run the commands, look at **your own** answers, and write the facts with their meaning. What you see here is Ama's machine.

### 1.1 What is it?

```console
$ hostname
kfl-lab01
$ grep -E "^(PRETTY_NAME|VERSION_CODENAME)" /etc/os-release
PRETTY_NAME="Ubuntu 24.04 LTS"
VERSION_CODENAME=noble
$ uname -r
6.18.44-fc-v5796
$ timedatectl show --property=Timezone --value
Etc/UTC
$ systemd-detect-virt || true
systemd-nspawn
```

The last command says whether the machine is real or lives inside another one. `none` means real hardware. `|| true` is there because the command reports a failure when the answer is "none".

### 1.2 What does it have?

```console
$ nproc
2
$ grep -m1 "model name" /proc/cpuinfo
model name      : Intel(R) Xeon(R) Processor @ 2.30GHz
$ free -h | awk '/Mem:/ {print "memory:", $2, " available:", $7}'
memory: 7.8Gi  available: 7.4Gi
$ swapon --show
$ df -h --output=source,fstype,size,used,pcent,target -x tmpfs -x devtmpfs
Filesystem     Type  Size  Used Use% Mounted on
/dev/vda       ext4  252G   21G  28% /
```

`swapon` prints nothing if there is no swap, a reserve on the disk for when memory runs out. That is a fact too: write "no swap". In the last command, `--output` chooses the columns, and `-x tmpfs` leaves out file systems that live only in memory. On a real machine, look at `lsblk` as well. It draws the disks and their parts as a tree.

### 1.3 Who can enter?

```console
$ awk -F: '$3 >= 1000 && $3 < 60000 {print $1, $3, $7}' /etc/passwd
ama 1000 /bin/bash
$ awk -F: '$3 == 0 {print $1}' /etc/passwd
root
$ getent group sudo
sudo:x:27:ama
$ sudo ls /etc/sudoers.d
README  ama
$ sudo awk -F: '$2 ~ /^\$/ {print $1}' /etc/shadow
$ sudo find /home /root -name authorized_keys 2>/dev/null
```

Take the first command apart, because you will use this shape for years. The lines of `/etc/passwd` have seven pieces with `:` between them. `-F:` tells `awk` to split there. `$3` is the third piece, the user's number. On Ubuntu, people have numbers from 1000 up. So it says: *for each line whose third piece is a person's number, print the name, the number and the shell.*

| Command | Answers |
|---|---|
| the second | who has number 0, which means all power. It must be `root` alone. Anything else is an alarm |
| `getent group sudo` | who may act as administrator |
| `sudo ls /etc/sudoers.d` | extra rules about who may |
| `/etc/shadow` | which accounts have a password at all |
| `authorized_keys` | who can enter with a key, without a password |

**Write the meaning:** for each person, does he or she still need this?

### 1.4 What runs on it?

```console
$ systemctl list-units --type=service --state=running --no-legend --no-pager | awk '{print $1}'
console-getty.service
cron.service
dbus.service
rsyslog.service
ssh.service
systemd-journald.service
systemd-logind.service
systemd-timedated.service
$ systemctl list-unit-files --type=service --state=enabled --no-legend --no-pager | awk '{print $1}' | head -8
cron.service
dmesg.service
e2scrub_reap.service
getty@.service
rsyslog.service
systemd-pstore.service
$ sudo ss -tlnH | awk '{print $4}' | sort -u
0.0.0.0:22
$ systemctl list-timers --all --no-legend --no-pager | awk '{print $NF}' | sort
apt-daily-upgrade.service
apt-daily.service
dpkg-db-backup.service
e2scrub_all.service
fstrim.service
man-db.service
motd-news.service
plocate-updatedb.service
systemd-tmpfiles-clean.service
$ ls /etc/cron.d /etc/cron.daily
/etc/cron.d:
e2scrub_all

/etc/cron.daily:
apt-compat  dpkg  man-db  plocate
$ sudo crontab -l 2>/dev/null | wc -l
0
```

**Running** means now. **Enabled** means it starts by itself when the machine starts. They are different, and the difference causes surprises: a service that runs but is not enabled is gone after the next restart. The last three lines find work that happens by itself at night. Look for it in both places, timers and cron. Forgotten night jobs are the classic mystery of old servers.

In the list of open doors, `127.0.0.1` means "only this machine can knock", and `0.0.0.0` or `*` or `[::]` means "anybody can".

### 1.5 What was set up differently?

Ubuntu knows how its settings files looked when they were installed. So you can ask which ones somebody has changed:

```console
$ sudo dpkg --verify | head -5
$ sudo find /etc -type f -newermt "$(date -d '1 day ago' +%F)" 2>/dev/null | sort | head -5
/etc/.pwd.lock
/etc/.updated
/etc/apparmor.d/local/usr.bin.man
/etc/apparmor.d/local/usr.sbin.rsyslogd
/etc/apt/sources.list
$ apt-mark showmanual | sort | head -5
adduser
apt
base-files
base-passwd
bash
$ ls /etc/apt/sources.list.d/
```

- `dpkg --verify` lists files that differ from the original. A `5` in the answer means that the content is different. No answer means that nothing was changed.
- `find -newermt` lists settings that were changed after a date.
- `apt-mark showmanual` lists packages that somebody asked for.
- `sources.list.d` shows where programs come from. An unknown source here is worth a question.

### 1.6 What is normal?

Measure on a quiet, ordinary day, more than once. One number is an accident; three are a pattern.

```console
$ for i in 1 2 3; do echo "$(date +%H:%M:%S) load $(cut -d' ' -f1 /proc/loadavg) available $(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo) MB"; sleep 2; done
10:17:14 load 1.81 available 7546 MB
10:17:16 load 1.75 available 7551 MB
10:17:18 load 1.75 available 7552 MB
$ sudo du -xsh /var/log /home /usr 2>/dev/null
20M     /var/log
3.6M    /home
254M    /usr
```

On a real server, take the three measurements in the morning, at noon and in the evening.

### 1.7 Write the document

Here is Ama's finished `BASELINE.md`. Use its **shape**, with your own facts. Notice how every table has a column for the meaning.

Save this as `BASELINE.md`:

```markdown
# Baseline of kfl-lab01

Made by Ama Kamara. Next review: in three months. Purpose of this machine: practice server for the Linux course.

## In one paragraph

A small virtual server with Ubuntu 24.04. It has two processors, about 8 GB of memory and plenty of free disk.
One person can sign in. The only service for visitors is SSH. It is healthy, and nothing on it is urgent.

## 1. What it is

| Fact | Value | Meaning |
|---|---|---|
| System | Ubuntu 24.04 | standard support until 2029; plan the upgrade in 2028 |
| Kind | virtual | a copy of the whole machine can be made before risky work |
| Time zone | UTC | times in the logs are Freetown time, all year |

## 2. What it has

| Fact | Value | Meaning |
|---|---|---|
| Processors | 2 | a load above 2 means that programs are waiting |
| Memory | 8 GB, no swap | if memory runs out, programs are stopped at once |
| Disk | 28 percent used | nothing to do |

## 3. Who can enter

| Account | Rights | Still needed? |
|---|---|---|
| ama | may use sudo | yes, she is the administrator |
| root | everything | no password, no key: nobody can sign in as root directly. Good |

## 4. What runs

| Service | For whom | If it stops |
|---|---|---|
| ssh, port 22 | administrators | nobody can reach the machine from outside |
| cron, rsyslog | the machine itself | night jobs and logs stop |

## 5. What is different from a fresh installation

Nothing under /etc was changed by hand.

## 6. What is normal

| Measure | On a quiet day | Look closer when |
|---|---|---|
| Load | below 0.5 | above 2 for ten minutes |
| Available memory | above 7 GB | below 1 GB |
| Disk | 28 percent | above 80, or 5 more in one week |

## If something is wrong, look here first

1. **Slow?** `uptime`, then `ps -eo pid,user,pcpu,comm --sort=-pcpu | head`. Compare the load with table 6.
2. **Disk full?** `df -h`, then `sudo du -xh --max-depth=1 /var | sort -h`.
3. **Cannot sign in?** Use the console of the hosting company. `systemctl status ssh`, then `sudo sshd -t`.
4. **It worked yesterday?** `bash changed.sh` shows what has changed.
```

```console
$ git add BASELINE.md
$ git commit -q -m "Baseline by hand"
```

**The colleague test.** Give your document to a friend, or read it yourself after two days. Ask: *which ports are open? Who can become administrator? What do I do when the disk is full?* If the answer takes longer than ten seconds to find, improve the document.

## Part 2. The baseline as a program

### 2.1 The plan before the code

| Decision | Why |
|---|---|
| Each fact is one line | then `diff` can compare |
| Everything is sorted | the same facts always come in the same order |
| Slow facts and fast facts go into separate files | so that differences mean something |
| Each run gets its own folder, named by date and time | nothing is ever overwritten |
| It only reads and never changes | you can run it on any server without fear |

### 2.2 Step 1: a small helper

Every section has the same shape: a heading, then the sorted output of a command. When you see the same thing three times, write a function.

Save this as `step1.sh`:

```bash
#!/usr/bin/env bash
section() {                  # section "TITLE" command words...
  echo "## $1"
  shift                      # throw the title away; what remains is the command
  "$@" 2>/dev/null | sort
  echo
}
section "people" awk -F: '$3 >= 1000 && $3 < 60000 {print $1}' /etc/passwd
section "administrators" getent group sudo
```

```console
$ bash step1.sh
## people
ama

## administrators
sudo:x:27:ama

```

`"$@"` means "all the words that are left, each one kept whole". This is how a function runs any command that you give it.

### 2.3 Step 2: the finished tool

Save this as `baseline.sh`:

```bash
#!/usr/bin/env bash
# file: baseline.sh
# Writes down the state of this machine. Only reads, never changes anything.
# Usage: sudo bash baseline.sh [FOLDER]      Result: FOLDER/DATE-TIME/slow.txt and fast.txt
set -u
export LC_ALL=C                                # sort the same way on every machine

if [ "$(id -u)" -ne 0 ]; then
  echo "Run it with sudo. Otherwise some answers are missing and look like changes." >&2
  exit 77
fi

root=${1:-baselines}
out="$root/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$out"

section() {                                    # section "TITLE" command words...
  echo "## $1"
  shift
  "$@" 2>/dev/null | sort
  echo
}

people()    { awk -F: '$3 >= 1000 && $3 < 60000 {print $1, "number", $3, "shell", $7}' /etc/passwd; }
powerful()  { awk -F: '$3 == 0 {print $1}' /etc/passwd; }
passwords() { awk -F: '$2 ~ /^\$/ {print $1}' /etc/shadow; }
keys()      { find /home /root -name authorized_keys -exec sha256sum {} +; }
enabled()   { systemctl list-unit-files --type=service,timer,socket --state=enabled --no-legend --no-pager | awk '{print $1}'; }
memory()    { awk '/MemTotal|MemAvailable/ {print $1, int($2/1024)}' /proc/meminfo; }
ports()     { ss -tulnH | awk '{print $1, $5}'; }
packages()  { dpkg-query -W -f '${Package} ${Version}\n'; }
settings()  { find /etc -type f -not -name '*.bak' -not -path '/etc/ssl/certs/*' -exec sha256sum {} + | awk '{print $2, substr($1,1,12)}'; }
night()     { ls /etc/cron.d /etc/cron.daily /etc/cron.weekly; cat /var/spool/cron/crontabs/* 2>/dev/null | grep -v '^#'; }

{
  echo "# Slow facts of $(hostname)"
  echo
  section "system"             grep -E '^(PRETTY_NAME|VERSION_ID)' /etc/os-release
  section "kernel"             uname -srm
  section "processors"         nproc
  section "people"             people
  section "all power (number 0)" powerful
  section "administrators"     getent group sudo
  section "sudo rules"         ls /etc/sudoers.d
  section "accounts with a password" passwords
  section "keys for signing in" keys
  section "starts by itself"   enabled
  section "open doors"         ports
  section "night jobs"         night
  section "packages"           packages
  section "fingerprints of settings" settings
} > "$out/slow.txt"

{
  echo "# Fast facts of $(hostname) at $(date '+%Y-%m-%d %H:%M')"
  echo
  section "awake since"        uptime -s
  section "load"               cut -d' ' -f1-3 /proc/loadavg
  section "memory in MB"       memory
  section "disks"              df -h --output=target,size,pcent -x tmpfs -x devtmpfs
  section "failed services"    systemctl --failed --no-legend --no-pager
} > "$out/fast.txt"

chmod -R go-rwx "$root"                        # it describes your doors: not for everybody's eyes
[ -n "${SUDO_USER:-}" ] && chown -R "$SUDO_USER": "$root"
echo "$out"
```

```console
$ sudo bash baseline.sh
baselines/20261231-101720
$ ls baselines/*
fast.txt  slow.txt
$ grep -A3 -E "^## (people|administrators|open doors)" baselines/*/slow.txt
## people
ama number 1000 shell /bin/bash

## all power (number 0)
--
## administrators
sudo:x:27:ama

## sudo rules
--
## open doors
tcp 0.0.0.0:22

## night jobs
$ cat baselines/*/fast.txt
# Fast facts of kfl-lab01 at 2026-12-31 10:17

## awake since
2026-12-31 10:03:50

## load
1.75 1.26 0.68

## memory in MB
MemAvailable: 7548
MemTotal: 8023

## disks
/           252G  28%
Mounted on  Size Use%

## failed services

$ shellcheck baseline.sh && echo "no problems found"
no problems found
```

New here:

| Piece | What it does |
|---|---|
| `{ ...; } > file` | sends the output of a whole group of commands into one file |
| `sha256sum` | makes a **fingerprint**: 64 characters that change completely if one letter of the file changes. So we notice every changed setting without copying secrets. We keep the first 12, which is plenty to see a difference |
| `find ... -exec sha256sum {} +` | gives all found files to `sha256sum` |
| `export LC_ALL=C` | the same alphabet everywhere, so that sorting never differs |
| `id -u` | your number; 0 is the administrator |

### 2.4 Step 3: what has changed?

Save this as `changed.sh`:

```bash
#!/usr/bin/env bash
# file: changed.sh
# Compares the two newest baselines, or two that you name.
# Usage: bash changed.sh            or: bash changed.sh OLD_FOLDER NEW_FOLDER
# Exit status: 0 nothing changed, 1 something changed
set -u
if [ $# -eq 2 ]; then
  old=$1 new=$2
else
  mapfile -t all < <(find baselines -mindepth 1 -maxdepth 1 -type d | sort)
  if [ "${#all[@]}" -lt 2 ]; then echo "You need two baselines first." >&2; exit 66; fi
  old=${all[-2]} new=${all[-1]}
fi
echo "Old: $old"
echo "New: $new"

# awk puts the title of the section in front of every fact, so each line explains itself
label() { awk '/^## /{t=substr($0,4); next} NF{print "[" t "] " $0}' "$1" | LC_ALL=C sort; }

gone=$(LC_ALL=C comm -23 <(label "$old/slow.txt") <(label "$new/slow.txt"))
come=$(LC_ALL=C comm -13 <(label "$old/slow.txt") <(label "$new/slow.txt"))

if [ -z "$gone$come" ]; then echo "Nothing has changed."; exit 0; fi
[ -n "$gone" ] && { echo; echo "Only in the old one:"; echo "$gone" | cut -c1-110; }
[ -n "$come" ] && { echo; echo "Only in the new one:"; echo "$come" | cut -c1-110; }
exit 1
```

`comm` compares two sorted files. `-23` shows what is only in the first, `-13` what is only in the second. `<( )` lets a command stand where a file is expected. `mapfile` reads lines into a numbered list, and `${all[-1]}` is the last item.

**First test: no change must give no answer.** A tool that raises false alarms is soon ignored.

```console
$ sleep 1; sudo bash baseline.sh
baselines/20261231-101721
$ bash changed.sh
Old: baselines/20261231-101720
New: baselines/20261231-101721
Nothing has changed.
```

**Second test: make four changes, and see whether it finds all four.** You play a careless colleague:

```console
$ sudo useradd -m -s /bin/bash temp-ibrahim
$ sudo usermod -aG sudo temp-ibrahim
$ echo "# temporary" | sudo tee -a /etc/ssh/ssh_config > /dev/null
$ echo "30 2 * * * root /usr/bin/true" | sudo tee /etc/cron.d/kfl-night > /dev/null
$ sleep 1; sudo bash baseline.sh
baselines/20261231-101722
$ bash changed.sh   # differs
Old: baselines/20261231-101721
New: baselines/20261231-101722

Only in the old one:
[administrators] sudo:x:27:ama
[fingerprints of settings] /etc/group 1a31849b7be6
[fingerprints of settings] /etc/group- 3e2fc01ecde3
[fingerprints of settings] /etc/gshadow a08c4c64b8c7
[fingerprints of settings] /etc/gshadow- d2946e487294
[fingerprints of settings] /etc/passwd e7b37062a7de
[fingerprints of settings] /etc/passwd- 0a2034797196
[fingerprints of settings] /etc/shadow 647eb5bd28f4
[fingerprints of settings] /etc/shadow- 87df18009d3c
[fingerprints of settings] /etc/ssh/ssh_config b00b4653f5bd
[fingerprints of settings] /etc/subgid 7001881515dd
[fingerprints of settings] /etc/subgid- e3b0c44298fc
[fingerprints of settings] /etc/subuid 7001881515dd
[fingerprints of settings] /etc/subuid- e3b0c44298fc

Only in the new one:
[administrators] sudo:x:27:ama,temp-ibrahim
[fingerprints of settings] /etc/cron.d/kfl-night ab5a3fb77063
[fingerprints of settings] /etc/group bd026cf22bc9
[fingerprints of settings] /etc/group- 8d680a35a268
[fingerprints of settings] /etc/gshadow a1f2235935e9
[fingerprints of settings] /etc/gshadow- b441322baf43
[fingerprints of settings] /etc/passwd 49d6b5e7717d
[fingerprints of settings] /etc/passwd- e7b37062a7de
[fingerprints of settings] /etc/shadow 4217f53dacf2
[fingerprints of settings] /etc/shadow- 647eb5bd28f4
[fingerprints of settings] /etc/ssh/ssh_config 89bddd51d02e
[fingerprints of settings] /etc/subgid 7d4e23254801
[fingerprints of settings] /etc/subgid- 7001881515dd
[fingerprints of settings] /etc/subuid 7d4e23254801
[fingerprints of settings] /etc/subuid- 7001881515dd
[night jobs] kfl-night
[people] temp-ibrahim number 1001 shell /bin/bash
```

Read the result like a detective. A person came. He is an administrator. A setting changed: its old fingerprint is gone and a new one is there. A night job appeared. You also see changes that you did not think of. Creating one user touches six files under `/etc`, and for each one the system keeps the version from before, with a `-` at the end of its name. Now you know which.

**Put everything back, and prove it:**

```console
$ sudo rm /etc/cron.d/kfl-night
$ sudo sed -i '$ d' /etc/ssh/ssh_config
$ sudo userdel -r temp-ibrahim 2>/dev/null
$ sleep 1; sudo bash baseline.sh
baselines/20261231-101724
$ bash changed.sh "$(ls -d baselines/* | head -1)" "$(ls -d baselines/* | tail -1)" || true
Old: baselines/20261231-101720
New: baselines/20261231-101724

Only in the old one:
[fingerprints of settings] /etc/group- 3e2fc01ecde3
[fingerprints of settings] /etc/gshadow- d2946e487294
[fingerprints of settings] /etc/passwd- 0a2034797196
[fingerprints of settings] /etc/shadow- 87df18009d3c
[fingerprints of settings] /etc/subgid- e3b0c44298fc
[fingerprints of settings] /etc/subuid- e3b0c44298fc

Only in the new one:
[fingerprints of settings] /etc/group- bd026cf22bc9
[fingerprints of settings] /etc/gshadow- a1f2235935e9
[fingerprints of settings] /etc/passwd- 49d6b5e7717d
[fingerprints of settings] /etc/shadow- 4217f53dacf2
[fingerprints of settings] /etc/subgid- 7d4e23254801
[fingerprints of settings] /etc/subuid- 7d4e23254801
```

In `sed`, `$ d` means "delete the last line". We compared with the **first** baseline, not with the one before. The people, the administrators and the night job are as they were. Only the copies whose names end in `-` still differ, because they remember the moment before the user was deleted. That is a real trace of what you did, and an investigator would be glad of it.

### 2.5 Practice case: use it to solve a fault

A colleague calls: *"Since this morning I cannot sign in with SSH."* You have yesterday's baseline. Here is the fault; type it without thinking about it too much, then play the engineer.

```console
$ sudo bash baseline.sh > /dev/null; sleep 1
$ echo "Port 2222" | sudo tee /etc/ssh/sshd_config.d/50-new.conf > /dev/null
$ sudo systemctl daemon-reload; sudo systemctl restart ssh.socket ssh
```

**1. See the problem yourself.** Never trust a description alone.

```console
$ timeout 5 bash -c "</dev/tcp/localhost/22" && echo "door 22 answers" || echo "door 22 is closed"
bash: socket: Address family not supported by protocol
bash: line 1: /dev/tcp/localhost/22: Address family not supported by protocol
door 22 is closed
$ systemctl is-active ssh
active
```

The service runs, and the door is closed. So it is not simply stopped.

**2. Ask what has changed.**

```console
$ sudo bash baseline.sh > /dev/null
$ bash changed.sh   # differs
Old: baselines/20261231-101724
New: baselines/20261231-101725

Only in the old one:
[open doors] tcp 0.0.0.0:22

Only in the new one:
[fingerprints of settings] /etc/ssh/sshd_config.d/50-new.conf bdc45620d3cb
[open doors] tcp 0.0.0.0:2222
```

**3. The answer is on the screen.** Door 22 is gone, door 2222 has come, and there is a new settings file, `50-new.conf`. Look at it, and at who made it and when:

```console
$ cat /etc/ssh/sshd_config.d/50-new.conf
Port 2222
$ ls -l /etc/ssh/sshd_config.d/50-new.conf
-rw-r--r-- 1 root root 10 Dec 31 10:17 /etc/ssh/sshd_config.d/50-new.conf
```

**4. Repair and prove it.**

```console
$ sudo rm /etc/ssh/sshd_config.d/50-new.conf
$ sudo sshd -t && sudo systemctl daemon-reload && sudo systemctl restart ssh.socket ssh
$ timeout 5 bash -c "</dev/tcp/localhost/22" && echo "door 22 answers"
door 22 answers
$ sleep 1; sudo bash baseline.sh > /dev/null; bash changed.sh "$(ls -d baselines/* | tail -3 | head -1)" "$(ls -d baselines/* | tail -1)"
Old: baselines/20261231-101724
New: baselines/20261231-101727
Nothing has changed.
```

Four minutes, without guessing. **5. Write it down** in `INCIDENT.md`: what people noticed, what you found, the cause, the repair, and how to prevent it. One sentence for each is enough.

Save this as `INCIDENT.md`:

```markdown
# Incident: SSH not reachable

| | |
|---|---|
| Noticed | signing in with SSH failed for everybody since the morning |
| Found | the service was active, but port 22 was closed and 2222 open (`changed.sh`) |
| Cause | a new file /etc/ssh/sshd_config.d/50-new.conf moved the port, without a note |
| Repair | removed the file, tested with `sshd -t`, restarted, checked port 22 |
| Prevent | changes to SSH only with `safe-edit.sh` and a line in `changes.log` |
```

### 2.6 Save it in Git, but not the secrets

The baselines describe the doors and people of a real machine. They do not belong on the internet. `.gitignore` tells Git what to leave out:

```console
$ rm step1.sh
$ echo "baselines/" > .gitignore
$ git add .
$ git commit -q -m "Baseline and change detection as programs, with a practice incident"
$ git status --short
$ git ls-files
.gitignore
BASELINE.md
INCIDENT.md
baseline.sh
changed.sh
```

## Part 3. On your own: `handover.sh`

Now without steps. Do not look at the solution until your own version works or you have tried for at least two hours. Being stuck is the part where you learn. When you are stuck, read your notes, then the manual, then the error, slowly.

**The order.** Sorie wants a tool that writes a first version of `BASELINE.md` for **any** server, so that an engineer only has to add the meaning.

**It must:**

- run with `sudo bash handover.sh > HANDOVER.md`
- write a heading with the machine's name and today's date
- have a table "What it is" with system, kernel, number of processors, memory in GB and disk use in percent
- have a table "Who can enter" with one line for each person, which says whether he or she is an administrator
- have a table "Open doors" with port and program
- end with a section "To be written by a person", with at least four questions
- refuse politely, with an exit status that is not 0, if it is run without `sudo`
- pass `shellcheck` without a remark

**Plan it on paper first.** Which commands from this chapter give each fact? Write the smallest version that works, one table, and run it. Then add the next table.

**Hints, if you need them.** Read one at a time.

1. Memory in GB: `awk '/MemTotal/ {printf "%.1f", $2/1024/1024}' /proc/meminfo`
2. One line for each person: a `while read` loop, as in `system-map.sh`, but split at `:`
3. Is somebody an administrator? `id -nG NAME` lists the groups. `grep -qw sudo` asks quietly whether the whole word is there
4. The program behind a port: it stands in quotation marks at the end of the lines of `ss -tlnpH`

**Test it** like the other tools: the good case, then without `sudo`, then after adding a user who is no administrator. Does the table show "no"?

## Hand in

Your repository with `BASELINE.md`, `baseline.sh`, `changed.sh`, `INCIDENT.md`, `handover.sh`, `README.md` and `.gitignore`. Before you hand it in:

```console
$ git ls-files | grep -c "baselines/" || true
0
```

The answer must be 0. Read your documents once more as a stranger, and push.

## Common mistakes

| What you see | Why | What to do |
|---|---|---|
| Hundreds of differences each time | fast facts are mixed with slow ones, or the output is not sorted | separate them, sort everything |
| Changes that nobody made | one baseline was made without `sudo` | the tool refuses now. Delete the bad one |
| `comm: file 1 is not in sorted order` | sorted with a different alphabet | `LC_ALL=C` for both |
| `You need two baselines first` | you are in another folder | `cd ~/lil/linux/w01/baseline` |
| The document is long and nobody reads it | output was pasted without meaning | begin with one paragraph; add the "Meaning" column |
| Real names, addresses and doors on GitHub | the baselines were committed | `.gitignore` before the first commit. If it has happened, delete the repository and begin again: Git remembers |

## Go deeper

**This is a real field of work.** What `changed.sh` does by hand is done for thousands of servers by tools such as AIDE, osquery and Ansible. The idea is the same: describe the wished state, compare, report. Later in this course you will let such a check run every night, and use it to notice an intruder.

**Why fingerprints and not copies?** A copy of `/etc` contains secrets: password hashes and private keys. A fingerprint proves that a file has changed and gives nothing away. But it cannot tell you **what** changed. If you want that as well, put `/etc` itself under Git. The tool `etckeeper` does it.

**What a baseline cannot see.** It compares what you thought of. A clever intruder changes something you do not look at, or changes the tools that you look with. That is why serious checks also run from outside the machine.

## Check yourself

1. Why is "the disk is 70 percent full" not enough? (concept)
2. Give two slow facts and two fast ones. (concept)
3. What is the difference between "running" and "enabled"? (1.4)
4. Which account may have number 0? (1.3)
5. `ss` shows `127.0.0.1:5432`. Can a stranger on the internet reach it? (1.4)
6. Why does `baseline.sh` refuse to run without `sudo`? (2.3)
7. What does a fingerprint tell you, and what not? (2.3, Go deeper)
8. Why do you test `changed.sh` first when nothing has changed? (2.4)

**Answers.** 1: without knowing what is normal, you cannot tell whether it matters. 2: slow: users, ports, packages, settings. Fast: load, memory, uptime, disk use. 3: running now; starts by itself with the machine. 4: only `root`. 5: no, only programs on the same machine. 6: some answers would be missing and would look like changes later. 7: that the file changed; not what changed in it. 8: false alarms make a tool worthless, so silence is the first thing to prove.

## Your variation

1. **Easy.** Add the size of `/var/log` to the fast facts.
2. **Medium.** Let `changed.sh` print `ALARM` in front of changes in "all power", "administrators" and "keys for signing in".
3. **Hard.** Take a baseline of a second machine, for example a friend's or a second virtual one, and compare the two with `changed.sh OLD NEW`. Write half a page: which differences are fine, and which should worry the owner?

## Solution of part 3

Compare it with yours only now. Yours may be better. What counts is whether it does everything on the list.

Save this as `handover.sh`:

```bash
#!/usr/bin/env bash
# file: handover.sh
# Writes the first version of a handover document for this server.
# Usage: sudo bash handover.sh > HANDOVER.md
set -u
if [ "$(id -u)" -ne 0 ]; then
  echo "Please run it with sudo: it has to read the list of open doors." >&2
  exit 77
fi
. /etc/os-release

echo "# Handover: $(hostname)"
echo
echo "Written by a program on $(date +%F). The meaning must be added by a person."
echo
echo "## What it is"
echo
echo "| Fact | Value | Meaning |"
echo "|---|---|---|"
echo "| System | $PRETTY_NAME | |"
echo "| Kernel | $(uname -r) | |"
echo "| Processors | $(nproc) | |"
echo "| Memory | $(awk '/MemTotal/ {printf "%.1f GB", $2/1024/1024}' /proc/meminfo) | |"
echo "| Disk in use | $(df --output=pcent / | tail -1 | tr -d ' ') | |"
echo
echo "## Who can enter"
echo
echo "| Person | Administrator? | Still needed? |"
echo "|---|---|---|"
while IFS=: read -r name _ number _; do
  if [ "$number" -ge 1000 ] && [ "$number" -lt 60000 ]; then
    if id -nG "$name" | grep -qw sudo; then admin=yes; else admin=no; fi
    echo "| $name | $admin | |"
  fi
done < /etc/passwd
echo
echo "## Open doors"
echo
echo "| Address and port | Program | For whom? |"
echo "|---|---|---|"
ss -tlnpH | awk '{split($0, q, "\""); print "| " $4 " | " q[2] " | |"}' | sort -u
echo
echo "## To be written by a person"
echo
echo "1. What is this server for, and who depends on it?"
echo "2. What happens if it is switched off for an hour?"
echo "3. Where are its backups, and when was one last restored?"
echo "4. Who decides about it, and how do we reach that person?"
```

```console
$ sudo bash handover.sh > HANDOVER.md
$ cat HANDOVER.md
# Handover: kfl-lab01

Written by a program on 2026-12-31. The meaning must be added by a person.

## What it is

| Fact | Value | Meaning |
|---|---|---|
| System | Ubuntu 24.04 LTS | |
| Kernel | 6.18.44-fc-v5796 | |
| Processors | 2 | |
| Memory | 7.8 GB | |
| Disk in use | 28% | |

## Who can enter

| Person | Administrator? | Still needed? |
|---|---|---|
| ama | yes | |

## Open doors

| Address and port | Program | For whom? |
|---|---|---|
| 0.0.0.0:22 | sshd | |

## To be written by a person

1. What is this server for, and who depends on it?
2. What happens if it is switched off for an hour?
3. Where are its backups, and when was one last restored?
4. Who decides about it, and how do we reach that person?
$ bash handover.sh   # fails
Please run it with sudo: it has to read the list of open doors.
$ shellcheck -e SC1091 handover.sh && echo "no problems found"
no problems found
```

One line deserves a word. `while ... done < /etc/passwd` feeds the file to the loop. `IFS=:` splits each line at the colons, and `_` is a name for "I do not need this piece".

## Workplace note

When a company takes over servers, or an employee leaves, somebody has to answer the questions you answered here. It is often given to the newest person, because the others find it dull. Take it. After a month you will be the only one who knows how everything fits together, and people will come to you.
