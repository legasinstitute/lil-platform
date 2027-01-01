---
id: m2-reproducible
lang: en
title: "Reproducible, documented software setup"
minutes: 480
outcomes:
  - "Describe a machine completely: software, people, services and changed settings."
  - "Write steps that may run a hundred times and change something only once."
  - "Build a machine from a folder of text files, and see beforehand what would change."
  - "Create a fresh, empty Ubuntu inside your own in one minute, and prove your setup on it."
  - "Do the same job in three ways (script, package, Ansible) and choose with reasons."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** The server that only Joseph understood

The server in Makeni is dead. The hardware is no problem, a new one arrives tomorrow. The problem is what was **on** it.

Joseph set it up three years ago. He installed things as he needed them, changed a line here and a line there, and wrote nothing down. He now works in Accra. This morning I rang him. He was friendly. He remembered about half.

We will need a week to find the other half, one complaint after the other. I never want to make that telephone call again. Build me a way in which a server is made **from a folder**, so that a new one is ready before lunch and is exactly like the old one.

## Before you begin

You need the lesson before this one (packages) and the shell scripts of the chapters before. Work in six sittings of about eighty minutes. You need the internet for parts D and F, about 150 MB.

You will also need about 1 GB of free disk. Look now:

```console
$ mkdir -p ~/lil/linux/w04/setup && cd ~/lil/linux/w04/setup
$ df -h / | tail -1
/dev/vda        252G   28G   45G  39% /
$ ps -p 1 -o comm=
systemd
```

The last answer must be `systemd`. In WSL see the chapter about services if it is something else.

## Concept

### 1. The cook and the recipe

Joseph was a good cook who never wrote a recipe. The soup was excellent, and when he left, there was no soup. A **recipe** is worth more than a pot of soup: anybody can cook from it, anywhere, as often as needed, and you can improve it.

A server that was made by hand is called a **snowflake**: beautiful, and there is no second one. A server that is made from files is called **reproducible**.

### 2. Describe the goal, not the way

A list of commands says what to **do**: "add the line, create the user, start the service". A description says how it shall **be**: "the line is there, the user exists, the service runs". The second kind is better, for one reason:

> A command that says "do" is right once. A command that says "it shall be so" is right always.

Run "add this line" three times, and the line is there three times. Run "the line shall be there" three times, and it is there once. Such a step is called **idempotent**. It looks first, and it changes something only if it is not yet right.

| Says "do" | Second time | Says "it shall be so" |
|---|---|---|
| `mkdir /srv/x` | error | `mkdir -p /srv/x` or `install -d` |
| `echo line >> file` | line is there twice | look with `grep -qxF`, then add |
| `useradd ama` | error | look with `id ama`, then add |
| `ln -s a b` | error, or a link in the wrong place | `ln -sfn a b` |
| `mv new old` | error, `new` is gone | `install new old`, `cmp` before |

### 3. The four parts of a machine

| Part | Can it be made from files? |
|---|---|
| software | yes: a list of packages |
| settings | yes: the files themselves |
| people and services | yes: a list, and unit files |
| **data** (orders, photos, databases) | **no.** Data needs a backup. That is a chapter of its own |

If you keep the first three in a folder in Git, a dead server costs an hour. If you keep only backups of the whole disk, you also keep all old mistakes.

### 4. Drift

A machine is made from the folder. On Tuesday somebody changes one line by hand "only for a moment". From then on, folder and machine tell different stories. This is called **drift**. The cure is simple: let the setup look again and again. It reports the difference, and it puts it right.

### 5. The only proof

"It works on my machine" proves nothing, because your machine has a history that you have forgotten. The proof is a **fresh, empty** machine and nothing but the folder. In part D you make such a machine in one minute, and you throw it away afterwards.

## Watch it done

Sorie shows you the difference with one single line. A shop computer shall know the address of the stock server.

```console
$ cp /etc/hosts hosts-a; cp /etc/hosts hosts-b
$ for i in 1 2 3; do echo "10.20.0.5 stock.kfl.example" >> hosts-a; done
$ grep -c stock hosts-a
3
```

"I ran it three times, as it happens in real life: once by me, once by a colleague, once because the network broke off. Now it is there three times. Next month the address changes. Somebody corrects **one** of the three lines. Good luck with the search."

```console
$ line="10.20.0.5 stock.kfl.example"
$ for i in 1 2 3; do grep -qxF "$line" hosts-b && echo "already there" || { echo "$line" >> hosts-b; echo "added"; }; done
added
already there
already there
$ grep -c stock hosts-b
1
```

"`grep -qxF`: **q**uiet, the whole line (**x**), and the text exactly as it stands (**F**), so that the dots are dots. It looks, and it only acts if it must. **And it says what it did.** 'Added' once, 'already there' twice. That is the whole secret of this lesson. The rest is practice."

## Lab

### Part A. Describe a machine (sitting 1)

Before you can build a machine again you must know what it is. This tool writes it down. It is the first project of the lesson.

**A1. Four questions, asked by hand.**

```console
$ apt-mark showmanual | wc -l; apt-mark showmanual | head -4
200
acl
adduser
apt
apt-utils
$ getent passwd | awk -F: '$3 >= 1000 && $3 < 60000 {print $1, $3, $7}'
ama 1000 /bin/bash
$ systemctl list-unit-files --state=enabled --type=service --no-legend | awk '{print $1}' | head -5
console-setup.service
cron.service
dmesg.service
e2scrub_reap.service
getty@.service
$ sudo dpkg --verify | awk '$2 == "c"' | head
??5?????? c /etc/initramfs-tools/update-initramfs.conf
??5?????? c /etc/sudoers
??5?????? c /etc/initramfs-tools/initramfs.conf
```

Software that somebody asked for; people; services that start with the machine; settings of packages that were changed. What is missing? Files that belong to no package at all. They are the ones that Joseph forgot:

```console
$ sudo find /etc /usr/local /opt -xdev -type f 2>/dev/null | sort > all-files
$ dpkg-query -L $(dpkg-query -W -f '${Package}\n') 2>/dev/null | sort -u > from-packages
$ comm -23 all-files from-packages | head -20; comm -23 all-files from-packages | wc -l
/etc/.pwd.lock
/etc/.updated
/etc/apparmor.d/local/ubuntu_pro_apt_news
/etc/apparmor.d/local/usr.bin.man
/etc/apparmor.d/local/usr.sbin.rsyslogd
/etc/apt/apt.conf.d/20auto-upgrades
/etc/apt/apt.conf.d/50unattended-upgrades
/etc/apt/sources.list.d/ubuntu.sources
/etc/ca-certificates.conf
/etc/console-setup/ISO-8859-1.acm
/etc/console-setup/Uni2-Fixed16.psf.gz
/etc/console-setup/cached_ISO-8859-1.acm.gz
/etc/console-setup/cached_ISO-8859-1_del.kmap.gz
/etc/console-setup/cached_UTF-8_del.kmap.gz
/etc/console-setup/cached_Uni2-Fixed16.psf.gz
/etc/console-setup/cached_setup_font.sh
/etc/console-setup/cached_setup_keyboard.sh
/etc/console-setup/cached_setup_terminal.sh
/etc/default/console-setup
/etc/default/keyboard
84
```

`comm -23` prints the lines that are only in the first list. Many of them are made by the installation itself, for example `/etc/passwd`. So a single list says little. **Two lists, compared, say everything.** That is how the tool will be used.

