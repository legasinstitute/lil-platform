---
id: m1b-shell-admin
lang: en
title: "The shell for administration"
minutes: 360
outcomes:
  - "Check the health of any Linux server in two minutes, and say in words whether it is well."
  - "Learn any command you have never seen from its own built-in manual."
  - "Change a real configuration file in three ways, test it before it takes effect, and undo it."
  - "Break a configuration on purpose, read the error, and repair it."
  - "Build two finished tools: a health report and a safe editor that cannot leave a broken file behind."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-31}
book: complete
---
## Ticket

**From:** Sorie Kanu
**Subject:** Work the system from the command line

On Friday somebody changed one line in the settings of a server in Bo, restarted the service, and went home. The line had a spelling mistake. The service never came back, nobody had a copy of the old file, and Bo worked on paper until Monday.

You will never do this, because from today you have a routine: look first, copy the file, change one thing, test, and only then switch it on. And when you meet a command you do not know, you will not guess. You will read its manual.

## Before you begin

You need lesson 1: moving around, `cat`, `grep`, `nano`, `>` and `>>`. Work in four sittings of about ninety minutes.

One service is used for practice: **SSH**, which lets you sign in to a computer from another one. Install it if you do not have it. It does no harm on your own machine.

```console
$ sudo apt-get install -y openssh-server > /dev/null 2>&1; echo "done"
done
$ sudo systemctl start ssh
$ systemctl is-active ssh
active
$ mkdir -p ~/lil/linux/w01/shell-admin
$ cd ~/lil/linux/w01/shell-admin
```

A `;` separates two commands on one line. Leave out `> /dev/null 2>&1` if you want to watch what the installer does. `systemctl start` starts a service now. On Ubuntu 24.04, SSH normally waits until the first visitor comes, and the test command later in this lesson only works after SSH has started once.

## Concept

### 1. A doctor's round

A doctor who enters a ward does not begin with surgery. She looks at a few numbers: temperature, pulse, breath. They take a minute and tell her whether anything needs attention. A server has such numbers too. There are five questions, always the same:

| Question | Command | Healthy looks like |
|---|---|---|
| Who are you, and how long have you been awake? | `hostnamectl`, `uptime` | the machine I expected; no surprise restart |
| How hard are you working? | `uptime`, `top` | load lower than the number of processors |
| Have you enough memory? | `free -h` | "available" well above zero |
| Have you enough disk? | `df -h` | below 80 percent |
| Is anything broken, and who is here? | `systemctl --failed`, `who` | nothing failed; only people I know |

**Two words need explaining.**

**Load** is the number of programs that want to run at the same moment, on average. Think of a bank: the processors are the counters, and the load is the number of customers who are being served or waiting. A load of 2 on a machine with 2 processors means every counter is busy and nobody waits. A load of 8 on the same machine means six are waiting. So a load number means nothing until you know the number of processors.

**Available memory** is what programs could still get. Linux uses empty memory to keep copies of files, because empty memory is wasted memory. So "free" is nearly always small, and that is healthy. Beginners read the wrong column and panic. Read **available**.

### 2. Nobody remembers everything

Ubuntu comes with thousands of commands. `ls` alone has about sixty options. No engineer knows them all. What they know is how to find out in ten seconds, without the internet, on a server at night:

| You want | Use |
|---|---|
| a short reminder | `COMMAND --help` |
| the full manual | `man COMMAND` |
| the manual of a **settings file** | `man 5 NAME`, for example `man 5 sshd_config` |
| a command whose name you do not know | `apropos WORD` |
| help for commands that are built into the shell, such as `cd` | `help cd` |

The manual is divided into numbered sections. You need three: **1** for commands, **5** for files, **8** for administration commands. `sshd_config(5)` means "sshd_config, in section 5".

**How to read the first lines of a manual page.** They look like a secret code and follow simple rules:

```text
cp [OPTION]... SOURCE... DIRECTORY
```

| Sign | Means |
|---|---|
| `[ ]` | optional: you may leave it out |
| `...` | may be repeated |
| CAPITALS or underlined | replace this with your own word |
| `a \| b` | one or the other |

So this line says: *`cp`, then options if you like, then one or more things to copy, then the folder to put them in.*

### 3. The safe change

A **configuration file** is a text that a service reads **when it starts**. Three facts follow, and they explain most accidents:

1. Changing the file changes nothing until the service reads it again.
2. If the file has a mistake, the service that is running now goes on working. It fails at the next start, perhaps weeks later, when nobody remembers the change.
3. So the time to find the mistake is **before** the restart, with a test command.

This is the routine. Print it. Follow it even when you are in a hurry, above all when you are in a hurry:

| Step | Question it answers | Typical command |
|---|---|---|
| 1. Read | what does it say now, and what does the manual say? | `grep`, `man 5` |
| 2. Copy | can I go back? | `sudo cp -p FILE FILE.bak` |
| 3. Change one thing | if it breaks, do I know what broke it? | `nano`, `sed`, or a new file |
| 4. Compare | did I change only what I meant to? | `diff` |
| 5. Test | will the service accept it? | `sshd -t`, `nginx -t`, `visudo -c` |
| 6. Switch on | read the new settings | `systemctl reload` |
| 7. Check | does it do what I wanted? | ask the service |
| 8. Write down | will a colleague understand it next year? | a note, with date and reason |

