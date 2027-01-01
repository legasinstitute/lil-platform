---
id: m2-systemd
lang: en
title: "systemd: managing services"
minutes: 420
outcomes:
  - "Start, stop, enable and disable services, and prove with a real restart that they come back."
  - "Read a service's state and its log, and find the line that matters."
  - "Repair the five usual ways in which a service fails to start."
  - "Change a service that belongs to Ubuntu without touching its original file."
  - "Build two finished tools: a doctor for one service, and a check for all services that must run."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Sorie Kanu
**Subject:** It ran for a year, and then it did not

Last night the power failed in Bo. The server started again by itself at six, as it should. At nine the shop rang: no stock lists.

The program that makes them had been started by hand a year ago. It ran, so everybody forgot about it. Nobody had told the server that it should also start **after a restart**. The mistake was a year old, and it showed itself in one night.

I want every service on our servers to be one of two things: known and coming back by itself, or switched off. And when one does not start, I want you to find the reason in five minutes, from the log, without guessing.

## Before you begin

You need the lesson before this one: processes, `TERM` and `KILL`, exit statuses. Work in five sittings of about ninety minutes.

**You will restart your machine several times.** Do that on your practice machine only, and save your other work first. In WSL, a restart means: type `wsl --shutdown` in PowerShell, wait ten seconds, and open Ubuntu again.

```console
$ mkdir -p ~/lil/linux/w03/services && cd ~/lil/linux/w03/services
$ ps -p 1 -o comm=
systemd
```

If the answer is `systemd`, you are ready. If it is something else, for example in an old WSL, type `wsl --update` and `wsl --shutdown` in PowerShell, and try again.

## Concept

### 1. A caretaker for programs

A **service** is a program that runs without anybody sitting in front of it: the web server, the database, the clock. Somebody must start it in the morning, look after it, start it again when it falls over, and write down what happened. On nearly every modern Linux this caretaker is **systemd**. It is process number 1, the first one after the kernel and the parent of all others.

You talk to it with two commands:

| Command | For |
|---|---|
| `systemctl` | tell the caretaker what to do, and ask how things are |
| `journalctl` | read the caretaker's diary |

### 2. Units

Everything that systemd looks after is called a **unit**, and each unit is described in a small text file. The ending tells you the kind:

| Ending | Kind |
|---|---|
| `.service` | a program |
| `.timer` | starts something at a certain time |
| `.socket` | opens a door, and starts the program when the first visitor knocks |
| `.mount` | a disk that is attached |
| `.target` | a group of units: "everything for normal work" |

If you leave the ending out, `systemctl` means `.service`.

### 3. Two switches, not one

This is the heart of the lesson, and of the ticket. Every service has **two** switches that know nothing of each other:

| | Question | On | Off |
|---|---|---|---|
| **active** | does it run **now**? | `start` | `stop` |
| **enabled** | shall it start **by itself when the machine starts**? | `enable` | `disable` |

So there are four situations:

| | enabled | disabled |
|---|---|---|
| **active** | good: runs, and will come back | **a trap**: runs, but not after the next restart |
| **inactive** | something is wrong: it should run | good, if nobody needs it |

The program in Bo was in the box "active, disabled" for a year.

### 4. Where the files are

| Folder | Who writes there | You |
|---|---|---|
| `/usr/lib/systemd/system` | Ubuntu and its packages | never change anything here. The next update overwrites it |
| `/etc/systemd/system` | the administrator | here are your own services and your changes. **Wins** over the first |
| `/run/systemd/system` | made for this session | gone after a restart |

### 5. The way to the fault

When a service does not run, go this way every time. Do not jump:

1. **`systemctl status NAME`**: what is its state, and what was the last result?
2. **`journalctl -u NAME`**: what did it say itself, just before the end?
3. **Read the unit file:** `systemctl cat NAME`: what was systemd supposed to do?
4. **Try the command by hand, as the same user.** Then you see the error directly.
5. Repair **one** thing, `daemon-reload` if you changed the unit file, start, look again.

## Watch it done

The stock lists have stopped. Sorie builds the case for you and then solves it. The file that he writes is a complete unit; you learn each line in part B.

```console
$ printf '%s\n' '#!/usr/bin/env bash' 'folder=$(cat /etc/kfl-stock.conf) || exit 1' 'echo "writing the stock list into $folder"' 'exec sleep infinity' | sudo tee /usr/local/bin/kfl-stock > /dev/null
$ sudo chmod 755 /usr/local/bin/kfl-stock
$ printf '%s\n' '[Unit]' 'Description=KFL stock lists' '[Service]' 'ExecStart=/usr/local/bin/kfl-stock' '[Install]' 'WantedBy=multi-user.target' | sudo tee /etc/systemd/system/kfl-stock.service > /dev/null
$ sudo systemctl daemon-reload; sudo systemctl start kfl-stock
$ sleep 1; systemctl status kfl-stock --no-pager   # fails
× kfl-stock.service - KFL stock lists
     Loaded: loaded (/etc/systemd/system/kfl-stock.service; disabled; preset: enabled)
     Active: failed (Result: exit-code) since Thu 2026-12-31 12:28:51 UTC; 959ms ago
   Duration: 295ms
    Process: 352 ExecStart=/usr/local/bin/kfl-stock (code=exited, status=1/FAILURE)
   Main PID: 352 (code=exited, status=1/FAILURE)
        CPU: 258ms

Dec 31 12:28:51 kfl-lab01 systemd[1]: Started kfl-stock.service - KFL stock lists.
Dec 31 12:28:51 kfl-lab01 kfl-stock[354]: cat: /etc/kfl-stock.conf: No such file or …ctory
Dec 31 12:28:51 kfl-lab01 systemd[1]: kfl-stock.service: Main process exited, code=e…ILURE
Dec 31 12:28:51 kfl-lab01 systemd[1]: kfl-stock.service: Failed with result 'exit-code'.
Hint: Some lines were ellipsized, use -l to show in full.
```

"First I read, then I think. `Active: failed`. The result is `exit-code`, and the status is 1. So the program did start, and it gave up by itself. **systemd is not to blame; the program is unhappy.** What did it say? The lines at the bottom are the last ones of its log. I read them all:"

```console
$ sudo journalctl -u kfl-stock --no-pager -o cat
Started kfl-stock.service - KFL stock lists.
cat: /etc/kfl-stock.conf: No such file or directory
kfl-stock.service: Main process exited, code=exited, status=1/FAILURE
kfl-stock.service: Failed with result 'exit-code'.
```

"There: `/etc/kfl-stock.conf: No such file or directory`. It cannot find its settings. That is a sentence I can work with."

```console
$ echo /srv/stock | sudo tee /etc/kfl-stock.conf
/srv/stock
$ sudo systemctl start kfl-stock; sleep 1; systemctl is-active kfl-stock
active
$ systemctl is-enabled kfl-stock   # fails
disabled
```

"It runs. Am I finished? **No.** `disabled`. That is exactly how it was in Bo. The second switch:"

```console
$ sudo systemctl enable kfl-stock
Created symlink /etc/systemd/system/multi-user.target.wants/kfl-stock.service → /etc/systemd/system/kfl-stock.service.
$ systemctl is-active kfl-stock; systemctl is-enabled kfl-stock
active
enabled
```

"Two answers, both right. Now I am finished."

## Lab

### Part A. Look around (sitting 1)

**A1. One service, line by line.** `cron` starts the nightly jobs. Everybody may ask:

```console
$ sudo systemctl status cron --no-pager
● cron.service - Regular background program processing daemon
     Loaded: loaded (/usr/lib/systemd/system/cron.service; enabled; preset: enabled)
     Active: active (running) since Thu 2026-12-31 12:27:49 UTC; 1min 8s ago
       Docs: man:cron(8)
   Main PID: 245 (cron)
      Tasks: 1 (limit: 1727)
     Memory: 432.0K (peak: 1.5M)
        CPU: 209ms
     CGroup: /system.slice/cron.service
             └─245 /usr/sbin/cron -f -P

Dec 31 12:27:49 kfl-lab01 systemd[1]: Started cron.service - Regular background prog…emon.
Dec 31 12:27:50 kfl-lab01 (cron)[245]: cron.service: Referenced but unset environmen…_OPTS
Dec 31 12:27:50 kfl-lab01 cron[245]: (CRON) INFO (pidfile fd = 3)
Dec 31 12:27:50 kfl-lab01 cron[245]: (CRON) INFO (Running @reboot jobs)
Hint: Some lines were ellipsized, use -l to show in full.
```

| Line | Says |
|---|---|
| the dot in front | on your screen: green runs, red failed, white is off |
| `Loaded:` | which file describes it, and after the semicolon: `enabled` or `disabled` |
| `Active:` | the state now, and since when |
| `Main PID:` | its process number. You know what to do with it from the last lesson |
| `Tasks`, `Memory`, `CPU` | what it uses |
| `CGroup:` | all its processes |
| the lines at the end | the last lines of its log |

**A2. Short questions for scripts.** They answer with one word and with the exit status:

```console
$ systemctl is-active cron
active
$ systemctl is-enabled cron
enabled
$ systemctl is-failed cron   # fails
active
$ systemctl is-active no-such-service   # fails
inactive
```

**A3. All of them.** Two lists that beginners mix up:

```console
$ systemctl list-units --type=service --state=running --no-pager --no-legend
  cron.service               loaded active running Regular background program processing …
  dbus.service               loaded active running D-Bus System Message Bus
  getty@tty1.service         loaded active running Getty on tty1
  kfl-stock.service          loaded active running KFL stock lists
  rsyslog.service            loaded active running System Logging Service
  serial-getty@ttyS0.service loaded active running Serial Getty on ttyS0
  serial-getty@ttyS1.service loaded active running Serial Getty on ttyS1
  systemd-journald.service   loaded active running Journal Service
  systemd-logind.service     loaded active running User Login Management
  systemd-networkd.service   loaded active running Network Configuration
  systemd-udevd.service      loaded active running Rule-based Manager for Device Events a…
  user@1000.service          loaded active running User Manager for UID 1000
$ systemctl list-unit-files --type=service --state=enabled --no-pager --no-legend | head -8
cron.service                      enabled enabled
dmesg.service                     enabled enabled
e2scrub_reap.service              enabled enabled
getty@.service                    enabled enabled
kfl-stock.service                 enabled enabled
rsyslog.service                   enabled enabled
systemd-network-generator.service enabled enabled
systemd-networkd.service          enabled enabled
$ systemctl --failed --no-pager
  UNIT LOAD ACTIVE SUB DESCRIPTION

0 loaded units listed.
```

The first list shows what runs **now**. The second shows what is meant to start **with the machine**. The third is the first question on every server in the morning.

**A4. Read a unit file** without looking for it:

```console
$ systemctl cat cron
# /usr/lib/systemd/system/cron.service
[Unit]
Description=Regular background program processing daemon
Documentation=man:cron(8)
After=remote-fs.target nss-user-lookup.target

[Service]
EnvironmentFile=-/etc/default/cron
ExecStart=/usr/sbin/cron -f -P $EXTRA_OPTS
IgnoreSIGPIPE=false
KillMode=process
Restart=on-failure
SyslogFacility=cron

[Install]
WantedBy=multi-user.target
```

The first line, with `#`, says where the file is. **A5. Ask for one single fact.** `show` knows some two hundred of them for each service:

```console
$ systemctl show cron -p MainPID -p ActiveEnterTimestamp -p Restart -p FragmentPath
Restart=on-failure
MainPID=245
FragmentPath=/usr/lib/systemd/system/cron.service
ActiveEnterTimestamp=Thu 2026-12-31 12:27:49 UTC
```

**Try it yourself, round 1.**

1. Is `ssh` running? Will it run after a restart? (On Ubuntu 24.04 the answer has a surprise. Look at `ssh.socket` too.)
2. Which file describes `rsyslog`, and which command does it start?
3. How many services are running?
4. Find a service that is enabled and does not run. Is that a fault?

**Answers.**

```console
$ systemctl is-active ssh ssh.socket; systemctl is-enabled ssh ssh.socket
inactive
active
disabled
enabled
$ systemctl show rsyslog -p FragmentPath -p ExecStart | cut -c1-90
ExecStart={ path=/usr/sbin/rsyslogd ; argv[]=/usr/sbin/rsyslogd -n -iNONE ; ignore_errors=
FragmentPath=/usr/lib/systemd/system/rsyslog.service
$ systemctl list-units --type=service --state=running --no-legend --no-pager | wc -l
12
```

1: the **socket** waits at the door, and systemd starts the service when the first visitor comes. So `ssh` may be inactive and disabled, and signing in works all the same. 4: often not. Many services do one thing at the start and end, for example `apparmor`. Their state is `active (exited)` or `inactive (dead)` with the result `success`.

### Part B. Your first service (sitting 2)

**B1. The program.** It writes one line every ten seconds. Any program can be a service: a script, Python, Java, whatever.

Save this as `heartbeat.sh`:

```bash
#!/usr/bin/env bash
# file: heartbeat.sh
# Says every few seconds that this machine is alive.
seconds=${INTERVAL:-10}
trap 'echo "heartbeat: goodbye"; exit 0' TERM
echo "heartbeat: started, one line every $seconds seconds"
while true; do
  echo "heartbeat: load $(cut -d' ' -f1 /proc/loadavg)"
  sleep "$seconds" &
  wait $!
done
```

`sleep ... & wait` looks strange. While Bash waits for a program in front, it does not listen to signals. With `wait` it does, and so the service stops at once and not after ten seconds.

**Always try it by hand first:**

```console
$ INTERVAL=1 timeout 3 bash heartbeat.sh; echo "exit status $?"
heartbeat: started, one line every 1 seconds
heartbeat: load 1.57
heartbeat: load 1.57
heartbeat: load 1.44
heartbeat: goodbye
exit status 124
$ sudo install -m 755 heartbeat.sh /usr/local/bin/heartbeat
```

It must not stay in your home folder: a service belongs to the machine, not to a person who may leave. `timeout` sent `TERM` after three seconds, and the program said goodbye. 124 is the way in which `timeout` says "the time was up".

**B2. The unit file.**

Save this as `heartbeat.service`:

```ini
[Unit]
Description=Says that this machine is alive
Documentation=https://legasinstitute.com

[Service]
ExecStart=/usr/local/bin/heartbeat
Environment=INTERVAL=5
DynamicUser=yes
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

| Line | Means |
|---|---|
| `[Unit]` | general things: name, order, needs |
| `Description` | one line for people. You see it in every list |
| `[Service]` | how the program is run |
| `ExecStart` | the command. **Always with the full path.** It is not a shell: `~`, `>` and `\|` do not work here |
| `Environment` | variables for the program |
| `DynamicUser=yes` | run it as a user that exists only while it runs, with no rights. Never as `root` without a reason |
| `Restart=on-failure` | if it falls over, start it again |
| `[Install]` | what `enable` does |
| `WantedBy=multi-user.target` | "I belong to the normal working state of this machine" |

**B3. Check, install, tell systemd.** Like `sshd -t`, there is a test:

```console
$ systemd-analyze verify ./heartbeat.service && echo "no mistakes found"
no mistakes found
$ sudo install -m 644 heartbeat.service /etc/systemd/system/
$ sudo systemctl daemon-reload
```

`daemon-reload` means: "read the unit files again". Do it after **every** change of a unit file. It does not touch running services.

**B4. The first switch.**

```console
$ sudo systemctl start heartbeat
$ sleep 8; systemctl status heartbeat --no-pager | cat
● heartbeat.service - Says that this machine is alive
     Loaded: loaded (/etc/systemd/system/heartbeat.service; disabled; preset: enabled)
     Active: active (running) since Thu 2026-12-31 12:29:09 UTC; 8s ago
       Docs: https://legasinstitute.com
   Main PID: 471 (bash)
      Tasks: 2 (limit: 1727)
     Memory: 820.0K (peak: 1.5M)
        CPU: 502ms
     CGroup: /system.slice/heartbeat.service
             ├─471 bash /usr/local/bin/heartbeat
             └─476 sleep 5