**A2. The tool.**

Save this as `inventory.sh`:

```bash
#!/usr/bin/env bash
# file: inventory.sh
# Writes down what a machine is, one fact on each line, sorted, so that two machines can be compared with diff.
# Usage: sudo bash inventory.sh > NAME.txt        Changes nothing.
set -uo pipefail
export LC_ALL=C
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
{
  . /etc/os-release; echo "system    $PRETTY_NAME"
  echo "zone      $(readlink -f /etc/localtime | sed 's#.*/zoneinfo/##')"
  dpkg-query -W -f '${db:Status-Abbrev} ${Package}\n' | awk '$1 == "ii" {print "package   " $2}'
  apt-mark showhold | sed 's/^/hold      /'
  getent passwd | awk -F: '$3 >= 1000 && $3 < 60000 {print "person    " $1, $7}'
  getent group | awk -F: '$4 != "" {print "group     " $1, $4}'
  systemctl list-unit-files --state=enabled --no-legend 2> /dev/null | awk '{print "enabled   " $1}'
  systemctl list-unit-files --state=masked --no-legend 2> /dev/null | awk '{print "masked    " $1}'
  # Settings and own programs: name, rights, owner and checksum. No contents, because there may be secrets inside.
  find /etc /usr/local /opt -xdev -type f \
       ! -path '/etc/ssl/certs/*' ! -name '*.cache' ! -name 'machine-id' ! -name 'ssh_host_*' ! -name '*shadow*' ! -name '*-' \
       -printf '%p %m %u:%g\n' 2> /dev/null | while read -r file rest; do
    echo "file      $file $rest $(sha256sum < "$file" | cut -c1-12)"
  done
} | sort -u
```

```console
$ shellcheck -e SC1091 inventory.sh && echo "no complaints"
no complaints
$ sudo bash inventory.sh > before.txt; wc -l < before.txt
679
$ awk '{print $1}' before.txt | sort | uniq -c
     27 enabled
    317 file
      2 group
      6 masked
    324 package
      1 person
      1 system
      1 zone
$ grep -E '^(system|zone|person|hold)' before.txt
person    ama /bin/bash
system    Ubuntu 24.04 LTS
zone      Etc/UTC
```

It keeps checksums, not contents. An inventory is sent by e-mail and lies in Git, and in `/etc` there are secrets.

**A3. Use it as a detective.** Somebody works on the machine for ten minutes, and nobody knows what he did. Here he is:

```console
$ sudo useradd -m -s /bin/bash musa; sudo ln -sfn /usr/share/zoneinfo/Europe/London /etc/localtime
$ echo 'net.ipv4.ip_forward=1' | sudo tee /etc/sysctl.d/99-test.conf > /dev/null; sudo chmod 666 /etc/crontab
$ sudo bash inventory.sh > after.txt; diff before.txt after.txt   # differs
111c111
< file      /etc/crontab 644 root:root ffb48ad57868
---
> file      /etc/crontab 666 root:root ffb48ad57868
137c137
< file      /etc/group 644 root:root 735eab786b34
---
> file      /etc/group 644 root:root cd43cf114823
248c248
< file      /etc/passwd 644 root:root aec01c5a8679
---
> file      /etc/passwd 644 root:root c2dd60d9017b
284,285c284,285
< file      /etc/subgid 644 root:root 7001881515dd
< file      /etc/subuid 644 root:root 7001881515dd
---
> file      /etc/subgid 644 root:root 2a2ba158c095
> file      /etc/subuid 644 root:root 2a2ba158c095
300a301
> file      /etc/sysctl.d/99-test.conf 644 root:root 7de9e61bfd3e
677a679
> person    musa /bin/bash
679c681
< zone      Etc/UTC
---
> zone      Europe/London
```

`<` was there before, `>` is there now. Read it aloud: the time zone was changed, there is a new person `musa`, a new settings file, and `/etc/crontab` may now be written by **everybody** (`666`). The last one is a real danger, and without the tool nobody would have seen it. The other lines (`subuid`, `passwd`, `group`) follow from the new person.

Clean up:

```console
$ sudo userdel -r musa 2>/dev/null; sudo ln -sfn /usr/share/zoneinfo/Etc/UTC /etc/localtime
$ sudo rm /etc/sysctl.d/99-test.conf; sudo chmod 644 /etc/crontab
$ sudo bash inventory.sh | diff before.txt - | grep '^[<>]' | grep -vE 'subuid|subgid|/etc/(passwd|group) ' ; echo "compared"
compared
```

**Try it yourself, round 1.**

1. What kinds of change does this tool **not** see? Name three.
2. Change the shell of a test person and find the change.
3. How could you see every morning what was changed the day before?

**Answers.** 1: changes in data folders such as `/srv` and `/var`; values that hold only until the next restart (`sysctl -w`); programs running now; what is inside a database. 2: `sudo useradd test1`, inventory, `sudo usermod -s /usr/sbin/nologin test1`, inventory, `diff`. 3: a timer that writes the inventory each night into a Git folder and commits it. Then `git log -p` is the diary of the machine.

*A good place to stop.*

### Part B. Bricks that look first (sitting 2)

You need five bricks: package, file, line, person, service. With them, nearly every server can be built.

**B1. The library.** Read every function. They all have the same form: **look, compare, act only if needed, say what happened.**

Save this as `lib.sh`:

```bash
# file: lib.sh
# Bricks for a machine that is described, not commanded. Each one looks first and changes only what is not right yet.
# CHECK=yes: say what would be changed, and change nothing.
CHECK=${CHECK:-no}
changes=0
touched=""                                  # the files changed in this run, so that services can be restarted

ok()      { printf 'ok        %s\n' "$*"; }
changed() { changes=$((changes + 1)); if [ "$CHECK" = yes ]; then printf 'would     %s\n' "$*"; else printf 'changed   %s\n' "$*"; fi; }
act()     { if [ "$CHECK" != yes ]; then "$@"; fi; }
stop()    { printf 'STOP      %s\n' "$*" >&2; exit 1; }

have_package() { [ "$(dpkg-query -W -f '${db:Status-Abbrev}' "$1" 2> /dev/null)" = "ii " ]; }

# packages NAME...      all in one go, because that is much quicker than one after the other
packages() {
  local p missing=()
  for p in "$@"; do have_package "$p" || missing+=("$p"); done
  if [ ${#missing[@]} -eq 0 ]; then ok "packages: all $# are here"; return; fi
  changed "packages: ${missing[*]}"
  act apt-get update -qq
  act env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -o DPkg::Lock::Timeout=300 \
      -o Dpkg::Options::=--force-confold install -y -qq --no-install-recommends "${missing[@]}" > /dev/null
}

# folder PATH MODE OWNER
folder() {
  if [ -d "$1" ] && [ "$(stat -c '%a %U:%G' "$1")" = "$2 $3" ]; then ok "folder $1"; return; fi
  changed "folder $1 ($2 $3)"
  act install -d -m "$2" -o "${3%:*}" -g "${3#*:}" "$1"
}

# file SOURCE TARGET MODE OWNER
file() {
  [ -f "$1" ] || stop "the file $1 is missing in the folder of the setup"
  if [ -f "$2" ] && cmp -s "$1" "$2" && [ "$(stat -c '%a %U:%G' "$2")" = "$3 $4" ]; then ok "file $2"; return; fi
  changed "file $2"
  touched="$touched $2"
  if [ "$CHECK" = yes ]; then
    if [ -f "$2" ]; then diff -u "$2" "$1" | tail -n +3 | sed 's/^/            /' || true; fi
    return
  fi
  # First a new file beside it, then change the name: nobody ever sees half a file.
  install -m "$3" -o "${4%:*}" -g "${4#*:}" "$1" "$2.kfl-new" && mv -f "$2.kfl-new" "$2"
}

# line FILE TEXT        the text is one whole line of the file
line() {
  if grep -qxF -- "$2" "$1" 2> /dev/null; then ok "line in $1: $2"; return; fi
  changed "line in $1: $2"
  touched="$touched $1"
  if [ "$CHECK" = yes ]; then return; fi
  if [ -s "$1" ] && [ -n "$(tail -c 1 "$1")" ]; then echo >> "$1"; fi      # the last line had no end
  printf '%s\n' "$2" >> "$1"
}

# link TARGET NAME
link() {
  if [ "$(readlink "$2" 2> /dev/null)" = "$1" ]; then ok "link $2"; return; fi
  changed "link $2 -> $1"
  act ln -sfn "$1" "$2"
}

# person NAME SHELL "GROUP GROUP"
person() {
  local g
  if ! id "$1" > /dev/null 2>&1; then changed "person $1"; act useradd -m -s "$2" "$1"; else ok "person $1"; fi
  if id "$1" > /dev/null 2>&1 && [ "$(getent passwd "$1" | cut -d: -f7)" != "$2" ]; then changed "shell of $1: $2"; act usermod -s "$2" "$1"; fi
  for g in $3; do
    if id -nG "$1" 2> /dev/null | tr ' ' '\n' | grep -qx "$g"; then continue; fi
    changed "group $g for $1"; act usermod -aG "$g" "$1"
  done
}

# service NAME [FILE...]     runs now, runs after a restart. Started again if one of its files was changed in this run
service() {
  local name=$1 f; shift
  if [ "$CHECK" != yes ]; then systemctl daemon-reload; fi
  if [ "$(systemctl is-enabled "$name" 2> /dev/null)" != enabled ]; then changed "service $name: starts with the machine"; act systemctl enable -q "$name"; fi
  if ! systemctl is-active -q "$name"; then changed "service $name: started"; act systemctl start "$name"; return; fi
  for f in "$@"; do
    case " $touched " in *" $f "*) changed "service $name: restarted, because $f is new"; act systemctl restart "$name"; return ;; esac
  done
  ok "service $name"
}

finish() {
  echo "----"
  if [ "$CHECK" = yes ]; then echo "$changes changes would be made"; else echo "$changes changes made"; fi
}
```

**B2. Try each brick by itself.** `source` puts the functions into your shell. We use a scratch folder first:

```console
$ shellcheck -s bash -e SC2034 lib.sh && echo "no complaints"
no complaints
$ cat > try-bricks.sh <<'END'
> . ./lib.sh
> me="$(id -un):$(id -gn)"
> folder scratch 750 "$me"
> printf 'zone=Bo\n' > new.conf
> file new.conf scratch/app.conf 640 "$me"
> line scratch/app.conf "printer=yes"
> link app.conf scratch/current.conf
> finish
> END
$ bash try-bricks.sh; echo; cat scratch/app.conf
changed   folder scratch (750 ama:ama)
changed   file scratch/app.conf
changed   line in scratch/app.conf: printer=yes
changed   link scratch/current.conf -> app.conf
----
4 changes made

zone=Bo
printer=yes
$ bash try-bricks.sh
ok        folder scratch
changed   file scratch/app.conf
changed   line in scratch/app.conf: printer=yes
ok        link scratch/current.conf
----
2 changes made
```

Look closely at the second run. **It is not quiet!** `file` puts back its version without the printer, and `line` adds the printer again. Two bricks quarrel about the same file, and they will do so for ever. That is a real and frequent mistake:

> One file has **one** master. Either the setup owns the whole file, or it owns single lines in it. Never both.

Repair it, and use the second run as the test:

```console
$ sed -i '/^line /d' try-bricks.sh; printf 'zone=Bo\nprinter=yes\n' > want.conf; sed -i 's/^printf .*/cp want.conf new.conf/' try-bricks.sh
$ bash try-bricks.sh | tail -1; bash try-bricks.sh
0 changes made
ok        folder scratch
ok        file scratch/app.conf
ok        link scratch/current.conf
----
0 changes made
```

**The rule of the second run:** a good setup says "0 changes made" when it runs again. If it does not, something in it is a command and not a description.

**B3. Look before you leap.** With `CHECK=yes` nothing is changed, and you see the difference:

```console
$ echo 'printer=no' > scratch/app.conf
$ CHECK=yes bash try-bricks.sh
ok        folder scratch
would     file scratch/app.conf
            @@ -1 +1,2 @@
            -printer=no
            +zone=Bo
            +printer=yes
ok        link scratch/current.conf
----
1 changes would be made
$ cat scratch/app.conf
printer=no
```

A minus is a line that would go, a plus is one that would come. The file itself is untouched. **On a machine that matters you always do this first.**

**Try it yourself, round 2.** Write a brick `absent PATH`: this file shall **not** exist. It must be quiet on the second run and obey `CHECK=yes`. Test it with `scratch/old.conf`.

**One good answer:**

```console
$ cat >> lib.sh <<'END'
>
> # absent PATH           this file shall not exist
> absent() {
>   if [ ! -e "$1" ] && [ ! -L "$1" ]; then ok "absent $1"; return; fi
>   changed "removed $1"
>   touched="$touched $1"
>   act rm -f "$1"
> }
> END
$ touch scratch/old.conf; bash -c '. ./lib.sh; CHECK=yes; absent scratch/old.conf; CHECK=no; absent scratch/old.conf; absent scratch/old.conf'
would     removed scratch/old.conf
changed   removed scratch/old.conf
ok        absent scratch/old.conf
```

### Part C. The machine in a folder (sitting 3)

Now the real thing: the **basic setup of every KFL server**. Sorie's wishes:

- certain tools are there, and each one with a reason
- time zone Freetown, security updates by themselves
- a person `support` who may read logs and restart the stock service, and nothing else
- signing in over SSH only with a key, never as root
- the service `heartbeat` from the last chapter

**C1. The list of software is the documentation.**

Save this as `packages.txt`:

```text
# name             why it is here
ca-certificates    https connections can be checked
cron               jobs at certain times
curl               ask web services from the shell
git                fetch and store setups
less               read logs
lsof               who uses this file or port?
nano               the editor that everybody can use
openssh-server     signing in from outside
procps             see and end processes
rsync              copies and backups
sudo               rights for single tasks
tree               see folders at a glance
unattended-upgrades security updates by themselves
```

One file for the machine **and** for people. So the two cannot tell different stories. If somebody wants to add a tool and cannot write the second column, he does not need the tool.

**C2. The settings, in folders like on the machine.** `files/etc/ssh/...` goes to `/etc/ssh/...`. Nobody must guess where something belongs:

```console
$ mkdir -p files/etc/ssh/sshd_config.d files/etc/sudoers.d files/etc/apt/apt.conf.d files/etc/systemd/system files/usr/local/bin
```

Save this as `files/etc/ssh/sshd_config.d/10-kfl.conf`:

```text
# KFL: only with a key, never as root
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
```

Save this as `files/etc/sudoers.d/kfl-support`:

