---
id: m1-packages
lang: en
title: "Package management: install, update, understand"
minutes: 480
outcomes:
  - "Install, inspect, remove and repair software with apt and dpkg, and predict what a command will do before it does it."
  - "Explain repositories, signatures, versions and dependencies, and read them on a real machine."
  - "Update a server safely: security first, services restarted, and a written record."
  - "Build your own package and your own signed repository, and install from it."
  - "Repair the six usual package problems."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** Eleven programs that nobody can update

I looked at the server in Kenema today. Somebody once needed a tool, searched the internet, found a page that said "copy this line into your terminal", and copied it. Then he did it ten more times.

Now there are eleven programs on that machine that Ubuntu knows nothing about. Nobody knows where they came from, which version they are, or whether they have holes. One of them had a hole. It was closed by its makers fourteen months ago, and we never heard of it.

I want you to learn the right way, and to learn it completely. At the end I want three things on every server: software only from sources that we know, a check that tells me in one minute what is out of date, and our own tools installed in the same clean way as everybody else's.

## Before you begin

You need the chapters before this one: the file system, permissions, `sudo`, and services. Work in six sittings of about eighty minutes.

**You need the internet for this lesson**, because software comes from there. All together you will download about 200 MB, most of it in part D. If your data is expensive, do part D where you have Wi-Fi.

You will install and remove things on purpose. Do it on your practice machine.

```console
$ mkdir -p ~/lil/linux/w04/packages && cd ~/lil/linux/w04/packages
$ lsb_release -ds 2>/dev/null
Ubuntu 24.04 LTS
```

If you see `Ubuntu 24.04`, all commands work as printed. Version numbers on your screen will be **newer** than the ones in this book. That is as it should be: software moves on, and this lesson is about exactly that.

## Concept

### 1. The market and the shop

You can buy medicine in two places. A man at the bus station sells you something in a bag without a label. It may help. If it does not, you will never find him again. The pharmacy gives you a sealed box with a name, a number, a maker and a date. If the maker finds a fault, the pharmacy knows which boxes to call back.

A program from a web page is the bag. A **package** is the sealed box.

### 2. The words

| Word | Meaning |
|---|---|
| **package** | one file, ending in `.deb`, with a program, its settings, its manual, and a label |
| **label** (the control data) | name, version, maker, what it needs |
| **repository** | the shelf: a server with thousands of packages and a signed list of them |
| **package manager** | the pharmacist: finds, checks, installs, updates and removes packages, and keeps the book |
| **dependency** | another package that this one needs in order to work |
| **version** | which edition. Newer usually means: fewer holes |

### 3. Two tools, one above the other

| Tool | Works with | Knows |
|---|---|---|
| `dpkg` | one `.deb` file, and the book of installed packages | nothing about the internet, and nothing about where to get what is missing |
| `apt` | repositories, dependencies, updates | everything above, and it calls `dpkg` for the real work |

You use `apt` for doing and `dpkg` for asking. When `apt` is broken, you repair with `dpkg`.

### 4. Two steps that beginners take for one

| Command | Does |
|---|---|
| `apt update` | fetches the **lists**: what is on the shelves today? Changes no program |
| `apt upgrade` | fetches the **new versions** of what you have, and installs them |

`update` without `upgrade` makes nothing safer. `upgrade` without `update` works with an old list. The two belong together, in this order.

### 5. Why should I believe a server that I have never seen?

Because of a **signature**, not because of the address. Ubuntu signs its lists with a private key. Your machine has the public key since the day it was installed. The way goes like this:

1. The file `InRelease` lists the checksums of all the lists. It is **signed**.
2. Each list (`Packages`) gives the checksum of every package.
3. Your machine checks 1 with the key, 2 with 1, and the package with 2.

If somebody on the way changes one single letter in one package, a checksum no longer fits, and `apt` refuses. That is why Ubuntu can use the simple `http://` for its packages: nobody can change them without being noticed. A line that you copy from a web page has none of this.

### 6. Where the updates come from

| Shelf | What is there |
|---|---|
| `noble` | the edition of the day on which Ubuntu 24.04 appeared. Never changes |
| `noble-security` | repaired holes. **Install at once** |
| `noble-updates` | repaired faults, and everything from security too |
| `noble-backports` | newer versions for those who ask for them |

"Noble" is the name of Ubuntu 24.04. The word after it matters: `main` is looked after by Ubuntu itself, `universe` by volunteers.

## Watch it done

Before Sorie installs anything, he asks four questions. He says them aloud each time. The wanted tool is `jq`, which reads the answers of web services (JSON).

```console
$ sudo apt update 2>/dev/null | tail -2
Reading state information...
206 packages can be upgraded. Run 'apt list --upgradable' to see them.
$ apt policy jq
jq:
  Installed: (none)
  Candidate: 1.7.1-3ubuntu0.24.04.4
  Version table:
     1.7.1-3ubuntu0.24.04.4 500
        500 http://archive.ubuntu.com/ubuntu noble-updates/main amd64 Packages
        500 http://security.ubuntu.com/ubuntu noble-security/main amd64 Packages
     1.7.1-3build1 500
        500 http://archive.ubuntu.com/ubuntu noble/main amd64 Packages
$ apt show jq 2>/dev/null | grep -E '^(Package|Version|Section|Installed-Size|Depends|APT-Sources|Description)'
Package: jq
Version: 1.7.1-3ubuntu0.24.04.4
Section: utils
Installed-Size: 116 kB
Depends: libc6 (>= 2.38), libjq1 (= 1.7.1-3ubuntu0.24.04.4)
APT-Sources: http://archive.ubuntu.com/ubuntu noble-updates/main amd64 Packages
Description: lightweight and flexible command-line JSON processor
$ apt-get install --simulate jq | grep -E '^(Inst|Remv|[0-9]+ upgraded)'
0 upgraded, 3 newly installed, 0 to remove and 206 not upgraded.
Inst libonig5 (6.9.9-1build1 Ubuntu:24.04/noble [amd64])
Inst libjq1 (1.7.1-3ubuntu0.24.04.4 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64])
Inst jq (1.7.1-3ubuntu0.24.04.4 Ubuntu:24.04/noble-updates, Ubuntu:24.04/noble-security [amd64])
```

"One: **do we have it?** `Installed: (none)`. No. Two: **where does it come from?** From `archive.ubuntu.com`. That is our pharmacy. Three: **what does it need?** A library of its own, `libjq1`, and one that every machine has. Four: **what will happen?** I let it play through, with `--simulate`. The tool and its helpers come, nothing goes. Look for the word `Remv`. If a command wants to remove something that I did not name, I stop and think."

```console
$ sudo apt install -y jq 2>/dev/null | grep -E 'newly installed|Setting up jq'
0 upgraded, 3 newly installed, 0 to remove and 206 not upgraded.
Setting up jq (1.7.1-3ubuntu0.24.04.4) ...
$ dpkg -s jq | grep -E '^(Status|Version)'
Status: install ok installed
Version: 1.7.1-3ubuntu0.24.04.4
$ echo '{"shop": "Bo", "rice": 62}' | jq .rice
62
$ grep -A3 'install -y jq' /var/log/apt/history.log
Commandline: apt install -y jq
Requested-By: ama (1000)
Install: libonig5:amd64 (6.9.9-1build1, automatic), jq:amd64 (1.7.1-3ubuntu0.24.04.4), libjq1:amd64 (1.7.1-3ubuntu0.24.04.4, automatic)
End-Date: 2026-12-31  14:34:53
```

"Installed, tried out, and **written in the book**: who, when, which command. In a year somebody will ask. The book will answer, and not my memory."

## Lab

### Part A. Ask before you do (sitting 1)

None of the commands in this part changes anything. Try them as often as you like.

**A1. What is on this machine?**

```console
$ dpkg-query -W | wc -l
327
$ dpkg -l bash openssh-server jq no-such-thing   # fails
Desired=Unknown/Install/Remove/Purge/Hold
| Status=Not/Inst/Conf-files/Unpacked/halF-conf/Half-inst/trig-aWait/Trig-pend
|/ Err?=(none)/Reinst-required (Status,Err: uppercase=bad)
||/ Name           Version                Architecture Description
+++-==============-======================-============-=================================================================
ii  bash           5.2.21-2ubuntu4        amd64        GNU Bourne Again SHell
ii  jq             1.7.1-3ubuntu0.24.04.4 amd64        lightweight and flexible command-line JSON processor
ii  openssh-server 1:9.6p1-3ubuntu13      amd64        secure shell (SSH) server, for secure access from remote machines
dpkg-query: no packages found matching no-such-thing
```

The two letters in front are the state. First what was wished, then what is:

| Letters | Say |
|---|---|
| `ii` | wished: installed. Is: installed. Good |
| `rc` | **r**emoved, but its **c**onfiguration is still here |
| `un` | unknown, never installed |
| `iU`, `iF`, `iH` | unpacked, half configured, half installed: something was interrupted. See part E |

**A2. The label of a package.**

