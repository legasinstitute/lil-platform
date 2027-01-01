---
id: m3-service-project
lang: en
title: "Project: create and manage a systemd service"
minutes: 540
outcomes:
  - "Turn a program into a service that starts by itself, recovers by itself and keeps its data."
  - "Run it with as few rights as possible, and measure the difference."
  - "Prove with tests that it survives a crash and a restart of the machine."
  - "Install a new version safely, and go back by itself when the new one is faulty."
  - "Build a second service alone that depends on the first."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Sorie Kanu
**Subject:** The stock service, done properly

Development has written a small program. The shops ask it over the network how many bags of rice are left, and tell it what they sold. It works well on the developer's laptop, in a black window that must not be closed.

I want it on the server for all shops, and I want to sleep. It must start with the machine. If it crashes at three in the morning, it must be back at one second past three. If somebody breaks into it, he must find himself in an empty room. And when development brings a new version with a mistake in it, the shops must not notice.

## Before you begin

You need both lessons before this one. Take seven sittings of about eighty minutes.

| Step | You will have |
|---|---|
| 1 | the program, understood and tried by hand |
| 2 | the smallest unit file that works |
| 3 | its own user, its own folders, its settings in a file |
| 4 | a service that gets up again after a fall |
| 5 | a service in a locked room, with limits |
| 6 | a test program that proves all of it, also after a restart |
| 7 | a deployment with versions and an automatic way back |
| 8 | a second service, planned and built by you alone |

```console
$ mkdir -p ~/lil/linux/w03/stock && cd ~/lil/linux/w03/stock
$ sudo apt-get install -y python3 curl > /dev/null 2>&1; python3 --version; curl --version | cut -d' ' -f1-2 | head -1
Python 3.12.3
curl 8.5.0
```

## Concept

### 1. What "in production" means

A program on a laptop has a person beside it. On a server nobody is there. So for everything that the person does without thinking, you must find a place in writing:

| The person does | On the server |
|---|---|
| starts it in the morning | `WantedBy=`, `enable` |
| sees that it has crashed, starts it again | `Restart=` |
| knows where the files are | fixed folders for program, settings, data |
| reads the black window | the journal |
| does not open strange files with it | its own user, hardening |
| notices that the laptop is getting slow | limits |
| tries the new version first | deployment with a check |

### 2. Four kinds of files, four places

Mixing them up is the most common mistake. They have different owners and different fates:

| Kind | Where | Owner | With a new version | In the backup |
|---|---|---|---|---|
| program | `/opt/kfl-stock` | root | replaced | no, it comes from development |
| settings | `/etc/kfl-stock` | root | stay | yes |
| data | `/var/lib/kfl-stock` | the service | stay | **yes, above all** |
| log | the journal | systemd | stays | perhaps |

The service may write **only** into its data folder. If it could change its own program, a burglar could do so as well, and stay for ever.

### 3. A health question

"The process exists" is not enough, as you saw in the last lesson. A good service can be asked: *Are you well?* Ours answers at the address `/health`. It says "ok" only when it could really read its data. Every check in this project asks this question.

## Watch it done

Sorie gets the program from development. Before he thinks about systemd, he reads it with six questions. He asks them about every program that he is given:

| Question | Where he finds the answer | Here |
|---|---|---|
| How is it started? | the first lines, or a README | `python3 stockd.py` |
| Where are its settings? | `os.environ`, a settings file | variables `PORT`, `DATA` |
| What does it write, and where? | `open(..., "w")` | one file in the folder `DATA` |
| Which doors does it open? | `bind`, `listen`, a port number | one port, 8090 |
| How does it stop? | `signal`, `SIGTERM` | it finishes what it is doing and closes |
| Whom does it need? | database, network, other services | nobody |

"With these six answers I can write the unit file almost by itself," he says. "Without them I would be guessing."

## Lab

## Part 1. The program

Save this as `stockd.py`:

```python
#!/usr/bin/env python3
# file: stockd.py
# Keeps the stock of the KFL shops and answers over HTTP.
#   GET  /health             ok, or an error
#   GET  /stock              all items
#   POST /sell/rice/2        two bags of rice were sold
# Settings: PORT (8090), DATA (folder for stock.json), VERSION
import json
import os
import signal
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8090"))
FILE = os.path.join(os.environ.get("DATA", "."), "stock.json")
VERSION = os.environ.get("VERSION", "development")
START = {"rice": 100, "oil": 40, "sugar": 60}
lock = threading.Lock()


def load():
    with open(FILE) as f:
        return json.load(f)


def save(stock):
    # First a new file, then change the name. If the power fails in between, the old file is still whole.
    with open(FILE + ".new", "w") as f:
        json.dump(stock, f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(FILE + ".new", FILE)


class Handler(BaseHTTPRequestHandler):
    def answer(self, code, data):
        body = (json.dumps(data) + "\n").encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        try:
            stock = load()
        except (OSError, ValueError) as error:
            print(f"cannot read the stock: {error}", flush=True)
            return self.answer(500, {"health": "bad", "version": VERSION})
        if self.path == "/health":
            return self.answer(200, {"health": "ok", "version": VERSION})
        if self.path == "/stock":
            return self.answer(200, stock)
        return self.answer(404, {"error": "unknown address"})

    def do_POST(self):
        parts = self.path.strip("/").split("/")
        if len(parts) != 3 or parts[0] != "sell" or not parts[2].isdigit():
            return self.answer(400, {"error": "use /sell/ITEM/NUMBER"})
        item, number = parts[1], int(parts[2])
        with lock:
            stock = load()
            if item not in stock:
                return self.answer(404, {"error": "unknown item"})
            if stock[item] < number:
                return self.answer(409, {"error": f"only {stock[item]} left"})
            stock[item] -= number
            save(stock)
        print(f"sold {number} {item}, {stock[item]} left", flush=True)
        return self.answer(200, {item: stock[item]})

    def log_message(self, *args):
        pass                                   # we write our own lines


if not os.path.exists(FILE):
    save(START)
server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
signal.signal(signal.SIGTERM, lambda *_: threading.Thread(target=server.shutdown).start())
print(f"stock service {VERSION} listens on port {PORT}, data in {FILE}", flush=True)
server.serve_forever()
server.server_close()
print("closed in good order", flush=True)
sys.exit(0)
```

You need not be able to write this yet. But find Sorie's six answers in it: mark the lines on paper.

**1.1 Try it by hand,** as a normal user, before systemd has anything to do with it:

```console
$ mkdir -p try && DATA=try python3 stockd.py &
[1] 325
$ sleep 3; curl -s localhost:8090/health
stock service development listens on port 8090, data in try/stock.json
{"health": "ok", "version": "development"}
$ curl -s localhost:8090/stock
{"rice": 100, "oil": 40, "sugar": 60}
$ curl -s -X POST localhost:8090/sell/rice/2
sold 2 rice, 98 left
{"rice": 98}
$ curl -s -X POST localhost:8090/sell/rice/500
{"error": "only 98 left"}
$ curl -s -X POST localhost:8090/sell/gold/1
{"error": "unknown item"}
$ kill %1; sleep 1; cat try/stock.json; echo
closed in good order
[1]+  Terminated              mkdir -p try && DATA=try python3 stockd.py
{"rice": 98, "oil": 40, "sugar": 60}
$ rm -r try
```

`curl` is a browser without a window. `-X POST` means "I am sending something", `-s` is silent. The refusals are correct as well: you cannot sell 500 bags out of 98.

**Try it yourself, round 1.** Sell sugar until only 10 are left, stop the program, start it again and ask for the stock. Is it still right? Then answer in one sentence: why is this program safe against `kill -9`, and the till from the first lesson was not?

**Answer.** Yes, it is right. It writes every sale to the disk at once, and the till kept the total in memory. A program that saves at every step loses at most the step that it is doing.

## Part 2. The smallest service

**2.1 The program goes to its place.** We think of later at once and give the folder a version number:

```console
$ sudo install -d -m 755 /opt/kfl-stock/releases/1.0
$ sudo install -m 644 stockd.py /opt/kfl-stock/releases/1.0/
$ sudo ln -sfn /opt/kfl-stock/releases/1.0 /opt/kfl-stock/current
$ ls -l /opt/kfl-stock
total 4
lrwxrwxrwx 1 root root   27 Dec 31 12:46 current -> /opt/kfl-stock/releases/1.0
drwxr-xr-x 3 root root 4096 Dec 31 12:46 releases
```

`current` is a link, a signpost. The unit file will always name `current`. A new version later means: turn the signpost.

**2.2 The unit file, first version:**

Save this as `step1.service`:

```ini
[Unit]
Description=KFL stock service

[Service]
ExecStart=/usr/bin/python3 /opt/kfl-stock/current/stockd.py

[Install]
WantedBy=multi-user.target
```

```console
$ sudo install -m 644 step1.service /etc/systemd/system/kfl-stock.service
$ sudo systemctl daemon-reload; sudo systemctl start kfl-stock; sleep 3
$ curl -s localhost:8090/health
{"health": "ok", "version": "development"}
$ ps -o user,args -C python3 | cat
USER     COMMAND
root     /usr/bin/python3 /opt/kfl-stock/current/stockd.py
$ ls -l /stock.json
-rw-r--r-- 1 root root 37 Dec 31 12:46 /stock.json
```

It works. Many people stop here. Look at what is wrong, line by line:

| What we see | Why it is bad |
|---|---|
| the user is `root` | whoever finds a hole in this program owns the whole server |
| the data lies in `/stock.json` | nobody will find it, nobody will back it up |
| settings are nowhere | to change the port, one must change the program |
| after a crash it stays down | no `Restart=` |

```console
$ sudo systemctl stop kfl-stock; sudo rm /stock.json
```

## Part 3. Its own user, its own folders

**3.1 The user.** In the last lesson you used `DynamicUser=yes`. Here we create a fixed one, because the data has an owner that a backup and a colleague shall recognise:

| | `DynamicUser=yes` | a fixed user |
|---|---|---|
| Effort | none | one command |
| Data that must stay | possible, in a special folder | simple |
| Best for | services without data, or with little | services with important data |

```console
$ sudo useradd --system --no-create-home --home-dir /var/lib/kfl-stock --shell /usr/sbin/nologin kfl-stock
$ getent passwd kfl-stock
kfl-stock:x:999:992::/var/lib/kfl-stock:/usr/sbin/nologin
```

**3.2 The settings:**

Save this as `stock.conf`:

```ini
# Settings of the stock service. After a change: sudo systemctl restart kfl-stock
PORT=8090
DATA=/var/lib/kfl-stock
```

```console
$ sudo install -d -m 755 /etc/kfl-stock
$ sudo install -m 640 -o root -g kfl-stock stock.conf /etc/kfl-stock/stock.conf
```

`640 root:kfl-stock`: root writes, the service reads, others see nothing. Today there is no password in it. One day there will be one.

**3.3 The unit file, second version.** Only the part `[Service]` grows:

Save this as `step2.service`:

```ini
[Unit]
Description=KFL stock service

[Service]
User=kfl-stock
Group=kfl-stock
EnvironmentFile=/etc/kfl-stock/stock.conf
StateDirectory=kfl-stock
StateDirectoryMode=0750
WorkingDirectory=/var/lib/kfl-stock
ExecStart=/usr/bin/python3 /opt/kfl-stock/current/stockd.py

[Install]
WantedBy=multi-user.target
```

| Line | Means |
|---|---|
| `EnvironmentFile=` | reads the settings from the file, one `NAME=value` in each line |
| `StateDirectory=kfl-stock` | creates `/var/lib/kfl-stock`, and gives it to the user. You need no `mkdir` and no `chown` |
| `WorkingDirectory=` | the folder in which the program stands |

```console
$ sudo install -m 644 step2.service /etc/systemd/system/kfl-stock.service
$ sudo systemctl daemon-reload; sudo systemctl start kfl-stock; sleep 3
$ curl -s localhost:8090/health; curl -s -X POST localhost:8090/sell/oil/3
{"health": "ok", "version": "development"}
{"oil": 37}
$ ps -o user,args -C python3 | cat
USER     COMMAND
kfl-sto+ /usr/bin/python3 /opt/kfl-stock/current/stockd.py
$ sudo ls -l /var/lib/kfl-stock; ls -ld /var/lib/kfl-stock
total 4
-rw-r--r-- 1 kfl-stock kfl-stock 37 Dec 31 12:46 stock.json
drwxr-x--- 2 kfl-stock kfl-stock 4096 Dec 31 12:46 /var/lib/kfl-stock
$ sudo journalctl -u kfl-stock --no-pager -o cat -n 2
stock service development listens on port 8090, data in /var/lib/kfl-stock/stock.json
sold 3 oil, 37 left
```