```text
# KFL: the support person may restart the stock service and read all logs
support ALL=(root) NOPASSWD: /usr/bin/systemctl restart kfl-stock.service, /usr/bin/systemctl status kfl-stock.service
```

Save this as `files/etc/apt/apt.conf.d/20auto-upgrades`:

```text
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
```

Save this as `files/usr/local/bin/heartbeat`:

```bash
#!/usr/bin/env bash
# Says every few seconds that this machine is alive.
seconds=${INTERVAL:-60}
trap 'exit 0' TERM
while true; do
  echo "heartbeat: load $(cut -d' ' -f1 /proc/loadavg)"
  sleep "$seconds" &
  wait $!
done
```

Save this as `files/etc/systemd/system/heartbeat.service`:

```ini
[Unit]
Description=Says that this machine is alive

[Service]
ExecStart=/usr/local/bin/heartbeat
DynamicUser=yes
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

**C3. The setup itself.** With good bricks it reads like Sorie's list:

Save this as `setup.sh`:

```bash
#!/usr/bin/env bash
# file: setup.sh
# The basic setup of every KFL server. May run as often as you like.
# Usage: sudo bash setup.sh            make the machine as described
#        sudo CHECK=yes bash setup.sh  only say what would be changed
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
. ./lib.sh
[ "$(id -u)" = 0 ] || stop "please run with sudo"
. /etc/os-release
[ "$VERSION_ID" = 24.04 ] || stop "made and tested for Ubuntu 24.04, this is $PRETTY_NAME"

# Software
mapfile -t names < <(grep -vE '^\s*(#|$)' packages.txt | awk '{print $1}')
packages "${names[@]}"

# Time and updates
link /usr/share/zoneinfo/Africa/Freetown /etc/localtime
file files/etc/apt/apt.conf.d/20auto-upgrades /etc/apt/apt.conf.d/20auto-upgrades 644 root:root

# People and rights. A mistake in a sudoers file can lock everybody out, so it is checked before it goes to its place.
person support /bin/bash "adm systemd-journal"
if command -v visudo > /dev/null; then visudo -cqf files/etc/sudoers.d/kfl-support || stop "mistake in kfl-support"; fi
file files/etc/sudoers.d/kfl-support /etc/sudoers.d/kfl-support 440 root:root

# Signing in
folder /etc/ssh/sshd_config.d 755 root:root
file files/etc/ssh/sshd_config.d/10-kfl.conf /etc/ssh/sshd_config.d/10-kfl.conf 644 root:root
if [ "$CHECK" != yes ]; then
  install -d -m 755 /run/sshd
  sshd -t || stop "sshd does not accept its settings; the service was not touched"
fi
service ssh.socket /etc/ssh/sshd_config.d/10-kfl.conf

# Our own service
file files/usr/local/bin/heartbeat /usr/local/bin/heartbeat 755 root:root
file files/etc/systemd/system/heartbeat.service /etc/systemd/system/heartbeat.service 644 root:root
service heartbeat.service /usr/local/bin/heartbeat /etc/systemd/system/heartbeat.service

finish
```

**The order matters:** software before settings, person before rights, check before use. And a mistake in the folder is found **before** something is touched: `visudo -c` and `sshd -t` are the two tests that save you a journey to Makeni.

> **Your own machine.** This setup switches off signing in with a password over SSH. If you reach your practice machine only in that way, copy your key first (`ssh-copy-id`). In WSL or in front of the machine there is no danger.

```console
$ shellcheck -x -e SC1091 setup.sh && echo "no complaints"
no complaints
$ sudo CHECK=yes bash setup.sh
would     packages: rsync
would     link /etc/localtime -> /usr/share/zoneinfo/Africa/Freetown
ok        file /etc/apt/apt.conf.d/20auto-upgrades
would     person support
would     group adm for support
would     group systemd-journal for support
would     file /etc/sudoers.d/kfl-support
ok        folder /etc/ssh/sshd_config.d
would     file /etc/ssh/sshd_config.d/10-kfl.conf
would     service ssh.socket: restarted, because /etc/ssh/sshd_config.d/10-kfl.conf is new
would     file /usr/local/bin/heartbeat
would     file /etc/systemd/system/heartbeat.service
would     service heartbeat.service: starts with the machine
would     service heartbeat.service: started
----
12 changes would be made
```

**C4. Do it.**

```console
$ sudo bash setup.sh
changed   packages: rsync
Scanning processes...
changed   link /etc/localtime -> /usr/share/zoneinfo/Africa/Freetown
ok        file /etc/apt/apt.conf.d/20auto-upgrades
changed   person support
changed   group adm for support
changed   group systemd-journal for support
changed   file /etc/sudoers.d/kfl-support
ok        folder /etc/ssh/sshd_config.d
changed   file /etc/ssh/sshd_config.d/10-kfl.conf
changed   service ssh.socket: restarted, because /etc/ssh/sshd_config.d/10-kfl.conf is new
changed   file /usr/local/bin/heartbeat
changed   file /etc/systemd/system/heartbeat.service
changed   service heartbeat.service: starts with the machine
changed   service heartbeat.service: started
----
12 changes made
$ sudo bash setup.sh | tail -3
ok        service heartbeat.service
----
0 changes made
```

Second run: 0 changes. Now believe nothing, and test the promises:

```console
$ date +%Z; readlink /etc/localtime
GMT
/usr/share/zoneinfo/Africa/Freetown
$ sudo -l -U support | tail -2
User support may run the following commands on kfl-lab01:
    (root) NOPASSWD: /usr/bin/systemctl restart kfl-stock.service, /usr/bin/systemctl status kfl-stock.service
$ sudo -u support journalctl -u heartbeat -n 1 --no-pager -o cat
heartbeat: load 2.62
$ sudo -u support sudo -n systemctl restart ssh   # fails
sudo: a password is required
$ sudo sshd -T | grep -E '^(passwordauthentication|permitrootlogin)'
permitrootlogin no
passwordauthentication no
$ systemctl is-active heartbeat; systemctl is-enabled heartbeat
active
enabled
```

`sshd -T` prints the settings as the program **understands** them, all files together. That is better than reading the files yourself.

**C5. Drift.** Somebody "helps" on Tuesday:

```console
$ sudo sed -i 's/^PasswordAuthentication no/PasswordAuthentication yes/' /etc/ssh/sshd_config.d/10-kfl.conf
$ sudo systemctl disable --now heartbeat 2> /dev/null; sudo gpasswd -d support adm
Removing user support from group adm
$ sudo CHECK=yes bash setup.sh | grep -v '^ok'
would     group adm for support
would     file /etc/ssh/sshd_config.d/10-kfl.conf
            @@ -1,4 +1,4 @@
             # KFL: only with a key, never as root
            -PasswordAuthentication yes
            +PasswordAuthentication no
             KbdInteractiveAuthentication no
             PermitRootLogin no
