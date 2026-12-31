---
id: m1-filesystem
lang: en
title: "The filesystem and how Linux is laid out"
minutes: 360
outcomes:
  - "Open a terminal, read the prompt, and move anywhere in a Linux system without getting lost."
  - "Create, copy, move, rename and safely delete files and folders."
  - "Say what each main folder of a Linux system is for, and prove it with a real file."
  - "Find any configuration file, log, program or lost file in at least four different ways."
  - "Build two finished tools: a reference sheet of your own system, and a script that writes it for you."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-31}
book: complete
---
## Ticket

**From:** Sorie Kanu
**Subject:** Learn where everything lives

Welcome to the systems team. Last night a web server in Kenema stopped. The person on call knew the fix, one line in one file, but needed forty minutes to find the file. Our customers waited forty minutes for a map.

By the end of this lesson you will have that map in your head. I want two things from you: a reference sheet of a real Linux system, made by hand so that you learn it, and a small program that makes the same sheet on any server in one second.

## Before you begin

**You need no experience with Linux.** If you can switch on a computer and type, you can do this lesson. Every command is printed in full, with the result you should see and an explanation. Take the lesson in four sittings of about ninety minutes. Good places to stop are marked.

You need one Linux system. Any of these works in the same way:

| You have | Use this |
|---|---|
| Windows 10 or 11 | Ubuntu inside Windows, called WSL. The setup lesson shows how to install it |
| Ubuntu or another Linux | Your own computer |
| A Mac | Ubuntu 24.04 in a virtual machine. The Mac's own terminal is similar, but its folders are different |

**How to read the boxes.** A box like this shows a terminal:

```console example
$ whoami
ama
```

- `$` is the end of the prompt, the computer's way of saying "ready". **Do not type the `$`.**
- What comes after `$` is what you type. Then press Enter.
- Lines without `$` are the computer's answer.
- `# words` at the end of a command are a comment for you. The computer ignores everything after `#`, so you may leave it out.
- A line that is too long for the page goes on below, a little further in. It is still **one** line: type it without pressing Enter in the middle.
- `# fails` means: this command is **meant** to go wrong, so that you see the error once in safety.

Our learner is called `ama` and her computer is called `kfl-lab01`. Where you see `ama`, you will see your own name. Dates and sizes will differ too. That is normal.

**Type the commands. Do not paste them.** Your fingers learn what your eyes only visit.

## Concept

### 1. What a terminal is

You are used to telling a computer what to do by pointing at pictures. A **terminal** is a window where you tell it in words. The program that reads your words, does the work and prints the answer is called the **shell**. On Ubuntu the shell is named **Bash**.

Why learn it, when pictures are easier? Three reasons:

1. **Servers have no pictures.** The machines that run websites and banks are in a locked room far away. You reach them through a terminal, or not at all.
2. **Words can be saved.** You can write ten commands in a file and run them on a hundred servers. Nobody can save a hundred mouse clicks.
3. **Words are exact.** "Click the grey button near the top" becomes one line that you can send to a colleague.

**Open a terminal now:**

- Windows with WSL: press the Windows key, type `Ubuntu`, press Enter.
- Ubuntu: hold Ctrl and Alt, and press T.

You see something like this, with a blinking cursor:

```text
ama@kfl-lab01:~$
```

This is the **prompt**. It tells you four things before you type anything:

| Part | Meaning |
|---|---|
| `ama` | who you are on this computer |
| `kfl-lab01` | which computer you are talking to. Read this every time: one day you will have six windows open to six servers |
| `~` | where you are. `~` is short for your own home folder |
| `$` | you are an ordinary user. If you ever see `#` here, you are the all-powerful `root` user, and mistakes are not forgiven |

### 2. What a command looks like

Almost every command has the same shape:

```text
ls      -l        /etc
|       |         |
command option    argument
what    how       on what
```

- The **command** is a program. `ls` lists what is in a folder.
- **Options** change how it works. They begin with `-`. `-l` means "long: show details".
- **Arguments** say what to work on. `/etc` is a folder.

Spaces separate the parts, so spaces matter: `ls-l` is wrong and `ls -l` is right. Capital letters matter too: `ls` works and `LS` does not.

### 3. One tree

On Windows, each disk has its own letter: `C:`, `D:`. Linux has no letters. There is **one tree**, and it starts at a single point called the **root**, written `/`. Every folder, disk, USB stick and even running program is somewhere in this tree.

```text
/                     the root: the start of everything
├── etc               settings
│   └── ssh
│       └── ssh_config
├── home              people's own folders
│   └── ama           Ama's home, also written ~
│       └── lil
├── usr               programs
│   └── bin
│       └── ls        the ls command itself
└── var               data that keeps changing
    └── log           the diary of the system
```

A **path** is the address of a file: the names you pass on the way, with `/` between them. The file at the end of the third branch above has the path `/etc/ssh/ssh_config`. Read it as: start at the root, go into `etc`, go into `ssh`, there is `ssh_config`.

There are two kinds of path, and mixing them up is the most common beginner's mistake in Linux:

| Kind | Begins with | Meaning | Compare with |
|---|---|---|---|
| **Absolute** | `/` | the full address from the root. It means the same thing wherever you are | "14 Wilkinson Road, Freetown, Sierra Leone" |
| **Relative** | anything else | directions from where you stand now | "two doors down on the left" |

Four short names are used in paths all day:

| Short name | Means |
|---|---|
| `.` | the folder I am in |
| `..` | the folder above this one |
| `~` | my home folder |
| `-` | (only with `cd`) the folder I was in before |

### 4. The map: what each folder is for

The layout is not random. It follows an agreement called the **Filesystem Hierarchy Standard**, so it is nearly the same on every Linux server in the world. Learn it once and you can find your way on a machine you have never seen.

Learn these eight by heart. They answer most questions of most working days:

| Folder | Holds | Remember it as | Go here when |
|---|---|---|---|
| `/etc` | settings of the system and its services, as plain text | "the control panel" | something is set up wrongly |
| `/var/log` | logs: what happened, and when | "the diary" | something broke and you need to know why |
| `/var` | other data that grows and changes: databases, mail, websites | "variable" | the disk is filling up |
| `/home` | one folder for each person | "the houses" | you look for a person's files |
| `/usr/bin` | nearly all programs | "the toolbox" | you ask where a command lives |
| `/tmp` | short-lived files; anyone may write here; may be emptied at restart | "the bin beside the desk" | you need a scratch place |
| `/root` | the home of the administrator, `root` | "the manager's office" | rarely |
| `/proc` | not real files: a live view of the running system | "the dashboard" | you ask what the machine is doing now |

And these, so that you know them when you meet them:

| Folder | Holds |
|---|---|
| `/boot` | the files that start the machine, including the Linux kernel |
| `/dev` | devices, shown as files. A disk is `/dev/sda` or `/dev/nvme0n1` |
| `/sys` | live view of hardware and drivers, a relative of `/proc` |
| `/usr/share/doc` | documents that come with programs |
| `/usr/local` | programs that you, not the system, installed |
| `/opt` | large programs from outside companies |
| `/srv` | data that this server offers to others |
| `/mnt`, `/media` | where other disks and USB sticks are attached to the tree |
| `/run` | small facts about the system since it started |
| `/bin`, `/sbin`, `/lib` | today only signposts that point into `/usr` |

**Do not confuse three things that sound alike:** `/` is the root of the tree. `/root` is a folder, the home of the administrator. `root` is the administrator's user name.

### 5. "Everything is a file"

You will hear this sentence often. It means that Linux shows very different things in the same way, as files in the tree: a text, a folder, a disk, the amount of free memory. So a few simple tools that read files can inspect the whole machine. You will see this for yourself in part F.

## Watch it done

Before you work alone, watch Sorie solve last night's problem on a practice machine. The question: *"Which port does the SSH service listen on, and where is that set?"* He has never seen this machine.

He thinks aloud: "It is a **setting**, so it is under `/etc`. The service is called `ssh`."

```console
$ ls /etc/ssh
moduli        ssh_host_ecdsa_key      ssh_host_ed25519_key.pub  sshd_config
ssh_config    ssh_host_ecdsa_key.pub  ssh_host_rsa_key          sshd_config.d
ssh_config.d  ssh_host_ed25519_key    ssh_host_rsa_key.pub
$ grep -n "Port" /etc/ssh/sshd_config
14:#Port 22
89:#GatewayPorts no
```

"Line numbers in front, then the text. The line begins with `#`, so it is switched off and only shows the normal value: 22. Next question: *which program is it?* A program, so it is in one of the `bin` folders."

```console
$ whereis -b sshd
sshd: /usr/sbin/sshd
```

"Two commands for the setting and one for the program. I did not search the disk. I knew **what kind of thing** I wanted, and the map told me where that kind lives."

That is the whole skill: **kind first, then place.**

## Lab

### Part A. Move around (sitting 1)

**A1. Ask where you are.** `pwd` means "print working directory". "Directory" is the older word for folder.

```console
$ pwd
/home/ama
```

You start in your home folder. **A2. Look around.** `ls` lists what is here.

```console
$ ls
```

Nothing, or very little. Is it really empty? Names that begin with a dot are hidden from a plain `ls`. The option `-a` means "all":

```console
$ ls -a
.  ..  .bash_logout  .bashrc  .profile
```

`.` is this folder and `..` is the one above it. The others are settings of your own shell. They are hidden only to keep your home tidy.

**A3. Go to the root and look at the tree's main branches.** `cd` means "change directory".

```console
$ cd /
$ pwd
/
$ ls
bin                dev   lib                media  proc  sbin                sys  var
bin.usr-is-merged  etc   lib.usr-is-merged  mnt    root  sbin.usr-is-merged  tmp
boot               home  lib64              opt    run   srv                 usr
```

Compare this list with the two tables above. Find `etc`, `home`, `usr` and `var`. Notice that `cd` prints nothing. **In Linux, silence means success.**

**A4. Walk down with a relative path, then an absolute one.** First step by step:

```console
$ cd var
$ cd log
$ pwd
/var/log
```

`cd var` had no `/` in front, so it meant "the `var` that is inside where I am now". Now go to the same place in one jump, from anywhere:

```console
$ cd /etc
$ cd /var/log
$ pwd
/var/log
```

**A5. Go back up, and home, in four ways.** Watch how the answer to `pwd` changes:

```console
$ cd ..
$ pwd
/var
$ cd ~
$ pwd
/home/ama
$ cd -
/var
$ cd
$ pwd
/home/ama
```

- `cd ..` went one level up, from `/var/log` to `/var`.
- `cd ~` went home.
- `cd -` went back to the previous place and printed its name.
- `cd` with nothing after it also goes home. It is the quickest way out when you are lost.

**A6. Let the computer type for you.** Type `cd /usr/sh` and press the **Tab** key once. The shell completes it to `/usr/share/`. If nothing happens, more than one name fits: press Tab again to see them all. Then press the **up arrow** key: your earlier commands come back, one by one. Professionals type about a third of what you see on their screens. The rest is Tab and the up arrow.

**A7. Meet three errors on purpose.** You will see them for the rest of your life, so make friends with them today:

```console
$ cd /ect   # fails
-bash: cd: /ect: No such file or directory
$ cd /etc/hostname   # fails
-bash: cd: /etc/hostname: Not a directory
$ sl /etc   # fails
-bash: sl: command not found
```

| The message says | It means | Do this |
|---|---|---|
| `No such file or directory` | the path is wrong. Here: `/ect` instead of `/etc` | check each letter; use Tab, which only completes names that exist |
| `Not a directory` | the thing exists, but it is a file. You cannot walk into a file | read it with `cat` |
| `command not found` | no program has this name. Here: `sl` instead of `ls` | check the spelling, or install the program. Ubuntu often suggests how |