Dec 31 12:29:09 kfl-lab01 systemd[1]: Started heartbeat.service - Says that this machine is alive.
Dec 31 12:29:10 kfl-lab01 heartbeat[471]: heartbeat: started, one line every 5 seconds
Dec 31 12:29:10 kfl-lab01 heartbeat[471]: heartbeat: load 1.41
Dec 31 12:29:15 kfl-lab01 heartbeat[471]: heartbeat: load 1.29
$ ps -o user,pid,args -p "$(systemctl show heartbeat -p MainPID --value)"
USER         PID COMMAND
heartbe+     471 bash /usr/local/bin/heartbeat
```

No `&`, no `nohup`, and nobody has to stay signed in. Everything that the program prints is in the log.

**B5. The restart test.** It runs. Now do what happened in Bo:

```console
$ systemctl is-active heartbeat; systemctl is-enabled heartbeat   # fails
active
disabled
$ sudo reboot
$ systemctl is-active heartbeat   # fails
inactive
```

You signed in again, and the service is not there. Nothing is broken. We only forgot the second switch:

```console
$ sudo systemctl enable heartbeat
Created symlink /etc/systemd/system/multi-user.target.wants/heartbeat.service → /etc/systemd/system/heartbeat.service.
$ sudo reboot
$ systemctl is-active heartbeat; systemctl is-enabled heartbeat
active
enabled
```

It is there, and nobody had to start it. **This is the only real proof.** Look at the line that `enable` printed: it made a link in the folder `multi-user.target.wants`. That is all that `enable` does.

**B6. All the switches.**

| Command | Now | After a restart |
|---|---|---|
| `start`, `stop` | on, off | unchanged |
| `restart` | off and on | unchanged |
| `reload` | reads its settings, does not stop | unchanged |
| `enable`, `disable` | **unchanged** | on, off |
| `enable --now`, `disable --now` | on, off | on, off |
| `mask`, `unmask` | cannot be started at all, not even by hand | the same |

```console
$ cd ~/lil/linux/w03/services
$ sudo systemctl disable --now heartbeat
Removed "/etc/systemd/system/multi-user.target.wants/heartbeat.service".
$ systemctl is-active heartbeat; systemctl is-enabled heartbeat   # fails
inactive
disabled
$ sudo rm /etc/systemd/system/heartbeat.service; sudo ln -s /dev/null /etc/systemd/system/heartbeat.service; sudo systemctl daemon-reload
$ sudo systemctl start heartbeat   # fails
Failed to start heartbeat.service: Unit heartbeat.service is masked.
$ sudo rm /etc/systemd/system/heartbeat.service; sudo install -m 644 heartbeat.service /etc/systemd/system/; sudo systemctl daemon-reload
$ sudo systemctl enable --now heartbeat
Created symlink /etc/systemd/system/multi-user.target.wants/heartbeat.service → /etc/systemd/system/heartbeat.service.
```

The three lines in the middle show what `mask` does inside: it replaces the unit file by a link to nothing. For services from Ubuntu's packages you simply type `sudo systemctl mask NAME`. Use it for services that another program would otherwise start again and again.

**Try it yourself, round 2.** Write a second service, `diskwatch`, that prints every 20 seconds how full the main disk is. It must not run as root, must come back after a restart, and must stop at once. Prove all three.

**One good answer:**

Save this as `diskwatch.sh`:

```bash
#!/usr/bin/env bash
# file: diskwatch.sh
trap 'exit 0' TERM
while true; do
  echo "diskwatch: $(df --output=pcent / | tail -1 | tr -d ' ') full"
  sleep 20 &
  wait $!
done
```

Save this as `diskwatch.service`:

```ini
[Unit]
Description=Reports how full the main disk is

[Service]
ExecStart=/usr/local/bin/diskwatch
DynamicUser=yes
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```console
$ sudo install -m 755 diskwatch.sh /usr/local/bin/diskwatch
$ systemd-analyze verify ./diskwatch.service && sudo install -m 644 diskwatch.service /etc/systemd/system/
$ sudo systemctl daemon-reload; sudo systemctl enable --now diskwatch
Created symlink /etc/systemd/system/multi-user.target.wants/diskwatch.service → /etc/systemd/system/diskwatch.service.
$ sleep 2; ps -o user=,args= -p "$(systemctl show diskwatch -p MainPID --value)"
diskwat+ bash /usr/local/bin/diskwatch
$ time sudo systemctl stop diskwatch

real    0m0.363s
user    0m0.136s
sys     0m0.053s
$ sudo reboot
$ systemctl is-active diskwatch; sudo journalctl -u diskwatch -b --no-pager -o cat | tail -1
active
diskwatch: 7% full
```

*A good place to stop.*

### Part C. The diary (sitting 3)

Everything that a service prints, and everything that systemd does with it, goes into the **journal**.

**C1. The options that you need every day.**

```console
$ cd ~/lil/linux/w03/services
$ sudo journalctl -u heartbeat --no-pager -n 4
Dec 31 12:32:06 kfl-lab01 heartbeat[257]: heartbeat: load 2.91
Dec 31 12:32:11 kfl-lab01 heartbeat[257]: heartbeat: load 2.67
Dec 31 12:32:16 kfl-lab01 heartbeat[257]: heartbeat: load 2.46
Dec 31 12:32:21 kfl-lab01 heartbeat[257]: heartbeat: load 2.26
$ sudo journalctl -u heartbeat --no-pager -n 2 -o cat
heartbeat: load 2.46
heartbeat: load 2.26
$ sudo journalctl -u heartbeat --since "1 minute ago" --no-pager | wc -l
13
```

| Option | Shows |
|---|---|
| `-u NAME` | only this unit |
| `-n 20` | the last 20 lines |
| `-f` | follows: new lines appear as they come. Leave with Ctrl+C |
| `-e` | jumps to the end |
| `--since "10 minutes ago"`, `--since today`, `--since "2026-12-30 06:00" --until "2026-12-30 07:00"` | a time |
| `-p err` | only errors and worse |
| `-b`, `-b -1` | since this start, during the start before |
| `-k` | only the kernel |
| `-g WORD` | only lines with this word |
| `-o cat` | only the text, without time and name |

**C2. What happened before the restart?** After a power cut this is the most important question. The machine numbers its starts: 0 is now, -1 the one before:

```console
$ sudo journalctl --list-boots --no-pager
IDX BOOT ID                          FIRST ENTRY                 LAST ENTRY
 -3 26f69fa4c0fc482fab52fb135c81223b Thu 2026-12-31 12:27:46 UTC Thu 2026-12-31 12:29:20 UTC
 -2 f8601bed1b9f4b2495fa2874d62fbf4d Thu 2026-12-31 12:29:34 UTC Thu 2026-12-31 12:30:13 UTC
 -1 cd3fbcc9fd194572bba0d1dd7d679110 Thu 2026-12-31 12:30:26 UTC Thu 2026-12-31 12:31:27 UTC
  0 90c5954dfa044377aa3a5820e4ef80ea Thu 2026-12-31 12:31:46 UTC Thu 2026-12-31 12:32:24 UTC
$ sudo journalctl -b -1 -u heartbeat --no-pager -o cat | tail -3
Stopping heartbeat.service - Says that this machine is alive...
heartbeat.service: Deactivated successfully.
Stopped heartbeat.service - Says that this machine is alive.
$ sudo journalctl -b -1 --no-pager -o short -n 3
Dec 31 12:31:27 kfl-lab01 systemd-shutdown[1]: Sending SIGTERM to remaining processes...
Dec 31 12:31:27 kfl-lab01 systemd-journald[180]: Received SIGTERM from PID 1 (systemd-shutdow).
Dec 31 12:31:27 kfl-lab01 systemd-journald[180]: Journal stopped
```