would     service ssh.socket: restarted, because /etc/ssh/sshd_config.d/10-kfl.conf is new
would     service heartbeat.service: starts with the machine
would     service heartbeat.service: started
----
5 changes would be made
$ sudo bash setup.sh | grep -v '^ok'
changed   group adm for support
changed   file /etc/ssh/sshd_config.d/10-kfl.conf
changed   service ssh.socket: restarted, because /etc/ssh/sshd_config.d/10-kfl.conf is new
changed   service heartbeat.service: starts with the machine
changed   service heartbeat.service: started
----
5 changes made
```

One command to see it, one to repair it. Many companies let the first one run every night and send the result to the team.

**Try it yourself, round 3.**

1. Add `htop` to all servers. How many files do you change?
2. The heartbeat shall come every 30 seconds. Change it in the folder, and watch the service restart by itself.
3. `tree` is no longer wanted. You delete the line in `packages.txt`. Is `tree` gone from the server?

**Answers.**

```console
$ echo 'htop               see at a glance what the machine is doing' >> packages.txt
$ sed -i 's/INTERVAL:-60/INTERVAL:-30/' files/usr/local/bin/heartbeat
$ sudo bash setup.sh | grep -v '^ok'
changed   file /usr/local/bin/heartbeat
changed   service heartbeat.service: restarted, because /usr/local/bin/heartbeat is new
----
2 changes made
$ sed -i '/^tree /d' packages.txt; sudo bash setup.sh | tail -1; command -v tree
0 changes made
/usr/bin/tree
```

3: **No.** The setup only knows what shall be there. It says nothing about what shall not. That is the limit of this way, and there are three answers: a brick `without_packages`, a report of strangers (`inventory.sh` and `diff`), or, best of all, a **new** machine from time to time instead of an old one that was changed fifty times.

*A good place to stop.*

### Part D. The proof: a fresh machine (sitting 4)

**D1. An empty Ubuntu.** `mmdebstrap` fetches the packages of a small Ubuntu and unpacks them into a folder. `systemd-nspawn` starts this folder as if it were a machine of its own, with its own systemd, its own people and its own processes. Only the kernel is shared with yours. It is a close relative of the containers that you will meet in the next course.

```console
$ sudo apt-get update > /dev/null; sudo apt-get install -y mmdebstrap systemd-container nftables 2>&1 | grep 'newly installed'
16 upgraded, 25 newly installed, 0 to remove and 190 not upgraded.
$ time sudo mmdebstrap --variant=apt --components=main,universe --include=systemd,systemd-sysv,dbus,libpam-systemd,ca-certificates,apt-utils noble /var/lib/machines/fresh 2>&1 | tail -1
I: success in 14.8235 seconds

real    0m14.959s
user    0m7.846s
sys     0m1.897s
$ sudo du -sh /var/lib/machines/fresh; sudo ls /var/lib/machines/fresh
121M    /var/lib/machines/fresh
bin   dev  home  lib.usr-is-merged  media  opt   root  sbin  sys  usr
boot  etc  lib   lib64              mnt    proc  run   srv   tmp  var
```

This folder stays untouched. For each test you take a copy.

**D2. Start it and work in it.** This little tool saves typing. The part `cable` gives the machine an address of its own, so that two servers do not fight for the same port. You will understand each line of it after the chapter about networks; until then, use it as it is:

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

```console
$ shellcheck fresh.sh && echo "no complaints"
no complaints
$ sudo bash fresh.sh new bo ~/lil/linux/w04/setup
bo is ready
$ sudo bash fresh.sh run bo hostname; sudo bash fresh.sh run bo ls /repo
bo
after.txt   files          hosts-a       lib.sh        scratch        want.conf
all-files   fresh.sh       hosts-b       new.conf      setup.sh
before.txt  from-packages  inventory.sh  packages.txt  try-bricks.sh
$ sudo bash fresh.sh run bo bash -c 'ls -d /proc/[0-9]* | wc -l; command -v git nano sudo ps || echo "no git, no nano, no sudo, not even ps"'
8
no git, no nano, no sudo, not even ps
$ machinectl list --no-pager
MACHINE CLASS     SERVICE        OS     VERSION ADDRESSES
bo      container systemd-nspawn ubuntu 24.04   10.20.200.2

1 machines listed.
```

It has its own name, its own address and its own few processes. It knows nothing of your history. And it shows your folder as `/repo`.

**D3. The moment of truth.**

```console
$ sudo bash fresh.sh run bo bash /repo/setup.sh
changed   packages: cron curl git less lsof nano openssh-server procps rsync sudo unattended-upgrades htop
changed   link /etc/localtime -> /usr/share/zoneinfo/Africa/Freetown
ok        file /etc/apt/apt.conf.d/20auto-upgrades
changed   person support
changed   group adm for support
changed   group systemd-journal for support
changed   file /etc/sudoers.d/kfl-support
ok        folder /etc/ssh/sshd_config.d
changed   file /etc/ssh/sshd_config.d/10-kfl.conf
changed   service ssh.socket: restarted, because /etc/ssh/sshd_config.d/10-kfl.conf is new
changed   file /usr/local/bin/heartbeat
changed   file /etc/systemd/system/heartbeat.service
changed   service heartbeat.service: starts with the machine
changed   service heartbeat.service: started
----
12 changes made
```

Read the result. If your setup forgot something that was on your own machine by chance, it falls over **here**, and not in Makeni. Then the second run and a real restart:

```console
$ sudo bash fresh.sh run bo bash /repo/setup.sh | tail -2
----
0 changes made
$ sudo bash fresh.sh restart bo
bo was restarted
$ sudo bash fresh.sh run bo bash -c 'systemctl is-active heartbeat; id support; date +%Z'
active
uid=1000(support) gid=1000(support) groups=1000(support),4(adm),999(systemd-journal)
GMT
```

**D4. Are two machines the same?** Make a second one, and let the inventory judge:

```console
$ sudo bash fresh.sh new makeni ~/lil/linux/w04/setup; sudo bash fresh.sh run makeni bash /repo/setup.sh | tail -1
makeni is ready
12 changes made
$ for m in bo makeni; do sudo bash fresh.sh run $m bash /repo/inventory.sh > $m.txt; done; wc -l bo.txt makeni.txt
  366 bo.txt
  366 makeni.txt
  732 total
$ diff bo.txt makeni.txt && echo "no difference at all"   # differs
56,57c56,57
< file      /etc/hostname 644 root:root 10c82066cba2
< file      /etc/hosts 644 root:root 122b09baa3e5
---
> file      /etc/hostname 644 root:root e354760086c7
> file      /etc/hosts 644 root:root b3be91894179
```

If lines are left, each one must have a reason that you can name: the name of the machine, a date in a file. Everything else is a fault in the setup.

**D5. Break it and repair it.** The setup must also fail well. We put a mistake into the SSH settings and look whether the door stays usable:

```console
$ echo 'PermitRootLogin perhaps' >> files/etc/ssh/sshd_config.d/10-kfl.conf
$ sudo bash fresh.sh run bo bash /repo/setup.sh | grep -v '^ok'
changed   file /etc/ssh/sshd_config.d/10-kfl.conf
/etc/ssh/sshd_config.d/10-kfl.conf line 5: unsupported option "perhaps".
STOP      sshd does not accept its settings; the service was not touched
$ sudo bash fresh.sh run bo systemctl is-active ssh.socket
active
$ sed -i '$d' files/etc/ssh/sshd_config.d/10-kfl.conf
$ sudo bash fresh.sh run bo bash /repo/setup.sh | grep -v '^ok'
changed   file /etc/ssh/sshd_config.d/10-kfl.conf
changed   service ssh.socket: restarted, because /etc/ssh/sshd_config.d/10-kfl.conf is new
----
2 changes made
```

It stopped, named the line, and did not touch the service. But look: the bad **file** is already in its place. If the machine restarts now, SSH does not start. A better brick would test first and then put it into place. That is the task "hard" at the end.

**Try it yourself, round 4.** Without looking at the answer:

1. Throw `makeni` away and make it new. How long does it take from nothing to "0 changes"?
2. Find out what `setup.sh` needs that a fresh machine does not have. (Take `ca-certificates` out of `packages.txt`. Does anything happen?)

**Answers.**

```console
$ sudo bash fresh.sh end makeni
makeni is gone
$ time (sudo bash fresh.sh new makeni ~/lil/linux/w04/setup; sudo bash fresh.sh run makeni bash /repo/setup.sh | tail -1; sudo bash fresh.sh run makeni bash /repo/setup.sh | tail -1)
makeni is ready
12 changes made
0 changes made

