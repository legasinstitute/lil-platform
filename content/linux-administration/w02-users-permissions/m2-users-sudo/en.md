---
id: m2-users-sudo
lang: en
title: "Users, groups and sudo"
minutes: 420
outcomes:
  - "Create, change, lock and remove accounts, and say what each step does to the system's files."
  - "Use groups so that access follows a person's work, and avoid the mistake that throws people out of their groups."
  - "Give a person one administrator command and nothing more, and prove it."
  - "Recognise sudo rules that look harmless and give everything away."
  - "Build two finished tools: one that welcomes a new colleague, one that closes the doors behind a leaver."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-31}
book: complete
---
## Ticket

**From:** Sorie Kanu
**Subject:** The man who left in October

Three things came out of last week's check, and none of them is technical.

Mohamed left us in October. His account still works. Nobody did anything wrong: nobody knew whose job it was.

Fatu starts on Monday. She needs an account, the right folders, and nothing else.

And when I asked who knows the administrator's password of the server in Bo, seven people raised their hands. If something is deleted there tomorrow, I cannot say who did it.

I want an answer for each: a way to let people in, a way to let them out, and a way to give a person **one** key and not the whole ring.

## Before you begin

You need the lesson before this one, and the two colleagues Hawa and Sahr from it. If you removed them, or work on another machine, create them again:

```console
$ id hawa || sudo useradd -m -s /bin/bash -c "Hawa Bangura" hawa
uid=1001(hawa) gid=1001(hawa) groups=1001(hawa)
$ id sahr || sudo useradd -m -s /bin/bash -c "Sahr Kamanda" sahr
uid=1002(sahr) gid=1002(sahr) groups=1002(sahr)
$ mkdir -p ~/lil/linux/w02/people && cd ~/lil/linux/w02/people
```

`||` means "only if that failed": create the person only if `id` does not find them.

Work in five sittings of about ninety minutes. **Use your practice machine.** In this lesson you change who may enter and who is administrator. Keep a second terminal open in which you are signed in as administrator with `sudo -i` whenever you change the rules of `sudo`. If you lock yourself out in one window, you repair it in the other. Leave it with `exit`.

## Concept

### 1. What an account is

To Linux a person is a **number**. The number is written on every file and every running program. The name is only for us. The table that connects them is a text file with one line for each account, `/etc/passwd`:

```text
hawa:x:1001:1001:Hawa Bangura:/home/hawa:/bin/bash
|    | |    |    |            |          |
|    | |    |    |            |          the shell that starts when she signs in
|    | |    |    |            her home folder
|    | |    |    her full name, a remark
|    | |    the number of her first group (GID)
|    | her number (UID)
|    "the password is somewhere else"
the name
```

Three files belong together:

| File | Holds | Who may read it |
|---|---|---|
| `/etc/passwd` | accounts: name, number, home, shell | everybody |
| `/etc/shadow` | scrambled passwords and their dates | only root |
| `/etc/group` | groups and their members | everybody |

The numbers tell you the kind of account:

| Number | Kind |
|---|---|
| 0 | `root`, the administrator. **Anybody with number 0 is root**, whatever the name |
| 1 to 999 | services: programs that need an identity, not people |
| 1000 and up | people |

### 2. Three separate questions

People mix these up, and then lock the wrong door:

| Question | Word | Decided by |
|---|---|---|
| Who are you? | **authentication** | a password, a key |
| What may you do? | **authorisation** | permissions, groups, sudo |
| What did you do? | **accounting** | the logs |

Seven people who share one password break all three at once. The system cannot tell who they are, all of them may do everything, and the log says only "root".

### 3. What sudo does

`sudo` means "do this one command as somebody else", normally as `root`. The difference from the shared password is large:

| | Shared root password | sudo |
|---|---|---|
| Who did it? | "root" | "hawa ran this at 10:42" |
| How much may they do? | everything | exactly what the rule says |
| Somebody leaves | change the password on every server, tell the others | remove one person |
| The password they type | the common one | their own |

On Ubuntu, `root` has no password at all. Nobody can sign in as root with one. That is on purpose.

### 4. How to read a sudo rule

Rules look strange until you read them as a sentence:

```text
%support   ALL   =   (root)   /usr/bin/systemctl restart cron
   |        |          |                  |
  who    on which    as whom         which command
         machines
```

*Members of the group `support` may, on all machines, as root, run exactly this command.* A `%` in front means a group. Without it, the name is a person. The well-known line `%sudo ALL=(ALL:ALL) ALL` in Ubuntu says: members of the group `sudo` may do everything, as anybody.

## Watch it done

Sorie looks for all human accounts on the server and asks of each one: should you be here?

```console
$ getent passwd | awk -F: '$3 >= 1000 && $3 < 60000 {print $1, $3, $5, $7}'
ama 1000 Ama Kamara /bin/bash
hawa 1001 Hawa Bangura /bin/bash
sahr 1002 Sahr Kamanda /bin/bash
$ getent passwd | awk -F: '$3 == 0 {print $1}'
root
$ getent group sudo
sudo:x:27:ama
```

"`getent passwd` prints the account table. `awk -F:` cuts each line at the colons, so `$3` is the number. People are 1000 and up. Three people: I know all of them.

"The second question is the one that attackers hope I forget: who has number **0**? Only `root` may be here. A second name with 0 would be a hidden administrator.

"The third: who is in the group `sudo`, and so may do everything? One person. For a small server that is good. Two would be better, because one can be ill.

"It took twenty seconds. In Bo it would have shown Mohamed in October."

## Lab

### Part A. Look at accounts (sitting 1)

**A1. Yourself and others.**

```console
$ id
uid=1000(ama) gid=1000(ama) groups=1000(ama),4(adm),27(sudo)
$ id hawa
uid=1001(hawa) gid=1001(hawa) groups=1001(hawa)
$ getent passwd hawa
hawa:x:1001:1001:Hawa Bangura:/home/hawa:/bin/bash
$ getent group hawa
hawa:x:1001:
$ groups hawa
hawa : hawa
```

`getent` ("get entries") asks the system's tables. It is better than `grep hawa /etc/passwd` for two reasons: it finds only the whole name, and it also works in companies where accounts come from a central server and not from the file.

**A2. The line in the secret file.** Only the administrator sees it:

```console
$ sudo getent shadow hawa
hawa:!:20818:0:99999:7:::
$ sudo passwd -S hawa
hawa L 2026-12-31 0 99999 7 -1
```

The second field of the first line is the scrambled password. `!` means: none, and signing in with a password is impossible. `passwd -S` says it in one letter:

| Letter | Means |
|---|---|
| `P` | has a password that can be used |
| `L` | locked, or never had one |
| `NP` | **empty** password. Dangerous: lock it at once |

**A3. Who was here?**

```console
$ last -n 5 | cat
reboot   system boot  6.18.44-fc-v5796 Thu Dec 31 10:43   still running
reboot   system boot  6.18.44-fc-v5796 Thu Dec 31 10:08   still running

wtmp begins Thu Dec 31 10:08:09 2026
$ sudo journalctl --no-pager -o cat -t sudo | grep COMMAND | tail -2
     ama : TTY=console ; PWD=/home/ama/lil/linux/w02/people ; USER=root ; COMMAND=/usr/bin/passwd -S hawa
     ama : TTY=console ; PWD=/home/ama/lil/linux/w02/people ; USER=root ; COMMAND=/usr/bin/journalctl --no-pager -o cat -t sudo
```

The second command shows the last uses of `sudo`: who (`ama`), where (`PWD`), as whom (`USER`) and what (`COMMAND`). There is your accounting. On your machine you will find every command of this course in it.

