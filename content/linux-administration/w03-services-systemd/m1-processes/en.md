---
id: m1-processes
lang: en
title: "Processes, signals and resource use"
minutes: 420
outcomes:
  - "Find any running program, and say who started it, what started it and what it uses."
  - "Stop a program so that it can save its work, and know when force is right."
  - "Find out in five minutes why a server is slow, full or stuck."
  - "Limit a greedy program so that it cannot harm the others."
  - "Build two finished tools: one that finds trouble among the processes, and one that stops programs politely."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Sorie Kanu
**Subject:** Two hours of sales are gone

On Saturday the till program in the Kenema shop became slow. A colleague had read on the internet that `kill -9` helps. It did: the program was gone at once. So were two hours of sales, because the program keeps them in memory and writes them down when it is closed properly. Nobody had closed it properly.

And the till was not even the culprit. Another program was using the whole processor.

I want you to be the person who looks first. Which program is it? What is it doing? How do I stop it so that it can put its papers in order? And only when it does not answer: how do I use force?

## Before you begin

You need parts 1 and 2 of this book. Work in five sittings of about ninety minutes. Everything happens on your practice machine. We shall make it slow, fill its memory and let programs die on purpose. Nothing here damages it.

```console
$ mkdir -p ~/lil/linux/w03/processes && cd ~/lil/linux/w03/processes
$ sudo apt-get install -y psmisc lsof strace htop > /dev/null 2>&1; command -v pstree lsof strace htop
/usr/bin/pstree
/usr/bin/lsof
/usr/bin/strace
/usr/bin/htop
```

## Concept

### 1. A program and a process

A recipe in a book is not a meal. A meal is what happens when somebody cooks it. In the same way, a **program** is a file on the disk, and a **process** is that program while it runs. Two people can cook from one recipe at the same time, and ten processes can run from one program.

Each process has papers that travel with it:

| Paper | Means | Shown as |
|---|---|---|
| PID | its number. No two living processes have the same | `PID` |
| PPID | the number of its **parent**, the process that started it | `PPID` |
| owner | whose rights it has | `USER` |
| state | what it is doing at this moment | `STAT` or `S` |
| memory | what it really occupies | `RSS`, `RES` |
| processor | how much computing time it uses | `%CPU` |

Every process has a parent, except number 1. That is `systemd`, which the kernel starts first and which starts everything else. So all processes together form a family tree.

### 2. What a process is doing

| Letter | State | In the kitchen | Is it bad? |
|---|---|---|---|
| `R` | running, or ready to run | cooking | no, unless it never ends |
| `S` | sleeping, waits for something | waiting for the water to boil | no. Most processes sleep nearly always |
| `D` | waits for a disk or a network disk, and cannot be disturbed | waiting for a delivery at the locked back door | only if it stays so |
| `T` | stopped, frozen | somebody said "stand still" | somebody did it on purpose |
| `Z` | zombie: finished, but the parent has not taken note | the meal is eaten, the bill lies on the table | one is harmless, hundreds are not |

A beginner sees two hundred processes and thinks the machine must be busy. Look at the letters: nearly all are `S`. A sleeping process costs no computing time at all.

### 3. Signals: how to talk to a process

You cannot open a window and tell a process something. You send it a **signal**, a very short message with a number:

| Signal | Number | Says | What the process does |
|---|---|---|---|
| `TERM` | 15 | "Please finish." | saves its work, closes its files, ends. **It may also ignore it** |
| `INT` | 2 | the same, from the keyboard: Ctrl+C | as above |
| `HUP` | 1 | "Your terminal is gone", or by custom: "Read your settings again" | ends, or reloads |
| `STOP` | 19 | "Freeze." | stands still. Cannot be ignored |
| `CONT` | 18 | "Go on." | goes on |
| `KILL` | 9 | nothing. It is not a message to the process at all | the **kernel** removes it. It never learns about it |

The last line is the whole ticket. With `KILL` the process gets no chance to write down anything. It is like pulling the plug from the wall. Sometimes you must. But you always ask politely first, and give it time to answer.

### 4. Two limits: processor and memory

They behave quite differently, and so does the trouble they cause:

| | Processor | Memory |
|---|---|---|
| When there is too little | everybody waits a little longer. Things get **slow** | there is no "a little". Somebody must **die** |
| Who decides | the kernel gives turns, thousands in a second | the kernel's **OOM killer** ends the biggest user |
| What helps | lower the priority (`nice`), limit, stop | limit, find the leak, buy more |

OOM means "out of memory".

## Watch it done

The machine is slow. Sorie signs in. First he prepares the situation, so that you can follow on your own machine: a program that computes senselessly.

```console
$ yes > /dev/null &
[1] 309
$ sleep 5; uptime
 11:19:20 up 1 min,  0 user,  load average: 2.69, 1.30, 0.49
$ ps -eo pid,ppid,user,stat,pcpu,pmem,etime,comm --sort=-pcpu | head -4
    PID    PPID USER     STAT %CPU %MEM     ELAPSED COMMAND
    312     290 ama      R+    112  0.2       00:00 ps
    309     290 ama      R     101  0.1       00:05 yes
    313     290 ama      S+   36.0  0.1       00:00 head
```

"One line stands out: `yes`, nearly 100 percent of one processor, state `R`. Before I do anything, I ask four questions. **What is it?** The full command line. **Who started it?** The owner and the parent. **How long has it been running?** `ETIME`. **Does anybody need it?**"

```console
$ pid=$(pgrep -x yes); ps -o pid,ppid,user,etime,args -p "$pid"
    PID    PPID USER         ELAPSED COMMAND
    309     290 ama            00:06 yes
$ ps -o pid,args -p "$(ps -o ppid= -p "$pid" | tr -d ' ')"
    PID COMMAND
    290 -bash
```

"The parent is a shell of Ama. I ask her: do you need this? She laughs. So: politely."

```console
$ kill "$pid"
$ sleep 1; pgrep -x yes   # fails
[1]+  Terminated              yes > /dev/null
```

"`kill` without a number sends `TERM`. It is an unhappy name, because it only asks. I check that it is really gone, and I write down what it was. **If the same program is back tomorrow, stopping it was not the solution.**"

## Lab

### Part A. See the processes (sitting 1)

**A1. Three views of the same thing.**

```console
$ ps
    PID TTY          TIME CMD
    290 ttyS0    00:00:01 bash
    322 ttyS0    00:00:00 ps
$ ps -ef | head -5
UID          PID    PPID  C STIME TTY          TIME CMD
root           1       0 11 11:17 ?        00:00:12 /sbin/init
root           2       0  0 11:17 ?        00:00:00 [kthreadd]
root           3       2  0 11:17 ?        00:00:00 [pool_workqueue_release]
root           4       2  0 11:17 ?        00:00:00 [kworker/R-rcu_g]
$ ps -ef | wc -l
88
```

`ps` alone shows only the processes of your own terminal. `-e` means every process, `-f` full lines. The names in square brackets, such as `[kthreadd]`, are parts of the kernel itself. You leave those alone.

**A2. Choose your own columns.** This is the form to learn by heart, because it answers most questions:

```console
$ ps -eo pid,ppid,user,stat,pcpu,rss,etime,comm --sort=-rss | head -6
    PID    PPID USER     STAT %CPU   RSS     ELAPSED COMMAND
    181       1 root     Ss    3.3 15360       01:34 systemd-journal
      1       0 root     Ss   11.2 12248       01:48 systemd
    234       1 systemd+ Ss    3.4  9216       01:23 systemd-network
    244       1 root     S<s   2.9  7936       01:21 systemd-logind
    224       1 root     Ss    4.9  6400       01:26 systemd-udevd
```

| Column | Means |
|---|---|
| `stat` | the state letter; more letters after it are details: `s` leads a session, `+` is in the foreground, `l` has several threads |
| `pcpu` | share of one processor, **as an average since it started** |
| `rss` | real memory in kilobytes |
| `etime` | for how long it has existed |
| `comm` | the short name; `args` shows the full command line |

`--sort=-rss` puts the largest first.

**A3. The family tree.**

```console
$ pstree -p | head -12
systemd(1)-+-agetty(273)
           |-agetty(275)
           |-cron(246)
           |-dbus-daemon(247)
           |-login(274)---bash(290)-+-head(330)
           |                        `-pstree(329)
           |-rsyslogd(256)-+-{rsyslogd}(261)
           |               |-{rsyslogd}(262)
           |               `-{rsyslogd}(265)
           |-systemd-journal(181)
           |-systemd-logind(244)
           |-systemd-network(234)
$ echo "$$"
290
$ pstree -sp $$
systemd(1)───login(274)───bash(290)───pstree(331)
```

`$$` is the PID of the shell that you are sitting in. `pstree -s` shows its ancestors, back to number 1.

**A4. Find by name.** `pgrep` finds numbers, and its options save you from traps:

```console
$ sleep 300 &
[1] 332
$ sleep 400 &
[2] 333
$ pgrep sleep
332
333
$ pgrep -a sleep
332 sleep 300
333 sleep 400
$ pgrep -af "sleep 400"
333 sleep 400
$ pgrep -u ama -c .
3
```

| Option | Means |
|---|---|
| `-a` | show the command line too |
| `-x` | the name must match **exactly** |
| `-f` | search in the whole command line, not only in the name |
| `-u NAME` | only this person's |
| `-c` | only count |

The old way, `ps -ef | grep sleep`, also finds the `grep` itself. That confuses people and has made many scripts fail.

**A5. A look inside: `/proc`.** For every process there is a folder with its number. It is not on the disk. The kernel makes it up when you look:

```console
$ p=$(pgrep -f "sleep 400")
$ ls /proc/$p | head -5
arch_status
attr
autogroup
auxv
cgroup
$ tr '\0' ' ' < /proc/$p/cmdline; echo
sleep 400
$ readlink /proc/$p/cwd /proc/$p/exe
/home/ama/lil/linux/w03/processes
/usr/bin/sleep
$ grep -E "^(State|PPid|VmRSS|Threads)" /proc/$p/status
State:  S (sleeping)
PPid:   290
VmRSS:      1664 kB
Threads:        1
$ kill $p $(pgrep -f "sleep 300")
```

`cwd` is the folder in which it was started, `exe` the program file. `ps`, `top` and `pgrep` read all their wisdom from here. If a strange process has a harmless name, `exe` shows the truth.

**Try it yourself, round 1.**

1. How many processes does root have, and how many do you have?
2. Which process uses the most memory?
3. What is the parent of `cron`?
4. Which program file belongs to PID 1?
5. Start `sleep 500 &` and find its state letter. Why this one?

**Answers.**

```console
$ pgrep -u root -c .; pgrep -u ama -c .
[1]-  Terminated              sleep 300
81
[2]+  Terminated              sleep 400
1
$ ps -eo rss,comm --sort=-rss | head -2
  RSS COMMAND
15360 systemd-journal
$ ps -o ppid= -p "$(pgrep -x cron)"
      1
$ sudo readlink /proc/1/exe
/usr/lib/systemd/systemd
$ sleep 500 & sleep 1; ps -o stat= -p $!; kill $!
[1] 354
S
```

5: `S`. It waits for time to pass and needs no processor for that. `$!` is the PID of the last program that you put into the background.

### Part B. In front, behind, and after you have gone

**B1. Behind your back with `&`.**

```console
$ sleep 200 &
[1]+  Terminated              sleep 500
[1] 357
$ sleep 201 &
[2] 358
$ jobs
[1]-  Running                 sleep 200 &
[2]+  Running                 sleep 201 &
$ kill %1
$ sleep 1; jobs
[1]-  Terminated              sleep 200
[2]+  Running                 sleep 201 &
```

The shell gives its background jobs small numbers. `%1` means "job 1". You may use it wherever a PID is wanted, but only in this shell.

**B2. You forgot the `&`.** The program runs in front, and your terminal is blocked. You do not have to stop it:

| Key or command | Does |
|---|---|
| Ctrl+Z | freezes the program and gives you the prompt back |
| `bg` | lets it go on, in the background |
| `fg` | brings it back to the front |
| Ctrl+C | ends it (signal `INT`) |

Try this now: type `sleep 60`, press Ctrl+Z, then type `jobs`, `bg`, `jobs`, `fg`, and press Ctrl+C. The same with commands, so that you can see it in the book:

```console
$ sleep 202 &
[3] 360
$ kill -STOP $!; sleep 1; jobs

[3]+  Stopped                 sleep 202
[2]-  Running                 sleep 201 &
[3]+  Stopped                 sleep 202
$ ps -o pid,stat,comm -p $!
    PID STAT COMMAND
    360 T    sleep
$ kill -CONT $!; sleep 1; jobs
[2]-  Running                 sleep 201 &
[3]+  Running                 sleep 202 &
$ kill %2 %3 2>/dev/null; sleep 1; jobs
[2]-  Terminated              sleep 201
[3]+  Terminated              sleep 202
```

`T` in the state column: frozen. A frozen program keeps its memory and its open files. It only gets no processor time.

**B3. After you have gone.** When you close the window, the shell sends `HUP` to its jobs, and they end. For a long job there are several ways:

| Way | Command | Best when |
|---|---|---|
| `nohup` | `nohup ./long-job.sh > job.log 2>&1 &` | you know it beforehand |
| `disown` | `disown %1` after starting | you forgot `nohup` |
| a transient service | `sudo systemd-run --unit=longjob COMMAND` | on servers. It is watched and has a log |
| `tmux` | a terminal that goes on living | you want to come back and look |

```console
$ nohup sh -c 'sleep 2; echo finished' > job.log 2>&1 &
[1] 365
$ wait; cat job.log
[1]+  Done                    nohup sh -c 'sleep 2; echo finished' > job.log 2>&1
nohup: ignoring input
finished
$ sudo systemd-run --quiet --unit=longjob sh -c 'sleep 2; echo finished'
$ sleep 4; sudo journalctl -u longjob --no-pager -o cat
Started longjob.service - /usr/bin/sh -c "sleep 2; echo finished".
finished
longjob.service: Deactivated successfully.
```