`reload` makes a service read its settings again without stopping. `restart` stops it and starts it again, which cuts off the people who are using it. Prefer `reload`.

## Watch it done

A colleague says: "The server feels slow." Sorie signs in and does the round. He says aloud what each answer means.

```console
$ uptime
 10:16:52 up 13 min,  0 user,  load average: 1.74, 1.21, 0.65
$ nproc
2
$ free -h
               total        used        free      shared  buff/cache   available
Mem:           7.8Gi       485Mi       6.4Gi        16Mi       1.2Gi       7.4Gi
Swap:             0B          0B          0B
$ df -h /
Filesystem      Size  Used Avail Use% Mounted on
/dev/vda        252G   21G   52G  28% /
$ systemctl --failed --no-pager
  UNIT LOAD ACTIVE SUB DESCRIPTION

0 loaded units listed.
```

"The three numbers at the end of `uptime` are the load over the last 1, 5 and 15 minutes. `nproc` says how many processors there are. The load is lower, so nobody waits. Available memory: most of it. Disk: look at `Use%`, there is room. Failed services: none. This machine is well. If it feels slow, the trouble is somewhere else: the network, or the program itself. I have just saved us from repairing a healthy server."

Notice what he did not do. He did not restart anything.

## Lab

### Part A. The two-minute round (sitting 1)

**A1. Identity.** Always check first that you are on the right machine.

```console
$ hostname
kfl-lab01
$ whoami
ama
$ id
uid=1000(ama) gid=1000(ama) groups=1000(ama),4(adm),27(sudo)
$ uname -r
6.18.44-fc-v5796
$ . /etc/os-release; echo "$PRETTY_NAME"
Ubuntu 24.04 LTS
```

`id` shows your user and your groups. If you see `sudo` among them, you may act as administrator. `uname -r` is the version of the Linux kernel.

**A2. Time awake and load.**

```console
$ uptime -p
up 13 minutes
$ uptime -s
2026-12-31 10:03:50
$ cat /proc/loadavg
1.74 1.21 0.65 3/172 470
```

`-p` is "pretty" and `-s` is "since". The first three numbers in `/proc/loadavg` are the same load numbers that `uptime` prints.

**A3. Make load yourself, so that you know what it looks like.** `yes` prints the letter y for ever. We send that to nowhere, let it run behind our back with `&`, and stop it after 20 seconds with `timeout`:

```console
$ timeout 20 yes > /dev/null &
[1] 471
$ sleep 5
$ ps -eo pid,user,pcpu,comm --sort=-pcpu | head -4
    PID USER     %CPU COMMAND
    472 ama      99.8 yes
      1 root      1.0 systemd
     74 ama       0.3 bash
$ wait
```

`ps` lists running programs, "processes". Read the options like this: `-e` every process, `-o` these columns, `--sort=-pcpu` the greatest use of the processor first (the `-` turns the order round). `yes` stands at the top with nearly 100 percent of one processor. That is what a runaway program looks like.

**A4. Watch it live.** Type `top`. It refreshes every three seconds.

```console example
$ top
```

| Key in `top` | Does |
|---|---|
| `1` | shows each processor by itself |
| `M`, `P` | sorts by memory, by processor |
| `k` | asks for a PID and stops that process |
| `q` | leaves |

`htop` is a friendlier version: `sudo apt install htop`.

**A5. Memory.**

```console
$ free -h
               total        used        free      shared  buff/cache   available
Mem:           7.8Gi       465Mi       6.4Gi        16Mi       1.2Gi       7.4Gi
Swap:             0B          0B          0B
$ ps -eo pid,user,rss,comm --sort=-rss | head -4
    PID USER       RSS COMMAND
     17 root     15960 systemd-journal
      1 root     12732 systemd
     40 root      8536 systemd-logind
```

`rss` is the memory that a process really occupies, in kilobytes. The second command answers "who is eating the memory?"

**A6. Disk: first the whole, then the parts.**

```console
$ df -h /
Filesystem      Size  Used Avail Use% Mounted on
/dev/vda        252G   21G   52G  28% /
$ sudo du -xh --max-depth=1 /usr 2>/dev/null | sort -h | tail -4
56M     /usr/bin
68M     /usr/share
121M    /usr/lib
254M    /usr
$ sudo du -xh --max-depth=1 /var 2>/dev/null | sort -h | tail -4
20M     /var/log
86M     /var/lib
146M    /var/cache
251M    /var
```

`df` answers "how full is the disk?" and `du` answers "what fills it?". `sort -h` understands K, M and G. When a disk is full, repeat the `du` command inside the largest folder, then inside the largest in there, until you reach the file. You will find it in under a minute.

**A7. Services and people.**

```console
$ systemctl is-system-running
running
$ systemctl --failed --no-pager --no-legend | wc -l
0
$ systemctl is-active ssh
active
$ who
$ last -n 3 | head -3
reboot   system boot  6.18.44-fc-v5796 Thu Dec 31 10:16   still running
reboot   system boot  6.18.44-fc-v5796 Thu Dec 31 10:08   still running

```

`running` is the best answer to the first question. `degraded` means that at least one service has failed. `who` may print nothing if you did not sign in through a login screen. That is not a fault. If you use WSL and `systemctl` says that the system was not booted with systemd, type `wsl --update` and `wsl --shutdown` in PowerShell, then open Ubuntu again.