**Try it yourself, round 1.** Cover the answers with your hand. After each one, check with `pwd`.

1. Go to `/usr/share` with one command.
2. From there, go to `/usr` without typing `usr`.
3. From there, go to `/usr/bin` with a relative path.
4. Go home in two different ways.
5. From your home, go to `/etc` using only `..` and `etc`, no `/` at the beginning.

**Answers.** 1: `cd /usr/share`. 2: `cd ..`. 3: `cd bin`. 4: `cd` or `cd ~`. 5: `cd ../../etc`, because home is `/home/ama`: up once is `/home`, up twice is `/`, then down into `etc`.

### Part B. Read what `ls` tells you

**B1. Ask for details.**

```console
$ ls -l /etc/hostname /etc/passwd
-rw-r--r-- 1 root root   10 Dec 31 10:06 /etc/hostname
-rw-r--r-- 1 root root 1107 Dec 31 10:16 /etc/passwd
```

One line for each file, in seven columns. Here is the first one, taken apart:

| Piece | Example | Meaning |
|---|---|---|
| type and permissions | `-rw-r--r--` | first letter: `-` file, `d` folder, `l` link. The rest says who may read (r), write (w) and run (x) it. You will learn this in week 3 |
| links | `1` | how many names this file has. Ignore it for now |
| owner | `root` | the user it belongs to |
| group | `root` | the group it belongs to |
| size | a number | in bytes. One byte is about one letter |
| date | month, day, time | when it was last changed |
| name | `/etc/hostname` | what it is called |

**B2. Make it easier to read.** Options can be joined: `-lh` is the same as `-l -h`. `h` means "human": sizes in K, M and G. `t` sorts by time, newest first. `S` sorts by size, largest first.

```console
$ ls -lhS /etc | head -5
total 492K
-rw-r--r-- 1 root root    13K Feb 22  2024 login.defs
-rw-r--r-- 1 root root    12K May 23  2023 nanorc
-rw-r--r-- 1 root root   9.6K Apr  8  2024 sudo_logsrvd.conf
-rw-r--r-- 1 root root   7.8K Dec 31 10:08 ld.so.cache
```

The `|` is called a **pipe**. It hands the answer of the command on the left to the command on the right. `head -5` keeps the first five lines. You will use pipes every day.

**B3. Look at a folder itself, not into it.** Compare the two:

```console
$ ls -l /home
total 4
drwxr-x--- 2 ama ama 4096 Dec 31 10:16 ama
$ ls -ld /home
drwxr-xr-x 3 root root 4096 Dec 31 10:16 /home
```

`-d` means "the directory itself". Without it, `ls` shows what is inside.

**B4. Ask what a file really is.** Linux does not trust names. A file called `photo.jpg` can hold anything. `file` looks inside:

```console
$ file /etc/hostname
/etc/hostname: ASCII text
$ file /usr/bin/ls | cut -d, -f1-2
/usr/bin/ls: ELF 64-bit LSB pie executable, x86-64
$ file /bin
/bin: symbolic link to usr/bin
```

A text, a program ("ELF ... executable" is what Linux calls a program; `cut` only shortens the long answer), and a signpost. `/bin` is a **symbolic link**: a name that points to another place, here to `/usr/bin`.

### Part C. Read files without changing them

**C1. Short files: `cat`** prints the whole file.

```console
$ cat /etc/hostname
kfl-lab01
$ cat /etc/os-release
PRETTY_NAME="Ubuntu 24.04 LTS"
NAME="Ubuntu"
VERSION_ID="24.04"
VERSION="24.04 LTS (Noble Numbat)"
VERSION_CODENAME=noble
ID=ubuntu
ID_LIKE=debian
HOME_URL="https://www.ubuntu.com/"
SUPPORT_URL="https://help.ubuntu.com/"
BUG_REPORT_URL="https://bugs.launchpad.net/ubuntu/"
PRIVACY_POLICY_URL="https://www.ubuntu.com/legal/terms-and-policies/privacy-policy"
UBUNTU_CODENAME=noble
LOGO=ubuntu-logo
```

The second file tells you exactly which Linux you have. Remember it. It is the first thing you will ask any new server.

**C2. Beginnings and ends: `head` and `tail`.** Logs grow at the end, so `tail` is the more useful one.

```console
$ head -3 /etc/passwd
root:x:0:0:root:/root:/bin/bash
daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin
bin:x:2:2:bin:/bin:/usr/sbin/nologin
$ tail -2 /etc/passwd
sshd:x:102:65534::/run/sshd:/usr/sbin/nologin
ama:x:1000:1000:Ama Kamara:/home/ama:/bin/bash
```

This file lists every user account on the machine, one for each line. Most are not people but services. The last one is you.

**C3. Long files: `less`** shows one screen at a time. Type:

```console example
$ less /etc/passwd
```

| Key | Does |
|---|---|
| Space, or Page Down | next screen |
| b, or Page Up | previous screen |
| `/root` then Enter | search for "root"; `n` jumps to the next one |
| `G` and `g` | to the end, to the beginning |
| **q** | quit. Remember this one |

**C4. Search inside files: `grep`** prints only the lines that contain a word.

```console
$ grep ama /etc/passwd
ama:x:1000:1000:Ama Kamara:/home/ama:/bin/bash
$ grep -c nologin /etc/passwd
20
```

The second command counts (`-c`) the accounts that are not allowed to sign in.

**Stop here for today if you like.** You can now walk through any Linux system and read what you find. Close the terminal by typing `exit`.

### Part D. Make, copy, move and delete (sitting 2)

Now you will change things, but only inside your own home. That is safe: an ordinary user cannot damage the system.

**D1. Make a place to work.** `mkdir` makes a directory. `-p` also makes the folders on the way.

```console
$ mkdir -p ~/lil/linux/w01
$ cd ~/lil/linux/w01
$ pwd
/home/ama/lil/linux/w01
```

All your work for this course goes into `~/lil/linux`, one folder for each week.