**3.4 Change a setting, as a colleague will do in a year.** Port 8091, and back:

```console
$ sudo sed -i 's/^PORT=.*/PORT=8091/' /etc/kfl-stock/stock.conf
$ curl -s localhost:8090/health
{"health": "ok", "version": "development"}
$ sudo systemctl restart kfl-stock; sleep 3; curl -s localhost:8091/health; curl -s localhost:8090/health   # fails
{"health": "ok", "version": "development"}
$ sudo sed -i 's/^PORT=.*/PORT=8090/' /etc/kfl-stock/stock.conf; sudo systemctl restart kfl-stock; sleep 3; curl -s localhost:8090/stock
{"rice": 100, "oil": 37, "sugar": 60}
```

The second line shows it again: a changed file does nothing until the service reads it. And the oil that was sold is still sold: the data survived two restarts.

**Try it yourself, round 2.** Break it in two ways and use your `svc-doctor.sh` from the last lesson: a letter instead of a number as the port, and a wrong user in the unit file. Write down what you see. Then repair.

**What you should find:** with `PORT=80x0` the program ends with status 1, and the journal shows `ValueError: invalid literal for int()`. With a wrong user it is 217.

*A good place to stop.*

## Part 4. Get up again

**4.1 The fall.** End the program by force, as a crash would:

```console
$ sudo kill -9 "$(systemctl show kfl-stock -p MainPID --value)"; sleep 3
$ systemctl is-active kfl-stock   # fails
failed
```

It stays on the floor. **4.2 Four lines help:**

```ini
[Unit]
StartLimitIntervalSec=300
StartLimitBurst=10

[Service]
Restart=on-failure
RestartSec=2
```

| Line | Means |
|---|---|
| `Restart=on-failure` | start again after a crash, but not after a proper end |
| `RestartSec=2` | take a breath of two seconds first. Without it, it tries ten times in a second |
| `StartLimitBurst=10` in `300` seconds | give up after ten falls in five minutes. Something is really wrong then |

| `Restart=` | after a proper end | after an error | after `kill -9` |
|---|---|---|---|
| `no` (normal) | - | - | - |
| `on-failure` | - | yes | yes |
| `always` | yes | yes | yes |

With all of them, `systemctl stop` really stops it. The caretaker knows the difference between falling and being sent to bed.

```console
$ sudo mkdir -p /etc/systemd/system/kfl-stock.service.d
$ printf '%s\n' '[Unit]' 'StartLimitIntervalSec=300' 'StartLimitBurst=10' '[Service]' 'Restart=on-failure' 'RestartSec=2' | sudo tee /etc/systemd/system/kfl-stock.service.d/restart.conf > /dev/null
$ sudo systemctl daemon-reload; sudo systemctl start kfl-stock; sleep 3
$ sudo kill -9 "$(systemctl show kfl-stock -p MainPID --value)"; sleep 1; systemctl is-active kfl-stock   # fails
activating
$ sleep 5; systemctl is-active kfl-stock; curl -s localhost:8090/stock
active
{"rice": 100, "oil": 37, "sugar": 60}
$ systemctl show kfl-stock -p NRestarts
NRestarts=1
```

One second after the fall it is `activating`, that is the breath. Then it is back, with all its data. `NRestarts` counts. If this number grows every day, the service is ill, even if nobody complains.

## Part 5. A locked room

**5.1 What could a burglar do now?** Suppose the program has a hole, and somebody can run commands through it. We play that with `systemd-run` and the same user:

```console
$ sudo systemd-run --quiet --pipe --wait -p User=kfl-stock sh -c 'ls /home; head -1 /etc/passwd; echo x > /tmp/tool && echo "can write to /tmp"; ls /opt'
ama
root:x:0:0:root:/root:/bin/bash
can write to /tmp
kfl-stock
```

He is not root, good. But he walks through the house, reads and puts down his tools. systemd can lock the doors, with one line each:

| Line | Closes |
|---|---|
| `NoNewPrivileges=yes` | no way to more rights, not even through `sudo` or setuid programs |
| `ProtectSystem=strict` | the whole disk can only be read, except the folders that you allow |
| `ProtectHome=yes` | `/home` and `/root` are empty for him |
| `PrivateTmp=yes` | his own `/tmp`, which nobody else sees |
| `PrivateDevices=yes` | no disks, no USB devices |
| `ProtectKernelTunables=yes`, `ProtectKernelModules=yes`, `ProtectControlGroups=yes` | hands off the kernel |
| `RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX` | only ordinary network |
| `SystemCallFilter=@system-service` | only the kernel functions that normal services need |
| `CapabilityBoundingSet=` | (empty) none of the special powers of root |
| `MemoryMax=200M`, `CPUQuota=50%`, `TasksMax=50` | cannot use up the machine |

**5.2 The complete unit file.** This is the version that stays. Everything from the parts before is in it:

Save this as `kfl-stock.service`:

```ini
# file: kfl-stock.service
[Unit]
Description=KFL stock service
Documentation=file:///opt/kfl-stock/current/README.md
After=network.target
StartLimitIntervalSec=300
StartLimitBurst=10

[Service]
User=kfl-stock
Group=kfl-stock
EnvironmentFile=/etc/kfl-stock/stock.conf
EnvironmentFile=-/opt/kfl-stock/current/version.conf
StateDirectory=kfl-stock
StateDirectoryMode=0750
WorkingDirectory=/var/lib/kfl-stock
ExecStart=/usr/bin/python3 /opt/kfl-stock/current/stockd.py
Restart=on-failure
RestartSec=2
TimeoutStopSec=20

# A locked room
UMask=0077
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectKernelLogs=yes
ProtectControlGroups=yes
ProtectClock=yes
ProtectHostname=yes
ProtectProc=invisible
RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX
RestrictNamespaces=yes
RestrictRealtime=yes
RestrictSUIDSGID=yes
LockPersonality=yes
SystemCallArchitectures=native
SystemCallFilter=@system-service
SystemCallFilter=~@privileged @resources
CapabilityBoundingSet=

# Limits
MemoryMax=200M
CPUQuota=50%
TasksMax=50

[Install]
WantedBy=multi-user.target
```

The `-` in `EnvironmentFile=-/...` means "if the file exists". You need it in part 7. `StateDirectory` is automatically allowed for writing, although `ProtectSystem=strict` closes everything else.

**5.3 Measure before and after.** systemd gives marks for locked doors: 10 is wide open, 0 is a prison:

```console
$ systemd-analyze security kfl-stock --no-pager | tail -1
→ Overall exposure level for kfl-stock.service: 9.2 UNSAFE :-{
$ sudo rm -r /etc/systemd/system/kfl-stock.service.d
$ sudo install -m 644 kfl-stock.service /etc/systemd/system/kfl-stock.service
$ systemd-analyze verify /etc/systemd/system/kfl-stock.service && sudo systemctl daemon-reload && sudo systemctl enable --now kfl-stock 2>/dev/null
$ sudo systemctl restart kfl-stock; sleep 4
$ systemd-analyze security kfl-stock --no-pager | tail -1
→ Overall exposure level for kfl-stock.service: 1.3 OK :-)
$ curl -s localhost:8090/stock
{"rice": 100, "oil": 37, "sugar": 60}
```

The mark is a help, not a goal. A service that must read your home folder cannot have `ProtectHome=yes`. What counts: every open door has a reason.

**5.4 The burglar again.** We start a shell **inside the same locked room**, with the same lines:

```console
$ sudo systemd-run --quiet --pipe --wait -p User=kfl-stock -p ProtectSystem=strict -p ProtectHome=yes -p PrivateTmp=yes -p NoNewPrivileges=yes -p StateDirectory=kfl-stock sh -c 'ls /home; echo x > /etc/x; echo x > /opt/kfl-stock/current/stockd.py; ls -A /tmp | wc -l; echo ok > /var/lib/kfl-stock/x && rm /var/lib/kfl-stock/x && echo "only my own folder"'
ls: cannot open directory '/home': Permission denied
/usr/bin/sh: 1: cannot create /etc/x: Read-only file system
/usr/bin/sh: 1: cannot create /opt/kfl-stock/current/stockd.py: Read-only file system
0
only my own folder
```

An empty house. The only thing that he can still do is change the stock data. That is why there are backups, in part 9 of this book.

**5.5 When a door is closed too tightly.** You will meet this often: the service worked, you added a line, and now it does not. The way out is always the same: **switch off half of the lines, look, halve again.** Try it: close the door that Python needs.

```console
$ sudo mkdir -p /etc/systemd/system/kfl-stock.service.d; printf '%s\n' '[Service]' 'RestrictAddressFamilies=' 'RestrictAddressFamilies=AF_UNIX' | sudo tee /etc/systemd/system/kfl-stock.service.d/try.conf > /dev/null
$ sudo systemctl daemon-reload; sudo systemctl restart kfl-stock; sleep 3; sudo journalctl -u kfl-stock --no-pager -o cat -n 20 | grep -E "Error|error" | tail -1
OSError: [Errno 97] Address family not supported by protocol
$ sudo rm -r /etc/systemd/system/kfl-stock.service.d; sudo systemctl daemon-reload; sudo systemctl reset-failed kfl-stock; sudo systemctl restart kfl-stock; sleep 3; curl -s localhost:8090/health
{"health": "ok", "version": "development"}
```

`Address family not supported by protocol`: the program wanted the network, and the room had no window. The message does not name systemd. That is why one must know which lines one has added.

*A good place to stop.*

## Part 6. The proof

Everything that you have claimed now becomes a test that anybody can run at any time.

Save this as `test-service.sh`:

```bash
#!/usr/bin/env bash
# file: test-service.sh
# Proves that the stock service does what we promise. It ends the program once by force: the shops notice 3 seconds.
# Usage: sudo bash test-service.sh        Exit status: 0 all good, 1 something failed
service=kfl-stock
url=http://localhost:$(sed -n 's/^PORT=//p' /etc/kfl-stock/stock.conf)
good=0; bad=0
[ "$(id -u)" -eq 0 ] || { echo "Run it with sudo." >&2; exit 2; }

check() {                                  # check "PROMISE" COMMAND ...
  if "${@:2}" > /dev/null 2>&1; then good=$((good + 1)); echo "ok    $1"
  else bad=$((bad + 1)); echo "FAIL  $1"; fi
}
fact()    { systemctl show "$service" -p "$1" --value; }
healthy() { curl -sf --max-time 5 "$url/health" | grep -q '"ok"'; }
wait_ok() { for _ in $(seq 20); do healthy && return 0; sleep 1; done; return 1; }
as()      { runuser -u "$service" -- "$@"; }
rice()    { curl -sf --max-time 5 "$url/stock" | grep -o '"rice": [0-9]*' | grep -o '[0-9]*'; }

check "it runs"                                   systemctl is-active -q "$service"
check "it will come back after a restart"         systemctl is-enabled -q "$service"
check "it says that it is healthy"                wait_ok
check "it does not run as root"                   test "$(ps -o user= -p "$(fact MainPID)")" = "$service"
check "nobody can sign in with its account"       test "$(getent passwd "$service" | cut -d: -f7)" = /usr/sbin/nologin
check "it cannot change its own program"          test "$(as test -w /opt/kfl-stock/current/stockd.py; echo $?)" = 1
check "others cannot read its data"               test "$(runuser -u nobody -- ls /var/lib/kfl-stock > /dev/null 2>&1; echo $?)" != 0
check "its memory is limited"                     test "$(fact MemoryMax)" != infinity
check "the room is locked (mark below 3)"         test "$(systemd-analyze security "$service" --no-pager | tail -1 | grep -o '[0-9]*\.[0-9]*' | cut -d. -f1)" -lt 3
check "it refuses nonsense"                       test "$(curl -s -o /dev/null -w '%{http_code}' -X POST "$url/sell/rice/abc")" = 400

before=$(rice); curl -s -X POST "$url/sell/rice/1" > /dev/null
check "a sale is counted"                         test "$(rice)" -eq $((before - 1))
old=$(fact MainPID); kill -9 "$old"; sleep 1
check "after a crash it comes back by itself"     wait_ok
check "it is really a new process"                test "$(fact MainPID)" != "$old"
check "nothing was lost in the crash"             test "$(rice)" -eq $((before - 1))

echo
echo "$good good, $bad failed."
[ "$bad" -eq 0 ]
```

```console
$ sudo bash test-service.sh
ok    it runs
ok    it will come back after a restart
ok    it says that it is healthy
ok    it does not run as root
ok    nobody can sign in with its account
ok    it cannot change its own program
ok    others cannot read its data
ok    its memory is limited
ok    the room is locked (mark below 3)
ok    it refuses nonsense
ok    a sale is counted
ok    after a crash it comes back by itself
ok    it is really a new process
ok    nothing was lost in the crash

14 good, 0 failed.
$ shellcheck test-service.sh && echo "no problems found"
no problems found
```