**Try it yourself, round 1.**

1. What is the number of `sahr`, and which shell does he get?
2. How many accounts exist on the machine in total? How many are people?
3. What is the shell of the account `sshd`, and what do you think it means?
4. Read this rule aloud: `hawa ALL=(root) /usr/bin/apt update`.

**Answers.**

```console
$ getent passwd sahr | cut -d: -f3,7
1002:/bin/bash
$ getent passwd | wc -l
25
$ getent passwd | awk -F: '$3 >= 1000 && $3 < 60000' | wc -l
3
$ getent passwd sshd
sshd:x:102:65534::/run/sshd:/usr/sbin/nologin
```

3: `nologin` is a program that only says no. Nobody can sign in with this account. It exists so that the service has an identity. 4: Hawa, on all machines, as root, may run exactly `apt update`. Not `apt install`.

### Part B. Create an account in two ways

**B1. Way 1: `adduser`, the friendly one.** It is made for people. It asks questions and shows what it does. Normally you type `sudo adduser fatu` and answer. So that the book can show everything, we give the answers in the command:

```console
$ sudo adduser --disabled-password --comment "Fatu Conteh" fatu
info: Adding user `fatu' ...
info: Selecting UID/GID from range 1000 to 59999 ...
info: Adding new group `fatu' (1003) ...
info: Adding new user `fatu' (1003) with group `fatu (1003)' ...
info: Creating home directory `/home/fatu' ...
info: Copying files from `/etc/skel' ...
info: Adding new user `fatu' to supplemental / extra groups `users' ...
info: Adding user `fatu' to group `users' ...
$ getent passwd fatu
fatu:x:1003:1003:Fatu Conteh,,,:/home/fatu:/bin/bash
$ sudo ls -A /home/fatu
.bash_logout  .bashrc  .profile
```

Where do the files in her new home come from? From the folder `/etc/skel`, "skeleton". Whatever you put in there, every **new** account gets a copy:

```console
$ ls -A /etc/skel
.bash_logout  .bashrc  .profile
```

**B2. Way 2: `useradd`, the plain one.** It asks nothing and does only what the options say. Without options it does surprisingly little:

```console
$ sudo useradd joseph
$ getent passwd joseph
joseph:x:1004:1004::/home/joseph:/bin/sh
$ ls -d /home/joseph   # fails
ls: cannot access '/home/joseph': No such file or directory
```

No home folder, and the shell is the simple `/bin/sh`. This is the most common mistake with `useradd`. Remove him and do it properly:

```console
$ sudo userdel joseph
$ sudo useradd -m -s /bin/bash -c "Joseph Koroma" joseph
$ getent passwd joseph
joseph:x:1004:1004:Joseph Koroma:/home/joseph:/bin/bash
$ sudo ls -ld /home/joseph
drwxr-x--- 2 joseph joseph 4096 Dec 31 10:44 /home/joseph
```

| Option | Means |
|---|---|
| `-m` | make the home folder |
| `-s /bin/bash` | this shell |
| `-c "..."` | the full name |
| `-G team1,team2` | extra groups |
| `-u 1500` | this number, when it must be the same on several servers |

| Way | Best when | Danger |
|---|---|---|
| `adduser` | you create one person by hand | exists in this form only on Debian and Ubuntu |
| `useradd` | in scripts, and on every Linux | forgetting `-m` and `-s` |

**B3. A first password that must be changed.** You give a new person a password for the first day. You must not know her password on the second day. So you set one and let it expire at once:

```console
$ echo "fatu:$(openssl rand -base64 12)" | sudo chpasswd
$ sudo passwd -S fatu
fatu P 2026-12-31 0 99999 7 -1
$ sudo chage -d 0 fatu
$ sudo chage -l fatu
Last password change                                    : password must be changed
Password expires                                        : password must be changed
Password inactive                                       : password must be changed
Account expires                                         : never
Minimum number of days between password change          : 0
Maximum number of days between password change          : 99999
Number of days of warning before password expires       : 7
```

`openssl rand -base64 12` makes 16 random characters. `chpasswd` reads `name:password`. We did not even look at it here. In real life you would hand it over on paper or by telephone, never in the same mail as the name. `chage -d 0` says "the last change was in 1970", so it is overdue, and the system asks for a new one when she signs in.

By hand it is simply:

```console example
$ sudo passwd fatu
```

You type the password twice. **Nothing appears while you type**, no dots, no stars. That is on purpose, and it frightens every beginner.

**What Fatu sees** when she signs in for the first time. The computer asks for the first password once more, and then for a new one:

```console example
$ su - fatu
Password:
You are required to change your password immediately (administrator enforced).
Changing password for fatu.
Current password:
New password:
Retype new password:
```

`su - fatu` means "switch user": sign in as Fatu in this window. Leave with `exit`. Try it with a password that you set yourself.

**Try it yourself, round 2.** Create Isatu Sesay with the name `isatu` using `useradd`, with a home folder and Bash, and with a file `WELCOME.txt` that **every** future colleague will get as well. She must change her password when she first signs in. Prove each point. Then remove her together with her home.

**One good answer:**

```console
$ echo "Welcome to KFL. Questions? Ask Ama in IT." | sudo tee /etc/skel/WELCOME.txt
Welcome to KFL. Questions? Ask Ama in IT.
$ sudo useradd -m -s /bin/bash -c "Isatu Sesay" isatu
$ echo "isatu:$(openssl rand -base64 12)" | sudo chpasswd; sudo chage -d 0 isatu
$ sudo cat /home/isatu/WELCOME.txt
Welcome to KFL. Questions? Ask Ama in IT.
$ sudo chage -l isatu | head -1
Last password change                                    : password must be changed
$ sudo userdel -r isatu 2>/dev/null; id isatu   # fails
id: ‘isatu’: no such user
$ sudo rm /etc/skel/WELCOME.txt
```

`userdel -r` also removes the home folder. Without `2>/dev/null` it mentions that there was no mailbox, which does not matter.

*A good place to stop.*

### Part C. Groups: access follows the work (sitting 2)

**C1. One first group, many others.** Every person has one **first** group, which her new files get. On Ubuntu it has her own name. All other groups are **extra** groups, and those give access.

```console
$ sudo groupadd payroll
$ sudo groupadd support
$ sudo usermod -aG payroll,support hawa
$ id hawa
uid=1001(hawa) gid=1001(hawa) groups=1001(hawa),1005(payroll),1006(support)
$ getent group payroll support
payroll:x:1005:hawa
support:x:1006:hawa
```

**C2. The famous mistake.** `-aG` means "**a**dd to these **g**roups". See what happens if you forget the `a`. Hawa shall also join `reports`:

```console
$ sudo groupadd reports
$ sudo usermod -G reports hawa
$ id -nG hawa
hawa reports
```

`payroll` and `support` are gone! `-G` alone means "exactly these groups and no others". There was no warning. If you do this to yourself with the group `sudo`, you are no longer administrator, and you find out at the next sign-in.

**Repair:** put back what was there. To know what was there, look at the log of the day, or at the baseline you built in part 1 of this book:

```console
$ sudo usermod -aG payroll,support hawa
$ id -nG hawa
hawa payroll support reports
```

There is a second way that cannot go wrong in this manner, because it adds one person to one group:

```console
$ sudo gpasswd -d hawa reports
Removing user hawa from group reports
$ sudo gpasswd -a hawa reports
Adding user hawa to group reports
$ id -nG hawa
hawa payroll support reports
```

| Way | Best when | Danger |
|---|---|---|
| `usermod -aG a,b PERSON` | several groups at once | forgetting `a` |
| `gpasswd -a PERSON GROUP` | one group; also `-d` to take out | only one group at a time |

**C3. "I am in the group, and it still does not work."** The groups of a person are read **when she signs in**. Watch it with yourself:

```console
$ sudo groupadd projects
$ sudo usermod -aG projects ama
$ id -nG ama
ama adm sudo projects
$ id -nG
ama adm sudo
```

Look closely. With a name, `id` reads the table: `projects` is there. Without a name, it asks the shell that you are sitting in: it is not there. This shell was started before the change. Three ways out:

| Way | Command | When |
|---|---|---|
| sign out and in again | `exit`, then sign in | always works, the clean way |
| one command with the new group | `sg projects -c "COMMAND"` | to test |
| a new shell with the new group | `newgrp projects` | when you cannot sign out now |

```console
$ sg projects -c "id -nG"
projects adm sudo ama
```

**C4. Take away and clean up.**

```console
$ sudo gpasswd -d ama projects
Removing user ama from group projects
$ sudo groupdel projects
$ getent group projects   # fails
```

**Try it yourself, round 3.** The group `events` shall have the members `sahr` and `fatu`. Then `fatu` leaves it, and `hawa` comes in. Hawa must keep all her other groups. Prove it, then remove the group.

**One good answer:**

```console
$ sudo groupadd events
$ sudo usermod -aG events sahr; sudo usermod -aG events fatu
$ sudo gpasswd -d fatu events
Removing user fatu from group events
$ sudo usermod -aG events hawa
$ getent group events
events:x:1008:sahr,hawa
$ id -nG hawa
hawa payroll support reports events
$ sudo groupdel events
```

### Part D. Close an account, and check that it is closed (sitting 3)

Now Mohamed. We build the situation that Sorie found: an account that is still alive in several ways.

```console
$ sudo useradd -m -s /bin/bash -c "Mohamed Turay" mohamed
$ sudo usermod -aG payroll,support mohamed
$ echo "mohamed:$(openssl rand -base64 12)" | sudo chpasswd
$ ssh-keygen -q -t ed25519 -N "" -C mohamed-laptop -f ./mohamed_key
$ sudo install -d -m 700 -o mohamed -g mohamed /home/mohamed/.ssh
$ sudo install -m 600 -o mohamed -g mohamed mohamed_key.pub /home/mohamed/.ssh/authorized_keys
$ sudo systemctl start ssh
$ ssh -i mohamed_key -o BatchMode=yes -o StrictHostKeyChecking=accept-new mohamed@localhost whoami
mohamed
```

`install` copies a file and sets owner and mode in one step; with `-d` it makes a folder. The file `mohamed_key` plays the part of the key on his laptop at home. He can sign in.

**D1. The lock that does not lock.** Most people do this and go home:

```console
$ sudo usermod -L mohamed
$ sudo passwd -S mohamed
mohamed L 2026-12-31 0 99999 7 -1
```

`L`, locked. Now try his laptop again:

```console
$ ssh -i mohamed_key -o BatchMode=yes mohamed@localhost whoami
mohamed
```

**He is still in.** `usermod -L` locks the *password*. He never used a password, he has a key. This is one of the most expensive misunderstandings in system administration. The door that closes for everything is the **expiry date** of the account:

```console
$ sudo usermod -e 1 mohamed
$ sudo chage -l mohamed | grep "Account expires"
Account expires                                         : Jan 02, 1970
$ ssh -i mohamed_key -o BatchMode=yes mohamed@localhost whoami   # fails
Your account has expired; please contact your system administrator.
Connection closed by 127.0.0.1 port 22
```

`-e 1` means "expired on day 1 after 1 January 1970". Now the account is closed for passwords and for keys.

**D2. What is left of him?** A closed account does not stop what is already there. Four places to look:

```console
$ sudo -u mohamed sleep 300 &
[1] 1233
$ echo "0 3 * * * /home/mohamed/report.sh" | sudo crontab -u mohamed -
$ sudo -u mohamed touch /tmp/from-mohamed.txt
$ sleep 1; ps -o pid,user,cmd -u mohamed
    PID USER     CMD
   1237 mohamed  sleep 300