```console
$ apt show openssh-server 2>/dev/null | head -22
Package: openssh-server
Version: 1:9.6p1-3ubuntu13.20
Priority: optional
Section: net
Source: openssh
Origin: Ubuntu
Maintainer: Ubuntu Developers <ubuntu-devel-discuss@lists.ubuntu.com>
Original-Maintainer: Debian OpenSSH Maintainers <debian-ssh@lists.debian.org>
Bugs: https://bugs.launchpad.net/ubuntu/+filebug
Installed-Size: 2151 kB
Provides: ssh-server
Pre-Depends: init-system-helpers (>= 1.54~)
Depends: adduser, libpam-modules, libpam-runtime, lsb-base, openssh-client (= 1:9.6p1-3ubuntu13.20), openssh-sftp-server, procps, ucf, debconf (>= 0.5) | debconf-2.0, libaudit1 (>= 1:2.2.1), libc6 (>= 2.38), libcom-err2 (>= 1.43.9), libcrypt1 (>= 1:4.1.0), libgssapi-krb5-2 (>= 1.17), libkrb5-3 (>= 1.13~alpha1+dfsg), libpam0g (>= 0.99.7.1), libselinux1 (>= 3.1~), libssl3t64 (>= 3.0.13), libwrap0 (>= 7.6-4~), zlib1g (>= 1:1.1.4)
Recommends: default-logind | logind | libpam-systemd, ncurses-term, xauth, ssh-import-id
Suggests: molly-guard, monkeysphere, ssh-askpass, ufw
Conflicts: sftp, ssh-socks, ssh2
Replaces: openssh-client (<< 1:7.9p1-8), ssh, ssh-krb5
Homepage: https://www.openssh.com/
Task: cloud-minimal, cloud-image, server-live, openssh-server
Download-Size: 512 kB
APT-Sources: http://archive.ubuntu.com/ubuntu noble-updates/main amd64 Packages
Description: secure shell (SSH) server, for secure access from remote machines
```

| Line | Use |
|---|---|
| `Version` | compare this with a warning from the news |
| `Depends` | without these it does not run |
| `Recommends` | without these it runs, but less well. `apt` installs them too |
| `Suggests` | only mentioned |
| `Maintainer` | who answers for it |

**A3. Which package does a file belong to?** You find a strange file. Is it Ubuntu's?

```console
$ dpkg -S /usr/bin/passwd
passwd: /usr/bin/passwd
$ dpkg -S /etc/crontab
cron-daemon-common: /etc/crontab
$ dpkg -S /usr/bin/ls; dpkg -S /bin/ls   # fails
coreutils: /usr/bin/ls
dpkg-query: no path found matching pattern /bin/ls
```

Look at the last one. The same program has two addresses, because `/bin` is only a link to `/usr/bin`. The book knows one of them. If `dpkg -S` finds nothing under `/bin`, `/sbin` or `/lib`, try the other address before you call a file a stranger.

**A4. And the other way round: which files belong to a package?**

```console
$ dpkg -L jq
/.
/usr
/usr/bin
/usr/bin/jq
/usr/share
/usr/share/doc
/usr/share/doc/jq
/usr/share/doc/jq/AUTHORS.gz
/usr/share/doc/jq/NEWS.md.gz
/usr/share/doc/jq/README.md
/usr/share/doc/jq/copyright
/usr/share/man
/usr/share/man/man1
/usr/share/man/man1/jq.1.gz
/usr/share/doc/jq/changelog.Debian.gz
$ dpkg -L openssh-server | grep -E '^/etc|sbin/'
/etc
/etc/default
/etc/default/ssh
/etc/init.d
/etc/init.d/ssh
/etc/pam.d
/etc/pam.d/sshd
/etc/ssh
/etc/ssh/moduli
/etc/ssh/sshd_config.d
/etc/ufw
/etc/ufw/applications.d
/etc/ufw/applications.d/openssh-server
/usr/sbin/sshd
```

This is the quickest way to find the settings, the manual and the examples of a new program.

**A5. Search by meaning.** You do not know the name, only what you need:

```console
$ apt search --names-only '^jq$|^tree$' 2>/dev/null
Sorting... Done
Full Text Search... Done
jq/noble-updates,noble-security,now 1.7.1-3ubuntu0.24.04.4 amd64 [installed]
  lightweight and flexible command-line JSON processor

tree/noble-updates 2.1.1-2ubuntu3.24.04.2 amd64 [upgradable from: 2.1.1-2ubuntu3]
  displays an indented directory tree, in color

$ apt-cache search 'disk usage' | grep -i ncurses
ncdu - ncurses disk usage viewer
```

**A6. Versions and shelves.**

```console
$ apt policy openssl
openssl:
  Installed: 3.0.13-0ubuntu3
  Candidate: 3.0.13-0ubuntu3.18
  Version table:
     3.0.13-0ubuntu3.18 500
        500 http://archive.ubuntu.com/ubuntu noble-updates/main amd64 Packages
        500 http://security.ubuntu.com/ubuntu noble-security/main amd64 Packages
 *** 3.0.13-0ubuntu3 500
        500 http://archive.ubuntu.com/ubuntu noble/main amd64 Packages
        100 /var/lib/dpkg/status
```

Read it from below. The numbers in front, 500 and 100, are priorities. The highest version with the highest priority wins, and that is the `Candidate`. Three stars mark the one that you have. If `Installed` and `Candidate` are not the same, an update is waiting.

**A7. Dependencies, in both directions.**

```console
$ apt-cache depends jq
jq
  Depends: libc6
  Depends: libjq1
$ apt-cache rdepends --installed libssl3t64 | head -8
libssl3t64
Reverse Depends:
  systemd
  libsystemd-shared
  wget
  systemd
  sudo
  python3-cryptography
```

The second list says who would be in trouble without `libssl3t64`. It is long, and that is the good side of packages: **one** library, used by many, updated **once**. Each program from a web page brings its own copy, and nobody updates that.

**Try it yourself, round 1.** Answer with commands only:

1. Which version of `curl` is installed, and is there a newer one?
2. Which package brought the command `useradd`?
3. Where is the manual page of `curl`?
4. Which three packages take the most room on your disk?
5. What would `sudo apt remove python3` take with it? (Only ask. Do not do it.)

**Answers.**

```console
$ apt policy curl 2>/dev/null | head -3
curl:
  Installed: 8.5.0-2ubuntu10
  Candidate: 8.5.0-2ubuntu10.18
$ dpkg -S "$(command -v useradd)"
passwd: /usr/sbin/useradd
$ dpkg -L curl | grep man1
/usr/share/man/man1
/usr/share/man/man1/curl.1.gz
$ dpkg-query -W -f '${Installed-Size}\t${Package}\n' | sort -rn | head -3
37216   linux-modules-6.8.0-31-generic
35919   libicu74
29327   libperl5.38t64
$ apt-get remove --simulate python3 | grep -c '^Remv'
29
```

The last answer is a warning. A great part of Ubuntu is written in Python. A person who "tidied up the old Python" has destroyed more than one server.

*A good place to stop.*

### Part B. Install and remove (sitting 2)

**B1. Three ways to remove, and they are not the same.** We take the little web server `lighttpd`, because it has settings and a service:

```console
$ sudo apt install -y lighttpd 2>/dev/null | grep -E 'newly installed|Setting up lighttpd '
0 upgraded, 5 newly installed, 0 to remove and 206 not upgraded.
Setting up lighttpd (1.4.74-1ubuntu3) ...
$ systemctl is-active lighttpd; systemctl is-enabled lighttpd
active
enabled
$ curl -s -o /dev/null -w '%{http_code}\n' http://localhost/
200
```

Did you see that? You only typed "install", and now a web server is running and open to the network, and it starts with the machine. On Ubuntu, installing a service means starting it. So **do not install a service that you do not need**.

Now change a setting, as people do, and remove the package:

```console
$ echo '# KFL: our own line' | sudo tee -a /etc/lighttpd/lighttpd.conf
# KFL: our own line
$ sudo apt remove -y lighttpd 2>/dev/null | grep -E 'to remove|Removing'
Use 'sudo apt autoremove' to remove them.
0 upgraded, 0 newly installed, 3 to remove and 206 not upgraded.
Removing lighttpd-mod-openssl (1.4.74-1ubuntu3) ...
Removing lighttpd-mod-deflate (1.4.74-1ubuntu3) ...
Removing lighttpd (1.4.74-1ubuntu3) ...
$ dpkg -l lighttpd | tail -1
rc  lighttpd       1.4.74-1ubuntu3 amd64        fast webserver with minimal memory footprint
$ ls /etc/lighttpd/ | head -3
conf-available
conf-enabled
lighttpd.conf
```

`rc`: the program is gone, and **your settings are still here**. That is meant kindly. If you install it again, it works as before. To remove everything:

```console
$ sudo apt purge -y lighttpd 2>/dev/null | grep -E 'Purging|to remove'
Use 'sudo apt autoremove' to remove them.
0 upgraded, 0 newly installed, 1 to remove and 206 not upgraded.
Purging configuration files for lighttpd (1.4.74-1ubuntu3) ...
$ dpkg -l lighttpd 2>&1 | tail -1
un  lighttpd       <none>       <none>       (no description available)
```