**A8. The network in one line each.**

```console
$ ip -brief address
lo               UNKNOWN        127.0.0.1/8
$ sudo ss -tlnp | head -5
State  Recv-Q Send-Q Local Address:Port Peer Address:PortProcess
LISTEN 0      4096         0.0.0.0:22        0.0.0.0:*    users:(("sshd",pid=456,fd=3),("systemd",pid=1,fd=40))
```

`ss -tln` lists the doors that are open on this machine: TCP, listening, as numbers. With `sudo` and `-p` it also names the program behind each door. Port 22 is SSH.

**Try it yourself, round 1.** Write each answer as one sentence for a manager, not as a number.

1. Is this machine working hard at the moment?
2. How much memory could a new program get?
3. Which folder directly under `/usr` is the largest?
4. When did this machine last start?
5. Which program listens on port 22?

**Example answers.** 1: "No. The load is far below the number of processors." 2: "About seven of eight gigabytes." 3: see the last line of `sudo du -xh --max-depth=1 /usr | sort -h`: the line above the total. 4: `uptime -s`. 5: `sudo ss -tlnp | grep ":22 "`. You see `sshd` and also `systemd`, because on Ubuntu 24.04 `systemd` opens the door and starts SSH when the first visitor knocks.

### Part B. Learn a command nobody taught you (sitting 2)

**B1. `--help` for a reminder.**

```console
$ df --help | head -8
Usage: df [OPTION]... [FILE]...
Show information about the file system on which each FILE resides,
or all file systems by default.

Mandatory arguments to long options are mandatory for short options too.
  -a, --all             include pseudo, duplicate, inaccessible file systems
  -B, --block-size=SIZE  scale sizes by SIZE before printing them; e.g.,
                           '-BM' prints sizes in units of 1,048,576 bytes;
```

**B2. The manual.** Open `man df`. You are inside `less`, which you know from lesson 1: Space, `/word`, `n`, `q`.

```console example
$ man df
```

Do this now: type `/inode` and Enter. You jump to the option `-i`. Press `q`. Test what you have learned:

```console
$ df -i /
Filesystem       Inodes  IUsed    IFree IUse% Mounted on
/dev/vda       16777216 516442 16260774    4% /
```

An **inode** is a file's entry in the disk's register. A disk can have free space and still refuse new files, because the register is full. Millions of tiny files do that. Now you know something many administrators find out at the worst moment.

**B3. Search the manuals when you do not know the name.** *"There must be a command that shows a calendar or counts lines..."*

```console
$ apropos -s 1 "count" 2>/dev/null | head -3
git-count-objects (1) - Count unpacked number of objects and their disk consumption
sum (1)              - checksum and count the blocks in a file
wc (1)               - print newline, word, and byte counts for each file
$ whatis ls df sshd_config
ls (1)               - list directory contents
df (1)               - report file system space usage
sshd_config (5)      - OpenSSH daemon configuration file
```

`apropos` searches the one-line descriptions. `-s 1` limits it to section 1, commands. `whatis` prints the description of a name you know. If the answer is "nothing appropriate", build the index once with `sudo mandb`.

**B4. The manual of a settings file.** This is the most useful habit in the whole lesson:

```console
$ man 5 sshd_config 2>/dev/null | grep -A6 "^ *LoginGraceTime"
       LoginGraceTime
               The  server disconnects after this time if the user has not successfully
               logged in.  If the value is 0, there is no time limit.  The  default  is
               120 seconds.

       LogLevel
               Gives  the  verbosity  level  that  is  used  when logging messages from
```

`-A6` prints six lines **after** each match too. You have just read, without the internet, what this setting does and what its normal value is.

**B5. Built-in commands have no manual page of their own.**

```console
$ type cd
cd is a shell builtin
$ help cd | head -3
cd: cd [-L|[-P [-e]] [-@]] [dir]
    Change the shell working directory.

```

**Try it yourself, round 2.** Use only the manuals. No internet, no friend.

1. `ls`: which option lists files in the reverse order?
2. `cp`: what does `-p` keep?
3. `sort`: which option removes repeated lines?
4. Which setting in `sshd_config` limits the wrong tries for each connection, and what is its normal value?
5. Find a command that shows the first lines of a file, as if you did not know its name.

**Answers, with the command that finds each:**

```console
$ man ls | grep -A1 -- "-r, --reverse"
       -r, --reverse
              reverse order while sorting
$ man cp | grep -A1 -- "^ *-p "
       -p     same as --preserve=mode,ownership,timestamps

$ man sort | grep -A1 -- "-u, --unique"
       -u, --unique
              with -c, check for strict ordering; without -c, output only the first  of
$ man 5 sshd_config 2>/dev/null | grep -A4 "^ *MaxAuthTries"
       MaxAuthTries
               Specifies the maximum number of authentication  attempts  permitted  per
               connection.   Once the number of failures reaches half this value, addi‐
               tional failures are logged.  The default is 6.

$ apropos -s 1 "first part" 2>/dev/null
head (1)             - output the first part of files
```

`--` tells `grep` that the options end here, so that it does not mistake `-r` for one of its own.

### Part C. One safe change, in slow motion (sitting 3)