$ sudo crontab -l -u mohamed
0 3 * * * /home/mohamed/report.sh
$ sudo find / -xdev -user mohamed ! -path "/home/mohamed*" 2>/dev/null
/var/spool/cron/crontabs/mohamed
$ sudo find / \( -path /proc -o -path /sys -o -path /mnt/c \) -prune -o -user mohamed ! -path "/home/mohamed*" -print 2>/dev/null
/tmp/from-mohamed.txt
/var/spool/cron/crontabs/mohamed
$ sudo grep -rn mohamed /etc/sudoers /etc/sudoers.d   # fails
```

Compare the two `find` commands. The first has `-xdev`, "stay on this disk", and on our machine it **missed** the file in `/tmp`, because `/tmp` is a disk of its own here. The second goes everywhere except into `/proc` and `/sys`, which are not real files, and `/mnt/c`, the Windows disk in WSL. `-prune` means "do not go in there", `-o` means "or else". When you look for something that must not be missed, ask first: *where is my search not looking?*

| Place | Question |
|---|---|
| running programs | is he still connected, or did he leave a program running? |
| scheduled jobs | does something run in his name every night? |
| files outside his home | what must a colleague take over? |
| sudo rules | is he named in one? (Here `grep` found nothing, which is good) |

**D3. Lock or delete?** Do not delete at once:

| | Keep the closed account | Delete with `userdel -r` |
|---|---|---|
| His files | keep his name as owner | those outside the home show only a number |
| His number | is not used again | the **next** new person may get it, and with it his files |
| Mistake? | open it again in a second | restore from a backup |

A good rule for a company: close on the last day, delete after ninety days, when the archive has been checked. See the danger in the second row with your own eyes:

```console
$ sudo pkill -KILL -u mohamed; sudo crontab -r -u mohamed; sudo pkill -x sleep; id -u mohamed
1005
$ sudo userdel -r mohamed 2>/dev/null
$ ls -l /tmp/from-mohamed.txt
-rw-rw-r-- 1 1005 1008 0 Dec 31 10:44 /tmp/from-mohamed.txt
$ sudo useradd -m -s /bin/bash -c "Newcomer" newcomer
$ id -u newcomer
1005
$ ls -l /tmp/from-mohamed.txt
-rw-rw-r-- 1 newcomer newcomer 0 Dec 31 10:44 /tmp/from-mohamed.txt
```

The newcomer got the free number, and now "owns" a file that she has never seen. Imagine that it had been the salary list. Clean up:

```console
$ sudo rm /tmp/from-mohamed.txt; sudo userdel -r newcomer 2>/dev/null; rm mohamed_key mohamed_key.pub
$ wait
```

**Try it yourself, round 4.** Joseph goes on leave for six months. He shall not be able to sign in in any way, and when he is back, everything must be as before. Close, prove, open, prove.

**One good answer:**

```console
$ sudo usermod -e 1 joseph
$ sudo chage -l joseph | grep "Account expires"
Account expires                                         : Jan 02, 1970
$ sudo usermod -e "" joseph
$ sudo chage -l joseph | grep "Account expires"
Account expires                                         : never
```

An empty date means "never". His groups, his files and his password were not touched.

*A good place to stop.*

### Part E. sudo: one key, not the whole ring (sitting 4)

**The job.** The group `support` shall be able to restart one service, `cron`, which starts the nightly jobs, and look at its state. Nothing else.

**E1. What may somebody do now?** `sudo -l` lists the rights, `-U` of another person:

```console
$ sudo -l -U hawa
User hawa is not allowed to run sudo on kfl-lab01.
$ sudo -l -U ama
Matching Defaults entries for ama on kfl-lab01:
    env_reset, mail_badpass,
    secure_path=/usr/local/sbin\:/usr/local/bin\:/usr/sbin\:/usr/bin\:/sbin\:/bin\:/snap/bin,
    use_pty