**B2. What came along must also go.** `lighttpd` brought helpers. Nobody needs them any more:

```console
$ apt-get autoremove --simulate | grep '^Remv'
Remv libdeflate0 [1.19-1build1.1]
Remv spawn-fcgi [1.6.4-2]
$ sudo apt autoremove --purge -y 2>/dev/null | grep -E 'to remove'
0 upgraded, 0 newly installed, 2 to remove and 206 not upgraded.
```

How does `apt` know that? It keeps a mark for each package: did a person ask for it (**manual**), or did it come as a helper (**auto**)?

```console
$ apt-mark showauto | wc -l; apt-mark showmanual | wc -l
126
201
$ apt-mark showmanual | grep jq
jq
```

| Command | Program | Settings | Helpers |
|---|---|---|---|
| `apt remove X` | gone | stay | stay |
| `apt purge X` | gone | gone | stay |
| `apt autoremove --purge` | | | gone, with their settings |

**B3. A certain version.** Sometimes the newest is not what you want:

```console
$ apt list --all-versions openssl 2>/dev/null
Listing... Done
openssl/noble-updates,noble-security 3.0.13-0ubuntu3.18 amd64 [upgradable from: 3.0.13-0ubuntu3]
openssl/noble,now 3.0.13-0ubuntu3 amd64 [installed,upgradable to: 3.0.13-0ubuntu3.18]

```

You ask for one with `sudo apt install openssl=VERSION`, with the version copied exactly from this list. An older one needs `--allow-downgrades`. For a server, that is a plaster and not a cure: the old version has the old holes.

**B4. Stand still, please.** Your stock program works only with this edition of a package, and the makers have promised a repair for next month. Until then:

```console
$ sudo apt-mark hold openssl
openssl set on hold.
$ apt-mark showhold
openssl
$ apt-get upgrade --simulate 2>/dev/null | grep -A1 'kept back'
The following packages have been kept back:
  libnetplan1 linux-image-virtual netplan-generator netplan.io openssl
$ sudo apt-mark unhold openssl
Canceled hold on openssl.
```

The other names in the list are not held by you. They need packages that are not here yet; you meet them in D5.

**Write down every hold, with a date and a reason.** A forgotten hold is a hole that stays open for years. The check that you build in part F shows them.

**B5. Only the box, please.** `apt download` fetches a package and does not install it. Look inside:

```console
$ apt-get download sl > /dev/null 2>&1; ls -l sl_*.deb
-rw-r--r-- 1 ama ama 12708 Feb  2  2019 sl_5.02-1_amd64.deb
$ dpkg --info sl_*.deb
 new Debian package, version 2.0.
 size 12708 bytes: control archive=960 bytes.
     516 bytes,    14 lines      control
    1021 bytes,    16 lines      md5sums
 Package: sl
 Version: 5.02-1
 Architecture: amd64
 Maintainer: Ubuntu Developers <ubuntu-devel-discuss@lists.ubuntu.com>
 Original-Maintainer: Markus Frosch <lazyfrosch@debian.org>
 Installed-Size: 59
 Depends: libc6 (>= 2.2.5), libncurses6 (>= 6), libtinfo6 (>= 6)
 Section: games
 Priority: optional
 Homepage: https://github.com/mtoyoda/sl
 Description: Correct you if you type `sl' by mistake
  Sl is a program that can display animations aimed to correct you
  if you type 'sl' by mistake.
  SL stands for Steam Locomotive.
$ dpkg --contents sl_*.deb | awk '{print $1, $6}'
drwxr-xr-x ./
drwxr-xr-x ./usr/
drwxr-xr-x ./usr/games/
-rwxr-xr-x ./usr/games/sl
drwxr-xr-x ./usr/share/
drwxr-xr-x ./usr/share/doc/
drwxr-xr-x ./usr/share/doc/sl/
-rw-r--r-- ./usr/share/doc/sl/README
-rw-r--r-- ./usr/share/doc/sl/README.Debian
-rw-r--r-- ./usr/share/doc/sl/README.jp
-rw-r--r-- ./usr/share/doc/sl/changelog.Debian.gz
-rw-r--r-- ./usr/share/doc/sl/copyright
drwxr-xr-x ./usr/share/man/
drwxr-xr-x ./usr/share/man/de/
drwxr-xr-x ./usr/share/man/de/man6/
-rw-r--r-- ./usr/share/man/de/man6/LS.6.gz
-rw-r--r-- ./usr/share/man/de/man6/sl.6.gz
drwxr-xr-x ./usr/share/man/de.UTF-8/
drwxr-xr-x ./usr/share/man/de.UTF-8/man6/
-rw-r--r-- ./usr/share/man/de.UTF-8/man6/LS.6.gz
-rw-r--r-- ./usr/share/man/de.UTF-8/man6/sl.6.gz
drwxr-xr-x ./usr/share/man/ja/
drwxr-xr-x ./usr/share/man/ja/man6/
-rw-r--r-- ./usr/share/man/ja/man6/LS.6.gz
-rw-r--r-- ./usr/share/man/ja/man6/sl.6.gz
drwxr-xr-x ./usr/share/man/ja.UTF-8/
drwxr-xr-x ./usr/share/man/ja.UTF-8/man6/
-rw-r--r-- ./usr/share/man/ja.UTF-8/man6/LS.6.gz
-rw-r--r-- ./usr/share/man/ja.UTF-8/man6/sl.6.gz
drwxr-xr-x ./usr/share/man/man6/
-rw-r--r-- ./usr/share/man/man6/LS.6.gz
-rw-r--r-- ./usr/share/man/man6/sl.6.gz
$ sudo dpkg -i sl_*.deb   # fails
Selecting previously unselected package sl.
(Reading database ... 20869 files and directories currently installed.)
Preparing to unpack sl_5.02-1_amd64.deb ...
Unpacking sl (5.02-1) ...
dpkg: dependency problems prevent configuration of sl:
 sl depends on libncurses6 (>= 6); however:
  Package libncurses6 is not installed.

dpkg: error processing package sl (--install):
 dependency problems - leaving unconfigured
Processing triggers for man-db (2.12.0-4build2) ...
Errors were encountered while processing:
 sl
```

There it is, the difference between the two tools. `dpkg` finds out that something is missing, and it cannot get it. Now the machine is in a half state. `apt` repairs it:

```console
$ dpkg -l sl | tail -1
iU  sl             5.02-1       amd64        Correct you if you type `sl' by mistake
$ sudo apt --fix-broken install -y 2>/dev/null | grep -E 'Correcting|newly installed|Setting up'
Correcting dependencies... Done
2 upgraded, 2 newly installed, 0 to remove and 204 not upgraded.
Setting up libtinfo6:amd64 (6.4+20240113-1ubuntu2.2) ...
Setting up libgpm2:amd64 (1.20.7-11) ...
Setting up libncurses6:amd64 (6.4+20240113-1ubuntu2.2) ...
Setting up libncursesw6:amd64 (6.4+20240113-1ubuntu2.2) ...
Setting up sl (5.02-1) ...
$ dpkg -l sl | tail -1
ii  sl             5.02-1       amd64        Correct you if you type `sl' by mistake
```

The clean way with a file on your disk is `sudo apt install ./NAME.deb`. The `./` in front is important. It says: "this is a file, not a name". Then `apt` fetches what is missing.

**Try it yourself, round 2.**

1. Install `figlet`, write your name with it, and remove it so that nothing at all remains. Prove it.
2. Who asked for `less` on your machine: a person or another package?
3. Which commands with `apt` were typed on this machine today?

**Answers.**

```console
$ sudo apt install -y figlet 2>/dev/null | grep 'newly'; figlet KFL
0 upgraded, 1 newly installed, 0 to remove and 204 not upgraded.
 _  _______ _
| |/ /  ___| |
| ' /| |_  | |
| . \|  _| | |___
|_|\_\_|   |_____|

$ sudo apt purge --autoremove -y figlet 2>/dev/null | grep 'to remove'; dpkg -l figlet 2>&1 | tail -1
0 upgraded, 0 newly installed, 1 to remove and 204 not upgraded.
dpkg-query: no packages found matching figlet
$ apt-mark showmanual less
less
$ grep '^Commandline' /var/log/apt/history.log | tail -5
Commandline: apt purge -y lighttpd
Commandline: apt autoremove --purge -y
Commandline: apt --fix-broken install -y
Commandline: apt install -y figlet
Commandline: apt purge --autoremove -y figlet
```

2: if the answer is the name, a person (or the installer of Ubuntu) asked for it. If the answer is empty, it came as a helper.

### Part C. The shelves (sitting 3)

**C1. Read your sources.**

```console
$ cat /etc/apt/sources.list.d/ubuntu.sources
Types: deb
URIs: http://archive.ubuntu.com/ubuntu/
Suites: noble noble-updates noble-backports
Components: main universe
Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg

Types: deb
URIs: http://security.ubuntu.com/ubuntu/
Suites: noble-security
Components: main universe
Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg

```

| Line | Says |
|---|---|
| `Types: deb` | ready programs (`deb-src` would be the source text) |
| `URIs` | the address |
| `Suites` | which shelves: see the table in the concept |
| `Components` | `main`, `universe`, ... |
| `Signed-By` | **with which key the list must be signed.** This line is the safety |

Older machines and many web pages write the same on one line, in `/etc/apt/sources.list`: `deb http://archive.ubuntu.com/ubuntu noble main universe`. Both work. The new form is easier to read and names the key.

**C2. See the chain of trust with your own eyes.** After `apt update` the lists are on your disk. We check a package by hand, as `apt` does it:

```console
$ cd /var/lib/apt/lists; ls | grep -E 'noble_InRelease|noble_universe.*Packages'
archive.ubuntu.com_ubuntu_dists_noble_InRelease
archive.ubuntu.com_ubuntu_dists_noble_universe_binary-amd64_Packages
$ gpgv --keyring /usr/share/keyrings/ubuntu-archive-keyring.gpg *archive.ubuntu.com_ubuntu_dists_noble_InRelease 2>&1 | tail -3
gpgv: Signature made Thu Apr 25 15:11:21 2024 UTC
gpgv:                using RSA key F6ECB3762474EDA9D21B7022871920D1991BC93C
gpgv: Good signature from "Ubuntu Archive Automatic Signing Key (2018) <ftpmaster@ubuntu.com>"
$ apt-cache show sl | grep -E '^(Filename|SHA256)'
Filename: pool/universe/s/sl/sl_5.02-1_amd64.deb
SHA256: aeda5a0e5f2ed185078e7819b9a6176eb6b09190d4b58dc46e049d9f01fa0ea9
$ cd ~/lil/linux/w04/packages; sha256sum sl_*.deb
aeda5a0e5f2ed185078e7819b9a6176eb6b09190d4b58dc46e049d9f01fa0ea9  sl_5.02-1_amd64.deb
```

"Good signature": the list really comes from Ubuntu. And the long number in the list is the same as the one of your file. So your file is the one that Ubuntu made. Nobody has touched it on the way.

**C3. Now somebody touches it.** We play the attacker and change one byte in the box:

```console
$ cp sl_*.deb changed.deb; printf 'X' | dd of=changed.deb bs=1 seek=2000 conv=notrunc status=none
$ sha256sum sl_*.deb changed.deb | cut -c1-20
aeda5a0e5f2ed185078e
5281bde25af59a91d683
```

One byte of thousands, and the whole number is different. `apt` would throw this file away.

**C4. A foreign shelf.** Sometimes the software that you need is not in Ubuntu, and its maker runs a repository. Before you add it, ask four questions:

1. Is it really not in Ubuntu? (`apt search`)
2. Is it the maker's own address, reached from the maker's own web site?
3. Does it have a signing key, and do I install the key **only for this repository** (`Signed-By`)?
4. Who looks after it in two years?

The pattern is always the same. This one is only to read, the address does not exist:

```console example
$ curl -fsSL https://packages.example.com/key.asc | sudo gpg --dearmor -o /etc/apt/keyrings/example.gpg
$ sudo nano /etc/apt/sources.list.d/example.sources
Types: deb
URIs: https://packages.example.com/apt
Suites: stable
Components: main
Signed-By: /etc/apt/keyrings/example.gpg
$ sudo apt update
```

Many web pages still say `apt-key add`. **Do not.** That key would then be good for **all** shelves, also for Ubuntu's own. Whoever has it could send you a false `openssh-server`. In part F you build a repository yourself, and then you will see each piece work.

**C5. All the ways to get software, compared.**

| Way | Updates | Checked | Use it when |
|---|---|---|---|
| `apt`, from Ubuntu | with the machine | signature | always first |
| `apt`, from the maker's repository | with the machine | signature, a key of theirs | Ubuntu does not have it, or it is too old |
| `snap` | by itself, several times a day | signature | desktop programs. On servers: only if you accept that it updates itself |
| `pip`, `npm` | by you, for each project | checksum | parts **for a program of yours**, in its own folder (`venv`). Never with `sudo` |
| a container image | by you | checksum | the next course, containers |
| a file from the maker's page | by you | only if you compare the checksum | last choice. Write down where it came from |
| `curl ... \| sudo bash` | never | **nothing** | never on a server |

**C6. Why the last line is so bad.** Such a line fetches a text and gives it to a shell with all rights, unread. Three things can go wrong, and none of them is rare: the page was changed by somebody; the page sends another text to `curl` than to your browser; the connection breaks in the middle, and half a command runs. We test the third one with a file of our own. The complete script would clear a scratch folder:

```console
$ mkdir -p demo/app/tmp demo/app/data; touch demo/app/data/orders.txt
$ printf 'rm -r demo/app/tmp' > clean.sh; head -c 14 clean.sh; echo
rm -r demo/app
$ head -c 14 clean.sh | bash; ls -l demo
total 0
```

The first 14 letters of `rm -r demo/app/tmp` are `rm -r demo/app`. The connection broke four letters too early, and the orders are gone. **Fetch, read, then run:** `curl -fsSLO ADDRESS`, `less FILE`, `bash FILE`. If you do not understand the file, do not run it.

**Try it yourself, round 3.**

1. How many shelves does your machine use? (Count the lines "http" in `apt policy` without a name.)
2. From which shelf does your installed `tzdata` come?
3. Is there any package on your machine that comes from no shelf at all?

**Answers.**

```console
$ apt policy 2>/dev/null | grep -c 'http'
8
$ apt policy tzdata 2>/dev/null | grep -A2 '\*\*\*'
 *** 2024a-2ubuntu1 500
        500 http://archive.ubuntu.com/ubuntu noble/main amd64 Packages
        100 /var/lib/dpkg/status
$ apt list --installed 2>/dev/null | grep 'local\]' | wc -l
0
```

None here, because this machine is new. The third one is the most useful question for a machine that you take over. `local` means: installed, but on no shelf. In Kenema this list, and the strangers in `/usr/local/bin`, were the eleven programs.

*A good place to stop.*

### Part D. Updates, without fear (sitting 4)

**D1. What is waiting?**

```console
$ sudo apt update 2>/dev/null | tail -1
204 packages can be upgraded. Run 'apt list --upgradable' to see them.
$ apt list --upgradable 2>/dev/null | tail -n +2 | wc -l
204
$ apt list --upgradable 2>/dev/null | grep -c -- '-security'
129
$ apt list --upgradable 2>/dev/null | grep openssl
openssl/noble-updates,noble-security 3.0.13-0ubuntu3.18 amd64 [upgradable from: 3.0.13-0ubuntu3]
```

**D2. Why does it matter?** Read what was repaired. Every package has a diary. `apt-get changelog openssl` fetches it from Ubuntu; for a package that is already installed, it lies on your disk. You will read one in a minute. The words `CVE-` and a number are the names of holes, the same names all over the world. **On the day on which a repair appears, the hole is public.** From that day on, attackers need only read the diary, too. That is why security updates are not for "some time".

**D3. First only one.** This shows the whole way in small:

```console
$ sudo apt install -y --only-upgrade openssl libssl3t64 2>/dev/null | grep -E 'upgraded|Setting up'
The following packages will be upgraded:
2 upgraded, 0 newly installed, 0 to remove and 202 not upgraded.
Setting up libssl3t64:amd64 (3.0.13-0ubuntu3.18) ...
Setting up openssl (3.0.13-0ubuntu3.18) ...
$ openssl version -v; dpkg-query -W openssl
OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)
openssl 3.0.13-0ubuntu3.18
$ zcat /usr/share/doc/openssl/changelog.Debian.gz | head -14
openssl (3.0.13-0ubuntu3.18) noble-security; urgency=medium

  * SECURITY UPDATE: Denial of Service
    - debian/patches/CVE-2026-107493.patch: Fix
      PEM_X509_INFO_read_bio_ex() failure with a caller-supplied stack
    - debian/patches/CVE-2026-107496.patch: Reject invalid group order
      during key generation
    - debian/patches/CVE-2026-121482.patch: Reduce CPU usage for
      crl_crldp_check
    - debian/patches/CVE-2026-84786.patch: Avoid unlikely DANE "2 1 0"
      check NPE.
    - CVE-2026-107493
    - CVE-2026-107496
    - CVE-2026-121482
```

There is the diary, with the names of the holes. And look at the first answer: `openssl version` still says 3.0.13. Only the last part of the package's version has changed. "Go deeper" explains why that is right.

**D4. The step that nearly everybody forgets.** The file on the disk is new. But a program that started **before** the update still has the old library in its memory, with the old hole. The machine can tell you which ones:

```console
$ sudo needrestart -b 2>/dev/null
NEEDRESTART-VER: 3.6
NEEDRESTART-KCUR: 6.8.0-31-generic
NEEDRESTART-KEXP: 6.8.0-31-generic
NEEDRESTART-KSTA: 1
NEEDRESTART-SVC: systemd-logind.service
NEEDRESTART-SESS: ama @ session #1
NEEDRESTART-SESS: ama @ user manager service
$ sudo lsof -n 2>/dev/null | grep -E 'DEL.*\.so' | awk '{print $1}' | sort | uniq -c | head
      1 (sd-pam)
      1 bash
      1 systemd
      1 systemd-l
```