The job: when somebody signs in to a KFL server with SSH, the server must first show the text *"KFL Group. Authorised users only."* The setting is called `Banner`.

**C1. Read.** What does the file say today, and what does the manual say?

```console
$ grep -n -i "banner" /etc/ssh/sshd_config
108:# no default banner path
109:#Banner none
$ man 5 sshd_config 2>/dev/null | grep -A7 "^ *Banner"
       Banner  The  contents  of  the specified file are sent to the remote user before
               authentication is allowed.  If the argument is none then  no  banner  is
               displayed.  By default, no banner is displayed.

       CASignatureAlgorithms
               Specifies  which  algorithms  are allowed for signing of certificates by
               certificate authorities (CAs).  The default is:

```

The line in the file begins with `#`. It is a comment: switched off. The manual says that `Banner` wants the name of a file whose content is shown.

**C2. Copy.** `-p` keeps owner, rights and date.

```console
$ sudo cp -p /etc/ssh/sshd_config /etc/ssh/sshd_config.bak
$ ls -l /etc/ssh/sshd_config /etc/ssh/sshd_config.bak
-rw-r--r-- 1 root root 3255 Apr  5  2024 /etc/ssh/sshd_config
-rw-r--r-- 1 root root 3255 Apr  5  2024 /etc/ssh/sshd_config.bak
```

**C3. Change one thing.** First the text itself, then the setting. Writing under `/etc` needs `sudo`, and this trips every beginner:

```console
$ echo "KFL Group. Authorised users only." > /etc/ssh/banner.txt   # fails
-bash: /etc/ssh/banner.txt: Permission denied
$ echo "KFL Group. Authorised users only." | sudo tee /etc/ssh/banner.txt
KFL Group. Authorised users only.
```

Why did `>` fail? Your own shell opens the file, before any command runs, and your shell is not the administrator. `sudo echo ... > file` fails for the same reason. `tee` is a small program that writes what it receives into a file, and `sudo` can run **that** as administrator.

Now open the settings with `sudo nano /etc/ssh/sshd_config`. Press Ctrl+W, type `Banner`, press Enter. Change the line

```text
#Banner none
```

to

```text
Banner /etc/ssh/banner.txt
```

Save with Ctrl+O and Enter, leave with Ctrl+X. To make this book testable, we do the same with one command. You will learn it properly in a moment:

```console
$ sudo sed -i "s|^#Banner none|Banner /etc/ssh/banner.txt|" /etc/ssh/sshd_config
```

**C4. Compare.** `diff` shows only the lines that differ: `<` is the old file, `>` the new one.

```console
$ diff /etc/ssh/sshd_config.bak /etc/ssh/sshd_config   # differs
109c109
< #Banner none
---
> Banner /etc/ssh/banner.txt
```

One line out, one line in, and nothing else. `109c109` means: line 109 was **c**hanged into line 109.

**C5. Test.** `sshd -t` reads the settings, tests them and stops. It says nothing when all is well.

```console
$ sudo sshd -t && echo "the settings are good"
the settings are good
```

`&&` means "and only if that worked".

**C6. Switch on, and C7. check.** Do not trust. Ask the service what it believes:

```console
$ sudo systemctl reload-or-restart ssh
$ systemctl is-active ssh
active
$ sudo sshd -T | grep -i "^banner"
banner /etc/ssh/banner.txt
$ ssh -o BatchMode=yes -o StrictHostKeyChecking=accept-new localhost   # fails
Warning: Permanently added 'localhost' (ED25519) to the list of known hosts.
KFL Group. Authorised users only.
ama@localhost: Permission denied (publickey,password).
```

`sshd -T` prints every setting that is in force. The last command signs in to your own machine. The banner appears, and then you are refused because you have no key yet. That is what we want: the text comes **before** the door opens. You will make keys in the lesson about SSH.

**C8. Write down** what you did, and why:

```console
$ echo "$(date +%F) ssh: Banner set to /etc/ssh/banner.txt. Reason: legal notice asked for by Sorie. Undo: sshd_config.bak" >> changes.log
$ cat changes.log
2026-12-31 ssh: Banner set to /etc/ssh/banner.txt. Reason: legal notice asked for by Sorie. Undo: sshd_config.bak
```

### Part D. Break it, read the error, repair it

You learn more from one broken service in the workshop than from ten that work. Everything here can be undone.

**D1. Make the mistake from the ticket: a spelling error.**

```console
$ sudo sed -i "s|^Banner|Baner|" /etc/ssh/sshd_config
$ sudo sshd -t   # fails
/etc/ssh/sshd_config: line 109: Bad configuration option: Baner
/etc/ssh/sshd_config: terminating, 1 bad configuration options
```

Read the message slowly. It names the **file**, the **line** and the **word** it does not know. Nearly every service does. Look at that line, with its neighbours:

```console
$ n=$(grep -n "^Baner" /etc/ssh/sshd_config | cut -d: -f1); sed -n "$((n-1)),$((n+1))p" /etc/ssh/sshd_config
# no default banner path
Baner /etc/ssh/banner.txt

$ systemctl is-active ssh
active
```

The service is still active! It has not read the file again. This is exactly the trap from the ticket: everything looks fine until the next restart. Had you not run the test, nobody would know.

**D2. Repair it by going back.**