real    0m17.150s
user    0m0.064s
sys     0m0.128s
$ sudo bash fresh.sh end makeni
makeni is gone
```

That number is your answer to Sorie's question "how long until Makeni runs again?". Your number depends on your internet connection. 2: nothing happens, because we put `ca-certificates` into the empty machine ourselves. Exactly such hidden gifts are the trap. Write down what your empty machine contains.

*A good place to stop.*

### Part E. A second way: a package that contains nothing (sitting 5)

You know how to build a package. A package may be empty and only have **dependencies**. It is called a **metapackage**, and `apt` does all the work:

```console
$ mkdir -p base/DEBIAN
$ needs=$(grep -vE '^\s*(#|$)' packages.txt | awk '{print $1}' | paste -sd, | sed 's/,/, /g')
$ printf 'Package: kfl-base\nVersion: 1.0\nArchitecture: all\nMaintainer: KFL Platform Team <platform@kfl.example>\nDepends: %s\nSection: metapackages\nPriority: optional\nDescription: Everything that belongs on every KFL server\n' "$needs" > base/DEBIAN/control
$ cat base/DEBIAN/control; dpkg-deb --root-owner-group --build base kfl-base_1.0_all.deb
Package: kfl-base
Version: 1.0
Architecture: all
Maintainer: KFL Platform Team <platform@kfl.example>
Depends: ca-certificates, cron, curl, git, less, lsof, nano, openssh-server, procps, rsync, sudo, unattended-upgrades, htop
Section: metapackages
Priority: optional
Description: Everything that belongs on every KFL server
dpkg-deb: building package 'kfl-base' in 'kfl-base_1.0_all.deb'.
$ sudo bash fresh.sh new kenema ~/lil/linux/w04/setup
kenema is ready
$ sudo bash fresh.sh run kenema bash -c 'apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends /repo/kfl-base_1.0_all.deb > /dev/null 2>&1; dpkg -l kfl-base | tail -1; command -v git rsync nano'
ii  kfl-base       1.0          all          Everything that belongs on every KFL server
/usr/bin/git
/usr/bin/rsync
/usr/bin/nano
```

Now remember round 3, question 3. Here the answer is different. Version 1.1 no longer needs `rsync`:

```console
$ sed -i 's/^Version: .*/Version: 1.1/; s/, rsync//' base/DEBIAN/control; dpkg-deb --root-owner-group --build base kfl-base_1.1_all.deb > /dev/null
$ sudo bash fresh.sh run kenema bash -c 'export DEBIAN_FRONTEND=noninteractive; apt-get install -y -qq --no-install-recommends /repo/kfl-base_1.1_all.deb > /dev/null 2>&1; apt-get autoremove -y | grep -A1 REMOVED; command -v rsync || echo "rsync is gone"'
The following packages will be REMOVED:
  libpopt0 rsync
rsync is gone
$ sudo bash fresh.sh end kenema
kenema is gone
```

`rsync` had come as a helper, nobody needs it now, and `autoremove` cleans up. So a metapackage can also take away. What it cannot do well: people, services with conditions, different machines.

### Part F. A third way: Ansible (sitting 5 and 6)

For two servers a script is enough. For fifty there are tools with exactly the same idea: describe, look, change only what is different. The best known is **Ansible**. It needs nothing on the other machine except SSH and Python.

```console
$ sudo apt-get install -y ansible-core 2>&1 | grep 'newly installed'
1 upgraded, 29 newly installed, 0 to remove and 189 not upgraded.
$ ansible --version | head -1
ansible [core 2.16.3]
```

The same setup as a **playbook**. Compare each block with your bricks:

Save this as `playbook.yml`:

```yaml
# file: playbook.yml
# The basic setup of every KFL server, the same as setup.sh
- name: Basic setup of a KFL server
  hosts: all
  become: true
  tasks:
    - name: Software
      ansible.builtin.apt:
        name: "{{ lookup('file', 'packages.txt') | split('\n') | reject('match', '^\\s*(#|$)') | map('split') | map('first') | list }}"
        update_cache: true
        install_recommends: false

    - name: Time zone
      ansible.builtin.file:
        src: /usr/share/zoneinfo/Africa/Freetown
        dest: /etc/localtime
        state: link

    - name: The support person
      ansible.builtin.user:
        name: support
        shell: /bin/bash
        groups: [adm, systemd-journal]
        append: true

    - name: Rights of the support person
      ansible.builtin.copy:
        src: files/etc/sudoers.d/kfl-support
        dest: /etc/sudoers.d/kfl-support
        mode: "0440"
        validate: /usr/sbin/visudo -cf %s

    - name: Settings
      ansible.builtin.copy:
        src: "files{{ item }}"
        dest: "{{ item }}"
        mode: "0644"
      loop:
        - /etc/apt/apt.conf.d/20auto-upgrades
        - /etc/ssh/sshd_config.d/10-kfl.conf

    - name: The heartbeat program
      ansible.builtin.copy:
        src: files/usr/local/bin/heartbeat
        dest: /usr/local/bin/heartbeat
        mode: "0755"
      notify: Restart heartbeat

    - name: The heartbeat unit
      ansible.builtin.copy:
        src: files/etc/systemd/system/heartbeat.service
        dest: /etc/systemd/system/heartbeat.service
        mode: "0644"
      notify: Restart heartbeat

    - name: The heartbeat service
      ansible.builtin.systemd_service:
        name: heartbeat
        enabled: true
        state: started
        daemon_reload: true

  handlers:
    - name: Restart heartbeat
      ansible.builtin.systemd_service:
        name: heartbeat
        state: restarted
```

| Your script | Ansible |
|---|---|
| `packages` | `apt` |
| `file` | `copy` |
| `person` | `user` |
| `service` | `systemd_service` |
| `touched` and the restart | `notify` and `handlers` |
| `CHECK=yes` | `--check --diff` |
| `visudo -c` before use | `validate` (**better than ours**: it tests before the file is put into place) |

Your machine was already made by `setup.sh`. So a playbook that says the same must find **nothing** to do:

```console
$ ansible-playbook -i localhost, -c local playbook.yml 2>/dev/null | grep -vE '^$'
PLAY [Basic setup of a KFL server] *********************************************
TASK [Gathering Facts] *********************************************************
ok: [localhost]
TASK [Software] ****************************************************************
ok: [localhost]
TASK [Time zone] ***************************************************************
ok: [localhost]
TASK [The support person] ******************************************************
ok: [localhost]
TASK [Rights of the support person] ********************************************
ok: [localhost]
TASK [Settings] ****************************************************************
ok: [localhost] => (item=/etc/apt/apt.conf.d/20auto-upgrades)
ok: [localhost] => (item=/etc/ssh/sshd_config.d/10-kfl.conf)
TASK [The heartbeat program] ***************************************************
ok: [localhost]
TASK [The heartbeat unit] ******************************************************
ok: [localhost]
TASK [The heartbeat service] ***************************************************
ok: [localhost]
PLAY RECAP *********************************************************************
localhost                  : ok=9    changed=0    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
```

Look at the last line, the **recap**. `changed` is the number that counts. If it is not 0, read which task it was: there the two descriptions differ. Now some drift, first only looking:

```console
$ sudo usermod -s /bin/sh support; echo '# somebody was here' | sudo tee -a /usr/local/bin/heartbeat > /dev/null
$ ansible-playbook -i localhost, -c local --check --diff playbook.yml 2>/dev/null | grep -E '^(changed|[-+][^-+]|localhost)'
changed: [localhost]
-# somebody was here
changed: [localhost]
changed: [localhost]
localhost                  : ok=10   changed=3    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0
$ ansible-playbook -i localhost, -c local playbook.yml 2>/dev/null | tail -2
localhost                  : ok=10   changed=3    unreachable=0    failed=0    skipped=0    rescued=0    ignored=0