### Part C. Signals (sitting 2)

You need a program that shows what it receives. Here is a small till, like the one in Kenema. Every second it sells something, and keeps the total **in memory**.

Save this as `till.py`:

```python
#!/usr/bin/env python3
# file: till.py
# A small cash till. It sells once a second and keeps the total in memory.
# TERM or Ctrl+C: writes the total into total.txt and ends.   HUP: reads the price again from price.txt.
import signal
import sys
import time

total = 0
price = 5


def close(signum, frame):
    with open("total.txt", "w") as f:
        f.write(f"{total}\n")
    print(f"till: closed properly, {total} saved", flush=True)
    sys.exit(0)


def new_price(signum, frame):
    global price
    with open("price.txt") as f:
        price = int(f.read())
    print(f"till: the price is now {price}", flush=True)


signal.signal(signal.SIGTERM, close)
signal.signal(signal.SIGINT, close)
signal.signal(signal.SIGHUP, new_price)
print("till: open", flush=True)
while True:
    time.sleep(1)
    total += price
```

You do not have to know Python. Read three lines: `signal.signal(signal.SIGTERM, close)` says "when `TERM` comes, do what stands under `close`". A program decides itself what it does with a signal.

**C1. Closed properly.**

```console
$ python3 till.py &
[1] 381
$ sleep 5; kill $!
till: open
$ sleep 1; cat total.txt
till: closed properly, 20 saved
[1]+  Done                    python3 till.py
20
```

**C2. With force, as in Kenema.**

```console
$ rm total.txt
$ python3 till.py &
[1] 386
$ sleep 5; kill -9 $!
till: open
$ sleep 1; cat total.txt   # fails
[1]+  Killed                  python3 till.py
cat: total.txt: No such file or directory
```

There are the lost sales. The till had no chance.

**C3. New settings without closing.** Many servers treat `HUP` like this. When you type `systemctl reload`, it is often this signal that is sent:

```console
$ echo 8 > price.txt
$ python3 till.py &
[1] 390
$ sleep 2; kill -HUP $!
till: open
$ sleep 2; kill $!; sleep 1; cat total.txt
till: the price is now 8
till: closed properly, 21 saved
[1]+  Done                    python3 till.py
21
```

**C4. A program that does not listen.**

Save this as `stubborn.sh`:

```bash
#!/usr/bin/env bash
# file: stubborn.sh
# Ignores the polite request to finish.
trap 'echo "stubborn: I heard you, and I do not care"' TERM
echo "stubborn: running"
while true; do sleep 1; done
```

```console
$ bash stubborn.sh &
[1] 398
$ sleep 2; kill $!
stubborn: running
$ sleep 2; ps -o pid,stat,args -p $!
stubborn: I heard you, and I do not care
    PID STAT COMMAND
    398 S    bash stubborn.sh
$ kill -KILL $!
$ sleep 1; ps -p $! -o pid,stat   # fails
[1]+  Killed                  bash stubborn.sh
    PID STAT
```

`trap` is the shell's way to say what happens when a signal comes. **Now** force was right, because we had asked and had given it time. How long? For a small program ten seconds. A big database may need minutes to close its books. Its manual says how many.

**C5. How did it end? The exit status tells you.**

```console
$ sh -c 'exit 3'; echo $?
3
$ sleep 100 & sleep 1; kill $!; wait $!; echo $?
[1] 409
[1]+  Terminated              sleep 100
143
$ sleep 100 & sleep 1; kill -9 $!; wait $!; echo $?
[1] 411
[1]+  Killed                  sleep 100
137
```

If a signal ended the program, the status is **128 plus the number of the signal**: 143 is `TERM` (128+15), and 137 is `KILL` (128+9). Remember 137. When you see it in a log and nobody typed `kill -9`, it was most likely the kernel, because the memory was full.

**C6. Four ways to choose whom you stop.**

| Command | Stops | Danger |
|---|---|---|
| `kill PID` | exactly one process | a wrong digit |
| `kill %1` | one job of this shell | none |
| `pkill -x NAME` | **all** with this name | also those of others, if you are root |
| `killall NAME` | the same on Linux | on some other systems it means "everything"! |

Always look with `pgrep -a` before you use `pkill`, with exactly the same options:

```console
$ sleep 301 & sleep 302 &
[1] 413
[2] 414
$ pgrep -a -x -u ama sleep
413 sleep 301
414 sleep 302
$ pkill -x -u ama sleep; sleep 1; pgrep -x -u ama -c sleep   # fails
[1]-  Terminated              sleep 301
[2]+  Terminated              sleep 302
0
```

**Try it yourself, round 2.**

1. Start the till, freeze it for five seconds, let it go on, close it properly. Is the money right? Explain.
2. Start the till twice. Close both properly with one command.
3. A colleague says "it ended with 139". Which signal was that, and what does it mean? Use `kill -l`.

**Answers.**

```console
$ python3 till.py & sleep 3; kill -STOP $!; sleep 5; kill -CONT $!; sleep 2; kill $!; sleep 1; cat total.txt
[1] 419
till: open

[1]+  Stopped                 python3 till.py
till: closed properly, 25 saved
[1]+  Done                    python3 till.py
25
$ python3 till.py & python3 till.py & sleep 2; pkill -f "till.py"; sleep 1; pgrep -fc "python3 till.py"   # fails
[1] 425
[2] 426
till: open
till: open
till: closed properly, 5 saved
till: closed properly, 5 saved
[1]-  Done                    python3 till.py
[2]+  Done                    python3 till.py
0
$ kill -l $((139 - 128))
SEGV
```

1: about five sales and not ten. While it was frozen, no time passed for it. 3: `SEGV`, "segmentation violation": the program touched memory that is not its own. It is a mistake in the program, or a broken memory chip. Restarting helps for a while; the programmer must repair it.

*A good place to stop.*

### Part D. Who uses the processor? (sitting 3)

**D1. The average can lie.** `ps` shows the average over the whole life of a process. A process that slept for three weeks and went mad five minutes ago looks innocent in `ps`. `top` measures **now**. So the picture for "slow at this moment" comes from `top`. With `-b` it prints a text instead of a moving picture, and with `-n 2` it measures twice. The second table is the good one:

```console
$ (sleep 20; exec yes > /dev/null) &
[1] 431
$ sleep 24; ps -eo pcpu,etime,comm --sort=-pcpu | grep -w yes
18.1       00:24 yes
$ top -b -n 2 -d 2 | grep -w yes | tail -1
    431 ama       20   0    3124   1536   1536 R 100.0   0.1   0:07.21 yes
$ pkill -x yes
[1]+  Terminated              ( sleep 20; exec yes > /dev/null )
```

`ps` says a small number, `top` says nearly 100. Both are right; they answer different questions.

**D2. Load, once more.** The load is the number of processes that want to run. Compare it with the number of processors:

```console
$ nproc
2
$ for i in 1 2 3 4; do timeout 45 yes > /dev/null & done
[1] 441
[2] 442
[3] 443
[4] 444
$ sleep 40; uptime
 11:21:33 up 3 min,  0 user,  load average: 2.43, 1.44, 0.63
$ top -b -n 1 | sed -n '3p;7,11p'
%Cpu(s): 29.3 us, 70.7 sy,  0.0 ni,  0.0 id,  0.0 wa,  0.0 hi,  0.0 si,  0.0 st
    PID USER      PR  NI    VIRT    RES    SHR S  %CPU  %MEM     TIME+ COMMAND
    446 ama       20   0    3124   1536   1536 R  30.6   0.1   0:21.08 yes
    449 ama       20   0    3124   1408   1408 R  30.6   0.1   0:20.78 yes
    448 ama       20   0    3124   1536   1536 R  26.5   0.1   0:20.89 yes
    447 ama       20   0    3124   1536   1536 R  24.5   0.1   0:20.85 yes
$ wait
[1]   Exit 124                timeout 45 yes > /dev/null
[2]   Exit 124                timeout 45 yes > /dev/null
[3]-  Exit 124                timeout 45 yes > /dev/null
[4]+  Exit 124                timeout 45 yes > /dev/null
```

Four hungry programs on two processors: each gets about the same share, half a processor or a little less. The line `%Cpu(s)` shows where the time goes: `us` is programs, `sy` the kernel, `id` idle, `wa` waiting for the disk. The first load number has climbed towards 4 and will need minutes to come down again.

**D3. Priority with `nice`.** Two programs that compute without end, both on the same processor. One is polite: its niceness is 19.

```console
$ taskset -c 0 timeout 12 yes > /dev/null &
[1] 453
$ taskset -c 0 timeout 12 nice -n 19 yes > /dev/null &
[2] 454
$ sleep 10; ps -eo pid,ni,pcpu,comm --sort=-pcpu | grep -w yes
    456   0 97.5 yes
    457  19  1.7 yes
$ wait
[1]-  Exit 124                taskset -c 0 timeout 12 yes > /dev/null
[2]+  Exit 124                taskset -c 0 timeout 12 nice -n 19 yes > /dev/null
```

`ni` is the niceness, from -20 (pushes forward) to 19 (lets everybody go first). The polite one gets the crumbs, but **only while somebody else wants the processor**. On an idle machine it runs at full speed. That is perfect for backups and big reports.

```console
$ sleep 500 &
[1] 460
$ renice -n 10 -p $!
460 (process ID) old priority 0, new priority 10
$ ps -o pid,ni,comm -p $!
    PID  NI COMMAND
    460  10 sleep
$ renice -n 0 -p $!   # fails
renice: failed to set priority for 460 (process ID): Permission denied
$ sudo renice -n 0 -p $!; kill $!
460 (process ID) old priority 10, new priority 0
```

Everybody may become more polite, but only the administrator may push somebody forward again.

**D4. A hard limit.** `nice` helps only while others are hungry. If a program must *never* use more than a fifth of a processor, the kernel can enforce it. `systemd-run` starts a program with a limit:

```console
$ sudo systemd-run --quiet --unit=greedy -p CPUQuota=20% sh -c 'exec yes > /dev/null'
[1]+  Terminated              sleep 500
$ sleep 6; top -b -n 2 -d 3 | grep -w yes | tail -1
    470 root      20   0    3124   1536   1536 R  20.3   0.1   0:02.01 yes
$ sudo systemctl stop greedy
```

The `> /dev/null` is important. Whatever a service prints goes into the system's log, and `yes` prints millions of lines. When we tested this lesson, we forgot it once. The log service then used a whole processor and threw away older messages to make room. A program that talks too much can harm a server too.

You will write such limits into service files in the project of this part.

| Way | Effect | Best when |
|---|---|---|
| `nice`, `renice` | goes to the back of the queue | a long job that must not disturb |
| `CPUQuota` | never more than this | a program that you do not trust, or rented machines |
| stop it | gone | nobody needs it |

### Part E. Who uses the memory? (sitting 4)

Save this as `leak.py`:

```python
#!/usr/bin/env python3
# file: leak.py
# Takes 20 megabytes more every half second and never gives them back: a memory leak.
import time

kept = []
while True:
    kept.append(bytearray(20_000_000))
    print(f"leak: {len(kept) * 20} MB", flush=True)
    time.sleep(0.5)
```

**E1. Recognise a leak: measure several times.** One number says nothing. A program with 300 MB may be healthy. A program that has more **each time you look** is not:

```console
$ timeout 15 python3 leak.py > /dev/null &
[1] 485
$ for i in 1 2 3 4; do sleep 2; ps -o rss=,comm= -p "$(pgrep -f '^python3 leak.py')"; done
87168 python3
165248 python3
243456 python3
321536 python3
$ wait
[1]+  Exit 124                timeout 15 python3 leak.py > /dev/null
```

**E2. What happens when nobody stops it.** We put it in a box of 100 MB, so that only the box gets full and not the machine:

```console
$ sudo systemd-run --quiet --scope -p MemoryMax=100M -p MemorySwapMax=0 python3 leak.py   # fails
leak: 20 MB
leak: 40 MB
leak: 60 MB
leak: 80 MB
leak: 100 MB
Killed
$ echo $?
137
$ sleep 2; sudo journalctl -k --no-pager -o cat | grep -iE "out of memory|oom-kill:" | tail -2 | cut -c1-150
oom-kill:constraint=CONSTRAINT_MEMCG,nodemask=(null),cpuset=/,mems_allowed=0,oom_memcg=/system.slice/run-rc776de400c99487a845eadc3dcf84102.scope,task_
Memory cgroup out of memory: Killed process 501 (python3) total-vm:132276kB, anon-rss:102016kB, file-rss:6272kB, shmem-rss:0kB, UID:0 pgtables:272kB o
```

`137`, as you learned: 128+9. Nobody typed `kill -9`. The kernel did it, and wrote into its log whom it ended and how big it was. When a program "just disappears" on a server, look here first.

**E3. A gentler limit.** `ulimit` in the shell limits what a program may ask for. It then gets an error instead of a bullet, and can react:

```console
$ (ulimit -v 200000; python3 leak.py 2>&1 | tail -1)
MemoryError
```

`MemoryError`: Python was told "no more". The number is in kilobytes, and it counts all memory that the program has *asked* for, which is more than it really uses.

| Way | What the program notices | Best when |
|---|---|---|
| `MemoryMax` | nothing, it is ended | services. Protects all others for certain |
| `MemoryHigh` | it becomes slow | a warning before the end |
| `ulimit -v` | an error | tests, single commands |

**E4. Memory: read the right line.**

```console
$ free -m
               total        used        free      shared  buff/cache   available
Mem:            1462         290        1186           0         114        1172
Swap:              0           0           0
$ grep -E "MemTotal|MemAvailable" /proc/meminfo
MemTotal:        1497944 kB
MemAvailable:    1208248 kB
```

Remember from part 1: **available** counts, not free.

**Try it yourself, round 3.** Start the leak in a box of 200 MB as a service named `leaktest`, without `--scope`. How long does it live? What does `systemctl status` say about its end? Clean up with `systemctl reset-failed`.