**D2. Make files in three ways.**

```console
$ touch empty.txt
$ echo "Freetown office" > office.txt
$ echo "opened 2019" >> office.txt
$ cat office.txt
Freetown office
opened 2019
$ ls -l
total 4
-rw-rw-r-- 1 ama ama  0 Dec 31 10:16 empty.txt
-rw-rw-r-- 1 ama ama 28 Dec 31 10:16 office.txt
```

- `touch` makes an empty file.
- `>` sends the answer of a command into a file **and wipes what was there before**.
- `>>` adds to the end and keeps what was there. Mixing up `>` and `>>` has destroyed many good files. Say it aloud once: *one arrow replaces, two arrows add.*

The third way is an editor. `nano` is the simplest one. Type `nano notes.txt`, write a line, press **Ctrl+O** and Enter to save, then **Ctrl+X** to leave. The two rows at the bottom of nano show its keys. `^` means the Ctrl key.

**D3. Copy with `cp`: the original stays.**

```console
$ cp office.txt office-copy.txt
$ mkdir backup
$ cp office.txt backup/
$ cp -r backup backup2
$ ls -R
.:
backup  backup2  empty.txt  office-copy.txt  office.txt

./backup:
office.txt

./backup2:
office.txt
```

`-r` means "recursive": the folder with everything inside it. Without it, `cp` refuses to copy a folder. `ls -R` lists folders inside folders.

**D4. Move and rename with `mv`.** Linux has no rename command. Renaming is moving to a new name.

```console
$ mv office-copy.txt freetown.txt
$ mv freetown.txt backup2/
$ ls backup2
freetown.txt  office.txt
```

The first `mv` changed the name. The second changed the place, because `backup2/` is a folder.

**D5. Delete with `rm`, carefully.** **There is no recycle bin in the terminal. What `rm` removes is gone.** So build a habit: *look first, then delete with the same words.*

```console
$ ls backup2/*.txt
backup2/freetown.txt  backup2/office.txt
$ rm backup2/freetown.txt
$ rmdir backup   # fails
rmdir: failed to remove 'backup': Directory not empty
$ rm -r backup
$ ls
backup2  empty.txt  office.txt
```

- `*` means "any letters", so `*.txt` means every name that ends in `.txt`.
- `rmdir` only removes empty folders. That is a safety, not a fault.
- `rm -r` removes a folder with everything in it.

**A rule for life:** never type `rm -r` with a path that begins with `/` unless you have read it twice. Ask first with `rm -ri`, which wants a yes for each file, whenever you are unsure.

**D6. Names with spaces.** The shell uses spaces to separate words, so this goes wrong:

```console
$ touch branch list.txt
$ ls
backup2  branch  empty.txt  list.txt  office.txt
```

You wanted one file and got two, `branch` and `list.txt`. Put quotation marks around names with spaces, or better, use `-` instead of spaces:

```console
$ rm branch list.txt
$ touch "branch list.txt"
$ mv "branch list.txt" branch-list.txt
$ ls
backup2  branch-list.txt  empty.txt  office.txt
```

**Try it yourself, round 2.** Stay in `~/lil/linux/w01`. Do all of it without looking back, then compare.

1. Make a folder `reports` with a folder `2027` inside it, in one command.
2. Make a file `reports/2027/january.txt` that contains the line `scanners: 40`.
3. Add the line `laptops: 12` without losing the first.
4. Make a copy called `february.txt` in the same folder.
5. Rename `february.txt` to `feb.txt`.
6. Show the whole tree under `reports`.
7. Delete only `feb.txt`, looking before you do.

**One good answer:**

```console
$ mkdir -p reports/2027
$ echo "scanners: 40" > reports/2027/january.txt
$ echo "laptops: 12" >> reports/2027/january.txt
$ cp reports/2027/january.txt reports/2027/february.txt
$ mv reports/2027/february.txt reports/2027/feb.txt
$ tree reports
reports
└── 2027
    ├── feb.txt
    └── january.txt

2 directories, 2 files
$ ls reports/2027/feb.txt
reports/2027/feb.txt
$ rm reports/2027/feb.txt
$ cat reports/2027/january.txt
scanners: 40
laptops: 12
```

If `tree` is not found, install it with `sudo apt install tree`. `sudo` runs one command as the administrator and asks for **your** password. While you type a password, nothing appears on the screen, not even stars. That is normal.

### Part E. Find anything, in five ways (sitting 3)

There is never only one way in Linux. A professional knows several and picks the quickest. First you need something to search. This program builds a small copy of a branch office's server with files hidden in it.

Type `nano make-practice.sh`, copy the program below into it, save with Ctrl+O and Enter, and leave with Ctrl+X.

Save this as `make-practice.sh`:

```bash
#!/usr/bin/env bash
# file: make-practice.sh
# Builds a practice server tree in ./kenema so that you can search it safely.
set -e                                        # stop at the first error
rm -rf kenema                                 # start clean: safe, it is our own folder
mkdir -p kenema/etc/portal kenema/var/log/portal kenema/home/{fatu,ibrahim,mariama} kenema/tmp

printf '%s\n' "# Portal settings" "port = 8080" "database = kenema_stock" "debug = no" > kenema/etc/portal/portal.conf
printf '%s\n' "# Old settings, do not use" "port = 80" > kenema/etc/portal/portal.conf.old

for day in 01 02 03; do                       # three small logs, one for each day
  printf '%s\n' "2027-01-$day 08:00 INFO portal started" "2027-01-$day 09:14 INFO 12 orders" \
    > "kenema/var/log/portal/portal-2027-01-$day.log"
done
echo "2027-01-02 11:31 ERROR cannot reach database kenema_stock" >> kenema/var/log/portal/portal-2027-01-02.log

echo "scanner order: 40 pieces" > kenema/home/fatu/order.txt
echo "holiday plan" > kenema/home/ibrahim/Holiday.TXT
head -c 3000000 /dev/zero > kenema/home/mariama/video-draft.bin      # a 3 MB file that wastes space
touch -d "2025-03-10" kenema/tmp/forgotten.tmp                       # an old file
echo "Practice tree is ready in $(pwd)/kenema"
```