User ama may run the following commands on kfl-lab01:
    (ALL : ALL) ALL
    (ALL) NOPASSWD: ALL
```

Hawa has nothing. Ama may do everything, because she is in the group `sudo`. The line with `NOPASSWD: ALL` is special to the practice machine on which this book was tested, so that no password is asked for. You do not have it, and you should not.

**E2. Write the rule.** Rules live in `/etc/sudoers` and in the folder `/etc/sudoers.d`. You know from part 1 of this book why a small file of your own is better. There is one iron law here: **never edit these files with an ordinary editor.** Use `visudo`. It tests before it saves:

```console example
$ sudo visudo -f /etc/sudoers.d/20-support
```

Type these lines, save with Ctrl+O, leave with Ctrl+X:

```text
# The support team looks after the nightly jobs. Asked for by Sorie Kanu.
%support ALL=(root) NOPASSWD: /usr/bin/systemctl restart cron, /usr/bin/systemctl status --no-pager cron
```

To make the book testable, we write the file next to it, **test it, and only then** put it in its place. This is also how a script does it:

```console
$ printf '%s\n' "# The support team looks after the nightly jobs. Asked for by Sorie Kanu." "%support ALL=(root) NOPASSWD: /usr/bin/systemctl restart cron, /usr/bin/systemctl status --no-pager cron" > support.rule
$ sudo visudo -c -f support.rule
support.rule: parsed OK
$ sudo install -m 440 -o root -g root support.rule /etc/sudoers.d/20-support
$ sudo visudo -c
/etc/sudoers: parsed OK
/etc/sudoers.d/20-support: parsed OK
/etc/sudoers.d/README: parsed OK
```

Three rules for every sudo rule:

- **The full path.** `/usr/bin/systemctl`, not `systemctl`. Find it with `command -v systemctl`.
- **The full command with its arguments.** Without arguments, *all* arguments are allowed, also `systemctl stop ssh`.
- **`NOPASSWD:` only for harmless things.** Normally sudo asks for the person's own password, and that is good: it stops somebody who sits down at an open screen. We use it here because restarting `cron` does no harm, and so that we can test without typing.

**E3. Prove both sides.** What must work, and what must not. `-n` means "do not ask for a password, fail instead":

```console
$ sudo -l -U hawa | tail -2
User hawa may run the following commands on kfl-lab01:
    (root) NOPASSWD: /usr/bin/systemctl restart cron, /usr/bin/systemctl status --no-pager cron
$ sudo -u hawa sudo -n systemctl restart cron && echo "hawa may restart cron"
hawa may restart cron
$ sudo -u hawa sudo -n systemctl status --no-pager cron 2>/dev/null | head -3
● cron.service - Regular background program processing daemon
     Loaded: loaded (/usr/lib/systemd/system/cron.service; enabled; preset: enabled)
     Active: active (running) since Thu 2026-12-31 10:44:02 UTC; 17ms ago
$ sudo -u hawa sudo -n systemctl restart ssh   # fails
sudo: a password is required
$ sudo -u hawa sudo -n cat /etc/shadow   # fails
sudo: a password is required
$ sudo -u sahr sudo -n systemctl restart cron   # fails
sudo: a password is required
```

Hawa, who is in `support`, may do exactly this. Everything else is refused, and Sahr, who is not in the group, may do nothing.

Why does it say "a password is required" and not "forbidden"? Because with `-n` sudo stops before it knows who is really sitting there. Without `-n` it asks for her password first, and only then says: *Sorry, user hawa is not allowed to execute this command.* It does not tell strangers what somebody may do.

**E4. The log knows the person.**

```console
$ sudo journalctl --no-pager -o cat -t sudo | grep "hawa : " | tail -2
    hawa : TTY=console ; PWD=/home/ama/lil/linux/w02/people ; USER=root ; COMMAND=/usr/bin/systemctl restart cron
    hawa : TTY=console ; PWD=/home/ama/lil/linux/w02/people ; USER=root ; COMMAND=/usr/bin/systemctl status --no-pager cron