**One honest warning:** each run of this test sells one real bag of rice, and the shops wait for about three seconds. On your practice machine that does not matter. On a live server, agree on a time, or give the service an item called `test`.

**Test the test.** Take one promise away and see whether it is noticed:

```console
$ sudo systemctl disable kfl-stock 2>/dev/null; sudo bash test-service.sh | grep FAIL
FAIL  it will come back after a restart
$ sudo systemctl enable kfl-stock 2>/dev/null
```

**And the last proof.** No program can replace it:

```console
$ curl -s localhost:8090/stock
{"rice": 98, "oil": 37, "sugar": 60}
$ sudo reboot
$ curl -s --retry 10 --retry-connrefused localhost:8090/stock
{"rice": 98, "oil": 37, "sugar": 60}
$ cd ~/lil/linux/w03/stock && sudo bash test-service.sh | tail -1
14 good, 0 failed.
```

The machine was off, nobody touched the service, and the stock is right to the bag.

**Try it yourself, round 3.** Add two promises of your own to the test. Ideas: `/tmp` of the service is its own; the port is open only on this machine and not to the network (`ss -ltn` shows `127.0.0.1`); it stops within five seconds.

**One good answer** for the second idea. Add this line below "it refuses nonsense":

```bash
check "it listens only on this machine"           test -z "$(ss -ltnH "sport = :${url##*:}" | awk '$4 !~ /^127/')"
```

`${url##*:}` is what stands after the last colon: the port. In part 8 of this book a web server is placed in front, which talks to the network safely.

*A good place to stop.*

## Part 7. A new version, without fear

Development sends version 1.1. In many companies this now happens: stop, copy over the old file, start, hope. If it fails, the old file is gone. You do it differently:

1. the new version gets **its own folder** beside the old one
2. **turn the signpost**, restart
3. ask: *are you healthy?*
4. **if not, turn the signpost back.** By itself, within seconds

Save this as `deploy.sh`:

```bash
#!/usr/bin/env bash
# file: deploy.sh
# Installs a version of the stock service. If it is not healthy, the old version comes back by itself.
# Usage: sudo bash deploy.sh VERSION FOLDER      FOLDER holds stockd.py
#        sudo bash deploy.sh --list              which versions are here?
#        sudo bash deploy.sh --back              return to the version before
# Exit status: 0 the wanted version runs, 1 it failed and the old one runs, 2 wrong use
base=/opt/kfl-stock; service=kfl-stock
stop() { echo "$1" >&2; exit 2; }
[ "$(id -u)" -eq 0 ] || stop "Run it with sudo."
port=$(sed -n 's/^PORT=//p' /etc/kfl-stock/stock.conf)

now=$(basename "$(readlink -f "$base/current")")
healthy() {                                # healthy VERSION: does this version answer within 20 seconds?
  for _ in $(seq 20); do
    curl -sf --max-time 3 "http://localhost:$port/health" | grep -q "\"ok\", \"version\": \"$1\"" && return 0
    sleep 1
  done
  return 1
}
switch() {                                 # switch VERSION: turn the signpost in one step, then restart
  ln -sfn "$base/releases/$1" "$base/current.new" && mv -T "$base/current.new" "$base/current"
  systemctl reset-failed "$service" 2>/dev/null
  systemctl restart "$service"
}

case "${1:-}" in
  --list)
    for d in "$base"/releases/*; do v=$(basename "$d"); if [ "$v" = "$now" ]; then echo "$v  <- runs"; else echo "$v"; fi; done
    exit 0 ;;
  --back)
    version=$(cat "$base/previous" 2>/dev/null) || stop "There is no version before this one."
    [ -d "$base/releases/$version" ] || stop "Version $version is not here any more." ;;
  "") stop "Usage: sudo bash deploy.sh VERSION FOLDER | --list | --back" ;;
  *)
    version=$1; from=${2:-}
    [[ "$version" =~ ^[0-9]+(\.[0-9]+)+$ ]]  || stop "A version looks like 1.2 or 1.2.3"
    [ -f "$from/stockd.py" ]                 || stop "There is no stockd.py in '$from'."
    [ ! -e "$base/releases/$version" ]       || stop "Version $version is here already. A version never changes: take a new number."
    python3 -c 'import ast, sys; ast.parse(open(sys.argv[1]).read())' "$from/stockd.py" || stop "Python does not understand this file. Nothing was changed."
    install -d -m 755 "$base/releases/$version"
    install -m 644 "$from/stockd.py" "$base/releases/$version/"
    echo "VERSION=$version" > "$base/releases/$version/version.conf" ;;
esac

echo "From $now to $version"
cp -p "/var/lib/kfl-stock/stock.json" "/var/lib/kfl-stock/stock.before-$version.json"      # the data, just in case
switch "$version"
if healthy "$version"; then
  [ "$version" = "$now" ] || echo "$now" > "$base/previous"
  echo "Version $version runs and is healthy."
  logger -t kfl-deploy "version $version installed by ${SUDO_USER:-root}, before: $now"
  exit 0
fi

echo "Version $version is NOT healthy. Its last words:"
journalctl -u "$service" -n 40 --no-pager -o cat | grep -vE "^(Started|Stopp|Starting)|systemd|Scheduled|Consumed" | uniq | tail -3 | sed 's/^/  /'
switch "$now"
if healthy "$now"; then echo "Version $now is back. The shops can go on working."
else echo "Version $now does not answer either! Look at once: systemctl status $service"; fi
logger -t kfl-deploy -p user.err "version $version failed, back to $now"
exit 1
```

New pieces:

| Piece | What it does |
|---|---|
| `ln -sfn` and then `mv -T` | makes the new signpost beside the old one and changes the name in **one** step. There is no moment without a signpost |
| `ast.parse(...)` | Python reads the program without running it: broken sentences show at once. It leaves no files behind. Our first version of this tool used `py_compile`, which left a folder that belonged to root in the learner's own folder |
| a version "never changes" | 1.1 today and 1.1 tomorrow must be the same, or nobody knows what runs |
| `-w '%{http_code}'` in the test | prints only the number of the answer |

**7.1 First, version 1.0 gets a name.** It was installed by hand:

```console
$ echo "VERSION=1.0" | sudo tee /opt/kfl-stock/releases/1.0/version.conf; sudo systemctl restart kfl-stock; sleep 1; curl -s --retry 10 --retry-connrefused localhost:8090/health
VERSION=1.0
{"health": "ok", "version": "1.0"}
```