Do not worry that you cannot write this yet. You will write longer ones yourself before this lesson ends. Run it and look:

```console
$ bash make-practice.sh
Practice tree is ready in /home/ama/lil/linux/w01/kenema
$ tree kenema
kenema
├── etc
│   └── portal
│       ├── portal.conf
│       └── portal.conf.old
├── home
│   ├── fatu
│   │   └── order.txt
│   ├── ibrahim
│   │   └── Holiday.TXT
│   └── mariama
│       └── video-draft.bin
├── tmp
│   └── forgotten.tmp
└── var
    └── log
        └── portal
            ├── portal-2027-01-01.log
            ├── portal-2027-01-02.log
            └── portal-2027-01-03.log

11 directories, 9 files
```

**Way 1: know the map.** *"Show me the settings of the portal."* It is a setting, so it is under `etc`. No search needed.

```console
$ cat kenema/etc/portal/portal.conf
# Portal settings
port = 8080
database = kenema_stock
debug = no
```

**Way 2: `find`, when you know something about the file.** The shape is `find WHERE WHAT`.

```console
$ find kenema -name "order.txt"
kenema/home/fatu/order.txt
$ find kenema -name "*.log"
kenema/var/log/portal/portal-2027-01-02.log
kenema/var/log/portal/portal-2027-01-03.log
kenema/var/log/portal/portal-2027-01-01.log
$ find kenema -name "holiday*"
$ find kenema -iname "holiday*"
kenema/home/ibrahim/Holiday.TXT
```

The third search found nothing, because the file is called `Holiday.TXT` and capital letters count. `-iname` ignores the difference. Always put the pattern in quotation marks.

`find` can also search by type, size and age, and join conditions:

```console
$ find kenema -type d
kenema
kenema/etc
kenema/etc/portal
kenema/tmp
kenema/var
kenema/var/log
kenema/var/log/portal
kenema/home
kenema/home/ibrahim
kenema/home/mariama
kenema/home/fatu
$ find kenema -type f -size +1M
kenema/home/mariama/video-draft.bin
$ find kenema -type f -mtime +365
kenema/tmp/forgotten.tmp
$ find kenema -name "*.conf*" -type f
kenema/etc/portal/portal.conf.old
kenema/etc/portal/portal.conf
```

| Condition | Finds |
|---|---|
| `-type f`, `-type d` | only files, only folders |
| `-size +1M` | larger than 1 megabyte. `-size -1M` smaller |
| `-mtime +365` | last changed more than 365 days ago. `-mtime -1` within the last day |

**Way 3: `grep -r`, when you know a word inside the file.**

```console
$ grep -r "kenema_stock" kenema
kenema/etc/portal/portal.conf:database = kenema_stock
kenema/var/log/portal/portal-2027-01-02.log:2027-01-02 11:31 ERROR cannot reach database kenema_stock
$ grep -rl "port" kenema/etc
kenema/etc/portal/portal.conf.old
kenema/etc/portal/portal.conf
$ grep -rn "ERROR" kenema/var/log
kenema/var/log/portal/portal-2027-01-02.log:3:2027-01-02 11:31 ERROR cannot reach database kenema_stock
```

`-r` searches all folders below, `-l` prints only the file names, `-n` adds line numbers. In three seconds you found the setting **and** the error that belongs to it.

**Way 4: `which`, `type` and `whereis`, for programs.**

