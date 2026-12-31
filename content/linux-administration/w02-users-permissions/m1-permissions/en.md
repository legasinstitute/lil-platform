---
id: m1-permissions
lang: en
title: "Permissions, ownership and the permission model"
minutes: 420
outcomes:
  - "Read any line of `ls -l` aloud and say who may do what."
  - "Set permissions with letters and with numbers, and test the result as another person."
  - "Explain why a folder's permissions work differently from a file's, and find the folder that blocks a path."
  - "Set up a folder that a team can share, in two ways."
  - "Build two finished tools: one that explains why somebody cannot open a file, and one that finds dangerous permissions."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-31}
book: complete
---
## Ticket

**From:** Sorie Kanu
**Subject:** Everybody can read the salaries

This morning a trainee in the Makeni office showed me something. He had typed one `cat` command, and the salary list of the whole company was on his screen. He did not break in. He did not guess a password. The file was simply open to everybody, and had been for two years.

An hour later the opposite problem arrived. Hawa in finance cannot open a report that she needs today, and nobody can tell her why.

Both are the same subject: **permissions**. I want you to be able to answer two questions about any file on any server. *Who can open this?* And: *why can this person not?* At the end you will have two tools that answer them.

## Before you begin

You need part 1 of this book: moving around, `ls -l`, `sudo`, `nano`, and running a script with `bash`. Work in five sittings of about ninety minutes. Good places to stop are marked.

**You will be three people in this lesson.** A permission can only be tested by somebody who is refused, so you need colleagues. We create two on your machine. You learn how these commands work in the next lesson. For now, type them:

```console
$ sudo useradd -m -s /bin/bash -c "Hawa Bangura" hawa
$ sudo useradd -m -s /bin/bash -c "Sahr Kamanda" sahr
$ id hawa
uid=1001(hawa) gid=1001(hawa) groups=1001(hawa)
$ id sahr
uid=1002(sahr) gid=1002(sahr) groups=1002(sahr)
```

To do something **as Hawa**, put `sudo -u hawa` in front. The administrator may act as anybody:

```console
$ whoami
ama
$ sudo -u hawa whoami
hawa
```

And we need a place that all three can reach, with a few files:

```console
$ sudo mkdir /srv/practice
$ sudo chown ama:ama /srv/practice
$ cd /srv/practice
$ echo "Ama 4200, Hawa 5100, Sahr 3900" > salaries.txt
$ echo "The office is closed on Monday." > notice.txt
$ printf '%s\n' '#!/usr/bin/env bash' 'echo "Hello from a program"' > hello.sh
$ chmod 644 salaries.txt notice.txt hello.sh
```

Replace `ama:ama` by your own name, twice: `yourname:yourname`. The line with `chown` makes the folder yours. The line with `printf` writes a small program of two lines. The last line gives all three files the same start; you will soon be able to read it.

## Concept

### 1. Three people at a door

Think of an office building in Freetown. Each room has an **owner**. Some rooms belong to a **team** as well. And there is **everybody else** who walks through the corridor. On the door hangs a card with three lines:

| Line on the card | Who it is for | Linux calls it |
|---|---|---|
| first | the owner of the room | **user**, `u` |
| second | the members of one team | **group**, `g` |
| third | all others | **other**, `o` |

Every file and every folder in Linux has such a card. It has exactly one owner, exactly one group, and three lines.

Each line can allow three things:

| Letter | Name | On a **file** | On a **folder** |
|---|---|---|---|
| `r` | read | see the content | see the list of names |
| `w` | write | change the content | add, rename and delete names |
| `x` | execute | run it as a program | go through it to what is inside |

Look at the last column for a while. Most people learn the first two columns, believe that folders work in the same way, and are confused for years. You will test every one of these in part C.

### 2. How Linux decides

When Hawa opens a file, Linux asks these questions, in this order, and **stops at the first yes**:

1. Is she `root`? Then let her in.
2. Is she the **owner**? Then the first line of the card counts, and only that.
3. Is she a member of the **group**? Then the second line counts, and only that.
4. Otherwise the third line counts.

"Only that" has a strange result. If the owner's line forbids something and the line for others allows it, the owner is refused and a stranger is let in. You will see it happen in part B.

There is one more rule, the one that explains Hawa's report. To reach `/srv/finance/2026/report.txt`, she walks through four doors: `/`, `srv`, `finance` and `2026`. She needs `x` on **every one of them**. One closed door on the way, and the best permissions on the file are of no use.

### 3. Letters and numbers

The card is written as nine characters, three for each line, always in the order `r w x`. A dash means "no":

```text
rw-r--r--
|  |  |
|  |  others: read
|  group: read
owner: read and write
```

There is a shorter way to write the same. Give each letter a value and add them up, separately for each line:

| Letter | Value |
|---|---|
| `r` | 4 |
| `w` | 2 |
| `x` | 1 |
| `-` | 0 |

`rw-` is 4+2+0 = **6**. `r--` is **4**. So `rw-r--r--` is `644`. No sum can be made in two ways, so each number has exactly one meaning:

| Number | Letters | In words |
|---|---|---|
| 7 | `rwx` | everything |
| 6 | `rw-` | read and write |
| 5 | `r-x` | read and run (or read and go through) |
| 4 | `r--` | only read |
| 3 | `-wx` | very rare |
| 2 | `-w-` | very rare |
| 1 | `--x` | only go through |
| 0 | `---` | nothing |

You need only a few of them in daily work. Learn these six by heart:

| Mode | For |
|---|---|
| `644` | an ordinary file that everybody may read |
| `600` | a private file: keys, passwords, salaries |
| `640` | a file that a team may read and nobody else |
| `755` | a program, or a folder that everybody may enter |
| `700` | a private folder |
| `750` | a folder that a team may enter and nobody else |

### 4. The principle behind all of it

**Least privilege**: give each person exactly what the work needs, and nothing more. Not because we do not trust Hawa, but because her password may be stolen, and then the thief can do whatever Hawa can do. When you are not sure, start closed and open one thing at a time. It is easy to notice that somebody cannot open a file, because they ring you. Nobody rings to say that they can open too much.

## Watch it done

Sorie looks at the salary file with Ama. He thinks aloud.

```console
$ ls -l salaries.txt
-rw-r--r-- 1 ama ama 31 Dec 31 10:43 salaries.txt
$ sudo -u sahr cat salaries.txt
Ama 4200, Hawa 5100, Sahr 3900
```

"First I read the card. The owner is `ama`. She may read and write. The last three characters are `r--`, so everybody else on this machine may read. I test it as Sahr, because I do not trust my reading. He gets the salaries. That is the hole.

"Who should read it? Only the owner. So the owner keeps read and write, 6, and the other two get nothing, 0 and 0."

```console
$ chmod 600 salaries.txt
$ ls -l salaries.txt
-rw------- 1 ama ama 31 Dec 31 10:43 salaries.txt
$ sudo -u sahr cat salaries.txt   # fails
cat: salaries.txt: Permission denied
$ cat salaries.txt
Ama 4200, Hawa 5100, Sahr 3900
```

"Now I test **both** sides. Sahr is refused, good. And Ama can still read it, also good. A lock that locks everybody out is not security, it is a breakdown. Always test one person who must get in and one who must not."

## Lab

### Part A. Read the card (sitting 1)

**A1. One line, piece by piece.**

```console
$ ls -l notice.txt
-rw-r--r-- 1 ama ama 32 Dec 31 10:43 notice.txt
```

| Piece | Meaning |
|---|---|
| first character: `-` | the kind: `-` a file, `d` a folder, `l` a link |
| the next nine | the card: owner, group, others |
| the number | how many names this file has. Nearly always 1 for a file |
| first name | the owner |
| second name | the group |
| number | the size in bytes |
| date and time | the last change of the content |
| the end | the name |

**A2. The same facts from another command.** `stat` prints everything about a file, and with `-c` only what you ask for. `%A` is the card in letters, `%a` in numbers, `%U` the owner, `%G` the group, `%n` the name:

```console
$ stat -c '%A %a %U %G %n' notice.txt salaries.txt hello.sh
-rw-r--r-- 644 ama ama notice.txt
-rw------- 600 ama ama salaries.txt
-rw-r--r-- 644 ama ama hello.sh
$ stat notice.txt
  File: notice.txt
  Size: 32              Blocks: 8          IO Block: 4096   regular file
Device: 254,0   Inode: 10557106    Links: 1
Access: (0644/-rw-r--r--)  Uid: ( 1000/     ama)   Gid: ( 1000/     ama)
Access: 2026-12-31 10:43:58.313667026 +0000
Modify: 2026-12-31 10:43:58.313667026 +0000
Change: 2026-12-31 10:43:58.314689546 +0000
 Birth: 2026-12-31 10:43:58.313667026 +0000
```

Use `ls -l` to look around, and `stat -c` when you want the number or when a script needs one fact.

**A3. A folder's own card.** `ls -l FOLDER` shows what is *inside*. To see the folder itself, add `-d`:

```console
$ ls -ld /srv/practice /etc /root /tmp
drwxr-xr-x 56 root root 4096 Dec 31 10:43 /etc
drwx------  3 root root 4096 Dec 31 10:05 /root
drwxr-xr-x  2 ama  ama  4096 Dec 31 10:43 /srv/practice
drwxrwxrwt  7 root root  140 Dec 31 10:43 /tmp
```

`/root` ends in `---`: closed to others. `/tmp` ends in `t`: something special, which you will meet in part E.

**A4. Real files, and why they are as they are.**

```console
$ ls -l /etc/passwd /etc/shadow /usr/bin/ls
-rw-r--r-- 1 root root     1209 Dec 31 10:43 /etc/passwd
-rw-r----- 1 root shadow    647 Dec 31 10:43 /etc/shadow
-rwxr-xr-x 1 root root   142312 Apr  5  2024 /usr/bin/ls
```

Read them aloud. `/etc/passwd` lists all accounts, and every program needs to look up names in it, so everybody may read it. It holds no passwords, in spite of its name. Those are in `/etc/shadow`, in a scrambled form, and there the others have nothing. `/usr/bin/ls` is a program: everybody may run it, only `root` may replace it.

**A5. Try to open the closed one.** Then look for the reason in the card:

```console
$ cat /etc/shadow   # fails
cat: /etc/shadow: Permission denied
$ sudo head -1 /etc/shadow
root:*:20818:0:99999:7:::
```

**Try it yourself, round 1.** Write the answers on paper before you look.

1. Turn into numbers: `rw-------`, `rwxr-xr-x`, `rw-rw-r--`, `r--r-----`.
2. Turn into letters: `755`, `640`, `711`, `444`.
3. A file shows `-rw-r----- 1 hawa finance`. What may Hawa do? A member of `finance`? Sahr, who is in neither?
4. What kind of thing is `drwxr-x---`?
5. Which command shows the number of `/etc/hosts`, and what is it?

**Answers.** 1: 600, 755, 664, 440. 2: `rwxr-xr-x`, `rw-r-----`, `rwx--x--x`, `r--r--r--`. 3: Hawa reads and writes; a member of finance reads; Sahr gets nothing. 4: a folder. The owner may do everything, the group may list and enter, others nothing. 5:

```console
$ stat -c %a /etc/hosts
644
```

### Part B. Change the card

The command is `chmod`, "change mode". Only the owner of a file, or the administrator, may use it.

**B1. With letters.** Say **who** (`u`, `g`, `o`, or `a` for all), then `+` to add, `-` to remove or `=` to set exactly, then **what**:

```console
$ ls -l hello.sh
-rw-r--r-- 1 ama ama 48 Dec 31 10:43 hello.sh
$ ./hello.sh   # fails
-bash: ./hello.sh: Permission denied
$ chmod u+x hello.sh
$ ls -l hello.sh
-rwxr--r-- 1 ama ama 48 Dec 31 10:43 hello.sh
$ ./hello.sh
Hello from a program
```

The program refused to run because nobody had `x`. After `u+x` the owner has it. Now you can start it by its name. `./` means "in this folder": Linux does not look for programs here by itself.

```console
$ sudo -u hawa ./hello.sh   # fails
sudo: unable to execute ./hello.sh: Permission denied
$ chmod a+x hello.sh
$ sudo -u hawa ./hello.sh
Hello from a program
$ chmod g+w,o= notice.txt
$ ls -l notice.txt hello.sh
-rwxr-xr-x 1 ama ama 48 Dec 31 10:43 hello.sh
-rw-rw---- 1 ama ama 32 Dec 31 10:43 notice.txt
```

`o=` with nothing after it means "others: exactly nothing". Several changes are separated by commas, without spaces.

**B2. With numbers.** A number sets all nine characters at once:

```console
$ chmod 644 notice.txt
$ stat -c '%a %A' notice.txt
644 -rw-r--r--
$ chmod 640 notice.txt
$ stat -c '%a %A' notice.txt
640 -rw-r-----
```

**B3. Which way, and when?**

| Way | Example | Best when | Danger |
|---|---|---|---|
| letters with `+` or `-` | `chmod g+r file` | you want to change **one** thing and leave the rest | you do not know the final result until you look |
| letters with `=` | `chmod u=rw,g=r,o= file` | you want an exact result that reads like a sentence | longer to type |
| numbers | `chmod 640 file` | you want an exact result, quickly; in scripts and documents | one wrong digit is easy to miss |

The last two do exactly the same. Prove it:

```console
$ chmod u=rw,g=r,o= notice.txt; stat -c %a notice.txt
640
$ chmod 640 notice.txt; stat -c %a notice.txt
640
```

There is a further way for "the same as that file there":

```console
$ chmod --reference=notice.txt salaries.txt
$ stat -c '%a %n' notice.txt salaries.txt
640 notice.txt
640 salaries.txt
$ chmod 600 salaries.txt
```

**B4. The owner who locks herself out.** Remember "stops at the first yes":

```console
$ chmod 044 notice.txt
$ ls -l notice.txt
----r--r-- 1 ama ama 32 Dec 31 10:43 notice.txt
$ cat notice.txt   # fails
cat: notice.txt: Permission denied
$ sudo -u sahr cat notice.txt
The office is closed on Monday.
```

The owner is refused and a stranger may read. It looks mad, and it follows from the rule exactly: Ama is the owner, so only the first line counts for her, and it says nothing. She is still the owner, so she may repair it:

```console
$ chmod 644 notice.txt
$ cat notice.txt
The office is closed on Monday.
```

**Try it yourself, round 2.** Create `diary.txt`, `poster.txt` and `tool.sh` with any content. Then set, and prove each with `stat` **and** by trying as Hawa:

1. `diary.txt`: only you, read and write. Use numbers.
2. `poster.txt`: you read and write, all others only read. Use letters with `=`.
3. `tool.sh`: everybody may read and run it, only you may change it. Use numbers.
4. Take the right to read `poster.txt` away from others only, with the shortest command.

**One good answer:**

```console
$ echo "My diary" > diary.txt; echo "Party on Friday" > poster.txt; printf '%s\n' '#!/usr/bin/env bash' 'date +%A' > tool.sh
$ chmod 600 diary.txt
$ chmod u=rw,go=r poster.txt
$ chmod 755 tool.sh
$ stat -c '%a %n' diary.txt poster.txt tool.sh
600 diary.txt
644 poster.txt
755 tool.sh
$ sudo -u hawa cat diary.txt   # fails
cat: diary.txt: Permission denied
$ sudo -u hawa cat poster.txt
Party on Friday
$ sudo -u hawa ./tool.sh
Thursday
$ chmod o-r poster.txt
$ sudo -u hawa cat poster.txt   # fails
cat: poster.txt: Permission denied
```

*A good place to stop.*

### Part C. Folders are different (sitting 2)

A folder is a list of names. That is all. Hold on to this sentence, and the three letters become clear: `r` lets you read the list, `w` lets you change the list, `x` lets you walk through to the things behind the names.