If the last lines of `-b -1` speak of shutting down in good order, somebody restarted the machine. If the diary simply breaks off in the middle of ordinary work, the power failed or the machine crashed.

**C3. Only the bad news.**

```console
$ sudo journalctl -p err -b --no-pager | tail -5
Dec 31 12:31:57 kfl-lab01 login[277]: PAM unable to dlopen(pam_lastlog.so): /usr/lib/security/pam_lastlog.so: cannot open shared object file: No such file or directory
Dec 31 12:31:57 kfl-lab01 login[277]: PAM adding faulty module: pam_lastlog.so
```

| Level | Number | Meaning |
|---|---|---|
| `emerg`, `alert`, `crit` | 0 to 2 | act now |
| `err` | 3 | something failed |
| `warning` | 4 | look when you have time |
| `notice`, `info`, `debug` | 5 to 7 | for your information |

`-p err` means "3 and worse". A healthy machine may show a few lines here, often about hardware. Learn what is normal on yours.

**C4. Your own lines.** `logger` writes into the journal. Use it in scripts, so that others can see what your script did:

```console
$ logger -t stocktake -p user.warning "42 bags missing in Bo"
$ sudo journalctl -t stocktake --no-pager -o short
Dec 31 12:32:25 kfl-lab01 stocktake[379]: 42 bags missing in Bo
```

**C5. How big is the diary?** It limits itself, but you may tidy up:

```console
$ sudo journalctl --disk-usage
Archived and active journals take up 50.0M in the file system.
$ sudo journalctl --rotate --vacuum-time=30d 2>&1 | tail -1
Vacuuming done, freed 0B of archived journals from /run/log/journal.
```

| Two diaries | Where | Best for |
|---|---|---|
| the journal | `/var/log/journal`, not a text file | searching by unit, time and level |
| ordinary text files | `/var/log/syslog`, `/var/log/auth.log` | `grep`, `tail`, and sending to another server |

Ubuntu Server writes both. The text files are made by `rsyslog`, which listens to the journal.

**Try it yourself, round 3.**

1. When was `cron` last started?
2. How many lines did `heartbeat` write in the last two minutes?
3. Show all uses of `sudo` in this start of the machine, only the commands.
4. Write a line as `ama-test` with the level `err`, and find it with `-p`.

**Answers.**

```console
$ systemctl show cron -p ActiveEnterTimestamp --value
Thu 2026-12-31 12:31:52 UTC
$ sudo journalctl -u heartbeat --since "2 minutes ago" --no-pager -o cat | wc -l
31
$ sudo journalctl -b -t sudo --no-pager -o cat | grep -o "COMMAND=.*" | tail -3
COMMAND=/usr/bin/journalctl --rotate --vacuum-time=30d
COMMAND=/usr/bin/journalctl -u heartbeat --since '2 minutes ago' --no-pager -o cat
COMMAND=/usr/bin/journalctl -b -t sudo --no-pager -o cat
$ logger -t ama-test -p user.err "this is only a test"; sleep 1; sudo journalctl -p err -t ama-test --no-pager -o cat
this is only a test
```

### Part D. Five services that do not start (sitting 4)

You learn repairing by repairing. Here are the five usual faults. For each one: build it, read `status` and the journal, understand, repair. **Cover the explanation with your hand and try first.**

**D1. The path is wrong.**

```console
$ sudo sed -i 's#^ExecStart=.*#ExecStart=/usr/local/bin/heart-beat#' /etc/systemd/system/heartbeat.service
$ sudo systemctl daemon-reload; sudo systemctl restart heartbeat; sleep 2
$ systemctl show heartbeat -p Result -p ExecMainStatus -p NRestarts; sudo journalctl -u heartbeat --no-pager -o cat | grep -v "load" | tail -5
Result=exit-code
NRestarts=4
ExecMainStatus=203
heartbeat.service: Failed with result 'exit-code'.
heartbeat.service: Scheduled restart job, restart counter is at 5.
heartbeat.service: Start request repeated too quickly.
heartbeat.service: Failed with result 'exit-code'.
Failed to start heartbeat.service - Says that this machine is alive.
```

`status=203/EXEC`. **203** means: systemd could not start the program at all. The path is wrong, the file is not executable (`chmod +x`), or its first line, `#!`, names a program that does not exist.

**D2. The user does not exist.**

```console
$ sudo install -m 644 heartbeat.service /etc/systemd/system/
$ sudo sed -i 's/^DynamicUser=yes/User=heart/' /etc/systemd/system/heartbeat.service
$ sudo systemctl daemon-reload; sudo systemctl reset-failed heartbeat; sudo systemctl restart heartbeat; sleep 2
$ sudo journalctl -u heartbeat --no-pager -o cat | grep -E "217|credentials" | tail -2
heartbeat.service: Failed to determine user credentials: No such process
heartbeat.service: Main process exited, code=exited, status=217/USER
```

`217/USER`: the user in the unit file is unknown. Create it, or correct the name.

**D3. The program itself fails.** This was the case in "Watch it done": status 1, or another small number. The meaning of small numbers is decided by the program. So **its own words** in the journal count.

```console
$ sudo install -m 644 heartbeat.service /etc/systemd/system/
$ sudo sed -i 's/^Environment=.*/Environment=INTERVAL=often/' /etc/systemd/system/heartbeat.service
$ sudo systemctl daemon-reload; sudo systemctl reset-failed heartbeat; sudo systemctl restart heartbeat; sleep 3
$ systemctl is-active heartbeat
active
$ sudo journalctl -u heartbeat --since "4 seconds ago" --no-pager -o cat | tail -4
Try 'sleep --help' for more information.
heartbeat: load 2.03
sleep: invalid time interval ‘often’
Try 'sleep --help' for more information.
```

Look closely: it is `active`, and yet it is sick! `sleep` does not understand "often", so the loop turns without a pause and fills the diary. **Active does not mean healthy.** It only means that a process exists. Stop it at once:

```console
$ sudo systemctl stop heartbeat
```

**D4. "Start request repeated too quickly".** The program falls over, is started again, falls over again. After five times within ten seconds systemd gives up:

```console
$ sudo install -m 644 heartbeat.service /etc/systemd/system/
$ sudo sed -i 's#^ExecStart=.*#ExecStart=/usr/bin/false#' /etc/systemd/system/heartbeat.service
$ sudo systemctl daemon-reload; sudo systemctl start heartbeat; sleep 4
$ sudo systemctl start heartbeat; sleep 1; sudo journalctl -u heartbeat --no-pager -o cat | grep -E "too quickly|Scheduled" | tail -3
heartbeat.service: Start request repeated too quickly.
heartbeat.service: Scheduled restart job, restart counter is at 1.
heartbeat.service: Scheduled restart job, restart counter is at 2.
$ systemctl show heartbeat -p Result -p NRestarts
Result=success
NRestarts=3
```

This message is **not the cause**. It only says that systemd is tired of trying. The cause stands above, at the first failure. After the repair you must tell systemd to forget its anger: `systemctl reset-failed NAME`.

**D5. The unit file has a mistake.**