**One good answer:**

```console
$ sudo systemd-run --quiet --unit=leaktest -p MemoryMax=200M -p MemorySwapMax=0 python3 "$PWD/leak.py"
$ sleep 12; systemctl show leaktest -p Result -p ExecMainStatus
Result=oom-kill
ExecMainStatus=9
$ sudo journalctl -u leaktest --no-pager -o cat | tail -4
leaktest.service: A process of this unit has been killed by the OOM killer.
leaktest.service: Main process exited, code=killed, status=9/KILL
leaktest.service: Failed with result 'oom-kill'.
leaktest.service: Consumed 1.467s CPU time.
$ sudo systemctl reset-failed leaktest
```

*A good place to stop.*

### Part F. Four strange cases (sitting 5)

Slow and full are the simple cases. These four cost beginners a whole day each. You shall need two minutes.

**F1. The zombie.** It cannot be killed, because it is already dead:

Save this as `zombie.py`:

```python
#!/usr/bin/env python3
# file: zombie.py
# Starts a child that ends at once, and never asks how it went. The child stays as a zombie.
import os
import time

if os.fork() == 0:
    os._exit(0)        # the child ends here
time.sleep(120)        # the parent sleeps and forgets it
```

```console
$ python3 zombie.py &
[1] 531
$ sleep 1; ps -eo pid,ppid,stat,comm | awk '$3 ~ /^Z/'
    533     531 Z    python3
$ z=$(ps -eo pid,stat | awk '$2 ~ /^Z/ {print $1}'); kill -9 "$z"; sleep 1; ps -o pid,stat,comm -p "$z"
    PID STAT COMMAND
    533 Z    python3
```

`kill -9` changed nothing. A zombie is only a line in a table: "this child has ended, and its parent has not asked how it went". It uses no memory and no processor. The mistake is in the **parent**. End the parent, and the line disappears:

```console
$ kill "$(ps -o ppid= -p "$z" | tr -d ' ')"; sleep 1; ps -p "$z"   # fails
[1]+  Terminated              python3 zombie.py
    PID TTY          TIME CMD
```

One or two zombies: ignore them. If there are more every hour, the parent has a fault. Report it with its name and number.

**F2. "Address already in use."** A program refuses to start, because another one sits on its door, its **port**:

```console
$ python3 -m http.server 8080 > /dev/null 2>&1 &
[1] 546
$ sleep 3; python3 -m http.server 8080 2>&1 | tail -1
OSError: [Errno 98] Address already in use
$ sudo ss -ltnp "sport = :8080"
State     Recv-Q    Send-Q       Local Address:Port       Peer Address:Port    Process
LISTEN    0         5                  0.0.0.0:8080            0.0.0.0:*        users:(("python3",pid=546,fd=3))
$ sudo lsof -i :8080 -P -n
COMMAND PID USER   FD   TYPE DEVICE SIZE/OFF NODE NAME
python3 546  ama    3u  IPv4   4900      0t0  TCP *:8080 (LISTEN)
$ sudo fuser 8080/tcp; echo
8080/tcp:              546

$ kill %1; sleep 1
[1]+  Terminated              python3 -m http.server 8080 > /dev/null 2>&1
```

Three tools give the same answer: which process holds the door. Then ask your four questions: what, who, how long, does anybody need it? Very often it is an old copy of the same program that was never closed.

**F3. The disk is full, and nobody can find the file.** `df` says full, `du` finds nothing. Build the case:

```console
$ sh -c 'exec 3> big.log; head -c 300M /dev/zero >&3; rm big.log; sleep 300' &
[1] 563
$ sleep 6; df -m --output=used / | tail -1; sudo du -xsm / 2>/dev/null | cut -f1
 1042
742
$ sudo lsof +L1 2>/dev/null | grep big.log
sh      563  ama    3w   REG  253,0 314572800     0 131099 /home/ama/lil/linux/w03/processes/big.log (deleted)
sleep   569  ama    3w   REG  253,0 314572800     0 131099 /home/ama/lil/linux/w03/processes/big.log (deleted)
```

Look at the difference between the two numbers: about 300 MB that `du` cannot see. The file was deleted, but a process still has it open. In part 2 you learned that a folder is only a list of names. The **name** is gone. The **content** stays until the last process closes it. This happens when somebody deletes a huge log file while the service is still writing to it. The remedy is to restart that process, or if that is impossible, to empty the file through the process's own hand:

```console
$ p=$(sudo lsof -t +L1 2>/dev/null | head -1); ls -l /proc/$p/fd/3
l-wx------ 1 ama ama 64 Dec 31 11:23 /proc/563/fd/3 -> '/home/ama/lil/linux/w03/processes/big.log (deleted)'
$ : > /proc/$p/fd/3; sleep 1; df -m --output=used / | tail -1
  742
$ kill %1; wait 2>/dev/null; pkill -f 'sleep 300'; true
```

`:` does nothing, and `>` empties the file. To avoid the problem altogether, empty a log with `: > file` instead of deleting it.

**F4. The program that just hangs.** No processor, no error, nothing happens. State `S`: it **waits**. But for what? `strace` shows the conversation between a program and the kernel:

```console
$ mkfifo orders.pipe
$ cat orders.pipe &
[1] 593
$ sleep 1; ps -o pid,stat,pcpu,args -p $!
    PID STAT %CPU COMMAND
    593 S     7.6 cat orders.pipe
$ sudo timeout 2 strace -p $! 2>&1 | head -3
strace: Process 593 attached
openat(AT_FDCWD, "orders.pipe", O_RDONLYstrace: Process 593 detached
 <detached ...>
```

Look at the second line. The program tries to open `orders.pipe`, and the line breaks off where the answer should stand. It is still waiting for it. A **pipe file** gives nothing until somebody writes into it. Now you know what is missing, and you can help:

```console
$ echo "12 bags of rice" > orders.pipe; wait
12 bags of rice
[1]+  Done                    cat orders.pipe
$ rm orders.pipe
```

You will see the same picture with a program that waits for a network answer (`connect`, `recvfrom`) or for a locked file (`flock`). You need not understand every line of `strace`. Look at the **last call**, the one without an answer.

**Try it yourself, round 4.** Ask a friend to start one of the four cases on your machine while you look away, or start all four and come back after lunch. Find out for each: which case, which process, which remedy. Write a protocol with the commands you typed.

**How to begin:** `ps` for `Z`; `ss -ltnp` for a port; `df` against `du` for the disk; `strace -p` for waiting.

### Part G. Project 1: `procwatch.sh`

A round among the processes, which gives a verdict. It asks:

| Question | Source | Limit |
|---|---|---|
| who uses a processor nearly alone, **now**? | the second table of `top` | 80 percent |
| who uses a large part of the memory? | `ps`, `pmem` | 30 percent |
| who waits for a disk that does not answer? | state `D` | any, seen twice |
| are there zombies? | state `Z` | more than 5 |
| who holds deleted files open? | `lsof +L1` | more than 100 MB |
| did the kernel end somebody because of memory? | the kernel's log of today | any |