**7.2 A good version.** Development has added salt:

```console
$ mkdir -p new-1.1 && sed 's/"sugar": 60}/"sugar": 60, "salt": 25}/' stockd.py > new-1.1/stockd.py; diff stockd.py new-1.1/stockd.py   # differs
18c18
< START = {"rice": 100, "oil": 40, "sugar": 60}
---
> START = {"rice": 100, "oil": 40, "sugar": 60, "salt": 25}
$ sudo bash deploy.sh 1.1 new-1.1
From 1.0 to 1.1
Version 1.1 runs and is healthy.
$ sudo bash deploy.sh --list
1.0
1.1  <- runs
$ curl -s localhost:8090/stock
{"rice": 97, "oil": 37, "sugar": 60}
```

The version is new, but there is no salt! Is that a fault of your deployment? No. `START` is used only when there is no data yet, and our data is older. **Program and data are two things.** Changing the data is a step of its own, called a migration, and development must supply it. You found this because you looked at the result and not only at the green message.

**7.3 A faulty version.** It starts, but it cannot do its work. Such mistakes are not seen by reading alone:

```console
$ mkdir -p new-1.2 && sed 's/"stock.json")/"stocks.json")/; s/^if not os.path.exists(FILE):/if False:/' new-1.1/stockd.py > new-1.2/stockd.py
$ time sudo bash deploy.sh 1.2 new-1.2   # fails
From 1.1 to 1.2
Version 1.2 is NOT healthy. Its last words:
  kfl-stock.service: Deactivated successfully.
  stock service 1.2 listens on port 8090, data in /var/lib/kfl-stock/stocks.json
  cannot read the stock: [Errno 2] No such file or directory: '/var/lib/kfl-stock/stocks.json'
Version 1.1 is back. The shops can go on working.

real    0m29.638s
user    0m0.147s
sys     0m0.060s
$ curl -s localhost:8090/health
{"health": "ok", "version": "1.1"}
```

The new version looked for `stocks.json`, which does not exist. The process ran, `systemctl` would have said `active`. Only the health question found it. After about half a minute the old version was back, by itself.

**7.4 A version that cannot even start, and wrong uses:**

```console
$ mkdir -p new-1.3 && sed 's/^import json/import jsom/' stockd.py > new-1.3/stockd.py
$ sudo bash deploy.sh 1.3 new-1.3   # fails
From 1.1 to 1.3
Version 1.3 is NOT healthy. Its last words:
  ModuleNotFoundError: No module named 'jsom'
  kfl-stock.service: Main process exited, code=exited, status=1/FAILURE
  kfl-stock.service: Failed with result 'exit-code'.
Version 1.1 is back. The shops can go on working.
$ sudo bash deploy.sh 1.1 new-1.1   # fails
Version 1.1 is here already. A version never changes: take a new number.
$ sudo bash deploy.sh latest new-1.1   # fails
A version looks like 1.2 or 1.2.3
$ mkdir -p new-1.4 && echo "def broken(" > new-1.4/stockd.py; sudo bash deploy.sh 1.4 new-1.4 2>&1 | tail -1
Python does not understand this file. Nothing was changed.
```

**7.5 Back on purpose,** because the shops do not like version 1.1:

```console
$ sudo bash deploy.sh --back
From 1.1 to 1.0
Version 1.0 runs and is healthy.
$ sudo bash deploy.sh --list
1.0  <- runs
1.1
1.2
1.3
$ sudo journalctl -t kfl-deploy --no-pager -o cat
version 1.1 installed by ama, before: 1.0
version 1.2 failed, back to 1.1
version 1.3 failed, back to 1.1
version 1.0 installed by ama, before: 1.1
$ sudo bash test-service.sh | tail -1
14 good, 0 failed.
$ shellcheck -e SC2015 deploy.sh && echo "no problems found"
no problems found
```

The faulty versions 1.2 and 1.3 are still in the list, so that development can examine them. The diary says who installed what and when. In six months, when somebody asks "since when is it like this?", you have the answer.

*A good place to stop.*

## Part 8. On your own: the price board

> "In every shop hangs a screen," writes Sorie. "It shall show a simple page with the stock, new every 30 seconds. Please write a second service, `kfl-board`, that asks the stock service and writes the page `/var/lib/kfl-board/index.html`. If the stock service is down, the page must not be empty: it shall show the last numbers and say from when they are. And it gets the same quality as the first one."

**Checklist:**

- a short script, tried by hand first
- its own user and its own folder. Everybody may read the page. It must **not** be able to read `/var/lib/kfl-stock`: it asks over HTTP like everybody else
- the right words for "after" and "needs". Think: shall the board stop when the stock service stops?
- `Restart=`, hardening with a mark below 3, limits
- the page is never half written (remember how `stockd.py` saves)
- at least six tests, among them: stock service stopped, board goes on; crash; restart of the machine
- a README with one paragraph: how a colleague finds a fault in it at night

Plan three hours. The solution is at the end.

## Hand in

Write `RUNBOOK.md`: one page for the colleague who is woken at night. What is this service, how do I see whether it is well, the three most likely faults and what to do, how do I go back to the old version, whom do I ring?

```console
$ cp /etc/systemd/system/kfl-stock.service /tmp/check.service && cmp kfl-stock.service /tmp/check.service && echo "the file in Git is the one that runs"
the file in Git is the one that runs
$ printf '%s\n' "# Stock service: night card" "" "What: tells the shops how many bags are left. Port 8090, only on this machine." "Is it well?  curl localhost:8090/health   and   sudo bash test-service.sh" "Down?        sudo bash svc-doctor.sh kfl-stock, then journalctl -u kfl-stock -e" "New version yesterday?  sudo bash deploy.sh --back" "Disk full?   df -h /var/lib: it cannot save sales" "Data:        /var/lib/kfl-stock/stock.json" "Ring:        Ama Kamara, then Sorie Kanu" > RUNBOOK.md
$ printf '%s\n' "# Stock service" "" "- stockd.py: the program. stock.conf: its settings" "- kfl-stock.service: the unit file, with recovery, a locked room and limits" "- test-service.sh: proves the promises. It sells one bag and restarts the service once" "- deploy.sh: new version, health question, automatic way back" "- RUNBOOK.md: the card for the night" "" "Tested on Ubuntu 24.04, with real restarts." > README.md
$ rm -r step1.service step2.service new-*
$ git init -q -b main
$ git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add .
$ git commit -q -m "Stock service: unit, settings, tests, deployment with a way back, night card"
$ git ls-files
README.md
RUNBOOK.md
deploy.sh
kfl-stock.service
stock.conf
stockd.py
test-service.sh
```