```console
$ sudo install -m 644 heartbeat.service /etc/systemd/system/
$ sudo sed -i 's/^Restart=.*/Restart=on-failur/; s/^\[Service\]/[Servise]/' /etc/systemd/system/heartbeat.service
$ sudo systemctl daemon-reload; sudo systemctl reset-failed heartbeat; sudo systemctl start heartbeat   # fails
Failed to start heartbeat.service: Unit heartbeat.service has a bad unit file setting.
See system logs and 'systemctl status heartbeat.service' for details.
$ systemd-analyze verify /etc/systemd/system/heartbeat.service   # fails
/etc/systemd/system/heartbeat.service:5: Unknown section 'Servise'. Ignoring.
heartbeat.service: Service has no ExecStart=, ExecStop=, or SuccessAction=. Refusing.
Unit heartbeat.service has a bad unit file setting.
```

`verify` names the file, the line and the word. systemd itself often only **ignores** a line that it does not know, and then a setting that you believe in has no effect. So run `verify` after every change.

**Repair everything** and see that it is well:

```console
$ sudo install -m 644 heartbeat.service /etc/systemd/system/
$ sudo systemctl daemon-reload; sudo systemctl reset-failed heartbeat; sudo systemctl start heartbeat; sleep 1; systemctl is-active heartbeat
active
```

**The table to keep:**

| You see | Means | Look at |
|---|---|---|
| `203/EXEC` | the program could not be started | path, `chmod +x`, first line |
| `217/USER` | unknown user | `User=` |
| `200/CHDIR` | the working folder is missing | `WorkingDirectory=` |
| `226/NAMESPACE` | a folder named in the unit does not exist | `ReadWritePaths=` and its relatives |
| `1/FAILURE`, `2` ... | the program gave up | its own words in the journal |
| `9/KILL` with `oom-kill` | too little memory | `MemoryMax=`, a leak |
| `start request repeated too quickly` | failed too often in a short time | the **first** failure, further up |
| `timeout` | it did not become ready, or did not stop, in time | what is it waiting for? `strace` |

### Part E. Change a service that is not yours (sitting 5)

`cron` belongs to Ubuntu. You want it to restart after **any** end, and to be more polite. Never change the file in `/usr/lib`: the next update would silently undo it. You add a small file that contains **only the difference**, a **drop-in**.

**Way 1: `systemctl edit`.** It opens your editor, puts the file in the right place and reloads:

```console example
$ sudo systemctl edit cron
```

Between the two marked lines you type:

```ini
[Service]
Restart=always
Nice=5
```

**Way 2: by hand,** as scripts do it:

```console
$ sudo mkdir -p /etc/systemd/system/cron.service.d
$ printf '%s\n' '[Service]' 'Restart=always' 'Nice=5' | sudo tee /etc/systemd/system/cron.service.d/kfl.conf > /dev/null
$ sudo systemctl daemon-reload; sudo systemctl restart cron
$ systemctl cat cron | tail -5

# /etc/systemd/system/cron.service.d/kfl.conf
[Service]
Restart=always
Nice=5
$ systemctl show cron -p Restart -p Nice; ps -o ni,args -C cron
Restart=always
Nice=5
 NI COMMAND
  5 /usr/sbin/cron -f -P
```

`systemctl cat` shows the original and your addition below it. **Prove that it works:** end the process by force and see it come back:

```console
$ before=$(systemctl show cron -p MainPID --value); sudo kill -9 "$before"; sleep 2
$ after=$(systemctl show cron -p MainPID --value); echo "$before is now $after"; systemctl is-active cron
879 is now 890
active
```

**What was changed on this machine?** After six months nobody remembers. systemd does:

```console
$ systemd-delta --type=extended --no-pager | grep -A1 cron
[EXTENDED]   /usr/lib/systemd/system/cron.service → /etc/systemd/system/cron.service.d/kfl.conf
[EXTENDED]   /usr/lib/systemd/system/rc-local.service → /usr/lib/systemd/system/rc-local.service.d/debian.conf
$ sudo rm -r /etc/systemd/system/cron.service.d; sudo systemctl daemon-reload; sudo systemctl restart cron
$ systemctl show cron -p Restart -p Nice
Restart=on-failure
Nice=0
```

`sudo systemctl revert cron` does the same as the `rm`.

**One trap:** a few settings are **lists**, above all `ExecStart`. A second line does not replace the first, it is added. Empty the list first:

```ini
[Service]
ExecStart=
ExecStart=/usr/sbin/cron -f -L 15
```

### Part F. Who comes first?

A program needs its database. If the machine starts both at the same moment, the program may be quicker and fail. There are two different wishes, and beginners write only one of them:

| Line | Means |
|---|---|
| `After=db.service` | **order**: if both start, start me later |
| `Wants=db.service` | **need**: start it too. If it fails, I start all the same |
| `Requires=db.service` | **strict need**: without it I do not start, and if it is stopped I stop as well |

`Requires` without `After` starts both at the same time. You nearly always want both lines. Try it with two small services:

```console
$ printf '%s\n' '[Unit]' 'Description=Practice database' '[Service]' 'Type=oneshot' 'RemainAfterExit=yes' 'ExecStart=/bin/sh -c "echo database: opening; sleep 2; echo database: ready"' | sudo tee /etc/systemd/system/practice-db.service > /dev/null
$ printf '%s\n' '[Unit]' 'Description=Practice app' 'Requires=practice-db.service' 'After=practice-db.service' '[Service]' 'Type=oneshot' 'RemainAfterExit=yes' 'ExecStart=/bin/echo app: I can work now' | sudo tee /etc/systemd/system/practice-app.service > /dev/null
$ sudo systemctl daemon-reload; sudo systemctl start practice-app
$ sudo journalctl -u practice-db -u practice-app --no-pager -o cat | grep -E "^(database|app)"
database: opening
database: ready
app: I can work now
```

We started only the app. systemd started the database, waited until it was ready, and then the app. Now without `After`:

```console
$ sudo systemctl stop practice-db practice-app; sudo sed -i '/^After=/d' /etc/systemd/system/practice-app.service; sudo systemctl daemon-reload
$ sudo systemctl start practice-app; sleep 3; sudo journalctl -u practice-db -u practice-app --no-pager -o cat | grep -E "^(database|app)" | tail -3
app: I can work now
database: opening
database: ready
```

The app says "I can work now" while the database is still opening. In real life that is a fault that appears on some mornings and not on others.

```console
$ sudo systemctl stop practice-app practice-db; sudo rm /etc/systemd/system/practice-*.service; sudo systemctl daemon-reload
```

`Type` tells systemd when a service counts as started:

| `Type=` | Started when | For |
|---|---|---|
| `simple` (normal), `exec` | the process runs | most programs |
| `notify` | the program says "ready" itself | modern servers such as PostgreSQL |
| `oneshot` | the command has **finished** | preparations |
| `forking` | the first process has gone into the background | old programs |

**Why does the machine start so slowly?** Ask it:

```console
$ systemd-analyze
Startup finished in 6.279s (kernel) + 15.315s (userspace) = 21.595s
graphical.target reached after 14.714s in userspace.
$ systemd-analyze blame --no-pager | head -4
11.547s dev-vda.device
 3.435s systemd-networkd.service
 2.966s systemd-udev-trigger.service
 2.610s rsyslog.service
$ systemd-analyze critical-chain cron.service --no-pager | tail -4
              └─systemd-remount-fs.service @3.149s +1.692s
                └─systemd-journald.socket @1.997s
                  └─system.slice @1.837s
                    └─-.slice @1.833s
```

### Part G. Project 1: `svc-doctor.sh`

You now know the way to the fault. Put it into a tool that goes this way every time, for any service, and tells you in plain words what to do next.

Save this as `svc-doctor.sh`:

```bash
#!/usr/bin/env bash
# file: svc-doctor.sh
# Examines one service and explains its state in plain words. Changes nothing.
# Usage: sudo bash svc-doctor.sh NAME
# Exit status: 0 healthy, 1 something to look at, 2 wrong use
name=${1:-}
[ -n "$name" ] || { echo "Usage: sudo bash svc-doctor.sh NAME" >&2; exit 2; }
case "$name" in *.*) ;; *) name="$name.service" ;; esac
fact() { systemctl show "$name" -p "$1" --value; }

if [ "$(fact LoadState)" = "not-found" ]; then
  echo "$name does not exist here. Similar names:"
  systemctl list-unit-files --no-legend --no-pager | awk '{print "  " $1}' | grep -i -- "${1:0:3}" | head -5
  exit 2
fi

active=$(fact ActiveState); enabled=$(fact UnitFileState); result=$(fact Result); status=$(fact ExecMainStatus)
echo "$name: $(fact Description)"
echo "  now:            $active ($(fact SubState)) since $(fact StateChangeTimestamp)"
echo "  after restart:  ${enabled:-not installed}"
echo "  file:           $(fact FragmentPath)"
if [ -n "$(fact DropInPaths)" ]; then echo "  changed by:     $(fact DropInPaths)"; fi
if [ "$(fact MainPID)" -gt 0 ] 2>/dev/null; then
  echo "  process:        $(fact MainPID), user $(ps -o user= -p "$(fact MainPID)"), $(( $(ps -o rss= -p "$(fact MainPID)") / 1024 )) MB"
fi
echo "  restarts:       $(fact NRestarts)"
echo

problems=0
say() { echo "- $1"; problems=$((problems + 1)); }

if [ "$(fact NeedDaemonReload)" = "yes" ]; then say "The unit file was changed, and systemd has not read it. Run: sudo systemctl daemon-reload"; fi
if [ "$active" = "active" ] && [ "$enabled" = "disabled" ]; then say "It runs, but it will NOT come back after a restart. Run: sudo systemctl enable $name"; fi
if [ "$active" != "active" ] && [ "$enabled" = "enabled" ] && [ "$result" = "success" ] && [ "$(fact Type)" != "oneshot" ]; then
  say "It should run and does not. Nobody reports a fault, so somebody has stopped it, or its work is done."; fi
if [ "$(fact NRestarts)" -gt 3 ]; then say "It has fallen over $(fact NRestarts) times. Active is not healthy: read its log."; fi

if [ "$result" != "success" ]; then
  case "$result:$status" in
    *:203)              say "The program could not be started (203). Check the path, chmod +x and the first line: $(systemctl show "$name" -p ExecStart --value | grep -o 'path=[^ ]*')" ;;
    *:217)              say "The user in the unit file does not exist (217): '$(fact User)'" ;;
    *:200)              say "The working folder does not exist (200): $(fact WorkingDirectory)" ;;
    *:226)              say "A folder that the unit file names does not exist (226). Look at ReadWritePaths and similar lines." ;;
    oom-kill:*)         say "The kernel ended it, because it used too much memory. Limit: $(fact MemoryMax)" ;;
    timeout:*)          say "It took too long to start or to stop. What is it waiting for?" ;;
    start-limit-hit:*)  say "systemd has given up after several failures. The cause is the FIRST failure below." ;;
    *)                  say "The program gave up by itself with status $status. Its own words are below." ;;
  esac
  say "After the repair: sudo systemctl reset-failed $name && sudo systemctl start $name"
fi

if [ "$problems" -eq 0 ]; then echo "Healthy, as far as systemd can see."; exit 0; fi
echo
echo "The last lines of its log:"
journalctl -u "$name" -n 8 --no-pager -o short 2>/dev/null | cut -c1-140 | sed 's/^/  /'
exit 1
```

It asks `systemctl show` for single facts and compares them. The large `case` is your table from part D in the form of a program: `$result:$status` is one text such as `exit-code:203`, and `*` stands for anything.

**Test it with a healthy service, a forgotten one, two sick ones and one that does not exist:**

```console
$ sudo bash svc-doctor.sh cron
cron.service: Regular background program processing daemon
  now:            active (running) since Thu 2026-12-31 12:33:17 UTC
  after restart:  enabled
  file:           /usr/lib/systemd/system/cron.service
  process:        939, user root, 2 MB
  restarts:       0

Healthy, as far as systemd can see.
$ sudo systemctl disable heartbeat 2>/dev/null; sudo bash svc-doctor.sh heartbeat   # fails
heartbeat.service: Says that this machine is alive
  now:            active (running) since Thu 2026-12-31 12:33:06 UTC
  after restart:  disabled
  file:           /etc/systemd/system/heartbeat.service
  process:        834, user heartbeat, 4 MB
  restarts:       0

- It runs, but it will NOT come back after a restart. Run: sudo systemctl enable heartbeat.service

The last lines of its log:
  Dec 31 12:33:12 kfl-lab01 heartbeat[834]: heartbeat: load 1.62
  Dec 31 12:33:17 kfl-lab01 heartbeat[834]: heartbeat: load 1.57
  Dec 31 12:33:22 kfl-lab01 heartbeat[834]: heartbeat: load 1.52
  Dec 31 12:33:27 kfl-lab01 heartbeat[834]: heartbeat: load 1.48
  Dec 31 12:33:32 kfl-lab01 heartbeat[834]: heartbeat: load 1.44
  Dec 31 12:33:37 kfl-lab01 heartbeat[834]: heartbeat: load 1.41
  Dec 31 12:33:43 kfl-lab01 heartbeat[834]: heartbeat: load 1.37
  Dec 31 12:33:48 kfl-lab01 heartbeat[834]: heartbeat: load 1.34
$ sudo sed -i 's#^ExecStart=.*#ExecStart=/usr/local/bin/heart-beat#' /etc/systemd/system/heartbeat.service; sudo systemctl daemon-reload; sudo systemctl restart heartbeat; sleep 5
$ sudo bash svc-doctor.sh heartbeat   # fails
heartbeat.service: Says that this machine is alive
  now:            failed (failed) since Thu 2026-12-31 12:33:53 UTC
  after restart:  disabled
  file:           /etc/systemd/system/heartbeat.service
  restarts:       5

- It has fallen over 5 times. Active is not healthy: read its log.
- The program could not be started (203). Check the path, chmod +x and the first line: path=/usr/local/bin/heart-beat
- After the repair: sudo systemctl reset-failed heartbeat.service && sudo systemctl start heartbeat.service

The last lines of its log:
  Dec 31 12:33:53 kfl-lab01 systemd[1]: heartbeat.service: Scheduled restart job, restart counter is at 4.
  Dec 31 12:33:53 kfl-lab01 systemd[1]: Started heartbeat.service - Says that this machine is alive.
  Dec 31 12:33:53 kfl-lab01 systemd[1]: heartbeat.service: Main process exited, code=exited, status=203/EXEC
  Dec 31 12:33:53 kfl-lab01 systemd[1]: heartbeat.service: Failed with result 'exit-code'.
  Dec 31 12:33:53 kfl-lab01 systemd[1]: heartbeat.service: Scheduled restart job, restart counter is at 5.
  Dec 31 12:33:53 kfl-lab01 systemd[1]: heartbeat.service: Start request repeated too quickly.
  Dec 31 12:33:53 kfl-lab01 systemd[1]: heartbeat.service: Failed with result 'exit-code'.
  Dec 31 12:33:53 kfl-lab01 systemd[1]: Failed to start heartbeat.service - Says that this machine is alive.
$ sudo rm /etc/kfl-stock.conf; sudo systemctl restart kfl-stock; sleep 1; sudo bash svc-doctor.sh kfl-stock   # fails
kfl-stock.service: KFL stock lists
  now:            failed (failed) since Thu 2026-12-31 12:33:59 UTC
  after restart:  enabled
  file:           /etc/systemd/system/kfl-stock.service
  restarts:       0

- The program gave up by itself with status 1. Its own words are below.
- After the repair: sudo systemctl reset-failed kfl-stock.service && sudo systemctl start kfl-stock.service

The last lines of its log:
  Dec 31 12:31:55 kfl-lab01 kfl-stock[258]: writing the stock list into /srv/stock
  Dec 31 12:33:59 kfl-lab01 systemd[1]: Stopping kfl-stock.service - KFL stock lists...
  Dec 31 12:33:59 kfl-lab01 systemd[1]: kfl-stock.service: Deactivated successfully.
  Dec 31 12:33:59 kfl-lab01 systemd[1]: Stopped kfl-stock.service - KFL stock lists.
  Dec 31 12:33:59 kfl-lab01 systemd[1]: Started kfl-stock.service - KFL stock lists.
  Dec 31 12:33:59 kfl-lab01 kfl-stock[1275]: cat: /etc/kfl-stock.conf: No such file or directory
  Dec 31 12:33:59 kfl-lab01 systemd[1]: kfl-stock.service: Main process exited, code=exited, status=1/FAILURE
  Dec 31 12:33:59 kfl-lab01 systemd[1]: kfl-stock.service: Failed with result 'exit-code'.
$ sudo bash svc-doctor.sh crom   # fails
crom.service does not exist here. Similar names:
  cron.service
$ shellcheck svc-doctor.sh && echo "no problems found"
no problems found
```