| Line of `needrestart -b` | Means |
|---|---|
| `NEEDRESTART-KCUR`, `KEXP` | the running kernel, and the newest one on the disk |
| `NEEDRESTART-KSTA: 1` | the kernel is the newest one. `3` means: restart the machine |
| `NEEDRESTART-SVC:` | this service uses old files. Restart it |
| `NEEDRESTART-SESS:` | your own session does, too. Sign out and in again |

The second command shows the same by hand: `DEL` stands before a library that is deleted on the disk and still in use.

**D5. Everything.** Play it through first. Look for `Remv`:

```console
$ apt-get upgrade --simulate 2>/dev/null | grep -E '^Remv|upgraded,'
197 upgraded, 0 newly installed, 0 to remove and 5 not upgraded.
$ sudo DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get upgrade -y > upgrade.log 2>&1
$ grep -E 'upgraded,|^Err|^E:' upgrade.log
197 upgraded, 0 newly installed, 0 to remove and 5 not upgraded.
$ apt list --upgradable 2>/dev/null | tail -n +2
libnetplan1/noble-updates 1.1.2-8ubuntu1~24.04.3 amd64 [upgradable from: 1.0-2ubuntu1]
linux-image-virtual/noble-updates,noble-security 6.8.0-163.163 amd64 [upgradable from: 6.8.0-31.31]
netplan-generator/noble-updates 1.1.2-8ubuntu1~24.04.3 amd64 [upgradable from: 1.0-2ubuntu1]
netplan.io/noble-updates 1.1.2-8ubuntu1~24.04.3 amd64 [upgradable from: 1.0-2ubuntu1]
python3-netplan/noble-updates 1.1.2-8ubuntu1~24.04.3 amd64 [upgradable from: 1.0-2ubuntu1]
```

This takes some minutes. **Some packages are left over, and one of them has a name that you should know:** `linux-image-virtual` is the kernel itself (on your machine perhaps `linux-image-generic`). A new kernel is always a **new package** beside the old one, so that you can go back. `apt-get upgrade` never installs new packages. Whoever only types this command has a machine that looks fresh and has an old kernel with old holes. So the second half:

```console
$ apt-get upgrade --with-new-pkgs --simulate 2>/dev/null | grep -E '^Remv|upgraded,'
5 upgraded, 14 newly installed, 0 to remove and 0 not upgraded.
$ sudo DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get upgrade --with-new-pkgs -y > upgrade2.log 2>&1
$ grep 'upgraded,' upgrade2.log; apt list --upgradable 2>/dev/null | tail -n +2 | wc -l
5 upgraded, 14 newly installed, 0 to remove and 0 not upgraded.
0
```

`apt upgrade` (without `-get`) does this by itself. The two words before the command: `DEBIAN_FRONTEND=noninteractive` means "do not ask me questions with coloured windows", and `NEEDRESTART_MODE=a` means "restart the services that need it, automatically". When you sit in front of it, leave both out and read the questions.

| Command | New packages | May remove packages | Use |
|---|---|---|---|
| `apt-get upgrade` | no | no | leaves the kernel behind! |
| `apt upgrade`, or `apt-get upgrade --with-new-pkgs` | yes, if needed | no | the usual one |
| `apt full-upgrade` | yes | **yes** | only after a look at the simulation |

**D6. Does the machine need a restart?**

```console
$ ls /run/reboot-required 2>&1; cat /run/reboot-required.pkgs 2>/dev/null; uname -r
/run/reboot-required
dbus
linux-image-6.8.0-163-generic
6.8.0-31-generic
$ sudo needrestart -b 2>/dev/null | grep -E 'KCUR|KEXP|KSTA'
NEEDRESTART-KCUR: 6.8.0-31-generic
NEEDRESTART-KEXP: 6.8.0-163-generic
NEEDRESTART-KSTA: 3
```

The new kernel lies on the disk (`KEXP`), and the old one is running (`KCUR`). If the file `/run/reboot-required` is there, the update is only finished after a restart. Agree on a time, restart, and look after the services as you learned in the last chapter.

**D7. If an update asks about a settings file.** You will meet this question one day:

```text
Configuration file '/etc/lighttpd/lighttpd.conf'
 ==> Modified (by you or by a script) since installation.
 ==> Package distributor has shipped an updated version.
   What would you like to do about it ?  Your options are:
    Y or I  : install the package maintainer's version
    N or O  : keep your currently-installed version
      D     : show the differences between the versions
```

First `D`, and read. Then normally `N`: keep yours. The new one is put beside it as `....dpkg-dist`, and you carry over what is useful. To find such leftovers later:

```console
$ sudo find /etc -name '*.dpkg-dist' -o -name '*.dpkg-old' -o -name '*.ucf-dist'
/etc/ca-certificates.conf.dpkg-old
```

**D8. By itself, every night.** Security updates can install themselves. That is the right choice for nearly every server:

```console
$ cat /usr/share/unattended-upgrades/20auto-upgrades
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
$ grep -vE '^\s*(//|$)' /etc/apt/apt.conf.d/50unattended-upgrades | head -12
Unattended-Upgrade::Allowed-Origins {
        "${distro_id}:${distro_codename}";
        "${distro_id}:${distro_codename}-security";
        "${distro_id}ESMApps:${distro_codename}-apps-security";
        "${distro_id}ESM:${distro_codename}-infra-security";
};
Unattended-Upgrade::Package-Blacklist {
};
Unattended-Upgrade::DevRelease "auto";
$ systemctl is-enabled apt-daily-upgrade.timer; systemctl list-timers 'apt-*' --no-pager | head -4
enabled
NEXT                        LEFT LAST                        PASSED UNIT                    ACTIVATES
Fri 2027-01-01 01:07:38 UTC   9h Thu 2026-12-31 10:08:09 UTC      - apt-daily.timer         apt-daily.service
Fri 2027-01-01 06:18:40 UTC  15h Thu 2026-12-31 10:08:09 UTC      - apt-daily-upgrade.timer apt-daily-upgrade.service

```

The list `Allowed-Origins` contains `-security`. So holes are closed by themselves, and all other updates wait for you. To switch it on, ask the package itself, and then see what it has written:

```console
$ echo 'unattended-upgrades unattended-upgrades/enable_auto_updates boolean true' | sudo debconf-set-selections
$ sudo dpkg-reconfigure -f noninteractive unattended-upgrades; cat /etc/apt/apt.conf.d/20auto-upgrades
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
$ apt-config dump | grep -E 'Periodic::(Update-Package-Lists|Unattended-Upgrade) '
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
```

It does **not** restart the machine by itself. If you want that at a quiet hour, there are two lines in `50unattended-upgrades`: `Unattended-Upgrade::Automatic-Reboot "true";` and `Unattended-Upgrade::Automatic-Reboot-Time "03:30";`. Only for a machine that comes back alone. You know from the last chapter how to test that.

**D9. A plan for a company.**

| When | What |
|---|---|
| every night | security updates, by themselves |
| every Tuesday | all other updates, first on the **test machine**, on Thursday on the others |
| before each larger update | a backup, and a note of the versions |
| after it | services checked, `/run/reboot-required` checked, record written |
| at once, any day | a hole that is being used, for example named in the news |

### Part E. Six repairs (sitting 5)

Cover the explanation and try first. The order is always: read the **first** line that says `E:`, not the last.

**E1. "Unable to locate package".**

```console
$ sudo apt install -y htopp   # fails
Reading package lists... Done
Building dependency tree... Done
Reading state information... Done
E: Unable to locate package htopp
```

The name is wrong, or the list is old (`apt update`), or the shelf is missing (`universe`). Search: `apt-cache search htop`.

**E2. "Could not get lock".** We hold the lock on purpose for some seconds, with a little program in the background:

```console
$ sudo python3 -c 'import fcntl,time;f=open("/var/lib/dpkg/lock-frontend","w");fcntl.lockf(f,fcntl.LOCK_EX);time.sleep(12)' &
[1] 15565
$ sleep 3; sudo apt-get install -y jq   # fails
E: Could not get lock /var/lib/dpkg/lock-frontend. It is held by process 15568 (python3)
N: Be aware that removing the lock file is not a solution and may break your system.
E: Unable to acquire the dpkg frontend lock (/var/lib/dpkg/lock-frontend), is another process using it?
$ sudo lsof /var/lib/dpkg/lock-frontend 2>/dev/null
COMMAND   PID USER   FD   TYPE DEVICE SIZE/OFF  NODE NAME
python3 15568 root    3wW  REG  253,0        0 24726 /var/lib/dpkg/lock-frontend
$ wait; sudo apt-get install -y jq | tail -1
[1]+  Done                    sudo python3 -c 'import fcntl,time;f=open("/var/lib/dpkg/lock-frontend","w");fcntl.lockf(f,fcntl.LOCK_EX);time.sleep(12)'
0 upgraded, 0 newly installed, 0 to remove and 0 not upgraded.
```