```console
$ sudo sed -i "s|^Baner|Banner|" /etc/ssh/sshd_config
$ sudo sshd -t && echo "good again"
good again
```

**D3. Practise the emergency.** Imagine that you do not know what is wrong. Restore the copy, test, reload. Ten seconds:

```console
$ sudo cp -p /etc/ssh/sshd_config.bak /etc/ssh/sshd_config
$ sudo sshd -t && sudo systemctl reload-or-restart ssh && echo "back to the old settings"
back to the old settings
$ sudo sshd -T | grep -i "^banner"
banner none
```

**D4. A second kind of mistake: a value that makes no sense.**

```console
$ echo "Port ninety" | sudo tee /etc/ssh/sshd_config.d/99-test.conf
Port ninety
$ sudo sshd -t   # fails
/etc/ssh/sshd_config.d/99-test.conf line 1: Badly formatted port number.
$ sudo rm /etc/ssh/sshd_config.d/99-test.conf
$ sudo sshd -t && echo "good"
good
```

**Write in your notes:** the exact words of both errors and what caused each. Your own list of errors will become your most valuable book.

### Part E. The same change in three ways (sitting 4)

There is a right tool for each situation, so you will make the same kind of change three times.

**Way 1: an editor.** You did it in part C with `nano`. Good for one server and when you want to look around.

**Way 2: `sed`, one command.** `sed` edits a stream of text. The pattern `s|old|new|` means "substitute old by new". `^` means "at the beginning of the line". **Always look before you change the file:** without `-i`, `sed` only prints.

```console
$ sed -n "s|^#MaxAuthTries 6|MaxAuthTries 4|p" /etc/ssh/sshd_config
MaxAuthTries 4
$ sudo sed -i.bak2 "s|^#MaxAuthTries 6|MaxAuthTries 4|" /etc/ssh/sshd_config
$ diff /etc/ssh/sshd_config.bak2 /etc/ssh/sshd_config   # differs
35c35
< #MaxAuthTries 6
---
> MaxAuthTries 4
$ sudo sshd -t && sudo sshd -T | grep -i "^maxauthtries"
maxauthtries 4
```

`-n` with `p` prints only the lines that would change. `-i.bak2` changes the file and keeps the old one with that ending. `sed` is good for the same change on many servers.

**Way 3: a small file of your own.** Many services read extra files from a folder whose name ends in `.d`. Look at the top of the main file:

```console
$ grep -n "^Include" /etc/ssh/sshd_config
12:Include /etc/ssh/sshd_config.d/*.conf
$ sudo cp -p /etc/ssh/sshd_config.bak /etc/ssh/sshd_config
$ printf '%s\n' "# KFL settings. Changed by Ama Kamara, see changes.log" "Banner /etc/ssh/banner.txt" "MaxAuthTries 4" | sudo tee /etc/ssh/sshd_config.d/10-kfl.conf
# KFL settings. Changed by Ama Kamara, see changes.log
Banner /etc/ssh/banner.txt
MaxAuthTries 4
$ sudo sshd -t && sudo sshd -T | grep -iE "^(banner|maxauthtries)"
maxauthtries 4
banner /etc/ssh/banner.txt
$ sudo systemctl reload-or-restart ssh
```

We first put the original file back. Now all of our own settings are in one small file. This is the best way on a real server, for three reasons: you see at a glance what KFL changed, a system update can replace the main file without a quarrel, and undoing everything means deleting one file.

| Way | Best when | Danger |
|---|---|---|
| editor | you look around; a single server | you change more than you meant to |
| `sed` | the same change on many servers; in scripts | a wrong pattern changes nothing, or too much. Look first |
| own file in `.d` | nearly always, if the service offers it | the order matters: in SSH the **first** value found wins |

**Prove that last sentence** instead of believing it:

```console
$ echo "MaxAuthTries 9" | sudo tee /etc/ssh/sshd_config.d/20-late.conf > /dev/null
$ sudo sshd -T | grep -i "^maxauthtries"
maxauthtries 4
$ sudo mv /etc/ssh/sshd_config.d/20-late.conf /etc/ssh/sshd_config.d/05-early.conf
$ sudo sshd -T | grep -i "^maxauthtries"
maxauthtries 9
$ sudo rm /etc/ssh/sshd_config.d/05-early.conf
```

The files are read in the order of their names. That is why they begin with numbers.

**Try it yourself, round 3.** A different setting, the full routine, without help: a user who connects must sign in within **30 seconds**. Use way 3. Then undo it.

1. Find the setting's name and its normal value in the manual.
2. Add it to `10-kfl.conf`.
3. Test, reload, and prove it with `sshd -T`.
4. Add a line to `changes.log`.
5. Remove the setting again and prove that the normal value is back.

**One good answer:**

```console
$ man 5 sshd_config 2>/dev/null | grep -A5 "^ *LoginGraceTime" | head -6
       LoginGraceTime
               The  server disconnects after this time if the user has not successfully
               logged in.  If the value is 0, there is no time limit.  The  default  is
               120 seconds.

       LogLevel
$ echo "LoginGraceTime 30" | sudo tee -a /etc/ssh/sshd_config.d/10-kfl.conf
LoginGraceTime 30
$ sudo sshd -t && sudo systemctl reload-or-restart ssh
$ sudo sshd -T | grep -i "^logingracetime"
logingracetime 30
$ echo "$(date +%F) ssh: LoginGraceTime 30. Reason: practice. Undo: remove the line from 10-kfl.conf" >> changes.log
$ sudo sed -i "/^LoginGraceTime/d" /etc/ssh/sshd_config.d/10-kfl.conf
$ sudo sshd -t && sudo sshd -T | grep -i "^logingracetime"
logingracetime 120
```