$ getent passwd support | cut -d: -f7
/bin/bash
```

For other machines, the names stand in a file, the **inventory**, for example `servers.ini`:

```ini
[shops]
bo.kfl.example
makeni.kfl.example
kenema.kfl.example
```

and the command is `ansible-playbook -i servers.ini playbook.yml`. All three are done at the same time, over SSH.

**Which one?**

| | Script with bricks | Metapackage | Ansible |
|---|---|---|---|
| needs | Bash | a package shelf | Python and SSH |
| good for | 1 to 5 machines, and to understand what happens | software for many machines | 5 to 1,000 machines |
| takes things away | only if told | yes, with `autoremove` | only if told (`state: absent`) |
| look first | what you build in | `--simulate` | `--check --diff` |
| who can read it | who knows Bash | who knows Debian | nearly every administrator |
| weak point | every brick is your own work and your own fault | people, conditions | slow with many small tasks, one more tool |

They go well together: a metapackage from your shelf for the software, Ansible for the rest.

## On your own: the second project

KFL opens a **training room** with eight computers. Describe them as a second role beside the basic setup, in its own folder `role-training`:

- everything from the basic setup
- ten accounts `learner01` to `learner10`, no `sudo`
- `figlet`, `cowsay` and `python3-venv`
- a folder `/srv/share` in which all learners can read and write, and in which files belong to the group `learners`
- a message of the day in `/etc/motd`
- the home folders are emptied by one command, `reset-room`, for the next class. It must refuse if somebody is signed in

Prove it on a fresh machine with: first run, second run, one drift, a restart, two inventories. Plan two hours. Then compare.

## Solution

```console
$ mkdir -p role-training && cd role-training
$ printf 'Welcome to the KFL training room.\nPut files for others into /srv/share. This computer is emptied after each class.\n' > motd
$ printf '%s\n' 'cowsay             the first program that everybody installs' 'figlet             large letters for posters' 'python3-venv       own folders for Python projects' > packages.txt
```

Save this as `reset-room`:

```bash
#!/usr/bin/env bash
# file: reset-room
# Empties the home folders of learner01 to learner10 for the next class.
# Exit status: 0 done, 1 somebody is still signed in
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
# systemd keeps a small helper for some seconds after somebody has left. It does not count.
busy=$(ps -eo user:32=,comm= | awk '$1 ~ /^learner[0-9][0-9]$/ && $2 !~ /^(systemd|\(sd-pam\))$/ {print $1}' | sort -u | tr '\n' ' ')
if [ -n "$busy" ]; then echo "still signed in: $busy" >&2; exit 1; fi
for n in $(seq -w 1 10); do
  home=/home/learner$n
  [ -d "$home" ] || continue
  find "$home" -mindepth 1 -delete
  cp -rT /etc/skel "$home"
  chown -R "learner$n:learner$n" "$home"
done
find /srv/share -mindepth 1 -delete
echo "the room is ready for the next class"
```

Save this as `setup.sh`:

```bash
#!/usr/bin/env bash
# file: role-training/setup.sh
# A computer of the training room: the basic setup and what the room needs.
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
bash "$here/../setup.sh"                       # first everything that every KFL machine has
cd "$here"
. ../lib.sh
mapfile -t names < <(awk '{print $1}' packages.txt)
packages "${names[@]}"
if getent group learners > /dev/null; then ok "group learners"; else changed "group learners"; act groupadd learners; fi
for n in $(seq -w 1 10); do person "learner$n" /bin/bash learners; done
folder /srv/share 2775 root:learners
line /etc/profile.d/kfl-share.sh 'case " $(id -nG) " in *" learners "*) umask 002 ;; esac'
file motd /etc/motd 644 root:root
file reset-room /usr/local/sbin/reset-room 755 root:root
finish
```

`2775`: the 2 in front lets new files belong to the group of the folder. `umask 002` lets the group write. You know both from the chapter about permissions.

```console
$ shellcheck -x -e SC1091,SC2016 setup.sh reset-room && echo "no complaints"; cd ..
no complaints
$ sudo bash fresh.sh new room1 ~/lil/linux/w04/setup
room1 is ready
$ sudo bash fresh.sh run room1 bash /repo/role-training/setup.sh | tail -22
changed   person learner03
changed   group learners for learner03
changed   person learner04
changed   group learners for learner04
changed   person learner05
changed   group learners for learner05
changed   person learner06
changed   group learners for learner06
changed   person learner07
changed   group learners for learner07
changed   person learner08
changed   group learners for learner08
changed   person learner09
changed   group learners for learner09
changed   person learner10
changed   group learners for learner10
changed   folder /srv/share (2775 root:learners)
changed   line in /etc/profile.d/kfl-share.sh: case " $(id -nG) " in *" learners "*) umask 002 ;; esac
changed   file /etc/motd
changed   file /usr/local/sbin/reset-room
----
26 changes made
$ sudo bash fresh.sh run room1 bash /repo/role-training/setup.sh | grep -E '^(changed|----|[0-9])'
----
0 changes made
----
0 changes made
```

Now the promises. Two learners share a file, and the reset works only when nobody is there:

```console
$ sudo bash fresh.sh run room1 su -l learner01 -c 'echo "hello from 1" > /srv/share/note; echo secret > ~/mine; id -nG'
learner01 learners
$ sudo bash fresh.sh run room1 su -l learner02 -c 'echo "hello from 2" >> /srv/share/note; cat /srv/share/note; ls -l /srv/share; cat /home/learner01/mine'   # fails
hello from 1
hello from 2
total 4
-rw-rw-r-- 1 learner01 learners 26 Dec 31 16:01 note
cat: /home/learner01/mine: Permission denied
$ sudo bash fresh.sh run room1 bash -c 'systemd-run -q --uid=learner03 sleep 60; sleep 1; reset-room'   # fails
still signed in: learner03
$ sudo bash fresh.sh run room1 bash -c 'pkill -u learner03; sleep 1; reset-room; ls -A /home/learner01; ls /srv/share | wc -l'
the room is ready for the next class
.bash_logout  .bashrc  .profile
0
$ sudo bash fresh.sh restart room1; sudo bash fresh.sh run room1 bash /repo/role-training/setup.sh | grep -E '^(changed|----|[0-9])'
room1 was restarted
----
0 changes made
----
0 changes made
```

**Check yours:** first run without a fault; second run with 0 changes in **both** parts; learner 2 can add to the shared file and cannot read the private one; the reset refuses and later works; still 0 changes after the restart.

## Hand in

```console
$ sudo bash fresh.sh end room1; sudo bash fresh.sh end bo
room1 is gone
bo is gone
$ rm -rf scratch hosts-a hosts-b all-files from-packages before.txt after.txt new.conf want.conf try-bricks.sh *.deb
$ printf '%s\n' '# KFL servers from a folder' '' '- `packages.txt`: software, with a reason for each' '- `files/`: settings, in the same folders as on the machine' '- `setup.sh`: makes a machine as described. First look: `sudo CHECK=yes bash setup.sh`' '- `role-training/`: a computer of the training room' '- `playbook.yml`: the same basic setup with Ansible' '- `inventory.sh`: what is this machine? For comparing' '- `fresh.sh`: an empty Ubuntu for tests' '' 'Not in here: data. It needs a backup.' '' 'Tested on a fresh Ubuntu 24.04: first run, second run without changes, restart.' > README.md
$ printf '%s\n' 'bo.txt' 'makeni.txt' > .gitignore
$ git init -q -b main 2>/dev/null; git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add -A && git commit -qm "KFL servers from a folder: basic setup, training room, proof on a fresh machine" && git show --stat --format=%s | tail -18
 README.md                                  | 13 ++++
 base/DEBIAN/control                        |  8 +++
 files/etc/apt/apt.conf.d/20auto-upgrades   |  2 +
 files/etc/ssh/sshd_config.d/10-kfl.conf    |  4 ++
 files/etc/sudoers.d/kfl-support            |  2 +
 files/etc/systemd/system/heartbeat.service | 10 +++
 files/usr/local/bin/heartbeat              |  9 +++
 fresh.sh                                   | 58 ++++++++++++++++++
 inventory.sh                               | 23 +++++++
 lib.sh                                     | 98 ++++++++++++++++++++++++++++++
 packages.txt                               | 14 +++++
 playbook.yml                               | 67 ++++++++++++++++++++
 role-training/motd                         |  2 +
 role-training/packages.txt                 |  3 +
 role-training/reset-room                   | 18 ++++++
 role-training/setup.sh                     | 17 ++++++
 setup.sh                                   | 40 ++++++++++++
 18 files changed, 390 insertions(+)