Repair the two sick services with the advice that the doctor gave:

```console
$ sudo install -m 644 heartbeat.service /etc/systemd/system/; sudo systemctl daemon-reload; sudo systemctl reset-failed heartbeat; sudo systemctl enable --now heartbeat 2>/dev/null
$ echo /srv/stock | sudo tee /etc/kfl-stock.conf > /dev/null; sudo systemctl start kfl-stock
$ sudo bash svc-doctor.sh heartbeat && sudo bash svc-doctor.sh kfl-stock | tail -1
heartbeat.service: Says that this machine is alive
  now:            active (running) since Thu 2026-12-31 12:34:11 UTC
  after restart:  enabled
  file:           /etc/systemd/system/heartbeat.service
  process:        1365, user heartbeat, 3 MB
  restarts:       0

Healthy, as far as systemd can see.
Healthy, as far as systemd can see.
```

### Part H. Project 2: `svc-check.sh`

The doctor helps when you know who is ill. This tool finds out. A list says which services this server must have, and which it must **not** have. This is the plan-and-compare idea from part 2 of the book.

Save this as `services.txt`:

```text
# service | on or off | why
cron|on|nightly jobs
rsyslog|on|text logs for the auditor
heartbeat|on|shows that the machine is alive
kfl-stock|on|stock lists for all shops, see the ticket from Bo
diskwatch|off|replaced by the monitoring
```

Save this as `svc-check.sh`:

```bash
#!/usr/bin/env bash
# file: svc-check.sh
# Compares the services of this machine with services.txt. Changes nothing.
# Usage: bash svc-check.sh        Exit status: 0 all as planned, 1 differences
cd "$(dirname "$0")" || exit 2
bad=0
printf '%-14s %-6s %-10s %-10s %s\n' SERVICE PLAN NOW "RESTART" VERDICT
while IFS='|' read -r name plan why; do
  now=$(systemctl is-active "$name" 2>/dev/null)
  later=$(systemctl is-enabled "$name" 2>/dev/null)
  verdict="ok"
  if [ "$plan" = "on" ]; then
    if   [ "$now" != "active" ];    then verdict="DOES NOT RUN: $why"
    elif [ "$later" = "disabled" ]; then verdict="WILL NOT COME BACK: $why"; fi
  else
    if   [ "$now" = "active" ];     then verdict="SHOULD BE OFF: $why"
    elif [ "$later" = "enabled" ];  then verdict="WILL COME BACK, SHOULD NOT: $why"; fi
  fi
  if [ "$verdict" != "ok" ]; then bad=$((bad + 1)); fi
  printf '%-14s %-6s %-10s %-10s %s\n' "$name" "$plan" "$now" "${later:-none}" "$verdict"
done < <(grep -vE '^[[:space:]]*(#|$)' services.txt)

failed=$(systemctl --failed --no-legend --no-pager --plain | awk '{print "  " $1}')
if [ -n "$failed" ]; then echo; echo "Failed, whether planned or not:"; echo "$failed"; bad=$((bad + 1)); fi
echo
if [ "$bad" -eq 0 ]; then echo "All services as planned."; else echo "$bad problem(s). Next: sudo bash svc-doctor.sh NAME"; exit 1; fi
```

```console
$ bash svc-check.sh   # fails
SERVICE        PLAN   NOW        RESTART    VERDICT
cron           on     active     enabled    ok
rsyslog        on     active     enabled    ok
heartbeat      on     active     enabled    ok
kfl-stock      on     active     enabled    ok
diskwatch      off    active     enabled    SHOULD BE OFF: replaced by the monitoring

1 problem(s). Next: sudo bash svc-doctor.sh NAME
$ sudo systemctl disable --now diskwatch 2>/dev/null
$ bash svc-check.sh
SERVICE        PLAN   NOW        RESTART    VERDICT
cron           on     active     enabled    ok
rsyslog        on     active     enabled    ok
heartbeat      on     active     enabled    ok
kfl-stock      on     active     enabled    ok
diskwatch      off    inactive   disabled   ok

All services as planned.
$ shellcheck svc-check.sh && echo "no problems found"
no problems found
```

The first run complained about one line: `diskwatch` ran although the plan says "off". You had forgotten your practice service, and the list had not. **And now the test that would have saved Bo:**

```console
$ sudo reboot
$ cd ~/lil/linux/w03/services && bash svc-check.sh
SERVICE        PLAN   NOW        RESTART    VERDICT
cron           on     active     enabled    ok
rsyslog        on     active     enabled    ok
heartbeat      on     active     enabled    ok
kfl-stock      on     active     enabled    ok
diskwatch      off    inactive   disabled   ok

All services as planned.
```

After a real restart, every service is as planned. Run it on every server after each restart, before you go home.

### Part I. On your own: `boot-report.sh`

Sorie wants a report of the last start, ten lines long, that he can read on his phone:

- when the machine started, and how long the start took
- whether the run **before** ended in good order or broke off
- how many errors there were since the start, and the three most frequent
- which services have failed
- the result of `svc-check.sh`

**Hints:** `uptime -s`; `systemd-analyze | head -1`; the last lines of `journalctl -b -1` contain words such as `Reached target` or `Journal stopped` after a proper shutdown; `sort | uniq -c | sort -rn`. The solution is at the end.

### Part J. Hand it in

Write `FAULTS.md`: the five faults from part D, each with what you saw, the cause and the repair, **in your own words**.

Save this as `README.md`:

```markdown
# Services

- `svc-doctor.sh`: explains one service and says what to do next. `sudo bash svc-doctor.sh cron`
- `svc-check.sh` and `services.txt`: compares all services with the plan. Run it after every restart
- `boot-report.sh`: what happened at the last start
- `heartbeat.sh`, `heartbeat.service`, `diskwatch.sh`, `diskwatch.service`: two complete services
- `FAULTS.md`: five ways in which a service does not start

Tested on Ubuntu 24.04, with real restarts.
```

## Solution of part I

Save this as `boot-report.sh`:

```bash
#!/usr/bin/env bash
# file: boot-report.sh
# A short report about the last start of this machine. Changes nothing.
# Usage: sudo bash boot-report.sh
if [ "$(id -u)" -ne 0 ]; then echo "Run it with sudo." >&2; exit 2; fi
here=$(dirname "$0")

echo "$(hostname) started at $(uptime -s), $(uptime -p)"
echo "The start took: $(systemd-analyze 2>/dev/null | head -1 | sed 's/.*= //')"

if ! journalctl -b -1 -n 1 --quiet > /dev/null 2>&1; then
  echo "The run before: no diary found"
elif journalctl -b -1 -n 60 --no-pager -o cat | grep -qE "Journal stopped|Reached target .*(Shutdown|Reboot|Power)|System is (rebooting|powering)"; then
  echo "The run before: ended in good order at $(journalctl -b -1 -n 1 --no-pager -o short-iso | tail -1 | cut -c1-19)"
else
  echo "The run before: BROKE OFF at $(journalctl -b -1 -n 1 --no-pager -o short-iso | tail -1 | cut -c1-19). Power cut or crash?"
fi

echo "Errors since the start: $(journalctl -b -p err --no-pager -o cat --quiet | grep -c .)"
journalctl -b -p err --no-pager -o cat --quiet | cut -c1-70 | sort | uniq -c | sort -rn | head -3
echo "Failed services: $(systemctl --failed --no-legend --no-pager --plain | awk '{printf "%s ", $1} END {if (NR == 0) printf "none"}')"
echo "Plan: $(bash "$here/svc-check.sh" | tail -1)"
```

```console
$ sudo bash boot-report.sh
kfl-lab01 started at 2026-12-31 12:34:26, up 0 minutes
The start took: 22.786s
The run before: ended in good order at 2026-12-31T12:34:25
Errors since the start: 2
      1 PAM unable to dlopen(pam_lastlog.so): /usr/lib/security/pam_lastlog.so
      1 PAM adding faulty module: pam_lastlog.so
Failed services: none
Plan: All services as planned.
$ shellcheck boot-report.sh && echo "no problems found"
no problems found
```

**Test the bad case too.** The next command switches the machine off as hard as a power cut: nothing is saved, nobody is asked. Use it only on a practice machine. Write down what you expect the report to say, then look:

```console
$ sync
$ echo b | sudo tee /proc/sysrq-trigger
$ cd ~/lil/linux/w03/services && sudo bash boot-report.sh | head -4
kfl-lab01 started at 2026-12-31 12:35:22, up 0 minutes
The start took: 18.831s
The run before: BROKE OFF at 2026-12-31T12:35:19. Power cut or crash?
Errors since the start: 2
```

`sync` writes everything to the disk first, so that your lesson files are safe. The report saw the difference: this time the diary has no end.

**Finish, and clean up the practice services:**

```console
$ printf '%s\n' "# Five faults" "" "| I saw | Cause | Repair |" "|---|---|---|" "| 203/EXEC | wrong path in ExecStart | correct it, daemon-reload, start |" > FAULTS.md
$ git init -q -b main
$ git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add .
$ git commit -q -m "Services: doctor, check against a plan, boot report"
$ sudo systemctl disable --now heartbeat diskwatch kfl-stock 2>/dev/null
$ sudo rm /etc/systemd/system/{heartbeat,diskwatch,kfl-stock}.service /usr/local/bin/{heartbeat,diskwatch,kfl-stock} /etc/kfl-stock.conf
$ sudo systemctl daemon-reload; systemctl --failed --no-legend | wc -l
0
```

## Common mistakes

| What you see or do | Why | What to do |
|---|---|---|
| It ran, and after the restart it is gone | started, but not enabled | `systemctl enable --now` |
| `Warning: The unit file ... changed on disk` | systemd has the old version in mind | `sudo systemctl daemon-reload` |
| `Unit x.service not found` | a spelling mistake, or the file is in the wrong folder | `systemctl list-unit-files \| grep x` |
| `~` or `>` in `ExecStart` does nothing | it is not a shell | full paths; or `/bin/sh -c "..."` |
| Works by hand, fails as a service | another user, another folder, other variables | try it with `sudo -u USER`, set `WorkingDirectory=` and `Environment=` |
| Killed a service, and it is back at once | `Restart=` | `systemctl stop` |
| `start request repeated too quickly` | it failed five times | find the first failure, then `reset-failed` |
| The log is empty | you are not allowed to see it | `sudo`, or the group `adm` |
| Changed a file in `/usr/lib` | the next update removes it | `systemctl edit` |
| A second `ExecStart=` in a drop-in | it is a list | write an empty `ExecStart=` first |

## Go deeper

**What does a target do?** Older systems had numbered run levels. systemd has targets: groups of units. `multi-user.target` is a normal server, `graphical.target` adds the screen, `rescue.target` is a small system for repairs with a root password. `systemctl get-default` shows where your machine goes when it starts.

**How does systemd know which processes belong to a service?** The kernel can put processes into boxes called **control groups**. A child of a child is still in the same box. That is why `systemctl stop` catches all of them, while `kill` with one PID does not. The limits `MemoryMax` and `CPUQuota` are written on the same box. Look: `systemd-cgls`.

**How `stop` works.** systemd sends `TERM`, waits 90 seconds (`TimeoutStopSec`), and then uses `KILL`. It is exactly what your tool `stop-nicely.sh` does. For a database you may need more than 90 seconds.

**Services without root.** Every person can have services too: `systemctl --user`, with files in `~/.config/systemd/user`. They normally run only while the person is signed in. `loginctl enable-linger` changes that.

## Check yourself

1. What does `enable` do, and what does it not do? (concept)
2. After changing a unit file, which command comes first? (B)
3. `status=203/EXEC`. Name three possible causes. (D)
4. What is the difference between `Requires=` and `After=`? (F)
5. Why should you not change files in `/usr/lib/systemd/system`? (E)
6. How do you see what a service wrote before the last restart? (C)
7. The service is `active (running)`. Is it healthy? (D)
8. What is the meaning of "start request repeated too quickly", and where is the real cause? (D)
9. Which command shows whether a service will come back? (A)
10. When do you use `mask`? (B)

**Answers.** 1: it starts the service with the machine from now on. It does not start it now. 2: `systemctl daemon-reload`. 3: wrong path, not executable, wrong first line. 4: need, and order. You usually want both. 5: updates overwrite them. 6: `journalctl -b -1 -u NAME`. 7: not necessarily. It only means that a process exists. 8: systemd has given up; the cause is the first failure in the journal. 9: `systemctl is-enabled NAME`. 10: when something else would start it again and again.

If you had fewer than eight right, repeat the parts in brackets.

## Your variation

1. **Easy.** Let `svc-check.sh` read the name of the list from the command line, so that each kind of server can have its own. *Hint: `${1:-services.txt}`.*
2. **Medium.** Teach `svc-doctor.sh` one more fault from your own experience, with a test case that produces it. *Hint: `man systemd.exec` has a table of all numbers from 200 up.*
3. **Hard.** Write `svc-apply.sh`, which makes the machine match `services.txt`, with the plan first and `--yes` to do it, like `apply-access.sh` in part 2. *Hint: a `need` function; `enable --now` and `disable --now`.*

## Quick reference

| I want to | Command |
|---|---|
| see how it is | `systemctl status NAME` |
| see what is broken | `systemctl --failed` |
| start, stop, restart, reload | `sudo systemctl start NAME` and so on |
| have it always, never | `sudo systemctl enable --now NAME`, `disable --now NAME` |
| read its log, follow it | `sudo journalctl -u NAME -e`, `-f` |
| read the time before the restart | `sudo journalctl -b -1` |
| see only errors | `sudo journalctl -p err -b` |
| see its file and all changes | `systemctl cat NAME`, `systemd-delta` |
| change it properly | `sudo systemctl edit NAME`, back with `revert` |
| test a unit file | `systemd-analyze verify FILE` |
| after editing by hand | `sudo systemctl daemon-reload` |
| after repeated failures | `sudo systemctl reset-failed NAME` |

## Workplace note

After a power cut, everybody runs. The person with a list knows after one minute what is missing, and the others are still opening windows. That list costs half an hour on a quiet day. When you take over a server, one of your first questions should be: "May I restart it?" If the answer is a frightened look, you have found your first task.