`tee -a` adds to the end, like `>>`. In `sed`, `/pattern/d` deletes the lines that match.

### Part F. Project 1: the health report

You did the round by hand in part A. Now build a program that does it, and gives a verdict. Small steps again.

**Step 1: get single numbers out of long answers.** Programs need `23`, not a table. Try each line and understand it before you go on:

```console
$ df --output=pcent / | tail -1 | tr -dc '0-9'; echo
28
$ awk '/MemAvailable/ {a=$2} /MemTotal/ {t=$2} END {print int(100*a/t)}' /proc/meminfo
94
$ cut -d" " -f1 /proc/loadavg
1.81
```

- `tr -dc '0-9'` deletes everything that is not a digit.
- `awk` reads line by line. On the line with `MemAvailable` it keeps the second word in `a`, on `MemTotal` in `t`, and at the end it prints the percentage.
- `cut -d" " -f1` cuts at the spaces and keeps the first piece.

**Step 2: turn a number into a verdict.** A function that compares:

Save this as `verdict.sh`:

```bash
#!/usr/bin/env bash
verdict() {                      # verdict VALUE WARN BAD
  if   [ "$1" -ge "$3" ]; then echo "BAD"
  elif [ "$1" -ge "$2" ]; then echo "WARN"
  else echo "ok"; fi
}
echo "disk 45 percent: $(verdict 45 80 90)"
echo "disk 84 percent: $(verdict 84 80 90)"
echo "disk 97 percent: $(verdict 97 80 90)"
```

```console
$ bash verdict.sh
disk 45 percent: ok
disk 84 percent: WARN
disk 97 percent: BAD
```

`-ge` means "greater or equal". Test all three answers, as here, before you trust a function.

**Step 3: the finished tool.**

Save this as `health.sh`:

```bash
#!/usr/bin/env bash
# file: health.sh
# The two-minute round as one command. Changes nothing.
# Usage: bash health.sh        Exit status: 0 all ok, 1 warning, 2 bad. Other programs can use that.
worst=0

line() {                                   # line NAME VALUE UNIT WARN BAD
  local word="ok" level=0
  if   [ "$2" -ge "$5" ]; then word="BAD";  level=2
  elif [ "$2" -ge "$4" ]; then word="WARN"; level=1; fi
  [ "$level" -gt "$worst" ] && worst=$level
  printf '%-18s %5s%-3s %s\n' "$1" "$2" "$3" "$word"
}

cpus=$(nproc)
load=$(awk -v c="$cpus" '{print int(100 * $1 / c)}' /proc/loadavg)        # load as a percentage of all processors
memory=$(awk '/MemAvailable/ {a=$2} /MemTotal/ {t=$2} END {print 100 - int(100*a/t)}' /proc/meminfo)
disk=$(df --output=pcent / | tail -1 | tr -dc '0-9')
inodes=$(df --output=ipcent / | tail -1 | tr -dc '0-9')
failed=$(systemctl --failed --no-legend --no-pager 2>/dev/null | wc -l)

echo "Health of $(hostname) at $(date '+%Y-%m-%d %H:%M'), $(uptime -p)"
echo
line "load"            "$load"        "%" 100 200
line "memory in use"   "$memory"      "%" 80 95
line "disk in use"     "$disk"        "%" 80 90
line "inodes in use"   "${inodes:-0}" "%" 80 90
line "failed services" "$failed"      ""  1 3
echo
case $worst in
  0) echo "This machine is well." ;;
  1) echo "Look at the WARN lines today." ;;
  2) echo "Look at the BAD lines now." ;;
esac
exit "$worst"
```

```console
$ bash health.sh
Health of kfl-lab01 at 2026-12-31 10:17, up 13 minutes

load                  90%   ok
memory in use          6%   ok
disk in use           28%   ok
inodes in use          4%   ok
failed services        0    ok

This machine is well.
$ echo "exit status: $?"
exit status: 0
$ shellcheck health.sh && echo "no problems found"
no problems found
```

`$?` holds the exit status of the last command: 0 means success, everything else a problem. `printf` prints in columns: `%-18s` is a text 18 letters wide.

**Step 4: test the bad case.** A health report that has only ever said "ok" has not been tested. Change a limit instead of filling your disk:

```console
$ sed 's/"\$disk"        "%" 80 90/"$disk" "%" 1 2/' health.sh > test-health.sh
$ bash test-health.sh | grep -E "disk|BAD"
disk in use           28%   BAD
Look at the BAD lines now.
$ rm test-health.sh verdict.sh
```

(Your own result depends on how full your disk is. Above two percent it says BAD, which is what the test wants to see.)

### Part G. Project 2: the editor that cannot leave a broken file

This is the routine from the concept as a program. It copies, lets you edit, shows the difference, tests, and **puts the old file back by itself when the test fails**. With this tool, the accident in Bo could not have happened.

Save this as `safe-edit.sh`:

```bash
#!/usr/bin/env bash
# file: safe-edit.sh
# Edit a configuration file with a copy, a test and an automatic way back.
# Usage: sudo bash safe-edit.sh FILE "TEST COMMAND"
# Example: sudo bash safe-edit.sh /etc/ssh/sshd_config "sshd -t"
set -u                                          # a misspelt variable is an error, not an empty word

file=${1:-}
check=${2:-}
if [ -z "$file" ] || [ -z "$check" ]; then
  echo 'Usage: safe-edit.sh FILE "TEST COMMAND"' >&2
  exit 64
fi
[ -f "$file" ] || { echo "$file is not a file" >&2; exit 66; }
[ -w "$file" ] || { echo "You may not change $file. Use sudo." >&2; exit 77; }

copy="$file.$(date +%Y%m%d-%H%M%S).bak"
cp -p "$file" "$copy"
echo "Copy: $copy"

${EDITOR:-nano} "$file"

if cmp -s "$copy" "$file"; then
  rm "$copy"
  echo "Nothing was changed."
  exit 0
fi

echo "Your change:"
diff "$copy" "$file"

if message=$(bash -c "$check" 2>&1); then
  echo "Test passed. The change is in the file. Reload the service to use it."
else
  cp -p "$copy" "$file"
  echo "Test FAILED, so the old file is back. The test said:"
  echo "$message"
  exit 1
fi
```

New pieces:

| Piece | What it does |
|---|---|
| `${1:-}` | the first word after the script's name, or nothing |
| `[ -z "$x" ]` | true when `x` is empty |
| `a \|\| b` | do `b` only if `a` failed |
| `>&2` | sends a message to the error channel, where errors belong |
| `${EDITOR:-nano}` | the editor of your choice, or nano |
| `cmp -s` | compares two files silently |

**Test it three times: a good change, a bad change, and no change.** So that the test runs without a person at the keyboard, we give it a robot instead of an editor. `EDITOR` may be any command:

Save this as `robot-good.sh`:

```bash
#!/usr/bin/env bash
sed -i "s|^#MaxSessions 10|MaxSessions 5|" "$1"
```

Save this as `robot-bad.sh`:

```bash
#!/usr/bin/env bash
sed -i "s|^#MaxSessions 10|MaxSesions 5|" "$1"
```

```console
$ sudo EDITOR="bash robot-good.sh" bash safe-edit.sh /etc/ssh/sshd_config "sshd -t"
Copy: /etc/ssh/sshd_config.20261231-101713.bak
Your change:
36c36
< #MaxSessions 10
---
> MaxSessions 5
Test passed. The change is in the file. Reload the service to use it.
$ sudo cp -p /etc/ssh/sshd_config.bak /etc/ssh/sshd_config
$ sudo EDITOR="bash robot-bad.sh" bash safe-edit.sh /etc/ssh/sshd_config "sshd -t"   # fails
Copy: /etc/ssh/sshd_config.20261231-101713.bak
Your change:
36c36
< #MaxSessions 10
---
> MaxSesions 5
Test FAILED, so the old file is back. The test said:
/etc/ssh/sshd_config: line 36: Bad configuration option: MaxSesions
/etc/ssh/sshd_config: terminating, 1 bad configuration options
$ sudo sshd -t && echo "the service would still start"
the service would still start
$ sudo EDITOR="true" bash safe-edit.sh /etc/ssh/sshd_config "sshd -t"
Copy: /etc/ssh/sshd_config.20261231-101713.bak
Nothing was changed.
$ bash safe-edit.sh /etc/ssh/sshd_config "sshd -t"   # fails
You may not change /etc/ssh/sshd_config. Use sudo.
$ shellcheck safe-edit.sh && echo "no problems found"
no problems found
```

Four situations, four correct answers. Now use it yourself with `nano`: `sudo bash safe-edit.sh /etc/ssh/sshd_config "sshd -t"`. Make a spelling mistake on purpose and watch it save you.

**Try it on something else.** The tool does not know anything about SSH. The file `/etc/sudoers` decides who may use `sudo`. A mistake in it can lock every administrator out, and it has its own test:

```console
$ sudo EDITOR="true" bash safe-edit.sh /etc/sudoers "visudo -c -f /etc/sudoers"
Copy: /etc/sudoers.20261231-101713.bak
Nothing was changed.
```

### Part H. Hand it in

Save this as `README.md`:

```markdown
# Shell administration

- `health.sh`: the two-minute round as one command. `bash health.sh`
- `safe-edit.sh`: edits a settings file with a copy, a test and an automatic way back.
  `sudo bash safe-edit.sh /etc/ssh/sshd_config "sshd -t"`
- `changes.log`: what I changed on my machine, why, and how to undo it
- `errors.md`: errors I caused on purpose, their exact words, and the repair

Tested on Ubuntu 24.04.
```

Now write `errors.md` yourself, from your notes of part D: at least two errors with the exact message, the cause and the repair. Then:

```console
$ printf '%s\n' "# Errors I caused on purpose" "" "| Message | Cause | Repair |" "|---|---|---|" "| Bad configuration option: Baner | spelling | sshd -t names the line; correct it |" > errors.md
$ rm robot-good.sh robot-bad.sh
$ git init -q -b main
$ git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add .
$ git commit -q -m "Health report, safe editor, change log and errors"
$ git status --short
$ ls
README.md  changes.log  errors.md  health.sh  safe-edit.sh
```