**Step 1: get the hungry ones out of `top`.**

```console
$ yes > /dev/null &
[1] 604
$ top -b -n 2 -d 1 -w 150 | awk '/^ *PID/ {table++; next} table == 2 && $9 + 0 >= 80 {print $1, $2, $9, $12}'
604 ama 100.0 yes
```

`awk` counts the tables by their heading, and prints from the second one the columns 1 (PID), 2 (owner), 9 (processor) and 12 (name). `$9 + 0` makes sure that it is compared as a number.

**Step 2: the finished tool.**

Save this as `procwatch.sh`:

```bash
#!/usr/bin/env bash
# file: procwatch.sh
# Looks for trouble among the processes. Changes nothing.
# Usage: sudo bash procwatch.sh      Limits can be set: CPU=50 MEM=20 sudo -E bash procwatch.sh
# Exit status: 0 nothing found, 1 something found
CPU=${CPU:-80}; MEM=${MEM:-30}; ZOMBIES=${ZOMBIES:-5}; HELD=${HELD:-100}
found=0

report() {                                  # report TITLE ADVICE, the lines come in as input
  local lines; lines=$(cat)
  if [ -z "$lines" ]; then echo "ok    $1"; return; fi
  echo "FOUND $1"
  while IFS= read -r l; do echo "        $l"; done <<< "$lines"
  echo "      What to do: $2"
  found=1
}

who() {                                     # who PID: one line that answers what, who, how long
  ps -o pid=,user=,etime=,args= -p "$1" | awk '{pid=$1; user=$2; age=$3; $1=$2=$3=""; sub(/^ +/, ""); print pid, user, "running for", age ":", substr($0, 1, 60)}'
}

echo "Processes of $(hostname), $(date '+%Y-%m-%d %H:%M'), load $(cut -d' ' -f1-3 /proc/loadavg), $(nproc) processors"
echo
report "a processor used at $CPU percent or more" "ask the owner; renice, limit or stop-nicely.sh" < <(
  top -b -n 2 -d 1 -w 150 | awk -v m="$CPU" '/^ *PID/ {t++; next} t == 2 && $9 + 0 >= m {print $1, $9}' |
  while read -r pid use; do echo "$use%  $(who "$pid")"; done)

report "memory used at $MEM percent or more" "measure again in ten minutes: does it grow? Then it is a leak" < <(
  ps -eo pid=,pmem= | awk -v m="$MEM" '$2 >= m {print $1, $2}' |
  while read -r pid use; do echo "$use%  $(who "$pid")"; done)

waiting() { ps -eo pid=,stat= | awk '$2 ~ /^D/ {print $1}' | sort; }
report "processes that wait for a disk" "look at the disks: dmesg, df, a network disk that is gone?" < <(
  first=$(waiting); sleep 2; comm -12 <(echo "$first") <(waiting) | grep . | while read -r pid; do who "$pid"; done)

report "more than $ZOMBIES zombies" "restart the parent, and report the fault in it" < <(
  ps -eo stat=,ppid= | awk '$1 ~ /^Z/ {n[$2]++; all++} END {for (p in n) print all, n[p], p}' |
  while read -r all n parent; do [ "$all" -gt "$ZOMBIES" ] && echo "$n zombies of $(who "$parent")"; done)

report "deleted files of $HELD MB or more, still open" "restart the process, or empty the file through /proc/PID/fd" < <(
  lsof -nP +L1 2>/dev/null | awk -v m="$HELD" 'NR > 1 && $7 ~ /^[0-9]+$/ && $7 / 1000000 >= m {printf "%d MB  PID %s %s %s\n", $7 / 1000000, $2, $1, $10}')

report "ended by the kernel today, for lack of memory" "limit or repair that program, or give the machine more memory" < <(
  journalctl -k --since today --no-pager -o short 2>/dev/null | grep -i "out of memory" | sed 's/^\(.\{15\}\).*Killed process/\1  killed:/' | cut -c1-90 | tail -5)

echo
if [ "$found" -eq 0 ]; then echo "Nothing found."; else echo "Please look at the FOUND lines."; fi
exit "$found"
```

New pieces:

| Piece | What it does |
|---|---|
| `CPU=${CPU:-80}` | take the limit from outside, or 80 |
| `report ... < <( ... )` | a whole little program delivers the lines |
| `awk '{n[$2]++} END {...}'` | counts for each value of column 2: here zombies for each parent |
| `comm -12 A B` | lines that are in both: still waiting after two seconds |

**Test it with real trouble.** The `yes` still runs. We add zombies and a deleted file:

Save this as `zombies.py`:

```python
#!/usr/bin/env python3
# file: zombies.py
# Seven forgotten children, for testing procwatch.sh
import os
import time

for _ in range(7):
    if os.fork() == 0:
        os._exit(0)
time.sleep(300)
```

```console
$ python3 zombies.py &
[2] 613
$ sh -c 'exec 3> big.log; head -c 200M /dev/zero >&3; rm big.log; exec sleep 300' &
[3] 614
$ sleep 6; sudo bash procwatch.sh   # fails
Processes of kfl-lab01, 2026-12-31 11:23, load 1.13 1.28 0.66, 2 processors

FOUND a processor used at 80 percent or more
        100.0%  604 ama running for 00:11: yes
      What to do: ask the owner; renice, limit or stop-nicely.sh
ok    memory used at 30 percent or more
ok    processes that wait for a disk
FOUND more than 5 zombies
        7 zombies of 613 ama running for 00:14: python3 zombies.py
      What to do: restart the parent, and report the fault in it
FOUND deleted files of 100 MB or more, still open
        209 MB  PID 614 sleep /home/ama/lil/linux/w03/processes/big.log
      What to do: restart the process, or empty the file through /proc/PID/fd
FOUND ended by the kernel today, for lack of memory
        Dec 31 11:22:21  killed: 501 (python3) total-vm:132276kB, anon-rss:102016kB, file-rss:6272
        Dec 31 11:22:37  killed: 517 (python3) total-vm:229936kB, anon-rss:204160kB, file-rss:6400
      What to do: limit or repair that program, or give the machine more memory

Please look at the FOUND lines.
```

Four findings: the hungry `yes`, the zombies with their parent, the deleted file with its size, and from part E the leak that the kernel ended. Now tidy up and run it again:

```console
$ pkill -x yes; pkill -f zombies.py; pkill -f "sleep 300"; sleep 1
[1]   Terminated              yes > /dev/null
[2]-  Terminated              python3 zombies.py
[3]+  Terminated              sh -c 'exec 3> big.log; head -c 200M /dev/zero >&3; rm big.log; exec sleep 300'
$ sudo bash procwatch.sh | tail -4
        Dec 31 11:22:37  killed: 517 (python3) total-vm:229936kB, anon-rss:204160kB, file-rss:6400
      What to do: limit or repair that program, or give the machine more memory

Please look at the FOUND lines.
$ shellcheck procwatch.sh && echo "no problems found"
no problems found
```

The kernel's log of today still names the leak. That is right: it happened today. Tomorrow the line is gone.

### Part H. Project 2: `stop-nicely.sh`