Another program is just installing something, usually the nightly update. **Wait.** Look who it is with the `lsof` line. Many web pages say: delete the lock file. That is like opening the door of a washing machine with a hammer. Two programs would write into the same book. `sudo apt-get -o DPkg::Lock::Timeout=300 install ...` waits by itself for up to five minutes. Use it in scripts.

**E3. Interrupted in the middle.** The power fails while a package is being installed. We make that half state with `--unpack`, which does the first half only:

```console
$ sudo apt purge -y sl > /dev/null 2>&1; sudo apt-get install -y libncurses6 > /dev/null 2>&1
$ sudo dpkg --unpack sl_*.deb | tail -1
Processing triggers for man-db (2.12.0-4build2) ...
$ dpkg -l sl | tail -1
iU  sl             5.02-1       amd64        Correct you if you type `sl' by mistake
$ sudo dpkg --audit
The following packages have been unpacked but not yet configured.
They must be configured using dpkg --configure or the configure
menu option in dselect for them to work:
 sl                   Correct you if you type `sl' by mistake

$ sudo dpkg --configure -a
Setting up sl (5.02-1) ...
$ dpkg -l sl | tail -1
ii  sl             5.02-1       amd64        Correct you if you type `sl' by mistake
```

`iU` means unpacked and not finished. `dpkg --configure -a` finishes everything that was left half done. It is the first repair after a power cut.

**E4. A dependency is missing.** You have seen it in B5: `sudo apt --fix-broken install`.

**E5. Files of a package are damaged or deleted.** Somebody has deleted a file. Check and repair:

```console
$ sudo rm /usr/games/sl; dpkg --verify sl
missing     /usr/games/sl
$ sudo apt-get install --reinstall -y sl 2>/dev/null | grep -E 'reinstalled|Setting up'
0 upgraded, 0 newly installed, 1 reinstalled, 0 to remove and 0 not upgraded.
Setting up sl (5.02-1) ...
$ dpkg --verify sl && echo "all files of sl are in order"
all files of sl are in order
```

`dpkg --verify` compares every file with the checksum from the box. `missing` is clear. A `5` in the third place means: the content is different. For a settings file (marked `c`) that is normal. For a program it is an **alarm**.

**E6. A shelf that is not signed, or gone.** We add one that does not exist:

```console
$ printf 'Types: deb\nURIs: http://archive.ubuntu.com/ubuntu/\nSuites: nobel\nComponents: main\nSigned-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg\n' | sudo tee /etc/apt/sources.list.d/typo.sources > /dev/null
$ sudo apt-get update 2>&1 | grep -E '^(E|W|Err)'
Err:6 http://archive.ubuntu.com/ubuntu nobel Release
E: The repository 'http://archive.ubuntu.com/ubuntu nobel Release' does not have a Release file.
$ sudo rm /etc/apt/sources.list.d/typo.sources; sudo apt-get update > /dev/null && echo "lists are in order"
lists are in order
```

"does not have a Release file": the address or the name of the shelf is wrong (`nobel` instead of `noble`), or your Ubuntu is so old that its shelf was moved away. If you see `NO_PUBKEY`, the key is missing: get it from the maker, as in C4. **Never** answer with `[trusted=yes]`. That switches off the check.

### Part F. Your own package, your own shelf (sitting 6)

KFL has tools of its own: you wrote several in the last chapters. Up to now you copied them with `install`. Then nobody knows which version is where, and nobody can remove them cleanly. Now they become a package.

**F1. The tool.** It answers Sorie's question: what is out of date on this machine? It is your first project of this lesson, so read it line by line.

Save this as `kfl-patch-report`:

```bash
#!/usr/bin/env bash
# file: kfl-patch-report
# Says in one minute how well a machine is looked after. Changes nothing.
# Exit status: 0 all good, 1 something to do, 2 cannot tell.
set -uo pipefail
todo=0
say()  { printf '%-9s %s\n' "$1" "$2"; }
bad()  { say "TO DO" "$1"; todo=1; }
good() { say "ok" "$1"; }

# How old is our knowledge? Without fresh lists every other answer is worthless.
lists=$(find /var/lib/apt/lists -maxdepth 1 -name '*InRelease' -printf '%T@\n' 2> /dev/null | sort -rn | head -1)
[ -n "$lists" ] || { say "UNKNOWN" "no package lists: run  sudo apt update"; exit 2; }
days=$(( ( $(date +%s) - ${lists%.*} ) / 86400 ))
if [ "$days" -gt 7 ]; then bad "the lists are $days days old: run  sudo apt update"; else good "the lists are $days days old"; fi

waiting=$(apt list --upgradable 2> /dev/null | tail -n +2)
security=$(grep -c -- '-security' <<< "$waiting")
all=$(grep -c . <<< "$waiting")
if [ "$security" -gt 0 ]; then bad "$security security updates are waiting"; else good "no security update is waiting"; fi
say "info" "$all updates are waiting in all"

held=$(apt-mark showhold | tr '\n' ' ')
if [ -n "$held" ]; then bad "held back: $held(is the reason still true?)"; else good "nothing is held back"; fi

if [ -e /run/reboot-required ]; then bad "the machine must be restarted"; else good "no restart is needed"; fi

if [ "$(apt-config dump | grep -c 'Periodic::Unattended-Upgrade "1"')" -gt 0 ]
then good "security updates install themselves"; else bad "automatic security updates are off"; fi

broken=$(dpkg --audit | wc -l)
if [ "$broken" -gt 0 ]; then bad "half installed packages: run  sudo dpkg --configure -a"; else good "no package is half installed"; fi

foreign=$(apt list --installed 2> /dev/null | grep 'local\]' | cut -d/ -f1 | grep -v '^kfl-' | tr '\n' ' ')
if [ -n "$foreign" ]; then bad "from no known shelf: $foreign"; else good "every package comes from a known shelf"; fi

exit "$todo"
```

```console
$ bash -n kfl-patch-report && shellcheck kfl-patch-report && echo "no complaints"
no complaints
$ bash kfl-patch-report; echo "exit status $?"
ok        the lists are 0 days old
ok        no security update is waiting
info      0 updates are waiting in all
ok        nothing is held back
TO DO     the machine must be restarted
ok        security updates install themselves
ok        no package is half installed
ok        every package comes from a known shelf
exit status 1
```

**A trap that caught the author of this book.** The first version of the line about automatic updates was `if apt-config dump | grep -q ...`. It said "off" on a machine where they were on. Why? `grep -q` stops at the first hit and closes the pipe. `apt-config` still wants to write, is ended by the system, and its status is not 0. With `set -o pipefail` the whole line then counts as failed. So in scripts with `pipefail`: count with `grep -c`, and do not use `grep -q` at the end of a pipe.

Your answers will be different. Test the bad case as well. A check that never says "bad" is worth nothing:

```console
$ sudo apt-mark hold curl > /dev/null; bash kfl-patch-report | grep 'TO DO'; sudo apt-mark unhold curl > /dev/null
TO DO     held back: curl (is the reason still true?)
TO DO     the machine must be restarted
```

**F2. Into the box.** A package is a folder that looks like the root of the disk, plus a folder `DEBIAN` with the label:

```console
$ mkdir -p box/DEBIAN box/usr/bin box/usr/share/doc/kfl-tools
$ install -m 755 kfl-patch-report box/usr/bin/
$ echo 'kfl-tools: tools of the KFL platform team. Questions: Sorie Kanu.' > box/usr/share/doc/kfl-tools/README
```

Save this as `box/DEBIAN/control`:

```text
Package: kfl-tools
Version: 1.0
Architecture: all
Maintainer: KFL Platform Team <platform@kfl.example>
Depends: bash (>= 5), apt
Section: admin
Priority: optional
Description: Tools of the KFL platform team
 kfl-patch-report says in one minute how well a machine is looked after.