**C1. Four experiments.** We change only the last digit, the one for others, and look through Hawa's eyes:

```console
$ mkdir room
$ echo "a letter" > room/letter.txt
$ chmod 755 room; chmod 644 room/letter.txt
$ sudo -u hawa ls room
letter.txt
$ sudo -u hawa cat room/letter.txt
a letter
```

With 5, `r-x`, she can do both. Now only `r`:

```console
$ chmod 754 room
$ sudo -u hawa ls -l room   # fails
ls: cannot access 'room/letter.txt': Permission denied
total 0
-????????? ? ? ? ?            ? letter.txt
$ sudo -u hawa cat room/letter.txt   # fails
cat: room/letter.txt: Permission denied
```

She sees the name, and question marks in place of everything else, because `ls` could read the list but could not go to the file to learn more about it. And she cannot open the letter. **`r` without `x` on a folder is nearly useless.** Now only `x`:

```console
$ chmod 751 room
$ sudo -u hawa ls room   # fails
ls: cannot open directory 'room': Permission denied
$ sudo -u hawa cat room/letter.txt
a letter
```

The opposite. She cannot see what is in the room, but if she **knows** the name, she gets it. This is a dark room that you may walk through. And nothing at all:

```console
$ chmod 750 room
$ sudo -u hawa cat room/letter.txt   # fails
cat: room/letter.txt: Permission denied
$ sudo stat -c '%a %n' room/letter.txt
644 room/letter.txt
```

The letter itself is still `644`, readable for all. It does not help her. The door is closed.

Write this table in your notes from what you saw:

| Others have | List the names | Open a file whose name you know |
|---|---|---|
| `r-x` (5) | yes | yes |
| `r--` (4) | names only, with errors | no |
| `--x` (1) | no | yes |
| `---` (0) | no | no |

**C2. Who may delete a file?** Most people answer: whoever may write to the file. Test it. We make a file that is read-only for everybody, and a folder in which Hawa may write:

```console
$ mkdir board
$ echo "Do not remove" > board/important.txt
$ chmod 444 board/important.txt
$ chmod 777 board
$ sudo -u hawa sh -c 'echo changed >> board/important.txt'   # fails
sh: 1: cannot create board/important.txt: Permission denied
$ sudo -u hawa rm -f board/important.txt
$ ls -A board | wc -l
0
```

She could not change one letter of it, and yet she could delete it. **Deleting changes the folder's list, not the file.** So the right to delete comes from `w` on the *folder*. This is why a folder with `777` is dangerous even when every file in it is protected.

**C3. Find the closed door.** Here is Hawa's report from the ticket. We build the situation:

```console
$ mkdir -p finance/2026/december
$ echo "Income 84 000" > finance/2026/december/report.txt
$ chmod 755 finance finance/2026/december
$ chmod 700 finance/2026
$ chmod 644 finance/2026/december/report.txt
$ sudo -u hawa cat finance/2026/december/report.txt   # fails
cat: finance/2026/december/report.txt: Permission denied
$ ls -l finance/2026/december/report.txt
-rw-r--r-- 1 ama ama 14 Dec 31 10:43 finance/2026/december/report.txt
```

The file is readable for everybody, and Hawa is refused. A beginner now sets the file to `777`, and it still does not work. You look at the **whole path**. `namei -l` prints the card of every door from the root to the file:

```console
$ namei -l /srv/practice/finance/2026/december/report.txt
f: /srv/practice/finance/2026/december/report.txt
drwxr-xr-x root root /
drwxr-xr-x root root srv
drwxr-xr-x ama  ama  practice
drwxr-xr-x ama  ama  finance
drwx------ ama  ama  2026
drwxr-xr-x ama  ama  december
-rw-r--r-- ama  ama  report.txt
```

Go down the list and look at the last three characters of each folder. One line has no `x` there: `2026`. That is the closed door. Open that one, and nothing else:

```console
$ chmod 755 finance/2026
$ sudo -u hawa cat finance/2026/december/report.txt
Income 84 000
```

**C4. Many files at once, and the famous disaster.** `-R` works through a whole tree. Watch what an impatient colleague does:

```console
$ mkdir -p site/images
$ echo "<h1>KFL</h1>" > site/index.html
$ echo "picture" > site/images/logo.txt
$ chmod -R 777 site
$ find site -printf '%m %y %p\n'
777 d site
777 d site/images
777 f site/images/logo.txt
777 f site/index.html
```

`find -printf` prints the mode, the kind and the path. Now everybody may change the website, and every text file is marked as a program. How do we repair it? One number for everything does not work: folders need `x`, files must not have it. So we treat them separately:

```console
$ find site -type d -exec chmod 755 {} +
$ find site -type f -exec chmod 644 {} +
$ find site -printf '%m %y %p\n'
755 d site
755 d site/images
644 f site/images/logo.txt
644 f site/index.html
```

`-type d` finds the folders, `-type f` the files. `{}` stands for what was found.

**The same in another way.** A capital `X` means "`x` only for folders, and for files that are already programs":

```console
$ chmod -R 777 site
$ chmod -R a-x,u=rwX,go=rX site
$ find site -printf '%m %y %p\n'
755 d site
755 d site/images
644 f site/images/logo.txt
644 f site/index.html
```

First `a-x` takes `x` from everything, then `X` gives it back to the folders alone. The first way is clearer, the second shorter. Use the one that you can explain.

**Never do this:** `sudo chmod -R 777 /` or the same on `/etc` or `/usr`. The machine stops working: `sudo` and SSH refuse to run when their files are open to everybody, and there is no undo.

**Try it yourself, round 3.**

1. Create `post/in/letter.txt`. Hawa must be able to read the letter if she knows its name, but she must not see what else is in `in`.
2. Close `post` completely for others. Show with `namei -l` where she is stopped.
3. Create a tree `shop` with two folders and two files, spoil it with `chmod -R 777`, and repair it so that others have nothing at all, and you have what you need.

**One good answer:**

```console
$ mkdir -p post/in; echo "Dear Hawa" > post/in/letter.txt; chmod 755 post; chmod 711 post/in; chmod 644 post/in/letter.txt
$ sudo -u hawa cat post/in/letter.txt
Dear Hawa
$ sudo -u hawa ls post/in   # fails
ls: cannot open directory 'post/in': Permission denied
$ chmod 700 post
$ namei -l /srv/practice/post/in/letter.txt | tail -3
drwx------ ama  ama  post
drwx--x--x ama  ama  in
-rw-r--r-- ama  ama  letter.txt
$ mkdir -p shop/a shop/b; echo 1 > shop/a/one; echo 2 > shop/b/two; chmod -R 777 shop
$ find shop -type d -exec chmod 700 {} +
$ find shop -type f -exec chmod 600 {} +
$ find shop -printf '%m %y %p\n'
700 d shop
700 d shop/b
600 f shop/b/two
700 d shop/a
600 f shop/a/one
```

*A good place to stop.*

### Part D. Owner and group (sitting 3)

**D1. Give a file to somebody else.** `chown` changes the owner, `chgrp` the group. Only the administrator may give files away. Otherwise you could fill the disk in somebody else's name:

```console
$ echo "Budget 2027" > budget.txt
$ chown hawa budget.txt   # fails
chown: changing ownership of 'budget.txt': Operation not permitted
$ sudo chown hawa budget.txt
$ ls -l budget.txt
-rw-rw-r-- 1 hawa ama 12 Dec 31 10:43 budget.txt
$ sudo chown hawa:hawa budget.txt
$ sudo chown :ama budget.txt
$ ls -l budget.txt
-rw-rw-r-- 1 hawa ama 12 Dec 31 10:43 budget.txt
```

| Command | Changes |
|---|---|
| `chown hawa FILE` | the owner |
| `chown hawa:finance FILE` | owner and group |
| `chown :finance FILE` or `chgrp finance FILE` | only the group |
| `chown -R hawa:finance FOLDER` | everything in the tree |

**D2. A group makes a team.** We create the group `payroll` for the people who work on the salaries. At first that is only Hawa:

```console
$ sudo groupadd payroll
$ sudo usermod -aG payroll hawa
$ id hawa
uid=1001(hawa) gid=1001(hawa) groups=1001(hawa),1003(payroll)
$ sudo chown ama:payroll salaries.txt
$ chmod 640 salaries.txt
$ ls -l salaries.txt
-rw-r----- 1 ama payroll 31 Dec 31 10:43 salaries.txt
$ sudo -u hawa cat salaries.txt
Ama 4200, Hawa 5100, Sahr 3900
$ sudo -u sahr cat salaries.txt   # fails
cat: salaries.txt: Permission denied
```

This is the solution to the ticket. Ama writes, the team reads, all others get nothing. Tomorrow a new person joins the team: you add her to the group and touch no file at all.

**D3. A shared folder, first try.** Now two people must *work* in the same folder. Sahr joins:

```console
$ sudo usermod -aG payroll sahr
$ sudo mkdir payteam
$ sudo chown root:payroll payteam
$ sudo chmod 770 payteam
$ sudo -u hawa sh -c 'umask 0022; echo "january" > payteam/january.txt'
$ sudo ls -l payteam
total 4
-rw-r--r-- 1 hawa hawa 8 Dec 31 10:43 january.txt
$ sudo -u sahr sh -c 'echo "checked by Sahr" >> payteam/january.txt'   # fails
sh: 1: cannot create payteam/january.txt: Permission denied
```

(`umask` is explained in D5.) Both are in the team, both may enter, and still Sahr cannot write in Hawa's file. Look at the group of `january.txt`: it is `hawa`, not `payroll`. A new file gets the group of the person who makes it. So the folder is shared, but the files are not.

**D4. The second try: the setgid bit.** One extra bit on the folder says: *whatever is created in here belongs to my group*. It is written as `g+s`, or as a **2** in front of the number:

```console
$ sudo chmod 2770 payteam
$ ls -ld payteam
drwxrws--- 2 root payroll 4096 Dec 31 10:43 payteam
$ sudo -u hawa sh -c 'umask 0022; echo "february" > payteam/february.txt'
$ sudo ls -l payteam
total 8
-rw-r--r-- 1 hawa payroll 9 Dec 31 10:43 february.txt
-rw-r--r-- 1 hawa hawa    8 Dec 31 10:43 january.txt
```

The `s` in place of the group's `x` shows the bit. `february.txt` now belongs to `payroll`. The old file keeps its old group, so repair it once:

```console
$ sudo chgrp payroll payteam/january.txt
```

**D5. The third piece: umask.** `february.txt` has the right group, but the group may only *read* it. That comes from the **umask** of the person who made it. The umask is a list of what is taken away from every new file:

```console
$ umask
0002
```

You may see `0002` or `0022`. New files start with `666` and new folders with `777`. Then the umask is taken away:

| umask | New file | New folder | Who can do what |
|---|---|---|---|
| `0002` | `664` | `775` | the group may write, others read |
| `0022` | `644` | `755` | only the owner writes, others read |
| `0027` | `640` | `750` | the group reads, others nothing |
| `0077` | `600` | `700` | only the owner |

Prove it:

```console
$ (umask 0022; touch u22; umask 0027; touch u27; umask 0077; touch u77; umask 0002; touch u02)
$ stat -c '%a %n' u02 u22 u27 u77
664 u02
644 u22
640 u27
600 u77
$ rm u02 u22 u27 u77
```

The round brackets start a second shell, so that your own umask does not change. Now the complete team folder, with a umask that lets the group write:

```console
$ sudo -u hawa sh -c 'umask 0002; echo "march" > payteam/march.txt'
$ sudo -u sahr sh -c 'echo "checked by Sahr" >> payteam/march.txt'
$ sudo cat payteam/march.txt
march
checked by Sahr
$ sudo ls -l payteam
total 12
-rw-r--r-- 1 hawa payroll  9 Dec 31 10:43 february.txt
-rw-r--r-- 1 hawa payroll  8 Dec 31 10:43 january.txt
-rw-rw-r-- 1 hawa payroll 22 Dec 31 10:43 march.txt
```

To set it for good, a person writes `umask 0002` at the end of the file `~/.profile`.

So a team folder has three parts, and if one is missing it fails in a confusing way:

| Part | Command | Without it |
|---|---|---|
| the group owns the folder | `chown root:payroll`, `chmod 770` | the team cannot enter |
| setgid | `chmod g+s` | new files belong to the person's own group |
| umask `0002` | in `~/.profile` | the others can read, but not change |

**D6. The same goal in a second way: ACL.** The third part depends on every person, and people forget. There is a better tool for shared folders, the **access control list**. It lets a card have more than three lines, and it can give a folder **default** lines for everything new.

```console
$ sudo apt-get install -y acl > /dev/null 2>&1; command -v setfacl
/usr/bin/setfacl
$ sudo mkdir aclteam
$ sudo chown root:payroll aclteam
$ sudo chmod 2770 aclteam
$ sudo setfacl -d -m g:payroll:rwX aclteam
$ sudo getfacl aclteam
# file: aclteam
# owner: root
# group: payroll
# flags: -s-
user::rwx
group::rwx
other::---
default:user::rwx
default:group::rwx
default:group:payroll:rwx
default:mask::rwx
default:other::---

$ sudo -u hawa sh -c 'umask 0022; echo "april" > aclteam/april.txt'
$ sudo -u sahr sh -c 'echo "checked by Sahr" >> aclteam/april.txt'
$ sudo ls -l aclteam
total 4
-rw-rw----+ 1 hawa payroll 22 Dec 31 10:43 april.txt
```

`-m` means modify, `-d` default, and `g:payroll:rwX` is the new line. Hawa's umask was the strict one, and Sahr can write all the same: the folder decides, not the person. The `+` at the end of the card in `ls -l` tells you that there is more to see with `getfacl`.

An ACL can also let in **one single person** without a group. Give Sahr, and only Sahr, the right to read `budget.txt`, then take it back:

```console
$ sudo chmod 600 budget.txt
$ sudo -u sahr cat budget.txt   # fails
cat: budget.txt: Permission denied
$ sudo setfacl -m u:sahr:r budget.txt
$ sudo -u sahr cat budget.txt
Budget 2027
$ getfacl budget.txt
# file: budget.txt
# owner: hawa
# group: ama
user::rw-
user:sahr:r--
group::---
mask::r--
other::---

$ sudo setfacl -b budget.txt
$ sudo -u sahr cat budget.txt   # fails
cat: budget.txt: Permission denied
```

| Way | Best when | Danger |
|---|---|---|
| owner, group, others | nearly always. Everybody understands it at a glance | only one group |
| setgid folder and umask | a team in which each person is set up properly | one person with the wrong umask |
| default ACL | a team folder that must work without care; two groups with different rights | easy to overlook: look for the `+` |

**Try it yourself, round 4.** The team `events` is Hawa and you. Sahr is not in it. Build the folder `/srv/practice/events` in which both can change each other's files, and into which Sahr cannot look. Use the second way, the default ACL. Prove it as Hawa and as Sahr. (For yourself, test with `sudo -u YOURNAME`: your own window does not know yet that you joined a group. The next lesson explains why.)

**One good answer:**

```console
$ sudo groupadd events
$ sudo usermod -aG events hawa; sudo usermod -aG events ama
$ sudo mkdir events
$ sudo chown root:events events
$ sudo chmod 2770 events
$ sudo setfacl -d -m g:events:rwX events
$ sudo -u hawa sh -c 'echo "hall booked" > events/plan.txt'
$ sudo -u ama sh -c 'echo "music booked" >> events/plan.txt'
$ sudo -u hawa cat events/plan.txt
hall booked
music booked
$ sudo -u sahr ls events   # fails
ls: cannot open directory 'events': Permission denied
```

*A good place to stop.*

### Part E. The three special bits (sitting 4)

You have met one of them. All three stand in the fourth digit, in front of the others:

| Bit | Number | Seen as | On a file | On a folder |
|---|---|---|---|---|
| setuid | 4000 | `s` in the owner's `x` | runs with the rights of the file's **owner** | nothing |
| setgid | 2000 | `s` in the group's `x` | runs with the rights of the file's **group** | new files get the folder's group |
| sticky | 1000 | `t` in the others' `x` | nothing today | only the owner of a file (or of the folder) may delete it |

**E1. Sticky: the cure for part C2.** Everybody may write in `/tmp`, so everybody could delete everybody's files. The `t` prevents it:

```console
$ stat -c '%a %A %n' /tmp
1777 drwxrwxrwt /tmp
$ mkdir box
$ chmod 1777 box
$ sudo -u hawa sh -c 'echo "Hawa was here" > box/hawa.txt'
$ sudo -u sahr rm -f box/hawa.txt   # fails
rm: cannot remove 'box/hawa.txt': Operation not permitted
$ sudo -u hawa rm -f box/hawa.txt
$ ls -A box | wc -l
0
```

**E2. Setuid: how a normal person changes a file that belongs to root.** You may change your own password. It is stored in `/etc/shadow`, which you may not even read. How is that possible?

```console
$ ls -l /usr/bin/passwd /etc/shadow
-rw-r----- 1 root shadow   647 Dec 31 10:43 /etc/shadow
-rwsr-xr-x 1 root root   64152 Apr  9  2024 /usr/bin/passwd
```

The `s` on `passwd` means: whoever starts this program, it runs as its owner, `root`. The program itself takes care that you change only your own password. This is useful and dangerous: a setuid program with a mistake makes everybody an administrator. So you must know which ones exist on a server:

```console
$ sudo find / -xdev -type f -perm -4000 2>/dev/null | sort
/usr/bin/chfn
/usr/bin/chsh
/usr/bin/gpasswd
/usr/bin/mount
/usr/bin/newgrp
/usr/bin/passwd
/usr/bin/su
/usr/bin/sudo
/usr/bin/umount
/usr/lib/dbus-1.0/dbus-daemon-launch-helper
/usr/lib/openssh/ssh-keysign
```

`-xdev` keeps the search on the main disk, and `-perm -4000` means "at least this bit". Every one of these belongs to a normal Ubuntu. Your list may be a little longer. On a real server you save the list, and an extra line one morning is an alarm. Your audit tool will do that.

**E3. Why an unknown setuid program is an alarm.** Somebody who was administrator for one minute can leave a program like this behind and keep the power for ever. See what it means:

```console
$ sudo cp /usr/bin/head innocent
$ sudo chmod 4755 innocent
$ ls -l innocent
-rwsr-xr-x 1 root root 43528 Dec 31 10:43 innocent
$ sudo -u sahr head -1 /etc/shadow   # fails
head: cannot open '/etc/shadow' for reading: Permission denied
$ sudo -u sahr ./innocent -c 20 /etc/shadow; echo
root:*:20818:0:99999
$ sudo rm innocent
```

Sahr has no rights at all, and yet he reads from the file with the passwords. Do this only on your own practice machine, and remove it at once, as we did.

### Part F. Break it and repair it: the key that is too open

Programs that care about security check permissions themselves. The most common case is the SSH key. Make a key for practice and allow it on your own machine:

```console
$ sudo systemctl start ssh
$ mkdir -p ~/.ssh && chmod 700 ~/.ssh
$ ssh-keygen -q -t ed25519 -N "" -C practice -f ~/.ssh/practice_key
$ cat ~/.ssh/practice_key.pub >> ~/.ssh/authorized_keys
$ chmod 600 ~/.ssh/authorized_keys
$ ls -l ~/.ssh
total 12
-rw------- 1 ama ama  90 Dec 31 10:43 authorized_keys
-rw------- 1 ama ama 399 Dec 31 10:43 practice_key
-rw-r--r-- 1 ama ama  90 Dec 31 10:43 practice_key.pub
$ ssh -i ~/.ssh/practice_key -o BatchMode=yes -o StrictHostKeyChecking=accept-new localhost hostname
Warning: Permanently added 'localhost' (ED25519) to the list of known hosts.
kfl-lab01
```

The key without `.pub` is private, `600`. The one with `.pub` may be seen by all. It works: `localhost` answered with its name. **Now break it**, as somebody does who copies keys from a USB stick:

```console
$ chmod 644 ~/.ssh/practice_key
$ ssh -i ~/.ssh/practice_key -o BatchMode=yes localhost hostname   # fails
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
@         WARNING: UNPROTECTED PRIVATE KEY FILE!          @
@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@
Permissions 0644 for '/home/ama/.ssh/practice_key' are too open.
It is required that your private key files are NOT accessible by others.
This private key will be ignored.
Load key "/home/ama/.ssh/practice_key": bad permissions
ama@localhost: Permission denied (publickey,password).
```

Read the message: it names the mode, the file and the reason, and the last line says only `Permission denied`. A beginner reads only that last line and looks for the fault on the server for an hour. **Repair:**

```console
$ chmod 600 ~/.ssh/practice_key
$ ssh -i ~/.ssh/practice_key -o BatchMode=yes localhost hostname
kfl-lab01
```

**Now the fault on the other side.** The server also checks: if others could write in your home folder, they could add their own key. It refuses, and this time it tells the visitor nothing:

```console
$ stat -c '%a %n' ~
750 /home/ama
$ chmod 777 ~
$ ssh -i ~/.ssh/practice_key -o BatchMode=yes localhost hostname   # fails
ama@localhost: Permission denied (publickey,password).
$ sudo journalctl -u ssh --no-pager -n 20 -o cat | grep -i "ownership" | tail -1
Authentication refused: bad ownership or modes for directory /home/ama
$ chmod 750 ~
$ ssh -i ~/.ssh/practice_key -o BatchMode=yes localhost hostname
kfl-lab01
```

The reason stood in the server's log: *bad ownership or modes*. When a refusal has no explanation, read the log of the side that refused.

Remove the practice key:

```console
$ sed -i '/ practice$/d' ~/.ssh/authorized_keys
$ rm ~/.ssh/practice_key ~/.ssh/practice_key.pub
```

*A good place to stop.*

### Part G. Project 1: `who-can.sh` (sitting 5)

In part C you looked for the closed door by eye. Now build the tool that answers Hawa in one second: *why can this person not open this file?*

**Step 1: list the doors.** `dirname` gives the folder that something is in. If we repeat it until we reach `/`, we have all the doors:

```console
$ mkdir -p ~/lil/linux/w02/permissions && cd ~/lil/linux/w02/permissions
$ dirname /srv/practice/finance/2026/december/report.txt
/srv/practice/finance/2026/december
$ f=/srv/practice/finance; while [ "$f" != "/" ]; do f=$(dirname "$f"); echo "$f"; done
/srv/practice
/srv
/
```

**Step 2: ask as another person.** The program `test` checks one thing and answers only with its exit status, 0 for yes. `runuser -u NAME` runs a command as that person. It is like `sudo -u`, made for scripts that already run as administrator:

```console
$ sudo runuser -u hawa -- test -r /srv/practice/salaries.txt; echo $?
0
$ sudo runuser -u hawa -- test -w /srv/practice/salaries.txt; echo $?
1
```

We do not work out the answer ourselves from the nine letters. We let Linux decide, so that groups and ACLs are always counted correctly. **Asking the system is better than imitating it.**

**Step 3: the finished tool.**

Save this as `who-can.sh`:

```bash
#!/usr/bin/env bash
# file: who-can.sh
# Explains what a person can do with a file, and if the way there is closed, which folder closes it.
# Usage: sudo bash who-can.sh PERSON PATH
# Exit status: 0 the person can reach it, 1 cannot, 2 wrong use
person=${1:-}
path=${2:-}

stop() { echo "$1" >&2; exit 2; }
[ -n "$person" ] && [ -n "$path" ] || stop "Usage: sudo bash who-can.sh PERSON PATH"
[ "$(id -u)" -eq 0 ]               || stop "Run it with sudo, so that it can ask as another person."
id "$person" > /dev/null 2>&1      || stop "There is no person called $person here."
[ -e "$path" ]                     || stop "$path does not exist."

can() { runuser -u "$person" -- test "$1" "$2"; }      # can -r FILE, can -w FILE, can -x FILE
path=$(realpath -s -- "$path")                         # the full path, from the root

doors=()                                               # every folder on the way, the root first
f=$path
while [ "$f" != "/" ]; do
  f=$(dirname "$f")
  doors=("$f" "${doors[@]}")
done

echo "Can $person reach $path?"
for door in "${doors[@]}"; do
  if can -x "$door"; then
    echo "  open    $door"
  else
    echo "  CLOSED  $door"
    echo
    echo "The way ends here:  $(stat -c '%A  owner %U, group %G' "$door")"
    echo "$person needs x on this folder."
    exit 1
  fi
done

owner=$(stat -c %U "$path")
group=$(stat -c %G "$path")
if [ "$person" = "$owner" ]; then
  place="the owner"
elif id -nG "$person" | tr ' ' '\n' | grep -qx -- "$group"; then
  place="a member of the group $group"
else
  place="one of the others"
fi

echo
echo "The card:   $(stat -c '%A (%a)  owner %U, group %G' "$path")"
echo "$person is $place."
for what in "-r read" "-w write" "-x run-or-enter"; do
  read -r option word <<< "$what"
  if can "$option" "$path"; then echo "  yes  $word"; else echo "  no   $word"; fi
done
if getfacl -cp "$path" 2>/dev/null | grep -qE '^(user|group):[^:]+:'; then
  echo "There are extra lines on this card: getfacl $path"
fi
exit 0
```

New pieces:

| Piece | What it does |
|---|---|
| `[ A ] \|\| stop "..."` | if the check fails, print the message and end |
| `doors=()` | an empty list |
| `doors=("$f" "${doors[@]}")` | puts a new item in front of the list |
| `"${doors[@]}"` | all items of the list, each one whole, even with spaces |
| `realpath -s` | makes `../a` into a full path |
| `grep -qx` | silent, and only when the **whole** line matches |
| `read -r a b <<< "x y"` | splits a text into words: `a` becomes x, `b` becomes y |

**Test it with cases whose answer you know.** One open way, one person outside the group, one closed way, and the wrong uses:

```console
$ sudo bash who-can.sh hawa /srv/practice/salaries.txt
Can hawa reach /srv/practice/salaries.txt?
  open    /
  open    /srv
  open    /srv/practice

The card:   -rw-r----- (640)  owner ama, group payroll
hawa is a member of the group payroll.
  yes  read
  no   write
  no   run-or-enter
$ sudo gpasswd -d sahr payroll
Removing user sahr from group payroll
$ sudo bash who-can.sh sahr /srv/practice/salaries.txt
Can sahr reach /srv/practice/salaries.txt?
  open    /
  open    /srv
  open    /srv/practice

The card:   -rw-r----- (640)  owner ama, group payroll
sahr is one of the others.
  no   read
  no   write
  no   run-or-enter
$ sudo bash who-can.sh sahr /srv/practice/payteam/march.txt   # fails
Can sahr reach /srv/practice/payteam/march.txt?
  open    /
  open    /srv
  open    /srv/practice
  CLOSED  /srv/practice/payteam

The way ends here:  drwxrws---  owner root, group payroll
sahr needs x on this folder.
$ sudo bash who-can.sh fatu /etc/hosts   # fails
There is no person called fatu here.
$ sudo bash who-can.sh hawa /no/such/file   # fails
/no/such/file does not exist.
$ bash who-can.sh hawa /etc/hosts   # fails
Run it with sudo, so that it can ask as another person.
```

Now Hawa's report. Close the door again, and let the tool find it:

```console
$ chmod 700 /srv/practice/finance/2026
$ sudo bash who-can.sh hawa /srv/practice/finance/2026/december/report.txt   # fails
Can hawa reach /srv/practice/finance/2026/december/report.txt?
  open    /
  open    /srv
  open    /srv/practice
  open    /srv/practice/finance
  CLOSED  /srv/practice/finance/2026

The way ends here:  drwx------  owner ama, group ama
hawa needs x on this folder.
$ chmod 755 /srv/practice/finance/2026
```

**Let another program read your code.** `shellcheck` knows hundreds of shell mistakes. No message means that it found none:

```console
$ shellcheck -e SC2015 who-can.sh && echo "no problems found"
no problems found
```

`-e SC2015` switches one advice off: it warns that `A && B || C` is not the same as "if A then B else C". It is right in general. Here we want exactly "if A or B is false, stop".

### Part H. Project 2: `perm-audit.sh`

The first tool answers a question. The second one asks the questions before anybody else does. It looks for five dangers:

| Danger | Why | How to find it |
|---|---|---|
| files that anybody may change | somebody changes a script that root runs | `-type f -perm -0002` |
| folders that anybody may change, without `t` | anybody can delete and replace | `-type d -perm -0002 ! -perm -1000` |
| files that belong to nobody | left behind by a deleted account; the next person with that number inherits them | `-nouser -o -nogroup` |
| private keys that others may read | whoever reads the key **is** that person | content `PRIVATE KEY`, and `-perm /077` |
| setuid programs that are new | a back door, as in part E3 | compare with a saved list |

In `-perm`, the sign matters: `-0002` means "all of these bits", `/077` means "at least one of these bits", and a number without a sign means "exactly this".

**First create the dangers,** so that the tool has something to find. A detector that was never tested on a real case is only a hope:

```console
$ mkdir /srv/practice/bad
$ echo "x" > /srv/practice/bad/open.txt; chmod 666 /srv/practice/bad/open.txt
$ mkdir /srv/practice/bad/openfolder; chmod 777 /srv/practice/bad/openfolder
$ echo "x" > /srv/practice/bad/orphan.txt; sudo chown 4321:4321 /srv/practice/bad/orphan.txt
$ ssh-keygen -q -t ed25519 -N "" -f /srv/practice/bad/server_key; chmod 644 /srv/practice/bad/server_key
$ ls -l /srv/practice/bad
total 20
-rw-rw-rw- 1 ama  ama     2 Dec 31 10:44 open.txt
drwxrwxrwx 2 ama  ama  4096 Dec 31 10:44 openfolder
-rw-rw-r-- 1 4321 4321    2 Dec 31 10:44 orphan.txt
-rw-r--r-- 1 ama  ama   399 Dec 31 10:44 server_key
-rw-r--r-- 1 ama  ama    95 Dec 31 10:44 server_key.pub
```

`orphan.txt` shows a number in place of a name: no account has it.

Save this as `perm-audit.sh`:

```bash
#!/usr/bin/env bash
# file: perm-audit.sh
# Looks for dangerous permissions. Only reads, never changes anything.
# Usage: sudo bash perm-audit.sh [FOLDER ...]        Normal: /etc /home /srv /usr/local
#        sudo bash perm-audit.sh --learn             Saves today's setuid programs as known
# Exit status: 0 nothing found, 1 something found, 2 wrong use
known="$(dirname "$0")/known-setuid.txt"
found=0

if [ "$(id -u)" -ne 0 ]; then echo "Run it with sudo. Otherwise it cannot look everywhere." >&2; exit 2; fi

setuid_now() {                               # every disk, but not the live views /proc and /sys
  find / \( -path /proc -o -path /sys -o -path /mnt/c \) -prune -o -type f -perm /6000 -print 2>/dev/null | LC_ALL=C sort
}

if [ "${1:-}" = "--learn" ]; then
  setuid_now > "$known"
  echo "Saved $(wc -l < "$known") known programs in $known"
  exit 0
fi

places=("$@")
[ ${#places[@]} -eq 0 ] && places=(/etc /home /srv /usr/local)

report() {                                   # report TITLE ADVICE, and the list comes in as input
  local list file
  list=$(cat)
  if [ -z "$list" ]; then echo "ok    $1"; return; fi
  echo "FOUND $1"
  while IFS= read -r file; do echo "        $(stat -c '%a %U:%G' "$file")  $file"; done <<< "$list"
  echo "      What to do: $2"
  found=1
}

echo "Permission audit of $(hostname), $(date '+%Y-%m-%d %H:%M'): ${places[*]}"
echo
report "files that anybody may change" "chmod o-w FILE" \
  < <(find "${places[@]}" -xdev -type f -perm -0002 2>/dev/null)
report "folders that anybody may change" "chmod o-w FOLDER, or chmod +t if everybody must write there" \
  < <(find "${places[@]}" -xdev -type d -perm -0002 ! -perm -1000 2>/dev/null)
report "files that belong to no account" "find out whose they were, then chown" \
  < <(find "${places[@]}" -xdev \( -nouser -o -nogroup \) 2>/dev/null)
report "private keys that others may read" "chmod 600 FILE, and replace the key: it may have been copied" \
  < <(find "${places[@]}" -xdev -type f -size -20k -perm /077 \
        -exec grep -lE -- '^-----BEGIN .*PRIVATE KEY-----' {} + 2>/dev/null)
if [ -f "$known" ]; then
  report "setuid or setgid programs that are new" "dpkg -S FILE names its package. No package? Raise the alarm" \
    < <(setuid_now | LC_ALL=C comm -13 "$known" -)
else
  echo "?     no list of known setuid programs. On a machine you trust: sudo bash $0 --learn"
fi
echo
if [ "$found" -eq 0 ]; then echo "Nothing dangerous found."; else echo "Please look at the FOUND lines."; fi
exit "$found"
```

New pieces:

| Piece | What it does |
|---|---|
| `"$@"` | all words after the script's name |
| `${#places[@]}` | how many items the list has |
| `\` at the end of a line | the command goes on in the next line |
| `find / \( -path A -o -path B \) -prune -o ... -print` | search everywhere, but do not go into A and B |
| `< <(command)` | gives the output of a command to a function as its input |
| `comm -13 A B` | lines that are only in B. Both must be sorted |
| `while IFS= read -r file` | one line after the other, with spaces kept |

Why is there no `-xdev` in `setuid_now`? Because it would skip every other disk, and `/tmp` is often one. A back door lies exactly where nobody looks. `/mnt/c` is the Windows disk in WSL, which has no Linux permissions.

Why `< <( )` and not a simple `|`? With a pipe, the function would run in a second shell, and `found=1` would be forgotten there. Everybody makes this mistake once. See it in small:

```console
$ n=0; echo hello | while read -r x; do n=1; done; echo "with a pipe: $n"
with a pipe: 0
$ n=0; while read -r x; do n=1; done < <(echo hello); echo "without: $n"
without: 1
```

**Test: teach it, audit, add a back door, audit again.**

```console
$ sudo bash perm-audit.sh --learn
Saved 18 known programs in ./known-setuid.txt
$ sudo bash perm-audit.sh /srv   # fails
Permission audit of kfl-lab01, 2026-12-31 10:44: /srv

FOUND files that anybody may change
        666 ama:ama  /srv/practice/bad/open.txt
      What to do: chmod o-w FILE
FOUND folders that anybody may change
        777 ama:ama  /srv/practice/bad/openfolder
        777 ama:ama  /srv/practice/board
      What to do: chmod o-w FOLDER, or chmod +t if everybody must write there
FOUND files that belong to no account
        664 UNKNOWN:UNKNOWN  /srv/practice/bad/orphan.txt
      What to do: find out whose they were, then chown
FOUND private keys that others may read
        644 ama:ama  /srv/practice/bad/server_key
      What to do: chmod 600 FILE, and replace the key: it may have been copied
ok    setuid or setgid programs that are new

Please look at the FOUND lines.
$ sudo cp /usr/bin/head /usr/local/bin/innocent; sudo chmod 4755 /usr/local/bin/innocent
$ sudo bash perm-audit.sh /usr/local   # fails
Permission audit of kfl-lab01, 2026-12-31 10:44: /usr/local

ok    files that anybody may change
ok    folders that anybody may change
ok    files that belong to no account
ok    private keys that others may read
FOUND setuid or setgid programs that are new
        4755 root:root  /usr/local/bin/innocent
      What to do: dpkg -S FILE names its package. No package? Raise the alarm

Please look at the FOUND lines.
$ sudo rm /usr/local/bin/innocent
```

All five kinds were found: four in the first run, the back door in the second. **Now repair what was found,** line by line, with the advice from the report, and run it again:

```console
$ chmod o-w /srv/practice/bad/open.txt /srv/practice/bad/openfolder
$ sudo chown ama:ama /srv/practice/bad/orphan.txt
$ chmod 600 /srv/practice/bad/server_key
$ sudo bash perm-audit.sh /srv   # fails
Permission audit of kfl-lab01, 2026-12-31 10:44: /srv

ok    files that anybody may change
FOUND folders that anybody may change
        777 ama:ama  /srv/practice/board
      What to do: chmod o-w FOLDER, or chmod +t if everybody must write there
ok    files that belong to no account
ok    private keys that others may read
ok    setuid or setgid programs that are new

Please look at the FOUND lines.
```

Still one! The folder `board` from part C2 has `777`. It stood in the first report as well. Did you notice it? We had forgotten it, and the tool had not:

```console
$ chmod 755 /srv/practice/board
$ sudo bash perm-audit.sh /srv && echo "exit status 0"
Permission audit of kfl-lab01, 2026-12-31 10:44: /srv

ok    files that anybody may change
ok    folders that anybody may change
ok    files that belong to no account
ok    private keys that others may read
ok    setuid or setgid programs that are new

Nothing dangerous found.
exit status 0
$ shellcheck perm-audit.sh && echo "no problems found"
no problems found
```

Run it on the whole normal list too, `sudo bash perm-audit.sh`, and read the result line by line. On a computer that has been in use for years you will often find something.

### Part I. On your own: write the rules

No steps this time. KFL gets a folder `/srv/kfl` with this content, and you decide the permissions:

| Path | Who works with it |
|---|---|
| `/srv/kfl/public/` | the staff all read. Only Ama changes |
| `/srv/kfl/payroll/` | only the group `payroll`, and all of them may change every file |
| `/srv/kfl/dropbox/` | everybody may put a file in. Nobody may delete the files of others |

Create it, write a file `RULES.md` with one line for each folder (owner, group, mode, reason), and prove each rule with one test that must work and one that must fail. **Checklist:** three folders; three lines of reasons; six tests with their results; `perm-audit.sh /srv/kfl` finds nothing. A full solution is at the end of the lesson. Try for at least half an hour before you look.

### Part J. Hand it in

Save this as `README.md`:

```markdown
# Permissions

- `who-can.sh`: why can this person not open this file?
  `sudo bash who-can.sh hawa /srv/practice/salaries.txt`
- `perm-audit.sh`: finds five kinds of dangerous permissions, changes nothing.
  `sudo bash perm-audit.sh --learn` once, then `sudo bash perm-audit.sh`
- `RULES.md`: the permissions of `/srv/kfl`, with reasons and tests