## Common mistakes

| What you see or do | Why | What to do |
|---|---|---|
| Works by hand, not as a service | other user, folder, variables | `sudo -u kfl-stock`, `WorkingDirectory=`, `EnvironmentFile=` |
| `Permission denied` when writing | `ProtectSystem=strict` | `StateDirectory=`, or `ReadWritePaths=` |
| The program stores data in `/opt` | program and data mixed | `/var/lib`, always |
| `EnvironmentFile` with `export PORT=...` or spaces around `=` | it is not a shell script | only `NAME=value` |
| After the update the old version still answers | the process was not restarted | `restart`; ask `/health` for the version |
| It restarts every two seconds for days | `Restart=` hides an illness | `NRestarts`, and a sensible `StartLimitBurst` |
| `systemd-analyze security` is 1.2, and the service does not run | too many doors closed | halve the lines, look, halve again |
| Passwords in the unit file | everybody can read unit files | `EnvironmentFile` with `640`, or `LoadCredential=` |
| The new version was copied over the old one | there is no way back | folders with versions, and a signpost |

## Go deeper

**Why does `os.replace` matter?** Writing a file takes time. If the power fails in the middle, half a file is left. Renaming a file is one single step for the disk's table: either the old one is there or the new one. `stockd.py`, `deploy.sh` and every good program use this trick. `fsync` before it makes sure that the content has really reached the disk.

**Readiness.** `Type=notify` lets the program say "now I am ready" itself. Then `systemctl restart` waits until it is true, and other services with `After=` really start afterwards. Our deployment asks `/health` instead, which works with every program.

**Without the three seconds.** During a restart the shops wait for a moment. Large companies run two copies and restart them one after the other, behind a load balancer. The idea is the same as your signpost: the new one is checked before the old one goes.

**Containers.** Docker and Podman pack the program together with everything that it needs into one box. The questions stay the same: which user, where is the data, what are the limits, is it healthy, how do I go back? If you can answer them here, containers will be easy. They are built from the same kernel functions as your locked room.

## Check yourself

1. Name the four kinds of files of a service and their places.
2. Why does the service have its own user, and why without a way to sign in?
3. What does `StateDirectory=` do for you?
4. The program crashes at three in the morning. Which two lines help, and what does the second prevent?
5. Why is `systemctl is-active` not enough after a deployment?
6. How does `deploy.sh` go back, and why is the old version still there?
7. After the update there was no salt in the stock. Why?
8. You added `ProtectHome=yes`, and the service fails. What are your next steps?

**Answers.** 1: program in `/opt`, settings in `/etc`, data in `/var/lib`, log in the journal. 2: a break-in stays small; nobody can use the account from outside. 3: it creates the folder in `/var/lib`, gives it to the user and allows writing there. 4: `Restart=on-failure` and `RestartSec=2`; it prevents ten starts in one second. 5: a process can exist and be unable to work; `/health` asks for the work. 6: it turns the signpost `current` to the old folder and restarts; versions are never overwritten. 7: the data was older than the program; the starting values are used only without data. 8: read the journal: which file does it need in `/home`? Move that file to `/etc` or `/var/lib`, rather than open the door again.

## Your variation

1. **Easy.** Let `deploy.sh` keep only the five newest versions, but never delete the running one or the one before. *Hint: `ls -v`, `head -n -5`.*
2. **Medium.** Give the stock service a second address, `/sold`, with the sales of today, in version 2.0. Deploy it with your own tool, with tests first. *Hint: a second file with one line for each sale.*
3. **Hard.** Run two copies of the service on two ports with a **template unit**, `kfl-stock@.service`, and write a deployment that restarts them one after the other. *Hint: `%i` in the unit file; think hard about who writes the data file.*

## Solution of part 8

**The thinking first.** The board needs the stock service, but shall go on without it: so `Wants=`, not `Requires=`, and `After=` for the order. Which user? Our first solution used `DynamicUser=yes`, because the board has no important data. The test "everybody may read the page" failed. The reason: with a dynamic user, systemd hides the folder in `/var/lib/private`, and nobody else may enter. That is good for secrets and wrong for a page that a screen must show. So the board gets a fixed user. **A test that fails is not a nuisance. It has just told you something that you did not know.**

Save this as `board.sh`:

```bash
#!/usr/bin/env bash
# file: board.sh
# Writes a page with the stock every EVERY seconds. If the stock service is silent, the last numbers stay, with their time.
every=${EVERY:-30}; url=${STOCK_URL:-http://localhost:8090}; out=${STATE_DIRECTORY:-.}
trap 'echo "board: closed"; exit 0' TERM

page() {                                   # page MESSAGE: builds the page from last.txt
  {
    echo '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>KFL stock</title>'
    echo "<meta http-equiv=\"refresh\" content=\"$every\"></head><body><h1>Stock</h1><table>"
    sed -E 's#^([a-z]+) ([0-9]+)$#<tr><td>\1</td><td>\2</td></tr>#' "$out/last.txt" 2>/dev/null
    echo "</table><p>$1</p></body></html>"
  } > "$out/index.html.new"
  mv "$out/index.html.new" "$out/index.html"      # never a half-written page
}

state=start
while true; do
  if answer=$(curl -sf --max-time 5 "$url/stock"); then
    echo "$answer" | grep -oE '"[a-z]+": [0-9]+' | tr -d '":' > "$out/last.txt"
    date '+%H:%M' > "$out/when.txt"
    page "As of $(cat "$out/when.txt")"
    [ "$state" = good ] || echo "board: the stock service answers"
    state=good
  else
    page "The stock service does not answer. Numbers from $(cat "$out/when.txt" 2>/dev/null || echo "an unknown time")"
    [ "$state" = bad ] || echo "board: the stock service does NOT answer, showing old numbers"
    state=bad
  fi
  sleep "$every" & wait $!
done
```

It writes into the diary only when something **changes**, not every 30 seconds. A diary with a thousand equal lines is read by nobody.

Save this as `kfl-board.service`:

```ini
# file: kfl-board.service
[Unit]
Description=KFL price board
Wants=kfl-stock.service
After=kfl-stock.service

[Service]
User=kfl-board
Group=kfl-board
StateDirectory=kfl-board
StateDirectoryMode=0755
UMask=0022
Environment=EVERY=30
ExecStart=/usr/local/bin/kfl-board
Restart=always
RestartSec=5
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectKernelTunables=yes
ProtectKernelModules=yes
ProtectKernelLogs=yes
ProtectControlGroups=yes
ProtectClock=yes
ProtectHostname=yes
RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX
RestrictNamespaces=yes
RestrictRealtime=yes
RestrictSUIDSGID=yes
LockPersonality=yes
MemoryDenyWriteExecute=yes
SystemCallArchitectures=native
SystemCallFilter=@system-service
SystemCallFilter=~@privileged @resources
CapabilityBoundingSet=
MemoryMax=50M
CPUQuota=20%
TasksMax=20

[Install]
WantedBy=multi-user.target
```

```console
$ mkdir -p try && STATE_DIRECTORY=try EVERY=2 timeout 5 bash board.sh; cat try/last.txt; rm -r try
board: the stock service answers
board: closed
rice 96
oil 37
sugar 60
$ sudo useradd --system --no-create-home --home-dir /var/lib/kfl-board --shell /usr/sbin/nologin kfl-board
$ sudo install -m 755 board.sh /usr/local/bin/kfl-board
$ systemd-analyze verify ./kfl-board.service; sudo install -m 644 kfl-board.service /etc/systemd/system/
$ sudo systemctl daemon-reload; sudo systemctl enable --now kfl-board 2>/dev/null; sleep 5; systemctl is-active kfl-board
active
$ systemd-analyze security kfl-board --no-pager | tail -1
→ Overall exposure level for kfl-board.service: 1.4 OK :-)
```

Save this as `test-board.sh`:

```bash
#!/usr/bin/env bash
# file: test-board.sh
# Proves the promises of the price board. Stops the stock service for a moment!   Usage: sudo bash test-board.sh
page=/var/lib/kfl-board/index.html; good=0; bad=0
[ "$(id -u)" -eq 0 ] || { echo "Run it with sudo." >&2; exit 2; }
check() { if "${@:2}" > /dev/null 2>&1; then good=$((good + 1)); echo "ok    $1"; else bad=$((bad + 1)); echo "FAIL  $1"; fi; }

sleep 2
check "it runs and will come back"            sh -c "systemctl is-active -q kfl-board && systemctl is-enabled -q kfl-board"
check "the page shows rice"                   grep -q "<td>rice</td>" "$page"
check "it does not run as root"               test "$(ps -o uid= -p "$(systemctl show kfl-board -p MainPID --value)" | tr -d ' ')" -ne 0
check "everybody may read the page"           runuser -u nobody -- cat "$page"
check "it cannot read the data of the stock"  test "$(runuser -u kfl-board -- ls /var/lib/kfl-stock > /dev/null 2>&1; echo $?)" != 0
systemctl kill -s KILL kfl-board; sleep 8
check "after a crash it comes back"           systemctl is-active -q kfl-board
systemctl stop kfl-stock; echo "      (the stock service is stopped for 35 seconds)"; sleep 35
check "without stock service it still runs"   systemctl is-active -q kfl-board
check "the old numbers are still there"       grep -q "<td>rice</td>" "$page"
check "the page says that they are old"       grep -q "does not answer" "$page"
systemctl start kfl-stock; sleep 35
check "when the service is back, it is new"   grep -q "As of" "$page"
echo; echo "$good good, $bad failed."; [ "$bad" -eq 0 ]
```

```console
$ sudo bash test-board.sh
ok    it runs and will come back
ok    the page shows rice
ok    it does not run as root
ok    everybody may read the page
ok    it cannot read the data of the stock
ok    after a crash it comes back
      (the stock service is stopped for 35 seconds)
ok    without stock service it still runs
ok    the old numbers are still there
ok    the page says that they are old
ok    when the service is back, it is new

10 good, 0 failed.
$ sudo journalctl -u kfl-board --no-pager -o cat | grep "^board" | tail -4
board: the stock service answers
board: the stock service does NOT answer, showing old numbers
board: the stock service answers
$ shellcheck board.sh test-board.sh && echo "no problems found"
no problems found
$ sudo reboot
$ sleep 10; systemctl is-active kfl-stock kfl-board; grep -o "As of.*[0-9]" /var/lib/kfl-board/index.html
active
active
As of 12:53
```

One detail is worth a second look. In our first version of this test we wanted to save time: we stopped the stock service and then ended the board by force, so that it would write its page at once. But suddenly the **stock service was running again**. Nobody had started it. The reason is `Wants=`: when systemd starts the board, also after a crash, it starts everything that the board wants. That is what we asked for. It only shows that one must know the dependencies before one stops something "for a moment". If a service must really stay off, use `mask`.

**Clean up** when you have handed in:

```console
$ cd ~/lil/linux/w03/stock && git add . && git commit -q -m "Price board: second service with tests"
$ sudo systemctl disable --now kfl-board kfl-stock 2>/dev/null
$ sudo rm -r /etc/systemd/system/kfl-{stock,board}.service /opt/kfl-stock /etc/kfl-stock /var/lib/kfl-stock /usr/local/bin/kfl-board
$ sudo rm -r /var/lib/kfl-board; sudo userdel kfl-stock; sudo userdel kfl-board
$ sudo systemctl daemon-reload; systemctl --failed --no-legend | wc -l
0
```

## Quick reference

| I want to | Do this |
|---|---|
| start a project like this | the six questions: start, settings, writes, doors, stop, needs |
| give a service a folder for data | `StateDirectory=NAME` |
| give it settings | `EnvironmentFile=/etc/NAME/NAME.conf`, mode 640 |
| let it recover | `Restart=on-failure`, `RestartSec=2` |
| lock the room | the list in part 5; `systemd-analyze security NAME` |
| set limits | `MemoryMax=`, `CPUQuota=`, `TasksMax=` |
| see why it fails | `svc-doctor.sh NAME`, `journalctl -u NAME -e` |
| install a version | `sudo bash deploy.sh 1.1 FOLDER` |
| go back | `sudo bash deploy.sh --back` |
| prove it | `sudo bash test-service.sh`, then restart the machine |

## Workplace note

The sentence "it works on my machine" has started many arguments between development and operations. You can end them, because you now speak both languages: you can read the program with six questions, and you can say what a server needs. Show this repository in an interview, and do not begin with the unit file. Begin with the faulty version 1.2 and let the interviewer watch how the old one comes back by itself.