```console
$ which ls
/usr/bin/ls
$ type cd
cd is a shell builtin
$ type ls
ls is aliased to `ls --color=auto'
$ whereis -b bash
bash: /usr/bin/bash
```

`cd` has no file of its own: it is built into the shell. `type` is the most honest of the three, because it tells you what will really run. Here it says that `ls` is an **alias**, a nickname for `ls` with some options already added.

**Way 5: ask the package system who owns a file.** On Ubuntu, `dpkg -S` tells you which installed software a file belongs to, and `dpkg -L` lists all files of one software:

```console
$ dpkg -S /etc/ssh/sshd_config.d
openssh-server: /etc/ssh/sshd_config.d
$ dpkg -L tree | head -6
/.
/usr
/usr/bin
/usr/bin/tree
/usr/share
/usr/share/doc
```

**Which way when?**

| You know | Use |
|---|---|
| what kind of thing it is | the map |
| its name, size or age | `find` |
| a word inside it | `grep -r` |
| it is a command | `type` |
| it came with some software | `dpkg -L` |

**The real system.** Search `/etc` in the same way. As an ordinary user you will not be allowed into every folder:

```console
$ find /etc -name "*.conf" 2>/dev/null | wc -l
51
$ sudo find /etc -name "sshd*"
/etc/ssh/sshd_config
/etc/ssh/sshd_config.d
/etc/pam.d/sshd
```

`2>/dev/null` throws the "Permission denied" messages away. `/dev/null` is a device that swallows everything you send it. `wc -l` counts lines. In the second search `sudo` lets you look everywhere: it runs one command as the administrator, and may ask for your own password.

**Try it yourself, round 3.** Work in the `kenema` tree. Find two different commands for each question.

1. Which file mentions scanners?
2. Which file wastes the most space?
3. On which day did the portal have an error?
4. Which port does the portal use today, and why not 80?

**Answers, with two ways each:**

```console
$ grep -rl "scanner" kenema
kenema/home/fatu/order.txt
$ grep -rli "SCANNER" kenema/home
kenema/home/fatu/order.txt
$ find kenema -type f -size +1M
kenema/home/mariama/video-draft.bin
$ du -a kenema | sort -n | tail -3
2936    kenema/home/mariama
2956    kenema/home
3004    kenema
$ grep -r "ERROR" kenema/var/log
kenema/var/log/portal/portal-2027-01-02.log:2027-01-02 11:31 ERROR cannot reach database kenema_stock
$ cat kenema/var/log/portal/*.log | grep "ERROR"
2027-01-02 11:31 ERROR cannot reach database kenema_stock
$ grep "port" kenema/etc/portal/portal.conf
port = 8080
$ grep -r "^port" kenema/etc
kenema/etc/portal/portal.conf.old:port = 80
kenema/etc/portal/portal.conf:port = 8080
```

Question 2: `du -a` gives the size of everything in kilobytes, and `sort -n` puts the largest last. The last lines are folders that contain the big file; `video-draft.bin` itself is the largest file. Question 4: 8080. The file that says 80 ends in `.old` and its first line says that nobody uses it. **Always check that the file you found is the file in use.**

### Part F. Everything is a file

**F1. The kernel's own files.** `/proc` holds no real files. Linux writes the answer at the moment you read it.

```console
$ cat /proc/uptime
781.53 913.38
$ head -3 /proc/meminfo
MemTotal:        8216156 kB
MemFree:         6709596 kB
MemAvailable:    7738404 kB
$ grep -c "^processor" /proc/cpuinfo
2
$ ls -l /proc/uptime
-r--r--r-- 1 root root 0 Dec 31 10:16 /proc/uptime
```

The first number of `uptime` is how many seconds the machine has been running. `meminfo` shows its memory, `cpuinfo` its processors. Look at the size in the last answer: **0 bytes**, and yet you just read text from it.

**F2. Look inside a running program.** Every running program has a number, its **PID**, and a folder in `/proc` with that number. `$$` is the PID of your own shell:

```console
$ echo "my shell is number $$"
my shell is number 74
$ grep -E "^(Name|State|Uid)" /proc/$$/status
Name:   bash
State:  S (sleeping)
Uid:    1000    1000    1000    1000
$ ls -l /proc/$$/cwd
lrwxrwxrwx 1 ama ama 0 Dec 31 10:16 /proc/74/cwd -> /home/ama/lil/linux/w01
```

`cwd` means "current working directory". Your shell's position in the tree is itself a link in the tree.

**F3. Devices.** The first letter of the long listing is new here: `c`, a device that gives or takes characters.

```console
$ ls -l /dev/null /dev/zero
crw-rw-rw- 1 root root 1, 3 Dec 31 10:16 /dev/null
crw-rw-rw- 1 root root 1, 5 Dec 31 10:16 /dev/zero
$ echo "this disappears" > /dev/null
```

**Stop here for today if you like.**

### Part G. Project 1: the map of your own system, by hand (sitting 4)

Now you build something to keep. It is the first piece in your portfolio.

**G1. Start a project folder with Git.** Git remembers every version of your files.

```console
$ mkdir -p ~/lil/linux/w01/system-map
$ cd ~/lil/linux/w01/system-map
$ git init -q -b main
$ git config user.name "Ama Kamara"
$ git config user.email "ama@example.org"
```

Use your own name and address. If you did the setup lesson, they are set already and you can skip the last two lines.

**G2. Write the sheet.** Type `nano MAP.md` and write a table. For every folder, give its purpose **in your own words** and one real file that you looked at yourself. Here is how Ama began:

Save this as `MAP.md`:

```markdown
# The map of kfl-lab01

Made by hand by Ama Kamara. System: Ubuntu 24.04.

| Folder | What it is for, in my words | Real example | What I saw in it |
|---|---|---|---|
| /etc | settings, all plain text | /etc/hostname | the name of this machine |
| /var/log | what happened, with times | /var/log/dpkg.log | every program that was installed |
| /usr/bin | the commands | /usr/bin/ls | the ls command, 140 KB |
| /home | people's own files | /home/ama | my work for this course |
| /proc | live facts, not real files | /proc/uptime | seconds since start |

## Three things I found by kind, not by searching

1. A setting: the time zone. Kind: setting, so /etc. Found: /etc/timezone or /etc/localtime.
2. A log: what was installed last. Kind: log, so /var/log. Found: /var/log/dpkg.log.
3. A program: the text editor. Kind: program, so /usr/bin. Found: /usr/bin/nano.
```

Now finish it. Add the rows for `/var`, `/tmp`, `/root`, `/boot`, `/dev`, `/opt` and `/usr/share/doc`. To fill the last two columns you must visit each folder. These commands help:

```console
$ ls -lh /var
total 36K
drwxr-xr-x  2 root root   4.0K Apr 22  2024 backups
drwxr-xr-x  8 root root   4.0K Dec 31 10:05 cache
drwxr-xr-x 14 root root   4.0K Dec 31 10:05 lib
drwxrwsr-x  2 root staff  4.0K Apr 22  2024 local
lrwxrwxrwx  1 root root      9 Dec 31 10:05 lock -> /run/lock
drwxrwxr-x  5 root syslog 4.0K Dec 31 10:16 log
drwxrwsr-x  2 root mail   4.0K Dec 31 10:05 mail
drwxr-xr-x  2 root root   4.0K Dec 31 10:05 opt
lrwxrwxrwx  1 root root      4 Dec 31 10:05 run -> /run
drwxr-xr-x  4 root root   4.0K Dec 31 10:05 spool
drwxrwxrwt  3 root root   4.0K Dec 31 10:16 tmp
$ ls -ld /tmp /root
drwx------ 3 root root 4096 Dec 31 10:05 /root
drwxrwxrwt 7 root root  140 Dec 31 10:16 /tmp
$ tail -2 /var/log/dpkg.log
2026-12-31 10:08:08 status half-configured tzdata:all 2024a-2ubuntu1
2026-12-31 10:08:08 status installed tzdata:all 2024a-2ubuntu1
$ ls /usr/share/doc | head -3
adduser
apt
base-files
$ ls /root   # fails
ls: cannot open directory '/root': Permission denied
```

The last answer is not a mistake of yours. `/root` belongs to the administrator, and you are not allowed in. Write that down as your finding: it is exactly what an ordinary user should see.

**G3. Save this version in Git.**

```console
$ git add MAP.md
$ git commit -q -m "Map of my system, made by hand"
$ git log --oneline
5bee21c (HEAD -> main) Map of my system, made by hand
```

The seven letters and digits are the name of this version. Yours will differ.

### Part H. Project 2: a program that draws the map

Sorie has sixty servers. Nobody makes sixty sheets by hand. You will build the program in **four small steps** and run it after each one. This is how all software is built: never write fifty lines and hope.

A **script** is a text file with commands in it. Bash reads it from top to bottom.

**Step 1: the smallest thing that works.**

Save this as `map1.sh`:

```bash
#!/usr/bin/env bash
echo "# The map of $(hostname)"
echo "Made on $(date +%Y-%m-%d) by $(whoami)"
```

```console
$ bash map1.sh
# The map of kfl-lab01
Made on 2026-12-31 by ama
```

The first line, `#!`, tells Linux to use Bash. `$( )` runs the command inside it and puts its answer there.

**Step 2: repeat something for a list of folders.** That is a **loop**.

Save this as `map2.sh`:

```bash
#!/usr/bin/env bash
for folder in /etc /var/log /usr/bin /home; do
  count=$(ls "$folder" | wc -l)
  echo "$folder has $count things in it"
done
```

```console
$ bash map2.sh
/etc has 119 things in it
/var/log has 14 things in it
/usr/bin has 462 things in it
/home has 1 things in it
```

Read it aloud: *for each folder in this list, do: count what is in it, then say so. Done.* `folder` and `count` are **variables**, names for values. You set one with `=` (no spaces around it) and use it with `$` in front.

**Step 3: what if a folder cannot be read?** Test it with a bad case before somebody else does. `if` asks a question:

Save this as `map3.sh`:

```bash
#!/usr/bin/env bash
for folder in /etc /root /nowhere; do
  if [ ! -d "$folder" ]; then
    echo "$folder: not on this system"
  elif [ ! -r "$folder" ]; then
    echo "$folder: exists, but $(whoami) may not read it"
  else
    echo "$folder: $(ls "$folder" | wc -l) things"
  fi
done
```

```console
$ bash map3.sh
/etc: 119 things
/root: exists, but ama may not read it
/nowhere: not on this system
```

`-d` asks "is it a folder?", `-r` asks "may I read it?", and `!` means "not". The spaces inside `[ ]` are required.

**Step 4: put it together.** This is the finished tool. Every line uses something you have just tried.

Save this as `system-map.sh`:

```bash
#!/usr/bin/env bash
# file: system-map.sh
# Prints a map of this Linux system as a Markdown table.
# Usage:  bash system-map.sh            print it
#         bash system-map.sh > map.md   save it

# One line for each folder: the path, a "|", and what it is for.
FOLDERS="/etc|settings of the system and its services
/var/log|logs: what happened, and when
/var|data that grows and changes
/home|one folder for each person
/root|home of the administrator
/usr/bin|programs
/usr/share/doc|documents that come with programs
/tmp|short-lived files
/boot|files that start the machine
/dev|devices, shown as files
/proc|live view of the running system
/opt|large programs from outside companies"

describe() {                         # answers: how many things, and one example
  local folder="$1"                  # $1 is the first word given to this function
  if [ ! -d "$folder" ]; then
    echo "not on this system | "
  elif [ ! -r "$folder" ]; then
    echo "not readable by $(whoami) | "
  else
    local count example
    count=$(find "$folder" -mindepth 1 -maxdepth 1 2>/dev/null | wc -l)
    example=$(find "$folder" -mindepth 1 -maxdepth 1 -type f 2>/dev/null | sort | head -1)
    echo "$count | ${example:-no plain file here}"
  fi
}

. /etc/os-release                    # reads NAME, VERSION_ID and others from that file

echo "# The map of $(hostname)"
echo
echo "$NAME $VERSION_ID, kernel $(uname -r). Made on $(date +%Y-%m-%d) by $(whoami)."
echo
echo "| Folder | What it is for | Things in it | One example |"
echo "|---|---|---|---|"
echo "$FOLDERS" | while IFS='|' read -r folder purpose; do
  echo "| $folder | $purpose | $(describe "$folder") |"
done
```

New pieces, one by one:

| Piece | What it does |
|---|---|
| `describe() { ... }` | a **function**: commands with a name, so that you can use them again |
| `local` | the variable belongs to this function only |
| `${example:-text}` | use `example`, or `text` if it is empty |
| `. /etc/os-release` | runs that file here, so its variables become ours |
| `while IFS='\|' read -r a b` | takes one line at a time and splits it at the `\|` |

Run it, save the result, and look:

```console
$ bash system-map.sh > generated.md
$ head -9 generated.md
# The map of kfl-lab01

Ubuntu 24.04, kernel 6.18.44-fc-v5796. Made on 2026-12-31 by ama.

| Folder | What it is for | Things in it | One example |
|---|---|---|---|
| /etc | settings of the system and its services | 121 | /etc/.pwd.lock |
| /var/log | logs: what happened, and when | 14 | /var/log/alternatives.log |
| /var | data that grows and changes | 12 | /var/.updated |
$ bash system-map.sh | grep /root
| /root | home of the administrator | not readable by ama |  |
```

**Check your work with a second pair of eyes.** `shellcheck` reads scripts and points out mistakes. Install it with `sudo apt install shellcheck`. It is silent when it finds nothing:

```console
$ shellcheck -e SC1091 system-map.sh && echo "no problems found"
no problems found
```

(`-e SC1091` skips one remark: shellcheck cannot follow `/etc/os-release`.)

**Compare the two maps.** Put your handmade sheet beside `generated.md`. Where do they differ? One surprise is waiting: `map2.sh` counted fewer things in `/etc` than `system-map.sh` did. Plain `ls` does not count hidden files, and `find` does. Which one would you rather have during a fault at three in the morning, and which one taught you more? Write two sentences about it at the end of `MAP.md`.

**Save everything and write the front page of your project.**

Save this as `README.md`:

```markdown
# System map

Two maps of a Linux system: one made by hand, one made by a program.

- `MAP.md`: made by hand, with what I saw in each folder
- `system-map.sh`: prints the same map for any Linux system
- `generated.md`: its result on my machine

Run it: `bash system-map.sh > generated.md`
Tested on Ubuntu 24.04. It changes nothing on the system.
```

```console
$ rm map1.sh map2.sh map3.sh
$ git add .
$ git commit -q -m "Program that draws the map of any system"
$ git status --short
$ git log --oneline | wc -l
2
```

`git status --short` prints nothing: everything is saved. To put it online, create an empty repository called `linux-portfolio` on github.com, then follow the two lines that GitHub shows under "push an existing repository". They look like this, with your own name:

```text
git remote add origin git@github.com:YOUR-NAME/linux-portfolio.git
git push -u origin main
```

## Common mistakes

| What you see | Why | What to do |
|---|---|---|
| `No such file or directory` | wrong letters, or a relative path from the wrong place | `pwd`, then use Tab |
| `Permission denied` | the file belongs to somebody else | ask yourself first whether you should be there. If yes, `sudo` |
| `command not found` after you made a script | the shell does not look in the current folder | `bash system-map.sh`, or `./system-map.sh` after `chmod +x system-map.sh` |
| The cursor blinks and nothing happens | the command waits for you, often because a quotation mark is missing | press **Ctrl+C** to stop it, and type it again |
| The prompt has changed to `>` | the same: the shell waits for the closing quotation mark | Ctrl+C |
| `[: missing ]` or `[-d: command not found` | spaces are missing inside `[ ]` | `[ -d "$x" ]` |
| `syntax error near unexpected token` with `$'\r'` | the file was saved by a Windows editor | write it with `nano` inside Linux, or run `sed -i 's/\r$//' FILE` |
| The file is empty after `>` | one arrow replaces | use `>>` to add |

## Go deeper

**Why are `/bin` and `/usr/bin` the same?** In the 1970s, the disk of one early Unix machine was full, so half of the programs moved to a second disk that was attached at `/usr`. The split stayed for forty years, long after the reason had gone. Modern systems have joined them again, and `/bin` is only a link. When you meet something strange in Linux, there is often a full disk in its past.

**Why is `/proc` so useful?** Tools like `ps`, `free` and `uptime` have no secret access to the system. They read `/proc` and print it nicely. If such a tool is missing on a tiny server, you can read the same facts yourself:

```console
$ free -m | head -2
               total        used        free      shared  buff/cache   available
Mem:            8023         470        6548          16        1267        7553
$ awk '/MemTotal/ {printf "%d MB in total\n", $2/1024}' /proc/meminfo
8023 MB in total
```

**A faster search.** `find` walks through every folder each time. `locate` looks in an index that is refreshed once a day, so it answers at once but does not know files from the last hours. Install it with `sudo apt install plocate`, refresh with `sudo updatedb`, then try `locate sshd_config`.

## Check yourself

Answer without looking. If you miss more than two, repeat the part in brackets.

1. You are in `/home/ama/lil`. Where does `cd ../..` take you? (A)
2. Is `lil/linux/w01` absolute or relative? How do you know? (A)
3. A line of `ls -l` begins with `d`. What is it? (B)
4. What is the difference between `>` and `>>`? (D)
5. A service does not start. Which two folders do you visit first? (map)
6. Find every file under `/var/log` that is larger than 10 MB. (E)
7. Find which file under `/etc` contains the word `PermitRootLogin`. (E)
8. Why does `/proc/uptime` have a size of 0? (F)
9. What is the difference between `/`, `/root` and `root`? (map)
10. Name two ways to find where the command `git` lives. (E)

**Answers.** 1: to `/home`. 2: relative, it does not begin with `/`. 3: a folder. 4: one replaces the file, two add to its end. 5: `/etc` for its settings and `/var/log` for what happened. 6: `sudo find /var/log -type f -size +10M`. 7: `sudo grep -rl PermitRootLogin /etc`. 8: it is not stored; the kernel writes it when you read it. 9: the start of the tree; the administrator's home; the administrator. 10: `which git`, `type git`, `whereis git`, or `dpkg -L git`.

## Your variation

Choose at least one. These have no printed answer, only a hint, because this is where it becomes yours.

1. **Easy.** Add three more folders to `system-map.sh`. *Hint: you only touch the `FOLDERS` list.*
2. **Medium.** Add a column with the size of each folder. *Hint: `du -sh FOLDER 2>/dev/null | cut -f1`.* It becomes slow. Which folder is to blame?
3. **Hard.** Write `compare-maps.sh`, which takes two saved maps and shows what changed. *Hint: `diff old.md new.md`.* Install a program between the two and see where it shows up.

## Quick reference

| I want to | Command |
|---|---|
| know where I am, see what is here | `pwd`, `ls -la` |
| go somewhere, up, home, back | `cd /path`, `cd ..`, `cd`, `cd -` |
| read a file | `cat`, `less`, `head -5`, `tail -5` |
| make a folder, a file | `mkdir -p a/b`, `touch f`, `echo text > f` |
| copy, move or rename, delete | `cp`, `cp -r`, `mv`, `rm`, `rm -r` |
| find by name, size, age | `find . -name "*.log"`, `-size +1M`, `-mtime +30` |
| find by content | `grep -rn "word" folder` |
| find a program | `type name`, `whereis name` |
| stop, clear the screen, leave | Ctrl+C, Ctrl+L, `exit` |

## Workplace note

On your first day in any systems job, somebody will give you access to a server that nobody has explained. What you did here is what a calm engineer does then: read `/etc/os-release`, look at `/etc` and `/var/log`, and write down what is found. Keep `system-map.sh`. You will add to it in every week of this course, and in week 24 it will be part of a server that you can defend in front of a panel.