```

**Never put a password or a private key into this folder.** Git forgets nothing. Secrets go to the machine by another way, and the README says by which.

## Common mistakes

| You see | Why | Do |
|---|---|---|
| the second run changes something again | a command instead of a description, or two bricks for one file | find the brick that is not quiet. One file, one master |
| works on your machine, not on the fresh one | something was there by chance | add it to `packages.txt` or `files/` |
| the setup stops and waits | a package asks a question | `DEBIAN_FRONTEND=noninteractive`, `--force-confold` |
| `unbound variable` | `set -u` found a name without a value | good! Give it a value or correct the name |
| `Could not get lock` | the nightly update is working | `-o DPkg::Lock::Timeout=300`, as in `lib.sh` |
| the service runs with old settings | nobody restarted it | give `service` the names of its files |
| nobody dares to run the setup any more | it was used once and then changed by hand | run it with `CHECK=yes` every night |
| `NAME exists already` | a test machine was left over | `sudo bash fresh.sh end NAME` |
| the test machine cannot reach the internet | another firewall on your machine (Docker, ufw) stops it | `sudo iptables -I FORWARD -i 'kfl+' -j ACCEPT; sudo iptables -I FORWARD -o 'kfl+' -j ACCEPT` |

## Go deeper

**Exactly the same versions?** Our setup installs the same **packages**, but the versions of today. In a month a new machine will have newer ones. For servers that is usually right, because newer means safer. If you truly need the same versions, there are two ways: a shelf of your own that you fill on purpose, or Ubuntu's **snapshot** service, which shows the shelves as they were on a certain day: `sudo apt update --snapshot 20261201T000000Z`. A machine that is frozen like this gets no repairs. Do it for a test, not for ever.

**Replace instead of repair.** With a setup that works on an empty machine, you may turn the usual idea round: do not change an old server, make a new one, test it, move the visitors over, throw the old one away. Then drift cannot grow. This is called **immutable infrastructure**. Containers and the cloud, both later in your path, are built on it.

**Why not simply copy the whole disk?** An image is quick to start and says nothing: nobody can read in it **why** something is there, and two images cannot be compared line by line. Good teams make images **from** the text files, by a program, and so have both.

**Order without a script.** Systems like NixOS go one step further: the whole machine is one description, and the old state can be chosen again when the machine starts. The idea is the same as in your `lib.sh`.

## Check yourself

1. What does idempotent mean? Give an example and a counterexample.
2. How do you test it in one line?
3. Why is `CHECK=yes` useful when the setup is idempotent anyway?
4. Two bricks look after the same file. What happens?
5. Which part of a server can never come out of the folder?
6. You remove a name from `packages.txt`. What happens to the package on the servers?
7. Why must the test machine be **fresh**?
8. What does Ansible do that your script does not?

**Answers.** 1: it may run many times, and the result is the same as after one time; `mkdir -p` and `echo >>` (concept 2). 2: run it twice; the second time must say 0 changes (B2). 3: you see on a living machine what would happen **before** it happens (B3, C5). 4: they undo each other's work for ever (B2). 5: the data (concept 3). 6: nothing. It stays (C, round 3). 7: your own machine has things that you have forgotten (concept 5, D3). 8: many machines at once over SSH, a test before the file is put into place, ready bricks for hundreds of tasks (F).

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** Let `setup.sh` write a line into the journal: when, how many changes, which version from Git. *Hint: `logger -t kfl-setup`, `git rev-parse --short HEAD`.*
- **Medium.** A timer runs `CHECK=yes` every night at three, and it only makes a noise if something would change. *Hint: let `finish` return 3 if `CHECK=yes` and `changes` is not 0. `OnFailure=` in the unit starts another unit.*
- **Hard.** Teach the brick `file` a fifth word: a test command, as in Ansible's `validate`. The new file is tested **before** it gets its name. Prove with D5 that the bad file no longer reaches its place. *Hint: write to a temporary file, run `TEST tempfile`, only then `mv`. For sshd: `sshd -t -f FILE` tests one single file.*

## Quick reference

| I want | Way |
|---|---|
| a line, only once | `grep -qxF "$line" file \|\| echo "$line" >> file` |
| a file with owner and rights | `install -m 644 -o root -g root SOURCE TARGET` |
| a folder | `install -d -m 750 -o ama -g ama PATH` |
| a link | `ln -sfn TARGET NAME` |
| a person, only if missing | `id ama > /dev/null 2>&1 \|\| useradd -m ama` |
| running and enabled | `systemctl enable --now NAME` |
| install without questions | `DEBIAN_FRONTEND=noninteractive apt-get install -y ...` |
| what is this machine? | `inventory.sh`, then `diff` |
| an empty Ubuntu | `mmdebstrap noble FOLDER`, `systemd-nspawn --boot -D FOLDER` |
| look first | `CHECK=yes`, `apt-get --simulate`, `ansible-playbook --check --diff` |

## Workplace note

When you are new in a team, ask one question: "If this server burned tonight, how would we build it again?" The answer tells you more than any diagram. If somebody says "ring Joseph", you have found your first project, and a very good one. Teams that can answer "we run one command, it takes twenty minutes, we tried it last month" sleep better, take holidays, and are not afraid of changes. That is what you have built here.