```

`Architecture: all` means: no machine code, runs everywhere. The first line of the description is short, further lines begin with a space.

```console
$ chmod -R u=rwX,go=rX box
$ dpkg-deb --root-owner-group --build box kfl-tools_1.0_all.deb
dpkg-deb: building package 'kfl-tools' in 'kfl-tools_1.0_all.deb'.
$ dpkg --contents kfl-tools_1.0_all.deb | awk '{print $1, $2, $6}'
drwxr-xr-x root/root ./
drwxr-xr-x root/root ./usr/
drwxr-xr-x root/root ./usr/bin/
-rwxr-xr-x root/root ./usr/bin/kfl-patch-report
drwxr-xr-x root/root ./usr/share/
drwxr-xr-x root/root ./usr/share/doc/
drwxr-xr-x root/root ./usr/share/doc/kfl-tools/
-rw-r--r-- root/root ./usr/share/doc/kfl-tools/README
$ sudo apt install -y ./kfl-tools_1.0_all.deb 2>/dev/null | grep 'Setting up'
Setting up kfl-tools (1.0) ...
$ dpkg -S /usr/bin/kfl-patch-report; kfl-patch-report | head -3
kfl-tools: /usr/bin/kfl-patch-report
ok        the lists are 0 days old
ok        no security update is waiting
info      0 updates are waiting in all
```

`chmod -R u=rwX,go=rX`: the rights in the box become the rights on every server. Your own files can often be written by your group (`rw-rw-r--`), and that must not travel. The large `X` means: `x` only for folders and for what is already a program. `--root-owner-group` makes `root` the owner of all files in the box. Without it they would belong to you, on every server.

**F3. A signed shelf.** With one machine we would be finished. With twenty, we need a shelf. First a key. This one has no password because it is for practice. A real one has a password and lives on one machine only:

```console
$ gpg --batch --quiet --passphrase '' --quick-gen-key 'KFL Packages <platform@kfl.example>' ed25519 sign 1y 2>&1 | grep -v '^$' | cut -c1-70
$ sudo mkdir -p /srv/kfl-repo && sudo chown "$USER": /srv/kfl-repo && cp kfl-tools_1.0_all.deb /srv/kfl-repo/
$ gpg --export platform@kfl.example > /srv/kfl-repo/kfl.gpg
```

A shelf is a folder with the packages, a list, and a signed list of lists. This script makes the last two:

Save this as `publish.sh`:

```bash
#!/usr/bin/env bash
# file: publish.sh
# Makes the lists of the KFL shelf new, and signs them. Use it after each new package.
set -euo pipefail
cd /srv/kfl-repo
apt-ftparchive packages . > Packages
apt-ftparchive -o APT::FTPArchive::Release::Origin=KFL \
               -o APT::FTPArchive::Release::Label=KFL release . > Release.new
gpg --batch --yes --local-user platform@kfl.example --clearsign --output InRelease Release.new
rm Release.new
echo "published: $(grep -c '^Package:' Packages) package(s)"
```

```console
$ bash publish.sh; ls /srv/kfl-repo
published: 1 package(s)
InRelease  Packages  kfl-tools_1.0_all.deb  kfl.gpg
$ cat /srv/kfl-repo/Packages | head -8
Package: kfl-tools
Architecture: all
Version: 1.0
Priority: optional
Section: admin
Maintainer: KFL Platform Team <platform@kfl.example>
Depends: bash (>= 5), apt
Filename: ./kfl-tools_1.0_all.deb
$ sudo install -m 644 /srv/kfl-repo/kfl.gpg /etc/apt/keyrings/kfl.gpg
$ printf 'Types: deb\nURIs: file:/srv/kfl-repo\nSuites: ./\nSigned-By: /etc/apt/keyrings/kfl.gpg\n' | sudo tee /etc/apt/sources.list.d/kfl.sources
Types: deb
URIs: file:/srv/kfl-repo
Suites: ./
Signed-By: /etc/apt/keyrings/kfl.gpg
$ sudo apt-get update 2>&1 | grep -E 'kfl|^E|^W' | tail -1
Get:6 file:/srv/kfl-repo ./ Packages [624 B]
$ apt policy kfl-tools
kfl-tools:
  Installed: 1.0
  Candidate: 1.0
  Version table:
 *** 1.0 500
        500 file:/srv/kfl-repo ./ Packages
        100 /var/lib/dpkg/status
```

`file:` is for one machine. For twenty, a web server shows the folder, and the line becomes `http://packages.kfl.example`. Nothing else changes, and the signature protects it all the same.

**F4. Version 1.1 reaches everybody.** This is what all the work was for. Improve the tool, raise the version, publish:

```console
$ sed -i 's/^exit "\$todo"/say "info" "checked by kfl-tools 1.1 on $(hostname)"\nexit "$todo"/' box/usr/bin/kfl-patch-report
$ sed -i 's/^Version: .*/Version: 1.1/' box/DEBIAN/control
$ dpkg-deb --root-owner-group --build box /srv/kfl-repo/kfl-tools_1.1_all.deb && bash publish.sh
dpkg-deb: building package 'kfl-tools' in '/srv/kfl-repo/kfl-tools_1.1_all.deb'.
published: 2 package(s)
$ sudo apt-get update > /dev/null; apt list --upgradable 2>/dev/null | grep kfl
kfl-tools/unknown 1.1 all [upgradable from: 1.0]
$ sudo apt-get install -y --only-upgrade kfl-tools 2>/dev/null | grep -E 'Unpacking|Setting up'
Unpacking kfl-tools (1.1) over (1.0) ...
Setting up kfl-tools (1.1) ...
$ kfl-patch-report | tail -1
info      checked by kfl-tools 1.1 on kfl-lab01
```

Your tool now travels the same way as every other update. It can be asked for (`dpkg -l kfl-tools`), checked (`dpkg --verify`), held, and removed without a trace.

**F5. An attacker changes your shelf.** Does the lock really hold?

```console
$ cp /srv/kfl-repo/Packages /tmp/good; sed -i 's/^Version: 1.1/Version: 9.9/' /srv/kfl-repo/Packages
$ sudo rm -rf /var/lib/apt/lists/*kfl*; sudo apt-get update 2>&1 | grep -E '^(E|W):' | cut -c1-120
E: Failed to fetch file:/srv/kfl-repo/./Packages  Hash Sum mismatch
E: Some index files failed to download. They have been ignored, or old ones used instead.
$ cp /tmp/good /srv/kfl-repo/Packages; sudo apt-get update > /dev/null && echo "in order again"
in order again
```

"Hash Sum mismatch" or "unexpected size": the list does not fit the signed list of lists. `apt` refuses, exactly as it should.

## On your own: the second project

Make a second package, `kfl-motd`. When somebody signs in, it shows one line from `/etc/kfl-motd.conf`, and how many security updates are waiting. It must

- bring its settings file so that an update does **not** overwrite changes (such files are listed in `DEBIAN/conffiles`, one path in each line),
- say hello when it has been installed (a script `DEBIAN/postinst`, executable),
- reach the machine through your signed shelf,
- disappear without a trace with `purge`.

Ubuntu runs every executable file in `/etc/update-motd.d` when somebody signs in. Build it before you read on.

## Solution

```console
$ mkdir -p motd/DEBIAN motd/etc/update-motd.d
$ echo 'MESSAGE="Welcome to KFL. Changes only with a ticket."' > motd/etc/kfl-motd.conf
```

Save this as `motd/etc/update-motd.d/60-kfl`:

```bash
#!/bin/sh
# One line for everybody who signs in, and the number of security updates.
[ -r /etc/kfl-motd.conf ] && . /etc/kfl-motd.conf
echo "${MESSAGE:-Welcome to KFL.}"
n=$(apt list --upgradable 2> /dev/null | grep -c -- '-security')
echo "Security updates waiting: $n"
```

Save this as `motd/DEBIAN/control`:

```text
Package: kfl-motd
Version: 1.0
Architecture: all
Maintainer: KFL Platform Team <platform@kfl.example>
Depends: apt
Section: admin
Priority: optional
Description: Greeting for everybody who signs in to a KFL server
```

Save this as `motd/DEBIAN/postinst`:

```bash
#!/bin/sh
set -e
if [ "$1" = configure ]; then
  echo "kfl-motd: change the greeting in /etc/kfl-motd.conf"
fi
```

```console
$ printf '/etc/kfl-motd.conf\n/etc/update-motd.d/60-kfl\n' > motd/DEBIAN/conffiles
$ chmod 755 motd/DEBIAN/postinst motd/etc/update-motd.d/60-kfl; chmod -R u=rwX,go=rX motd
$ dpkg-deb --root-owner-group --build motd /srv/kfl-repo/kfl-motd_1.0_all.deb && bash publish.sh
dpkg-deb: building package 'kfl-motd' in '/srv/kfl-repo/kfl-motd_1.0_all.deb'.
published: 3 package(s)
$ sudo apt-get update > /dev/null; sudo apt-get install -y kfl-motd 2>/dev/null | grep -E 'Setting up|kfl-motd:'
Setting up kfl-motd (1.0) ...
kfl-motd: change the greeting in /etc/kfl-motd.conf
$ sudo run-parts /etc/update-motd.d | tail -2
Welcome to KFL. Changes only with a ticket.
Security updates waiting: 0
```

Now the hard test. Somebody changes the greeting, and version 1.1 arrives. Will the change survive?

```console
$ sudo sed -i 's/Welcome to KFL/Welcome to Bo/' /etc/kfl-motd.conf
$ sed -i 's/^Version: .*/Version: 1.1/' motd/DEBIAN/control; sed -i 's/Changes only/All changes only/' motd/etc/kfl-motd.conf
$ dpkg-deb --root-owner-group --build motd /srv/kfl-repo/kfl-motd_1.1_all.deb > /dev/null && bash publish.sh
published: 4 package(s)
$ sudo apt-get update > /dev/null; sudo DEBIAN_FRONTEND=noninteractive apt-get -o Dpkg::Options::=--force-confold install -y kfl-motd 2>/dev/null | grep -A3 'Configuration file'
Configuration file '/etc/kfl-motd.conf'
 ==> Modified (by you or by a script) since installation.
 ==> Package distributor has shipped an updated version.
 ==> Using current old file as you requested.
$ cat /etc/kfl-motd.conf; ls /etc/kfl-motd.conf*
MESSAGE="Welcome to Bo. Changes only with a ticket."
/etc/kfl-motd.conf  /etc/kfl-motd.conf.dpkg-dist
$ sudo apt-get purge -y kfl-motd 2>/dev/null | grep Purging; ls /etc/kfl-motd.conf* 2>&1   # fails
Purging configuration files for kfl-motd (1.1) ...
ls: cannot access '/etc/kfl-motd.conf*': No such file or directory
```