**Clean up the practice settings** on your machine, or keep the banner if you like it:

```console
$ sudo cp -p /etc/ssh/sshd_config.bak /etc/ssh/sshd_config
$ sudo rm -f /etc/ssh/sshd_config.d/10-kfl.conf /etc/ssh/sshd_config.*bak* /etc/ssh/sshd_config.bak /etc/ssh/banner.txt
$ sudo sshd -t && sudo systemctl reload-or-restart ssh && echo "clean"
clean
```

## Common mistakes

| What you see or do | Why | What to do |
|---|---|---|
| `Permission denied` with `sudo echo x > /etc/file` | your own shell opens the file, not `sudo` | `echo x \| sudo tee /etc/file` |
| "Free memory is only 200 MB!" | you read the wrong column | read **available** |
| `Missing privilege separation directory: /run/sshd` | SSH has not been started since the machine was switched on | `sudo systemctl start ssh`, then test again |
| The setting is in the file but does nothing | the service has not read it, or an earlier file sets it first | `reload`; then `sshd -T` |
| `sed -i` changed nothing and said nothing | the pattern does not match, perhaps because of a space | run it without `-i` first; use `diff` |
| The service is active, so the file must be right | it still runs with the old settings | always run the test command |
| `No manual entry for ...` | a shell built-in, or the manuals are not installed | `help NAME`; `sudo apt install man-db manpages` |
| A backup inside a `.d` folder is read as a setting | every matching file in there counts | keep backups elsewhere, or with an ending such as `.bak` that is not `.conf` |
| Five changes at once, and now it fails | you do not know which one did it | go back, then one at a time |

## Go deeper

**Why does `sshd -T` exist?** Because on a real server a setting can come from five places: the program's own default, the main file, a file in `.d`, a `Match` rule for some users, and the command line. Reading one file tells you what somebody wrote. Asking the service tells you what is true. Look for the same command in every service that you run: `nginx -T`, `postgres -C`, `apache2ctl -S`, `systemctl show`.

**Why the load can be high while the processor sleeps.** On Linux, programs that wait for a slow disk count as load too. So a load of 20 with an idle processor means: look at the disk. In `top`, the number `wa` (waiting) tells you.

**Exit statuses are a language.** `health.sh` ends with 0, 1 or 2. Monitoring systems such as Nagios have used exactly these three numbers for twenty-five years. Your little script already speaks their language.

## Check yourself

1. The load is 3.5. Is that bad? (A)
2. `free` says 150 MB free and 5 GB available. Do you buy memory? (concept)
3. The disk is 96 percent full. Which command do you type next? (A)
4. Which manual page explains the settings of `/etc/ssh/sshd_config`? (B)
5. Put in order: reload, test, copy, compare, change, read. (concept)
6. Why does `sudo echo hello > /etc/motd` fail? (C)
7. You made a mistake in a settings file, and the service still works. Why, and until when? (D)
8. Name one advantage of a file in `sshd_config.d` over changing the main file. (E)
9. What does `sed "s|a|b|" file` do to the file? (E)
10. What does `$?` hold? (F)

**Answers.** 1: you cannot say without the number of processors. On 8 it is fine, on 1 it is not. 2: no. 3: `sudo du -xh --max-depth=1 / | sort -h | tail`. 4: `man 5 sshd_config`. 5: read, copy, change, compare, test, reload. 6: the shell, not `sudo`, opens the file for writing. 7: it reads its settings only when it starts or reloads; until then. 8: your changes are together, survive updates, and are undone by deleting one file. 9: nothing: it only prints the result. `-i` would change the file. 10: the exit status of the last command.

## Your variation

1. **Easy.** Add the number of signed-in people to `health.sh`. *Hint: `who | wc -l`.*
2. **Medium.** Let `health.sh` take its limits from a small file `health.conf` if there is one. *Hint: `[ -f health.conf ] && . ./health.conf`, and defaults with `${DISK_WARN:-80}`.*
3. **Hard.** Give `safe-edit.sh` a third argument, the name of a service. After a good test it asks "Reload now? y/n" and does it. If the service is not active afterwards, it puts the old file back and reloads again. *Hint: `read -r -p`, `systemctl is-active -q`.*

## Quick reference

| I want to | Command |
|---|---|
| see load, memory, disk | `uptime`, `free -h`, `df -h` |
| see what fills a disk | `sudo du -xh --max-depth=1 /var \| sort -h` |
| see the busiest programs | `ps -eo pid,user,pcpu,rss,comm --sort=-pcpu \| head` |
| see what failed | `systemctl --failed` |
| see open doors | `sudo ss -tlnp` |
| read a manual, search manuals | `man 5 NAME`, `apropos WORD` |
| copy, compare | `sudo cp -p F F.bak`, `diff F.bak F` |
| write under `/etc` | `echo "text" \| sudo tee FILE` |
| test SSH, see its real settings | `sudo sshd -t`, `sudo sshd -T` |
| use new settings | `sudo systemctl reload SERVICE` |

## Workplace note

People will judge you by how you change things. An engineer who says "I have a copy, I tested it, here is the difference, and this is how we undo it" is trusted with important systems early. `safe-edit.sh` and `changes.log` are small, but they show that habit. Bring them to an interview.