This tool would have saved the sales in Kenema. It asks politely, waits, reports, and uses force only if you allow it.

Save this as `stop-nicely.sh`:

```bash
#!/usr/bin/env bash
# file: stop-nicely.sh
# Stops one process politely: TERM, then patience. Force only if you allow it.
# Usage: bash stop-nicely.sh PID [SECONDS] [--force]        Normal: 10 seconds, no force
# Exit status: 0 it has ended, 1 it still runs, 2 wrong use
pid=${1:-}; seconds=10; force=no
for word in "${@:2}"; do
  case "$word" in
    --force) force=yes ;;
    *[!0-9]*|"") echo "I do not understand '$word'." >&2; exit 2 ;;
    *) seconds=$word ;;
  esac
done

stop() { echo "$1" >&2; exit 2; }
[[ "$pid" =~ ^[0-9]+$ ]]        || stop "Usage: bash stop-nicely.sh PID [SECONDS] [--force]"
[ "$pid" -ne 1 ]                || stop "PID 1 is the whole system. No."
[ -d "/proc/$pid" ]             || stop "There is no process $pid."
kill -0 "$pid" 2>/dev/null      || stop "Process $pid belongs to $(ps -o user= -p "$pid"). Use sudo."

gone() { [ ! -d "/proc/$1" ] || [ "$(ps -o stat= -p "$1" | cut -c1)" = "Z" ]; }

echo "Process:   $(ps -o args= -p "$pid" | cut -c1-70)"
echo "Owner:     $(ps -o user= -p "$pid"), running for $(ps -o etime= -p "$pid" | tr -d ' ')"
children=$(pgrep -P "$pid" | wc -l)
if [ "$children" -gt 0 ]; then echo "Children:  $children (they usually end with it; check afterwards)"; fi

kill -TERM "$pid"
echo "Asked politely (TERM). Waiting up to $seconds seconds."
for ((i = 1; i <= seconds; i++)); do
  sleep 1
  if gone "$pid"; then echo "It ended after $i second(s)."; exit 0; fi
done

echo "It still runs after $seconds seconds."
if [ "$force" = "no" ]; then
  echo "Does it still save something? Look: sudo strace -p $pid"
  echo "If force is right:  bash stop-nicely.sh $pid 1 --force"
  exit 1
fi
kill -KILL "$pid"
sleep 1
if gone "$pid"; then echo "Ended with force (KILL). Unsaved work is lost."; exit 0; fi
echo "Even KILL did not help. State: $(ps -o stat= -p "$pid"). D means that it waits for a disk."
exit 1
```

New pieces:

| Piece | What it does |
|---|---|
| `"${@:2}"` | all words from the second on |
| `*[!0-9]*` | matches every text that contains something other than a digit |
| `kill -0 PID` | sends nothing, only checks: does it exist, and may I? |
| `for ((i = 1; i <= n; i++))` | counts from 1 to n |

**Test all the ways it can go:** a polite program, a stubborn one without and with force, and the wrong uses:

```console
$ python3 till.py & sleep 3; bash stop-nicely.sh $!; cat total.txt
[1] 738
till: open
Process:   python3 till.py
Owner:     ama, running for 00:03
Asked politely (TERM). Waiting up to 10 seconds.
till: closed properly, 15 saved
It ended after 1 second(s).
[1]+  Done                    python3 till.py
15
$ bash stubborn.sh & sleep 1; echo $! > stubborn.pid; bash stop-nicely.sh "$(cat stubborn.pid)" 3   # fails
[1] 753
stubborn: running
Process:   bash stubborn.sh
Owner:     ama, running for 00:02
Children:  1 (they usually end with it; check afterwards)
Asked politely (TERM). Waiting up to 3 seconds.
stubborn: I heard you, and I do not care
It still runs after 3 seconds.
Does it still save something? Look: sudo strace -p 753
If force is right:  bash stop-nicely.sh 753 1 --force
$ bash stop-nicely.sh "$(cat stubborn.pid)" 2 --force
Process:   bash stubborn.sh
Owner:     ama, running for 00:06
Children:  1 (they usually end with it; check afterwards)
Asked politely (TERM). Waiting up to 2 seconds.
stubborn: I heard you, and I do not care
It still runs after 2 seconds.
Ended with force (KILL). Unsaved work is lost.
[1]+  Killed                  bash stubborn.sh
$ bash stop-nicely.sh 1   # fails
PID 1 is the whole system. No.
$ bash stop-nicely.sh 999999   # fails
There is no process 999999.
$ bash stop-nicely.sh "$(pgrep -x cron)"   # fails
Process 246 belongs to root. Use sudo.
$ bash stop-nicely.sh abc   # fails
Usage: bash stop-nicely.sh PID [SECONDS] [--force]
$ shellcheck -e SC2015 stop-nicely.sh && echo "no problems found"
no problems found
```

### Part I. On your own: `who-eats.sh`

`ps` shows single processes. But a web server may have forty small ones that together eat everything. Sorie wants a table by **program**: name, how many processes, total memory in MB, and the owner; the largest first; only the first ten. With the option `--user` the same by person.

**Checklist:** the sum over all lines is about what `free` calls "used"; the option works; a wrong option gives a clear message; `shellcheck` has nothing to say. *Hint: `ps -eo comm=,user=,rss=` and an `awk` that adds up in a table, as in `procwatch.sh`.* The solution is at the end.

### Part J. Hand it in

Write `INCIDENT.md`, half a page, about the hungry `yes` or one of the four strange cases: what was noticed, what you looked at in which order, what the cause was, what you did, and how to prevent it.

Save this as `README.md`:

```markdown
# Processes

- `procwatch.sh`: looks for six kinds of trouble. `sudo bash procwatch.sh`
- `stop-nicely.sh`: TERM, patience, and force only with `--force`. `bash stop-nicely.sh PID 10`
- `who-eats.sh`: memory by program or by person
- `INCIDENT.md`: one case from the first sign to the remedy
- `till.py`, `stubborn.sh`, `leak.py`, `zombie.py`, `zombies.py`: programs that misbehave on purpose, for testing

Tested on Ubuntu 24.04. Needs the packages `psmisc` and `lsof`.
```

## Solution of part I

Save this as `who-eats.sh`:

```bash
#!/usr/bin/env bash
# file: who-eats.sh
# Memory added up by program, or by person with --user. Changes nothing.
# Usage: bash who-eats.sh [--user]
case "${1:-}" in
  "")     by=1; title=PROGRAM ;;
  --user) by=2; title=PERSON ;;
  *)      echo "Usage: bash who-eats.sh [--user]" >&2; exit 2 ;;
esac
printf '%-20s %9s %8s\n' "$title" PROCESSES MB
ps -eo comm:30=,user:20=,rss= | awk -v by="$by" '
  { n[$by]++; mb[$by] += $NF / 1024 }
  END { for (x in n) printf "%-20s %9d %8.1f\n", x, n[x], mb[x] }' | sort -k3 -nr | head -10
```