```

Not "root did something", but "hawa", with the exact command. Sorie's question from the ticket has an answer.

### Part F. Rules that give everything away

These rules look reasonable. Each of them makes a person administrator. You must recognise them in other people's files, so see them happen.

**F1. A program that can start other programs.** Somebody in support must search the whole disk, so she gets `find`:

```console
$ echo '%support ALL=(root) NOPASSWD: /usr/bin/find' > bad.rule; sudo install -m 440 bad.rule /etc/sudoers.d/90-bad
$ sudo -u hawa sudo -n find /etc/hostname -exec whoami \;
root
```

`find` can run any command with `-exec`, and it runs it as root. The rule "may use find" means "may do everything". The same is true of many everyday programs: editors such as `nano` and `vim`, `less` and `man` (they can start a shell), `tar`, `awk`, `python3`, `bash`, `cp`, `tee`, `chmod`, `chown`. Before you allow a program, ask: *can it start another program, or write to any file?* If yes, do not give it away.

**F2. A star that matches too much.** Support shall read logs, but only logs:

```console
$ echo '%support ALL=(root) NOPASSWD: /usr/bin/cat /var/log/*' > bad.rule; sudo install -m 440 bad.rule /etc/sudoers.d/90-bad
$ sudo -u hawa sudo -n cat /var/log/../../etc/shadow | head -1
root:*:20818:0:99999:7:::
```

`..` means "one folder up", and `*` in the arguments of a sudo rule matches **everything**, slashes and spaces too. She reads the password file through the log folder.

**F3. "Everything except..."** `ALL, !/usr/bin/passwd` forbids one name and leaves a thousand other ways. She copies the program under another name and runs that. **A list of what is allowed can be complete. A list of what is forbidden never is.**

Remove the bad rule at once:

```console
$ sudo rm /etc/sudoers.d/90-bad; rm bad.rule
$ sudo -u hawa sudo -n find /etc/hostname   # fails
sudo: a password is required
```

**F4. The right way for each wish:**

| Wish | Not | But |
|---|---|---|
| read logs | `cat /var/log/*` | the group `adm`, which may read logs on Ubuntu: no sudo needed |
| change one settings file | `nano /etc/motd` | `sudoedit /etc/motd` |
| do something complicated | five commands with stars | one script that belongs to root and that nobody else may write, allowed by its full path, with `""` after it for "no arguments" |

**Reading logs without sudo:**

```console
$ sudo usermod -aG adm hawa
$ sudo -u hawa journalctl --no-pager -n 1 -o cat -t sudo
pam_unix(sudo:session): session opened for user hawa(uid=1001) by (uid=1000)
$ sudo gpasswd -d hawa adm
Removing user hawa from group adm
```

**`sudoedit`** copies the file, lets the person edit the copy **with her own rights**, and puts it back as root. The editor never runs as root:

```console
$ echo "Welcome to the KFL server" | sudo tee /etc/motd
Welcome to the KFL server
$ echo '%support ALL=(root) NOPASSWD: sudoedit /etc/motd' > motd.rule
$ sudo visudo -c -f motd.rule && sudo install -m 440 motd.rule /etc/sudoers.d/21-support-motd
motd.rule: parsed OK
$ sudo -u hawa env EDITOR="sed -i s/server/practice-server/" sudo -n -e /etc/motd
$ cat /etc/motd
Welcome to the KFL practice-server
$ sudo -u hawa sudo -n -e /etc/hosts   # fails
sudo: a password is required
```

In real life she types `sudoedit /etc/motd` and her editor opens. We used `sed` as a robot, as in part 1.

**A script of your own.** It checks that a service name is on a short list:

Save this as `restart-service.sh`:

```bash
#!/bin/bash
# file: restart-service.sh
# Restarts one of a few allowed services. Installed as /usr/local/sbin/restart-service, owned by root.
case "${1:-}" in
  cron|ssh) systemctl restart "$1" && echo "$1 restarted" ;;
  *) echo "Allowed: cron, ssh" >&2; exit 2 ;;
esac
```

```console
$ sudo install -m 755 -o root -g root restart-service.sh /usr/local/sbin/restart-service
$ echo '%support ALL=(root) NOPASSWD: /usr/local/sbin/restart-service' > script.rule
$ sudo visudo -c -f script.rule && sudo install -m 440 script.rule /etc/sudoers.d/22-support-script
script.rule: parsed OK
$ sudo -u hawa sudo -n /usr/local/sbin/restart-service cron
cron restarted
$ sudo -u hawa sudo -n /usr/local/sbin/restart-service nginx   # fails
Allowed: cron, ssh
$ sudo -u hawa sh -c 'echo "bash" >> /usr/local/sbin/restart-service'   # fails
sh: 1: cannot create /usr/local/sbin/restart-service: Permission denied
```

The last test is the most important one. If Hawa could change the script, she could write anything into it, and sudo would run it as root.

### Part G. Break it and repair it

**G1. A spelling mistake.** This time we do what you must never do, and write a faulty file directly:

```console
$ echo '%support ALL=(root NOPASSWD: /usr/bin/uptime' | sudo tee /etc/sudoers.d/30-typo > /dev/null
$ sudo true
/etc/sudoers.d/30-typo:1:20: syntax error
%support ALL=(root NOPASSWD: /usr/bin/uptime
                   ^~~~~~~~~
$ sudo visudo -c   # fails
/etc/sudoers.d/30-typo:1:20: syntax error
%support ALL=(root NOPASSWD: /usr/bin/uptime
                   ^~~~~~~~~
/etc/sudoers.d/30-typo:1:20: syntax error
%support ALL=(root NOPASSWD: /usr/bin/uptime
                   ^~~~~~~~~
```

Read the message: file, line, and an arrow at the place. This version of `sudo` ignores the faulty line and goes on. Older versions refused to work **at all**, for everybody, and then only somebody who was still root, or who could sit down at the machine itself, could help. That is why you keep the second window with `sudo -i` open. Repair:

```console
$ sudo rm /etc/sudoers.d/30-typo
/etc/sudoers.d/30-typo:1:20: syntax error
%support ALL=(root NOPASSWD: /usr/bin/uptime
                   ^~~~~~~~~
$ sudo visudo -c
/etc/sudoers: parsed OK
/etc/sudoers.d/20-support: parsed OK
/etc/sudoers.d/21-support-motd: parsed OK
/etc/sudoers.d/22-support-script: parsed OK
/etc/sudoers.d/README: parsed OK
```

**G2. The rule that is silently ignored.** You write a perfect rule into a file with a perfect name, and nothing happens:

```console
$ echo '%support ALL=(root) NOPASSWD: /usr/bin/uptime' > uptime.rule
$ sudo visudo -c -f uptime.rule && sudo install -m 440 uptime.rule /etc/sudoers.d/uptime.rule
uptime.rule: parsed OK
$ sudo -l -U hawa | grep uptime   # fails
```

No error, no rule. The reason is in the manual: sudo skips every file in this folder whose name contains a **dot** or ends in `~`. That protects you from backup copies made by editors. Give it a name without a dot:

```console
$ sudo mv /etc/sudoers.d/uptime.rule /etc/sudoers.d/23-uptime
$ sudo -l -U hawa | grep uptime
    (root) NOPASSWD: /usr/bin/uptime
```

**Remember:** after every change of a rule, ask `sudo -l -U PERSON`. As with SSH: not what you wrote counts, but what the service understood.

**Try it yourself, round 5.** The group `reports` (Hawa is a member) shall be able to see how full the disks are for all folders with `df -h`, as root and without a password, and nothing else, also not `df` with other options. Write the rule, test it, prove both sides, remove it.

**One good answer:**

```console
$ echo '%reports ALL=(root) NOPASSWD: /usr/bin/df -h' > reports.rule
$ sudo visudo -c -f reports.rule && sudo install -m 440 reports.rule /etc/sudoers.d/40-reports
reports.rule: parsed OK
$ sudo -u hawa sudo -n df -h | wc -l | xargs test 1 -lt && echo "df -h works"
df -h works
$ sudo -u hawa sudo -n df -i   # fails
sudo: a password is required
$ sudo rm /etc/sudoers.d/40-reports /etc/sudoers.d/23-uptime; rm ./*.rule
```

*A good place to stop.*

### Part H. An account for a program

A program that runs all day should not run as `root`, and not as a person either. If it runs as root and has a mistake, an attacker owns the machine. If it runs as Ama, it stops working when Ama leaves. So it gets an account of its own, with no home, no password and no way to sign in:

```console
$ sudo useradd --system --no-create-home --shell /usr/sbin/nologin kfl-stock
$ getent passwd kfl-stock
kfl-stock:x:999:996::/home/kfl-stock:/usr/sbin/nologin
$ sudo su - kfl-stock   # fails
su: warning: cannot change directory to /home/kfl-stock: No such file or directory
This account is currently not available.
$ sudo -u kfl-stock whoami
kfl-stock
$ sudo -u kfl-stock cat /etc/shadow   # fails
cat: /etc/shadow: Permission denied
$ sudo userdel kfl-stock
```

`--system` gives it a number below 1000. Nobody can sign in, but the administrator can start a program under this name. You use this in the part about services.

### Part I. Project 1: `new-person.sh` (sitting 5)

Creating a colleague has eight steps. Whoever does them by hand forgets one. The new person's **role** decides the groups, and the roles stand in a file that Sorie can read.

Save this as `roles.txt`:

```text
# role      groups (separated by commas, - for none)
finance     payroll,reports
support     support
intern      -
```

**Step 1: read one role out of the file.** Try the line by itself:

```console
$ awk -v r=finance '$1 == r {print $2}' roles.txt
payroll,reports
$ awk -v r=boss '$1 == r {print $2}' roles.txt
```

`-v r=finance` hands a value to `awk`. An unknown role prints nothing, and that is how the program will notice it.

**Step 2: the finished tool.** Read it from top to bottom. First it checks everything, and only then does it change anything:

Save this as `new-person.sh`:

```bash
#!/usr/bin/env bash
# file: new-person.sh
# Creates an account for a new colleague. The role decides the groups.
# Usage: sudo bash new-person.sh LOGIN "Full Name" ROLE
# Exit status: 0 created, 1 something failed on the way, 2 nothing was changed
login=${1:-}; name=${2:-}; role=${3:-}
roles="$(dirname "$0")/roles.txt"
letters=/root/first-passwords                 # only root can look in here
log=/var/log/kfl-access.log

stop() { echo "$1 Nothing was changed." >&2; exit 2; }

# 1. Check everything first
[ -n "$role" ]                              || stop 'Usage: sudo bash new-person.sh LOGIN "Full Name" ROLE.'
[ "$(id -u)" -eq 0 ]                        || stop "Run it with sudo."
[[ "$login" =~ ^[a-z][a-z0-9-]{1,30}$ ]]    || stop "'$login' is not a good login: small letters, digits and - only."
[[ "$name" != *[:,]* ]]                     || stop "The name must not contain a colon or a comma."
! getent passwd "$login" > /dev/null        || stop "$login exists already."
groups=$(awk -v r="$role" '$1 == r {print $2}' "$roles")
[ -n "$groups" ]                            || stop "There is no role '$role'. Roles: $(awk '!/^#/ && NF {print $1}' "$roles" | paste -sd ' ')."
if [ "$groups" = "-" ]; then groups=""; fi
for g in ${groups//,/ }; do
  getent group "$g" > /dev/null             || stop "The role needs the group '$g', which does not exist."
done

# 2. Now change something. set -e ends the script at the first failure
set -e
useradd -m -s /bin/bash -c "$name" ${groups:+-G "$groups"} "$login"
chmod 750 "/home/$login"
password=$(openssl rand -base64 12)
echo "$login:$password" | chpasswd
chage -d 0 "$login"                           # must be changed at the first sign-in
install -d -m 700 "$letters"
( umask 077; echo "$password" > "$letters/$login" )
echo "$(date '+%F %T') NEW $login ($name) role=$role groups=${groups:-none} by=${SUDO_USER:-root}" >> "$log"

# 3. Say what is true now, by asking the system
echo "Created: $(getent passwd "$login" | cut -d: -f1,5)"
echo "Groups:  $(id -nG "$login")"
echo "The first password is in $letters/$login. Hand it over in person, then delete that file."
```

New pieces:

| Piece | What it does |
|---|---|
| `[[ "$x" =~ ^[a-z]...$ ]]` | does the text have this form? Stops spaces, slashes and other surprises |
| `! command \|\| stop` | stop if the command **does** succeed |
| `${groups//,/ }` | the text with every comma turned into a space |
| `${groups:+-G "$groups"}` | only if `groups` is not empty: the option `-G` and its value |
| `set -e` | from here on, end at the first command that fails |
| `( umask 077; ... )` | a second shell in which new files are private |

Why does the password go into a file and not onto the screen? Because a screen has neighbours, and a terminal can be scrolled back tomorrow.

**Test the refusals first.** A tool that changes accounts must be hard to use wrongly:

```console
$ sudo bash new-person.sh   # fails
Usage: sudo bash new-person.sh LOGIN "Full Name" ROLE. Nothing was changed.
$ sudo bash new-person.sh "Aminata Bah" "Aminata Bah" finance   # fails
'Aminata Bah' is not a good login: small letters, digits and - only. Nothing was changed.
$ sudo bash new-person.sh hawa "Hawa Bangura" finance   # fails
hawa exists already. Nothing was changed.
$ sudo bash new-person.sh aminata "Aminata Bah" boss   # fails
There is no role 'boss'. Roles: finance support intern. Nothing was changed.
$ id aminata   # fails
id: ‘aminata’: no such user
```

Four refusals, and Aminata was not half created. Now the real thing, with two roles:

```console
$ sudo bash new-person.sh aminata "Aminata Bah" finance
Created: aminata:Aminata Bah
Groups:  aminata payroll reports
The first password is in /root/first-passwords/aminata. Hand it over in person, then delete that file.
$ sudo bash new-person.sh david "David Cole" intern
Created: david:David Cole
Groups:  david
The first password is in /root/first-passwords/david. Hand it over in person, then delete that file.
$ sudo chage -l aminata | head -1
Last password change                                    : password must be changed
$ sudo wc -c /root/first-passwords/aminata
17 /root/first-passwords/aminata
$ sudo ls -l /root/first-passwords
total 8
-rw------- 1 root root 17 Dec 31 10:44 aminata
-rw------- 1 root root 17 Dec 31 10:44 david
$ sudo cat /var/log/kfl-access.log
2026-12-31 10:44:03 NEW aminata (Aminata Bah) role=finance groups=payroll,reports by=ama
2026-12-31 10:44:03 NEW david (David Cole) role=intern groups=none by=ama
$ shellcheck -e SC2015 new-person.sh && echo "no problems found"
no problems found
```

17 characters: 16 and the end of the line. The log line says who created the account: `by=ama`.

### Part J. Project 2: `leaver.sh`

Part D gave you the list. The tool follows it in the right order. And because it is dangerous, it **shows its plan first** and does nothing until you add `--yes`. Every tool that destroys or closes something should work like this.

Save this as `leaver.sh`:

```bash
#!/usr/bin/env bash
# file: leaver.sh
# Closes the account of somebody who leaves, and keeps the files.
# Usage: sudo bash leaver.sh LOGIN          shows the plan, changes nothing
#        sudo bash leaver.sh LOGIN --yes    does it
# Exit status: 0 done or planned, 2 nothing was changed because of an error
login=${1:-}; go=${2:-}
archive=/srv/leavers
log=/var/log/kfl-access.log

stop() { echo "$1 Nothing was changed." >&2; exit 2; }
[ -n "$login" ]                               || stop "Usage: sudo bash leaver.sh LOGIN [--yes]."
[ "$(id -u)" -eq 0 ]                          || stop "Run it with sudo."
getent passwd "$login" > /dev/null            || stop "There is no account $login."
[ "$(id -u "$login")" -ge 1000 ]              || stop "$login is not a person but part of the system."
[ "$login" != "${SUDO_USER:-}" ]              || stop "You cannot close your own account."

home=$(getent passwd "$login" | cut -d: -f6)
file="$archive/$login-$(date +%F).tar.gz"

echo "Account:        $(getent passwd "$login" | cut -d: -f1,5)"
echo "Groups:         $(id -nG "$login")"
echo "Programs now:   $(pgrep -c -u "$login")"
echo "Night jobs:     $(crontab -l -u "$login" 2>/dev/null | grep -vc '^#')"
echo "SSH keys:       $(grep -c . < <(cat "$home/.ssh/authorized_keys" 2>/dev/null))"
echo "Home:           $home, $(du -sh "$home" 2>/dev/null | cut -f1)"
echo "Sudo rules that name $login:"
grep -rnE "^[[:space:]]*${login}[[:space:]]" /etc/sudoers /etc/sudoers.d 2>/dev/null | sed 's/^/  /'
echo "Files elsewhere:"
find / \( -path /proc -o -path /sys -o -path /mnt/c -o -path /var/spool/cron -o -path "$home" \) -prune \
  -o -user "$login" -print 2>/dev/null | sed 's/^/  /'
echo

if [ "$go" != "--yes" ]; then
  echo "This was only the plan. To close the account: sudo bash leaver.sh $login --yes"
  exit 0
fi

usermod -L -e 1 "$login"                                   # 1. no new sign-in: neither password nor key
pkill -KILL -u "$login"                                    # 2. end what is running
install -d -m 700 "$archive"
if crontab -l -u "$login" > "$archive/$login-crontab.txt" 2>/dev/null; then
  crontab -r -u "$login"                                   # 3. keep a copy of the night jobs, then stop them
else
  rm -f "$archive/$login-crontab.txt"
fi
echo "$(id -nG "$login")" > "$archive/$login-groups.txt"   # 4. remember the groups, then take them away
usermod -G "" "$login"
[ -f "$home/.ssh/authorized_keys" ] && mv "$home/.ssh/authorized_keys" "$home/.ssh/authorized_keys.closed"
( umask 077; tar -czf "$file" -C "$(dirname "$home")" "$(basename "$home")" )      # 5. archive the home folder
echo "$(date '+%F %T') LEFT $login archive=$file by=${SUDO_USER:-root}" >> "$log"

echo "Closed. Check:"
echo "  expires:   $(chage -l "$login" | awk -F': ' '/Account expires/ {print $2}')"
echo "  password:  $(passwd -S "$login" | cut -d' ' -f2)  (L means locked)"
echo "  groups:    $(id -nG "$login")"
echo "  programs:  $(pgrep -c -u "$login")"
echo "  archive:   $(tar -tzf "$file" | wc -l) entries in $file"
echo "Still to do by a person: the sudo rules and the files listed above."
echo "Delete the account after 90 days: sudo userdel -r $login"
```

**Why this order?** First the door, then the people in the room. If you ended his programs first, he could sign in again in the next second.

**Build Mohamed once more, with everything he left behind,** and let the tool find it:

```console
$ sudo useradd -m -s /bin/bash -c "Mohamed Turay" -G payroll,support mohamed
$ ssh-keygen -q -t ed25519 -N "" -C mohamed-laptop -f ./mohamed_key
$ sudo install -d -m 700 -o mohamed -g mohamed /home/mohamed/.ssh
$ sudo install -m 600 -o mohamed -g mohamed mohamed_key.pub /home/mohamed/.ssh/authorized_keys
$ echo "0 3 * * * /home/mohamed/report.sh" | sudo crontab -u mohamed -
$ sudo -u mohamed sh -c 'echo "stock list" > /tmp/stock.txt'
$ sudo -u mohamed sleep 300 > /dev/null 2>&1 &
[1] 1596
$ sleep 1; ssh -i mohamed_key -o BatchMode=yes mohamed@localhost whoami
mohamed
$ sudo bash leaver.sh mohamed
Account:        mohamed:Mohamed Turay
Groups:         mohamed payroll support
Programs now:   1
Night jobs:     1
SSH keys:       1
Home:           /home/mohamed, 28K
Sudo rules that name mohamed:
Files elsewhere:
  /tmp/stock.txt

This was only the plan. To close the account: sudo bash leaver.sh mohamed --yes
```

Read the plan like a checklist. Everything is there. Now do it, and try his laptop:

```console
$ sudo bash leaver.sh mohamed --yes
Account:        mohamed:Mohamed Turay
Groups:         mohamed payroll support
Programs now:   1
Night jobs:     1
SSH keys:       1
Home:           /home/mohamed, 28K
Sudo rules that name mohamed:
Files elsewhere:
  /tmp/stock.txt

Closed. Check:
  expires:   Jan 02, 1970
  password:  L  (L means locked)
  groups:    mohamed
  programs:  0
  archive:   8 entries in /srv/leavers/mohamed-2026-12-31.tar.gz
Still to do by a person: the sudo rules and the files listed above.
Delete the account after 90 days: sudo userdel -r mohamed
$ ssh -i mohamed_key -o BatchMode=yes mohamed@localhost whoami   # fails
mohamed@localhost: Permission denied (publickey,password).
$ sudo ls -l /srv/leavers
total 12
-rw------- 1 root root 2554 Dec 31 10:44 mohamed-2026-12-31.tar.gz
-rw-r--r-- 1 root root   34 Dec 31 10:44 mohamed-crontab.txt
-rw-r--r-- 1 root root   24 Dec 31 10:44 mohamed-groups.txt
$ sudo cat /srv/leavers/mohamed-groups.txt
mohamed payroll support
$ sudo tail -1 /var/log/kfl-access.log
2026-12-31 10:44:04 LEFT mohamed archive=/srv/leavers/mohamed-2026-12-31.tar.gz by=ama
```

And the refusals:

```console
$ sudo bash leaver.sh root   # fails
root is not a person but part of the system. Nothing was changed.
$ sudo bash leaver.sh ama --yes   # fails
You cannot close your own account. Nothing was changed.
$ sudo bash leaver.sh nobody-here   # fails
There is no account nobody-here. Nothing was changed.
$ shellcheck -e SC2015,SC2005 leaver.sh && echo "no problems found"
no problems found
```

### Part K. On your own: `who-is-who.sh`

Sorie wants a page that he can read in one minute every first Monday of the month. One line for each **person** (not for services): login, full name, whether the account is open or closed, the state of the password, whether the person may use sudo, and the groups.

**Checklist:** only numbers 1000 to 59999; a closed account is recognised by its expiry date; the program changes nothing; it refuses to work without sudo; `shellcheck` has nothing to say. *Hints: `getent passwd`, a `while IFS=: read` loop, field 8 of `getent shadow` is the expiry day, `passwd -S`, and `sudo -l -U PERSON` prints "may run" if there is a rule.* The solution is at the end.

### Part L. Hand it in

Save this as `README.md`:

```markdown
# People and access

- `new-person.sh`: creates an account by role. `sudo bash new-person.sh aminata "Aminata Bah" finance`
- `leaver.sh`: shows what somebody leaves behind, and closes the account with `--yes`
- `who-is-who.sh`: one line for each person, for the monthly check
- `restart-service.sh`: a script that is safe to allow in sudo, with its rule below
- `roles.txt`: which role gets which groups

Sudo rule: `%support ALL=(root) NOPASSWD: /usr/local/sbin/restart-service`

Tested on Ubuntu 24.04. No passwords and no keys are in this folder.
```

The last sentence is a promise, so keep it. A key in Git stays in its history for ever, even when you delete the file:

```console
$ rm -f mohamed_key mohamed_key.pub
$ ls
README.md  leaver.sh  new-person.sh  restart-service.sh  roles.txt
$ git init -q -b main
$ git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add .
$ git commit -q -m "Welcome new colleagues, close leavers, narrow sudo rules"
$ git ls-files
README.md
leaver.sh
new-person.sh
restart-service.sh
roles.txt
```

## Solution of part K

Save this as `who-is-who.sh`:

```bash
#!/usr/bin/env bash
# file: who-is-who.sh
# One line for each person with an account. Changes nothing.
# Usage: sudo bash who-is-who.sh
if [ "$(id -u)" -ne 0 ]; then echo "Run it with sudo." >&2; exit 2; fi
today=$(( $(date +%s) / 86400 ))              # days since 1970, the way /etc/shadow counts

printf '%-10s %-16s %-7s %-9s %-5s %s\n' LOGIN NAME ACCOUNT PASSWORD SUDO GROUPS
getent passwd | while IFS=: read -r login _ uid _ name _ _; do
  if [ "$uid" -lt 1000 ] || [ "$uid" -ge 60000 ]; then continue; fi

  expires=$(getent shadow "$login" | cut -d: -f8)
  if [ -n "$expires" ] && [ "$expires" -le "$today" ]; then account=closed; else account=open; fi

  case "$(passwd -S "$login" | cut -d' ' -f2)" in
    P)  password="set" ;;
    L)  password="locked" ;;
    NP) password="EMPTY" ;;
    *)  password="?" ;;
  esac

  if sudo -l -U "$login" 2>/dev/null | grep -q "may run"; then admin=yes; else admin=-; fi
  printf '%-10s %-16s %-7s %-9s %-5s %s\n' "$login" "${name%%,*}" "$account" "$password" "$admin" "$(id -nG "$login")"
done
```

```console
$ sudo bash who-is-who.sh
LOGIN      NAME             ACCOUNT PASSWORD  SUDO  GROUPS
ama        Ama Kamara       open    locked    yes   ama adm sudo
hawa       Hawa Bangura     open    locked    yes   hawa payroll support reports
sahr       Sahr Kamanda     open    locked    -     sahr
fatu       Fatu Conteh      open    set       -     fatu users
joseph     Joseph Koroma    open    locked    -     joseph
aminata    Aminata Bah      open    set       -     aminata payroll reports
david      David Cole       open    set       -     david
mohamed    Mohamed Turay    closed  locked    -     mohamed
$ bash who-is-who.sh   # fails
Run it with sudo.
$ shellcheck who-is-who.sh && echo "no problems found"
no problems found
$ git add who-is-who.sh && git commit -q -m "Monthly list of people"
```

`IFS=: read` cuts the line at the colons and puts each piece into a variable. `_` is a name for "I do not need this one". `${name%%,*}` keeps what stands before the first comma.

On the practice machine of this book Ama has no password, so hers shows as `locked`. Yours will say `set`. Hawa has "yes" under sudo because of the narrow rules of `support`: the list says that there is a rule, and `sudo -l -U hawa` says which.

Look at your list with Sorie's eyes. Is anybody "open" who should not be? Does anybody have sudo without a reason?

**Clean up the machine** for the next lesson, which starts from zero:

```console
$ for p in fatu joseph aminata david mohamed; do sudo userdel -r $p 2>/dev/null; done
$ sudo rm -rf /srv/leavers /root/first-passwords /var/log/kfl-access.log /tmp/stock.txt /usr/local/sbin/restart-service
$ sudo rm -f /etc/sudoers.d/20-support /etc/sudoers.d/21-support-motd /etc/sudoers.d/22-support-script /etc/motd
$ for g in payroll support reports; do sudo groupdel $g; done
$ sudo visudo -c && sudo -l -U hawa
/etc/sudoers: parsed OK
/etc/sudoers.d/README: parsed OK
User hawa is not allowed to run sudo on kfl-lab01.
```

## Common mistakes

| What you see or do | Why | What to do |
|---|---|---|
| `usermod -G team hawa`, and her other groups are gone | `-G` means "exactly these" | `usermod -aG`, or `gpasswd -a` |
| Added to a group, and nothing changed | groups are read at sign-in | sign out and in |
| `useradd` made no home folder | it does only what you say | `useradd -m -s /bin/bash` |
| Account locked with `-L`, and the person still signs in | the key does not need the password | `usermod -L -e 1` |
| Nothing appears when typing a password | on purpose | type on, press Enter |
| `hawa is not in the sudoers file` | there is no rule for her | that is right, or add a narrow rule |
| A rule in `/etc/sudoers.d` does nothing | a dot in the name of the file | rename it; check with `sudo -l -U` |
| `sudo: a password is required` in a script | no `NOPASSWD`, and nobody there to type | a narrow rule for exactly this command |
| `userdel: user mohamed is currently used by process 4711` | a program of his still runs | `sudo pkill -KILL -u mohamed`, then again |
| The new person owns old files | she got a number that was free again | close accounts, delete late; `find / -nouser` |
| `sudo` rule with `*` | it matches more than you think | exact commands, or a script |

## Go deeper

**How is a password stored?** Not at all. `/etc/shadow` holds the result of a calculation that goes only one way: from the password to the result, never back. When you sign in, the computer does the calculation again and compares. Ubuntu 24.04 uses a method called `yescrypt`, which is slow on purpose. For you it takes a blink. For a thief who wants to try a thousand million passwords, the blinks add up to centuries. The field also contains a random piece, the **salt**, so that two people with the same password have different lines.

**Where the questions are really asked.** `login`, `ssh`, `su` and `sudo` do not check passwords themselves. They ask a common system called **PAM**, whose settings are in `/etc/pam.d`. If a company wants "at least fourteen characters" or "a code from the telephone as well", this is where it is switched on, once for all.

**Many servers.** With forty machines nobody creates accounts by hand on each. Accounts then live in one central directory (LDAP, Active Directory, or a sign-in service), and every machine asks there. `getent` shows them in the same way, which is why your scripts used `getent` and not the file. Your roles file is the same idea in small: *access is a table, and the machines follow it.*

**Is `sudo` itself safe?** It is a setuid program, as you saw in the last lesson, and serious mistakes have been found in it, for example in January 2021. Updates of `sudo` are never optional.

## Check yourself

1. Which number does `root` have, and what does it mean if a second account has it? (concept)
2. What is the difference between `usermod -G` and `usermod -aG`? (C)
3. You locked an account with `usermod -L`. Who can still get in? (D)
4. Why should you not delete a leaver's account on the last day? (D)
5. Hawa was added to `reports` a minute ago and cannot open the folder. What do you tell her? (C)
6. Read aloud: `%web ALL=(root) /usr/bin/systemctl reload nginx`. (concept)
7. Why is `hawa ALL=(root) /usr/bin/vim /etc/hosts` a bad rule? (F)
8. A correct rule in `/etc/sudoers.d/web.conf` has no effect. Why? (G)
9. Which command shows what Sahr may do with sudo? (E)
10. Why does a service get its own account? (H)

**Answers.** 1: 0. It is a second administrator, perhaps hidden by an attacker. 2: exactly these groups, against in addition to the old ones. 3: anybody with an SSH key for it, and programs that already run. 4: his number would be free for the next person, who would own his files; and nothing could be opened again. 5: sign out and in again. 6: members of `web` may, on all machines, as root, run exactly this command. 7: `vim` can start a shell, and then she is root. Use `sudoedit`. 8: the dot in the name. 9: `sudo -l -U sahr`. 10: if it is broken into, the thief gets only the rights of that service.

If you had fewer than eight right, repeat the parts in brackets.

## Your variation

1. **Easy.** Let `new-person.sh` accept an end date for interns: `new-person.sh david "David Cole" intern 2027-03-31`. *Hint: `chage -E DATE LOGIN`.*
2. **Medium.** Let `new-person.sh` read a whole list from a CSV file with one person in each line, and end with a summary: created, refused, why. *Hint: `while IFS=, read -r login name role`.*
3. **Hard.** Write `returner.sh`, which opens a closed account again: expiry, password, groups from `/srv/leavers/NAME-groups.txt`, keys and night jobs. Test that somebody who was closed and opened has exactly what he had before. *Hint: save the output of `id`, `crontab -l` and `chage -l` before and after, and use `diff`.*

## Quick reference

| I want to | Command |
|---|---|
| see a person, all people | `id hawa`, `getent passwd` |
| create, by hand or in a script | `sudo adduser NAME`, `sudo useradd -m -s /bin/bash -c "Full Name" NAME` |
| set a password, force a change | `sudo passwd NAME`, `sudo chage -d 0 NAME` |
| add to a group, take out | `sudo usermod -aG GROUP NAME`, `sudo gpasswd -d NAME GROUP` |
| close completely, open again | `sudo usermod -L -e 1 NAME`, `sudo usermod -U -e "" NAME` |
| end all of a person's programs | `sudo pkill -KILL -u NAME` |
| delete with home | `sudo userdel -r NAME` |
| find files without an owner | `sudo find / -xdev -nouser` |
| write a sudo rule | `sudo visudo -f /etc/sudoers.d/NAME` (no dot) |
| test all rules, see a person's rights | `sudo visudo -c`, `sudo -l -U NAME` |
| let somebody edit one file | rule with `sudoedit FILE` |
| see who used sudo | `sudo journalctl -t sudo` |

## Workplace note

Many break-ins need no clever attack. They use an account that nobody closed or a right that nobody needed. The person who closes them is seldom praised, because nothing happens, and that is the point. When you start a new job, ask on the first day: "Who has access, and who checked it last?" Often you will hear silence. You now have the tools that fill it.