It survived. `--force-confold` gives the answer `N` from D7 in advance: keep ours, and put the new one beside it. Scripts that update servers need this, or they wait for an answer that never comes.

**Check yours:**

| Test | Good |
|---|---|
| `dpkg-deb --info` of your package | name, version, maker, a sentence of description |
| all files in it | belong to `root/root` |
| `apt policy kfl-motd` | shows your shelf |
| changed settings after an update | still there |
| after `purge` | no file left |

## Hand in

Write `STRANGERS.md`: every program on your machine that came from no shelf (`apt list --installed | grep local]`, and the files in `/usr/local/bin` and `/opt`), where it came from, and what you will do with it: replace, package or remove.

```console
$ printf '%s\n' '# Software that comes from no shelf' '' '| Program | From | Decision |' '|---|---|---|' '| heartbeat | own script, chapter 3 | goes into kfl-tools 1.2 |' > STRANGERS.md
$ printf '%s\n' '# KFL packages' '' '- `kfl-patch-report`: how well is this machine looked after?' '- `box/`: the package kfl-tools' '- `motd/`: the package kfl-motd, with settings that survive updates' '- `publish.sh`: makes and signs the lists of the shelf in /srv/kfl-repo' '' 'New version: change, raise `Version` in `DEBIAN/control`, build, publish.' > README.md
$ printf '%s\n' '*.deb' '*.log' > .gitignore; rm -rf demo clean.sh
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add -A && git commit -qm "KFL packages: patch report, greeting, signed shelf" && git ls-files
.gitignore
README.md
STRANGERS.md
box/DEBIAN/control
box/usr/bin/kfl-patch-report
box/usr/share/doc/kfl-tools/README
kfl-patch-report
motd/DEBIAN/conffiles
motd/DEBIAN/control
motd/DEBIAN/postinst
motd/etc/kfl-motd.conf
motd/etc/update-motd.d/60-kfl
publish.sh
```

The `.deb` files are not in Git: they are made from the folder. **The private key is not in Git either.** It is in `~/.gnupg`, and it needs a safe place of its own.

## Common mistakes

| You see | Why | Do |
|---|---|---|
| `E: Unable to locate package` | wrong name, or old lists | `sudo apt update`, then `apt search` |
| `Permission denied ... are you root?` | no `sudo` | with `sudo`. For questions you need none |
| an update that changes nothing | only `apt update` was typed | `sudo apt upgrade` as well |
| the hole is still there after the update | the old program is still running | `sudo needrestart -b`, restart the service or the machine |
| `kept back` | the update needs new packages, a hold, or Ubuntu hands it out in steps | `apt list --upgradable`, `apt-mark showhold`. In steps ("phasing"): wait some days |
| `apt` wants to remove 80 packages | you named something that everything needs | answer `n` |
| scripts complain: `apt does not have a stable CLI interface` | `apt` is made for people | use `apt-get` and `apt-cache` in scripts |
| the disk is full of `.deb` files | the store in `/var/cache/apt/archives` | `sudo apt clean` |

## Go deeper

**On other systems the ideas are the same.** You will meet Red Hat, Rocky, Alma, Fedora and Amazon Linux at work. They have `.rpm` instead of `.deb`:

| Question | Ubuntu, Debian | Red Hat family |
|---|---|---|
| install, remove | `apt install`, `apt remove` | `dnf install`, `dnf remove` |
| lists and updates | `apt update` + `apt upgrade` | `dnf upgrade` (does both) |
| only security | `unattended-upgrade` | `dnf upgrade --security` |
| who owns this file | `dpkg -S FILE` | `rpm -qf FILE` |
| files of a package | `dpkg -L X` | `rpm -ql X` |
| checked against the box | `dpkg --verify X` | `rpm -V X` |
| undo | by hand, with versions | `dnf history undo last` |
| shelves | `/etc/apt/sources.list.d` | `/etc/yum.repos.d` |

**How are versions compared?** Not like ordinary numbers. `dpkg` can tell you:

```console
$ dpkg --compare-versions 1.10 gt 1.9 && echo "1.10 is newer than 1.9"
1.10 is newer than 1.9
$ dpkg --compare-versions 2.0~beta1 lt 2.0 && echo "a ~ comes before everything: a beta is older than the release"
a ~ comes before everything: a beta is older than the release
$ dpkg --compare-versions 1:0.5 gt 3.0 && echo "a number with : in front beats all others"
a number with : in front beats all others
```

**Why does Ubuntu show an "old" version although the hole is closed?** Ubuntu does not jump to the newest edition in the middle of its life. It carries the repair back into the edition that you have, and raises only the last part of the number, for example from `3.0.13-0ubuntu3` to `3.0.13-0ubuntu3.5`. So a scanner that only compares the first part raises a false alarm. The truth is in the changelog: `apt-get changelog openssl | grep CVE-NUMBER`.

**What is in the box, really?** A `.deb` is an archive with three parts: a small file with the number of the format, the label (`control.tar`) and the files (`data.tar`). Both can be looked at without installing anything:

```console
$ dpkg-deb --ctrl-tarfile kfl-tools_1.0_all.deb | tar -t
./
./control
$ dpkg-deb --fsys-tarfile kfl-tools_1.0_all.deb | tar -t | tail -3
./usr/share/doc/
./usr/share/doc/kfl-tools/
./usr/share/doc/kfl-tools/README
```

**Is my machine clean?** For all packages at once. Without the `grep` you see everything that differs. Lines with a `c` are settings that somebody changed, which is fine:

```console
$ sudo dpkg --verify | grep sudoers
??5?????? c /etc/sudoers
```

## Check yourself

1. What does `apt update` change on your programs?
2. `dpkg -l` shows `rc`. What does that mean?
3. Why may Ubuntu use `http://` for its packages?
4. You updated `libssl3t64`. Why is the web server still in danger, and how do you find it?
5. `apt` says "Could not get lock". What do you do, and what do you not do?
6. Why is `apt-key add` dangerous?
7. A scanner says: "OpenSSL 3.0.13 has hole CVE-X". Ubuntu's last update was yesterday. What do you check?
8. What is the difference between `remove`, `purge` and `autoremove`?

**Answers.** 1: nothing. It only fetches the lists (concept 4). 2: removed, its settings are still there (A1, B1). 3: the list is signed, and it holds the checksum of each package (concept 5, C2). 4: the running program has the old library in its memory; `sudo needrestart -b` (D4). 5: look who holds it, and wait. Do not delete the lock file (E2). 6: the key would be good for all shelves (C4). 7: the changelog of the installed package, for the name of the hole ("Go deeper"). 8: the program; the program and its settings; helpers that nobody needs any more (B2).

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** Give `kfl-patch-report` the option `--short`: one line only, for example `kfl-lab01: 3 security, restart needed`. *Hint: collect the words in a variable and print them at the end.*
- **Medium.** Let the machine write the report into the journal every morning at seven. *Hint: a `.service` with `Type=oneshot` and a `.timer`, both inside the package, in `usr/lib/systemd/system`.*
- **Hard.** Show your shelf through a web server, on `http://localhost:8088`, and install from there. *Hint: a service with `python3 -m http.server 8088 --directory /srv/kfl-repo --bind 127.0.0.1`. Then change only the line `URIs`. Does the attack from F5 still fail?*

## Quick reference

| I want | Command |
|---|---|
| to know where it comes from | `apt policy X` |
| to see what would happen | `apt-get install --simulate X` |
| install, without questions | `sudo apt-get install -y X` |
| remove without a trace | `sudo apt purge --autoremove X` |
| the owner of a file | `dpkg -S FILE` |
| the files of a package | `dpkg -L X` |
| damaged files | `dpkg --verify X`, `sudo apt-get install --reinstall X` |
| what is waiting | `sudo apt update`, `apt list --upgradable` |
| old programs in memory | `sudo needrestart -b` |
| finish a half installation | `sudo dpkg --configure -a`, `sudo apt --fix-broken install` |
| who did what | `/var/log/apt/history.log` |
| strangers | `apt list --installed \| grep local]` |

## Workplace note

Ask any security team what they find first: machines without updates. It is not exciting work, and it prevents more break-ins than any expensive product. Two habits set a good administrator apart. The first: nothing gets onto a server that the package manager does not know. The second: after every update he asks whether the **running** programs are new as well, not only the files. When you can show a report like yours for all machines, every Monday, you have an answer that most companies do not have.