Tested on Ubuntu 24.04. Needs the package `acl`.
```

Finish `RULES.md`. The lines below only show the form of its beginning. Then save everything in Git:

```console
$ sudo chown ama:ama known-setuid.txt
$ printf '%s\n' "# Rules for /srv/kfl" "" "| Folder | Owner | Group | Mode | Reason |" "|---|---|---|---|---|" "| public | ama | ama | 755 | all read, one person changes |" > RULES.md
$ git init -q -b main
$ git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add .
$ git commit -q -m "Tools that explain and check permissions"
$ ls
README.md  RULES.md  known-setuid.txt  perm-audit.sh  who-can.sh
```

Keep Hawa and Sahr. You need them in the next lesson. Remove the practice files:

```console
$ sudo rm -r /srv/practice
$ sudo groupdel events; sudo groupdel payroll
```

## Common mistakes

| What you see or do | Why | What to do |
|---|---|---|
| `chmod 777` "to make it work" | it hides the fault and opens the door to all | `who-can.sh`, then open one thing |
| The file is `644`, and still `Permission denied` | a folder on the way has no `x` | `namei -l PATH` |
| `ls -l FOLDER` shows files, not the folder | you asked for the content | `ls -ld FOLDER` |
| `chmod -R 644 FOLDER`, and now nothing opens | folders lost their `x` | `find -type d ... 755`, `find -type f ... 644` |
| `Operation not permitted` with `chmod` | you are not the owner | `sudo`, or ask the owner |
| Added to a group, and still refused | groups are read when you sign in | sign out and in again |
| Team folder: colleagues cannot change files | setgid or the umask is missing | part D, or a default ACL |
| `./x.sh: Permission denied` | the file has no `x` | `chmod u+x x.sh`, or `bash x.sh` |
| `UNPROTECTED PRIVATE KEY FILE` | others may read your key | `chmod 600 KEY` |
| `chmod 000 file`, and root still reads it | root needs no permission to read | that is normal |
| On a USB stick or `/mnt/c` nothing changes | those disks do not store Linux permissions | work in your home folder |

## Go deeper

**Where is the card kept?** Not in the file and not in the folder, but in the **inode**, the file's entry in the disk's register. The folder only holds names and inode numbers. This is why the same file can have two names in two folders (`ln a b`) and only one card. Change it through one name and look through the other:

```console
$ cd ~; echo "one file" > first; ln first second; chmod 600 first
$ ls -li first second
10554337 -rw------- 2 ama ama 9 Dec 31 10:44 first
10554337 -rw------- 2 ama ama 9 Dec 31 10:44 second
$ rm first second
```

The number in front is the inode. Both names have the same one, and the count behind the card is now 2.

**Why does a script need `r` and a program only `x`?** A program such as `ls` is loaded by the kernel. A script is read by `bash`, and `bash` is an ordinary program that must open the file. Linux also ignores setuid on scripts: it would be too easy to abuse.

**Root is not quite above everything.** Mark a file as unchangeable with `sudo chattr +i FILE`, and even root cannot delete it until somebody types `chattr -i`. `lsattr` shows it. Administrators use it to protect a file from their own mistakes. And systems such as AppArmor, which Ubuntu uses, limit programs even when they run as root. You will meet it in the part about hardening.

**The leading zero.** `umask` prints four digits: the first is for the special bits. In programming languages such as Python and C a number like `644` must be marked as octal, counted in eights: `0o644` in Python, `0644` in C. `chmod(file, 644)` without the mark is a famous mistake: it sets something quite different.

## Check yourself

1. What is `rwxr-x---` in numbers? (concept)
2. Which right do you need on a folder to delete a file in it? (C)
3. A file is `r--r--r--`. May its owner delete it? What does it depend on? (C)
4. Others have `--x` on a folder. What can they do? (C)
5. Hawa is the owner of a file with mode `077`. May she read it? (B)
6. What does the 2 in `2770` do on a folder? (D)
7. New files are `640`. What is the umask? (D)
8. What does the `+` in `-rw-rw----+` tell you? (D)
9. Which command shows the permissions of every folder on a path? (C)
10. Why is an unknown setuid program an alarm? (E)

**Answers.** 1: 750. 2: `w`, and `x` as well, to get there. 3: yes, if they may write in the folder. The mode of the file does not matter. 4: open things whose names they know, but not list them. 5: no. She is the owner, so only the first digit counts. 6: new files get the folder's group. 7: `0027`. 8: there is an ACL, use `getfacl`. 9: `namei -l`. 10: whoever starts it gets the rights of its owner, mostly root.

If you had fewer than eight right, repeat the parts in brackets before the next lesson.

## Your variation

1. **Easy.** Let `who-can.sh` accept several people: `who-can.sh hawa,sahr FILE`. *Hint: `for person in ${1//,/ }`, and turn the `exit` in the loop into `continue`.*
2. **Medium.** Give `perm-audit.sh` a sixth check: home folders that others may enter. *Hint: `find /home -mindepth 1 -maxdepth 1 -type d -perm /007`.*
3. **Hard.** Write `perm-save.sh` and `perm-restore.sh`: the first stores owner, group and mode of a whole tree in a text file, the second puts them back after a `chmod -R` disaster. *Hint: `getfacl -R FOLDER > saved.acl` and `setfacl --restore=saved.acl`. Then try it without those two, with `find -printf` and a `while read` loop.*

## Solution of part I

```console
$ cd ~/lil/linux/w02/permissions
$ sudo groupadd payroll; sudo usermod -aG payroll hawa
$ sudo mkdir -p /srv/kfl/public /srv/kfl/payroll /srv/kfl/dropbox
$ sudo chown ama:ama /srv/kfl/public; sudo chmod 755 /srv/kfl/public
$ sudo chown root:payroll /srv/kfl/payroll; sudo chmod 2770 /srv/kfl/payroll
$ sudo setfacl -d -m g:payroll:rwX /srv/kfl/payroll
$ sudo chmod 1777 /srv/kfl/dropbox
$ stat -c '%a %U:%G %n' /srv/kfl/*
1777 root:root /srv/kfl/dropbox
2770 root:payroll /srv/kfl/payroll
755 ama:ama /srv/kfl/public
```

Six tests, one that must work and one that must fail for each folder:

```console
$ echo "Welcome" > /srv/kfl/public/hello.txt && sudo -u sahr cat /srv/kfl/public/hello.txt
Welcome
$ sudo -u sahr touch /srv/kfl/public/mine.txt   # fails
touch: cannot touch '/srv/kfl/public/mine.txt': Permission denied
$ sudo -u hawa sh -c 'echo "may" > /srv/kfl/payroll/may.txt' && echo "hawa may write"
hawa may write
$ sudo -u sahr ls /srv/kfl/payroll   # fails
ls: cannot open directory '/srv/kfl/payroll': Permission denied
$ sudo -u sahr sh -c 'echo "from Sahr" > /srv/kfl/dropbox/sahr.txt' && echo "sahr may drop a file"
sahr may drop a file
$ sudo -u hawa rm -f /srv/kfl/dropbox/sahr.txt   # fails
rm: cannot remove '/srv/kfl/dropbox/sahr.txt': Operation not permitted
$ sudo bash perm-audit.sh /srv/kfl
Permission audit of kfl-lab01, 2026-12-31 10:44: /srv/kfl

ok    files that anybody may change
ok    folders that anybody may change
ok    files that belong to no account
ok    private keys that others may read
ok    setuid or setgid programs that are new

Nothing dangerous found.
```

`dropbox` is open to everybody, and the audit does not complain, because the `t` makes it safe. That is the difference between `777` and `1777`.

```console
$ sudo rm -r /srv/kfl; sudo groupdel payroll
```

## Quick reference

| I want to | Command |
|---|---|
| see the card, of a folder itself | `ls -l FILE`, `ls -ld FOLDER` |
| see the number | `stat -c '%a %U:%G %n' FILE` |
| see every door on a path | `namei -l PATH` |
| test as another person | `sudo -u hawa cat FILE` |
| set exactly, change one thing | `chmod 640 FILE`, `chmod g+w FILE` |
| repair a tree | `find T -type d -exec chmod 755 {} +` and `find T -type f -exec chmod 644 {} +` |
| change owner and group | `sudo chown hawa:payroll FILE` |
| make a team folder | `chown root:team F; chmod 2770 F; setfacl -d -m g:team:rwX F` |
| let everybody write safely | `chmod 1777 FOLDER` |
| see and remove an ACL | `getfacl FILE`, `setfacl -b FILE` |
| find what is open to all | `find PLACE -xdev -perm -0002 ! -type l` |

## Workplace note

"Permission denied" is one of the most frequent sentences on a Linux server, and `chmod 777` a frequent wrong answer to it. The person who says "wait, let me see which door is closed", and then opens exactly that one, is worth a great deal to a team. You may be asked in an interview what `x` means on a folder. Now you do not only know the answer: you have seen it, and you have written the tool.