```console
$ bash who-eats.sh
PROGRAM              PROCESSES       MB
systemd-journal              1     15.1
systemd                      1     12.2
systemd-network              1      9.0
bash                         2      8.4
systemd-logind               1      7.8
systemd-udevd                1      6.2
rsyslogd                     1      5.2
dbus-daemon                  1      4.2
ps                           1      3.8
agetty                       2      3.5
$ bash who-eats.sh --user
PERSON               PROCESSES       MB
root                        78     50.3
ama                          6     18.6
systemd-network              1      9.0
syslog                       1      5.2
messagebus                   1      4.2
$ bash who-eats.sh --all   # fails
Usage: bash who-eats.sh [--user]
$ shellcheck who-eats.sh && echo "no problems found"
no problems found
```

`$NF` is the last column, whatever its number. The program's name could contain a space; for a tool like this that is acceptable, and we say so in the README. The sum is a little too high, because processes share some memory and it is counted for each of them.

```console
$ rm -f job.log nohup.out stubborn.pid price.txt total.txt
$ printf '%s\n' "# Incident: the machine was slow" "" "1. Noticed: load 1.9 on 2 processors, users complained." "2. Looked: top, second table: yes at 99 percent, owner ama." "3. Cause: a test program that was never closed." "4. Done: stop-nicely.sh, ended after 1 second." "5. Prevention: tests run with timeout from now on." > INCIDENT.md
$ git init -q -b main
$ git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add .
$ git commit -q -m "Find trouble among processes, stop programs politely"
$ ls
INCIDENT.md  leak.py       stop-nicely.sh  till.py      zombie.py
README.md    procwatch.sh  stubborn.sh     who-eats.sh  zombies.py
```

## Common mistakes

| What you see or do | Why | What to do |
|---|---|---|
| `kill -9` as the first step | it is quick, and unsaved work is lost | `TERM`, patience, then force |
| "Free memory is nearly 0" | Linux uses empty memory for copies of files | read `available` |
| `ps` shows 2 percent, and the machine is slow | the average over weeks | `top`, second table |
| `ps -ef \| grep x` always finds something | it finds the `grep` | `pgrep -a x` |
| `pkill java` ended all of them | it takes every match | `pgrep -a` first, with the same options |
| Killed a service, and it is back | `systemd` starts it again | `systemctl stop`, see the next lesson |
| A zombie does not die | it is dead already | deal with the parent |
| `Operation not permitted` | not your process | who is the owner? Then `sudo`, if it is right |
| A log was deleted, the disk stays full | a process has it open | `lsof +L1`, restart that service |
| The status is 137 | ended with `KILL`, often by the kernel | `journalctl -k`, search for "Out of memory" |
| `load` is high and the processor idle | processes in state `D` count too | look at the disks |

## Go deeper

**Why can the kernel run hundreds of processes on two processors?** It gives each one a slice of a few thousandths of a second and then the next. The change is so quick that all seem to run at once. When somebody waits, for a key, a disk or the network, his turn is given away at once. That is why sleeping costs nothing.

**Threads.** A process can have several workers who share the same memory: threads. `ps -eLf` shows them, column `NLWP` counts them. A program with four threads can use 400 percent of the processor in `top`. That is not a mistake: 100 percent means **one** processor.

**What is state `D` really?** The process is inside the kernel, in the middle of talking to a disk. The kernel does not allow even `KILL` here, because a half-finished write could damage the disk's order. When the disk answers, the signal is delivered. If a network disk never answers, the process stays. Then you repair the disk or the network, not the process.

**How the OOM killer chooses.** Each process gets a number of points, mainly from its memory. You can see it in `/proc/PID/oom_score`, and you can protect an important service with `OOMScoreAdjust` in its service file. Protecting everything protects nothing.

**Core dumps.** When a program dies of `SEGV`, the kernel can save a picture of its memory at that moment. Programmers find the fault with it. On Ubuntu the tool `coredumpctl` from the package `systemd-coredump` lists them.

## Check yourself

1. What is the difference between a program and a process? (concept)
2. Which signal does `kill 4711` send, and may the process ignore it? (C)
3. Exit status 143, and 137. What happened? (C)
4. `ps` shows 1 percent for a process, `top` shows 98. Who is right? (D)
5. The load is 6, the machine has 8 processors. Is that a problem? (D)
6. Why does `kill -9` not help against a zombie? (F)
7. `df` says 100 percent, `du` finds only half of it. What do you look for? (F)
8. How do you find out which program holds port 80? (F)
9. A backup makes the server slow by day. Name two ways without stopping it. (D)
10. How do you recognise a memory leak? (E)

**Answers.** 1: a file on the disk, and that file while it runs. 2: `TERM`; yes. 3: ended by `TERM`; ended by `KILL`, perhaps by the kernel for lack of memory. 4: both: the average since the start, and now. 5: no, six of eight are busy. 6: it has ended already; only its parent can remove the entry. 7: a deleted file that is still open, with `lsof +L1`. 8: `sudo ss -ltnp "sport = :80"`. 9: `renice`, `CPUQuota`; or run it at night. 10: measure several times; the memory only grows.

If you had fewer than eight right, repeat the parts in brackets.

## Your variation

1. **Easy.** Let `procwatch.sh` print a short line `OK` or `PROBLEM` at the very top, so that one sees it on a phone. *Hint: collect the text in a file first.*
2. **Medium.** Write `leakwatch.sh PID MINUTES`, which measures the memory every minute and says at the end whether it grew steadily. *Hint: a file with one number in each line; compare each with the one before.*
3. **Hard.** Extend `stop-nicely.sh` with `--tree`: the whole family, children first. Take care that nothing new is started in between. *Hint: `pgrep -P` in a function that calls itself; freeze the parent with `STOP` first.*

## Quick reference

| I want to | Command |
|---|---|
| see everything, the hungriest first | `ps -eo pid,ppid,user,stat,pcpu,rss,etime,args --sort=-pcpu` |
| see it live | `top` (`1`, `M`, `P`, `q`), `htop` |
| find by name | `pgrep -a NAME`, `pgrep -af TEXT` |
| see the family | `pstree -sp PID` |
| stop politely, freeze, go on | `kill PID`, `kill -STOP PID`, `kill -CONT PID` |
| use force | `kill -KILL PID` |
| run in the background, survive signing out | `COMMAND &`, `nohup COMMAND > log 2>&1 &` |
| be polite | `nice -n 19 COMMAND`, `renice -n 10 -p PID` |
| set limits | `sudo systemd-run -p MemoryMax=200M -p CPUQuota=20% COMMAND` |
| who holds a port, a file, a deleted file | `sudo ss -ltnp`, `sudo lsof FILE`, `sudo lsof +L1` |
| what is it waiting for | `sudo strace -p PID` |
| whom did the kernel end | `sudo journalctl -k \| grep -i "out of memory"` |

## Workplace note

When a server is slow, everybody in the room has an opinion, and somebody will say "just restart it". Often that helps, and nobody ever learns what it was, so it comes back next Saturday. Take two minutes before the restart: `top`, `ps`, `journalctl -k`, and save what you saw. The person who can say on Monday *what* it was is the one whom they call next time, and soon the one who decides.
