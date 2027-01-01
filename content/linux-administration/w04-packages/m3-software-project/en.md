---
id: m3-software-project
lang: en
title: "Project: a reproducible application server build"
minutes: 600
outcomes:
  - "Build a complete application server from a Git folder: software, program, web server, people, services, settings."
  - "Test a server against its promises with one command."
  - "Save the data, destroy the server, and bring everything back against the clock."
  - "Bring out a new version and go back, with Git as the only switch."
  - "Plan and build a second, different server alone."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** The stock server, from the folder alone

You can make a basic machine from a folder. Now do it with a server that the shops really use.

The stock service of the last chapter runs on **one** machine, and it was put there by hand, step by step, by us. I want the whole server as a folder in Git: the program, the web server in front of it, the people, the services, the settings, the nightly backup. And I want an exam. On Friday at ten I will throw the server away, in front of the team. You get an empty Ubuntu, the folder, and the last backup. I will hold a watch.

If that goes well, you will build a second server, of another kind, without help.

## Before you begin

You need the two lessons before this one and the project of the chapter about services. This project takes about ten hours. Work in seven parts, one at a time. Each part ends with something that runs.

You need the internet, about 60 MB, and the empty machine from the last lesson. We take over three files from there: the bricks, the inventory and the tool for test machines. If you have your own, use your own.

Each test machine has an address of its own. Your own machine then plays a shop that asks over the network.

## Concept

### 1. What belongs to a server?

| Layer | Here | In the folder |
|---|---|---|
| system | Ubuntu 24.04, the KFL basic setup | `packages.txt`, `files/` |
| people | `kfl-stock`, who may do nothing except run the service | `build.sh` |
| program | `stockd.py`, in a certain version | `app/` |
| service | unit file, settings | `files/etc/systemd`, `files/etc/kfl-stock` |
| door to the outside | nginx, a web server | `files/etc/nginx` |
| care | nightly backup, checks | `files/usr/local/sbin`, `verify.sh` |
| **data** | how many bags are left | **not here.** In the backup |

### 2. Why another web server in front?

`stockd.py` listens only on `127.0.0.1`, that is, only for its own machine. That was wise: it is a small program, written by us. In front of it we put **nginx**, which has served half of the world's web pages for twenty years. It is like the counter in a shop. The customer talks to the counter. Only the counter talks to the store room. This is called a **reverse proxy**. At the counter we decide who may do what: everybody may ask, only the shops' network may sell.

### 3. The order of work

```text
 the folder in Git ──► build.sh ──► a server ──► verify.sh ──► "12 promises kept"
                                      ▲
 the backup ──────────► restore ──────┘
```

`build.sh` makes, `verify.sh` judges. They are two programs on purpose. A builder who judges his own work always finds it good.

### 4. Two numbers that every boss understands

| Number | Question | Ours is decided by |
|---|---|---|
| **RTO**, recovery time | how long may it take until it runs again? | how quick `build.sh` and `restore` are |
| **RPO**, recovery point | how much work may be lost? | how old the last backup is |

With a nightly backup, up to one day of sales is lost. Is that acceptable? That is not a technical question. You ask Sorie, and write his answer down.

## Watch it done

Before he writes a line, Sorie writes down the **promises**. He does it with the last chapter open beside him.

> 1. The page `/health` answers on port 80 and names the version from Git.
> 2. The service runs as `kfl-stock`, not as root.
> 3. Port 8090 cannot be reached from outside.
> 4. Everybody may read the stock. Only the shops may sell.
> 5. After a restart of the machine everything is back by itself.
> 6. If the program dies, it is back within five seconds.
> 7. The numbers survive an update of the program.
> 8. There is a backup of last night, and it can be read.
> 9. A second run of the build changes nothing.

"That is my order to myself," he says. "Each line can be tested with a command. 'The server is secure and stable' cannot be tested, so I do not write it. When all nine are green on an **empty** machine, I am finished. Not before, and not after."

## Lab

## Part 1. The folder, and what we take over

```console
$ mkdir -p ~/lil/linux/w04/kfl-stock-server && cd ~/lil/linux/w04/kfl-stock-server
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ mkdir -p app files/etc/{kfl-stock,systemd/system,nginx/sites-available,ssh/sshd_config.d,apt/apt.conf.d} files/usr/local/sbin
$ for f in inventory.sh fresh.sh; do cp ../setup/$f . 2>/dev/null || echo "take $f from the last lesson"; done; ls
app  files  fresh.sh  inventory.sh
```

The bricks get better. In the last lesson you saw a weak point: a bad settings file reached its place before anybody tested it. Now `file` gets a fifth word, a **test**. And there are three new bricks: for a person that is only a service, for something that shall not exist, and for a program in versions.

Save this as `lib.sh`:

```bash
# file: lib.sh
# Bricks for a machine that is described, not commanded. Each one looks first and changes only what is not right yet.
# CHECK=yes: say what would be changed, and change nothing.
CHECK=${CHECK:-no}
changes=0
touched=""

ok()      { printf 'ok        %s\n' "$*"; }
changed() { changes=$((changes + 1)); if [ "$CHECK" = yes ]; then printf 'would     %s\n' "$*"; else printf 'changed   %s\n' "$*"; fi; }
act()     { if [ "$CHECK" != yes ]; then "$@"; fi; }
stop()    { printf 'STOP      %s\n' "$*" >&2; exit 1; }

have_package() { [ "$(dpkg-query -W -f '${db:Status-Abbrev}' "$1" 2> /dev/null)" = "ii " ]; }

packages() {                                # NAME...
  local p missing=()
  for p in "$@"; do have_package "$p" || missing+=("$p"); done
  if [ ${#missing[@]} -eq 0 ]; then ok "packages: all $# are here"; return; fi
  changed "packages: ${missing[*]}"
  act apt-get update -qq
  act env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -o DPkg::Lock::Timeout=300 \
      -o Dpkg::Options::=--force-confold install -y -qq --no-install-recommends "${missing[@]}" > /dev/null
}

folder() {                                  # PATH MODE OWNER:GROUP
  if [ -d "$1" ] && [ "$(stat -c '%a %U:%G' "$1")" = "$2 $3" ]; then ok "folder $1"; return; fi
  changed "folder $1 ($2 $3)"
  act install -d -m "$2" -o "${3%:*}" -g "${3#*:}" "$1"
}

file() {                                    # SOURCE TARGET MODE OWNER:GROUP [TEST...]   the word FILE in TEST is the new file
  local src=$1 dst=$2 mode=$3 owner=$4 new="$2.kfl-new" w cmd=(); shift 4
  [ -f "$src" ] || stop "the file $src is missing in the folder"
  if [ -f "$dst" ] && cmp -s "$src" "$dst" && [ "$(stat -c '%a %U:%G' "$dst")" = "$mode $owner" ]; then ok "file $dst"; return; fi
  changed "file $dst"
  touched="$touched $dst"
  if [ "$CHECK" = yes ]; then
    if [ -f "$dst" ]; then diff -u "$dst" "$src" | tail -n +3 | sed 's/^/            /' || true; fi
    return
  fi
  install -m "$mode" -o "${owner%:*}" -g "${owner#*:}" "$src" "$new"
  if [ $# -gt 0 ]; then
    for w in "$@"; do if [ "$w" = FILE ]; then cmd+=("$new"); else cmd+=("$w"); fi; done
    if ! "${cmd[@]}"; then rm -f "$new"; stop "$src did not pass its test. $dst was not changed"; fi
  fi
  mv -f "$new" "$dst"
}

link() {                                    # TARGET NAME
  if [ "$(readlink "$2" 2> /dev/null)" = "$1" ]; then ok "link $2"; return; fi
  changed "link $2 -> $1"
  touched="$touched $2"
  act ln -sfn "$1" "$2"
}

absent() {                                  # PATH
  if [ ! -e "$1" ] && [ ! -L "$1" ]; then ok "absent $1"; return; fi
  changed "removed $1"
  touched="$touched $1"
  act rm -f "$1"
}

service_person() {                          # NAME      runs a service, cannot sign in, has no home
  if id "$1" > /dev/null 2>&1; then ok "service person $1"; return; fi
  changed "service person $1"
  act useradd --system --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin --user-group "$1"
}

service() {                                 # NAME [FILE...]     restarted if one of the files was changed in this run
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

Test the new part of `file` alone, with a test that says no:

```console
$ shellcheck -s bash -e SC2034 lib.sh && echo "no complaints"
no complaints
$ echo "good" > a; echo "bad" > b; me="$(id -un):$(id -gn)"
$ bash -c '. ./lib.sh; file a target 644 '"$me"' grep -q good FILE; file b target 644 '"$me"' grep -q good FILE'   # fails
changed   file target
changed   file target
STOP      b did not pass its test. target was not changed
$ cat target; ls target*; rm a b target
good
target
```

"good" is still in its place, and no rest lies about. That is what we want for `nginx` and for `sshd`.

## Part 2. The program

It is the program of the last chapter, unchanged. Whoever has it copies it. Here it is once more, so that this folder is complete:

Save this as `app/stockd.py`:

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

The version stands in a file of its own. One place, one truth:

```console
$ echo 1.0 > app/VERSION
$ mkdir -p /tmp/try; (cd app; DATA=/tmp/try VERSION=$(cat VERSION) timeout 4 python3 stockd.py &) ; sleep 2; curl -s localhost:8090/health; sleep 3; rm -r /tmp/try
stock service 1.0 listens on port 8090, data in /tmp/try/stock.json
{"health": "ok", "version": "1.0"}
closed in good order
$ git add -A && git commit -qm "Bricks and the stock program 1.0" && git log --oneline
8cff7ee (HEAD -> main) Bricks and the stock program 1.0
```

## Part 3. The settings

Save this as `packages.txt`:

```text
# name             why it is here
ca-certificates    https connections can be checked
cron               jobs at certain times
curl               verify.sh asks the service with it
iproute2           ss: who listens on which port?
less               read logs
nginx-light        the counter: answers on port 80 and passes on to the stock service
openssh-server     signing in from outside
procps             see and end processes
python3-minimal    the stock program is written in Python
sudo               rights for single tasks
unattended-upgrades security updates by themselves
```

`nginx-light` is the small edition of nginx. Less software means fewer holes.

Save this as `files/etc/kfl-stock/stock.conf`:

```text
# Settings of the stock service. Belongs to the folder in Git. Change it there, then run build.sh
PORT=8090
DATA=/var/lib/kfl-stock
```

Save this as `files/etc/systemd/system/kfl-stock.service`:

```ini
# file: kfl-stock.service
[Unit]
Description=KFL stock service
After=network.target
StartLimitIntervalSec=300
StartLimitBurst=10

[Service]
User=kfl-stock
Group=kfl-stock
EnvironmentFile=/etc/kfl-stock/stock.conf
EnvironmentFile=/opt/kfl-stock/current/version.conf
StateDirectory=kfl-stock
StateDirectoryMode=0750
WorkingDirectory=/var/lib/kfl-stock
ExecStart=/usr/bin/python3 /opt/kfl-stock/current/stockd.py
Restart=on-failure
RestartSec=2

# A locked room
UMask=0077
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectKernelTunables=yes
ProtectControlGroups=yes
RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX
RestrictSUIDSGID=yes
LockPersonality=yes
SystemCallFilter=@system-service
CapabilityBoundingSet=

# Limits
MemoryMax=200M
TasksMax=50

[Install]
WantedBy=multi-user.target
```

You know every line from the last chapter. Now the new one, the counter:

Save this as `files/etc/nginx/sites-available/kfl-stock`:

```nginx
# The counter in front of the stock service
server {
    listen 80 default_server;
    server_name _;
    server_tokens off;                       # do not tell strangers our version of nginx
    client_max_body_size 1k;                 # nobody needs to send us more

    location = /health { proxy_pass http://127.0.0.1:8090; }
    location = /stock  { proxy_pass http://127.0.0.1:8090; }

    location /sell/ {
        allow 127.0.0.1;                     # tests on this machine
        allow 10.20.0.0/16;                  # the network of the shops
        deny all;
        proxy_pass http://127.0.0.1:8090;
        proxy_set_header X-Shop $remote_addr;
    }

    location / { return 404; }               # what is not named does not exist
}
```

| Line | Means |
|---|---|
| `listen 80 default_server` | the ordinary door of the web, for every name |
| `location = /health` | exactly this address |
| `location /sell/` | everything that begins like this |
| `proxy_pass` | ask the program behind, and pass its answer on |
| `allow`, `deny` | read from above, the first that fits counts |

Save this as `files/etc/ssh/sshd_config.d/10-kfl.conf`:

```text
# KFL: only with a key, never as root
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
```

Save this as `files/etc/apt/apt.conf.d/20auto-upgrades`:

```text
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
```

## Part 4. The data: save and bring back

The folder can make everything except the numbers. So the server gets two tools. The first one saves.

Save this as `files/usr/local/sbin/stock-backup`:

```bash
#!/usr/bin/env bash
# file: stock-backup
# Saves the data of the stock service. Keeps the last 14. Prints the name of the new file.
# The service need not stop: stockd.py always replaces its file as a whole, so we never catch half a file.
set -euo pipefail
umask 077
to=${1:-/var/backups/kfl-stock}
install -d -m 700 "$to"
name="$to/stock-$(date +%Y%m%d-%H%M%S).tar.gz"
tar -C /var/lib -czf "$name.part" kfl-stock
# A backup that cannot be read is no backup. So read it at once.
tar -xzOf "$name.part" kfl-stock/stock.json | python3 -c 'import json,sys; json.load(sys.stdin)'
mv "$name.part" "$name"
find "$to" -maxdepth 1 -name 'stock-*.tar.gz' | sort -r | tail -n +15 | xargs -r rm --
echo "$name"
```

Save this as `files/usr/local/sbin/stock-restore`:

```bash
#!/usr/bin/env bash
# file: stock-restore
# Brings the data back from a backup. The data of today is put aside, not deleted.
# Usage: stock-restore FILE        Exit status: 0 done, 1 the file is no good and nothing was changed
set -euo pipefail
file=${1:?"usage: stock-restore FILE"}
[ "$(id -u)" = 0 ] || { echo "please run as root" >&2; exit 1; }
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
# First everything that can go wrong, far away from the living data
tar -C "$tmp" -xzf "$file" || { echo "cannot unpack $file, nothing was changed" >&2; exit 1; }
python3 -c 'import json,sys; json.load(open(sys.argv[1]))' "$tmp/kfl-stock/stock.json" 2> /dev/null \
  || { echo "there is no good stock.json in $file, nothing was changed" >&2; exit 1; }
systemctl stop kfl-stock
if [ -e /var/lib/kfl-stock/stock.json ]; then
  mv /var/lib/kfl-stock/stock.json "/var/lib/kfl-stock/stock.json.before-$(date +%Y%m%d-%H%M%S)"
fi
install -m 600 -o kfl-stock -g kfl-stock "$tmp/kfl-stock/stock.json" /var/lib/kfl-stock/stock.json
systemctl start kfl-stock
for _ in $(seq 20); do
  if curl -fs http://127.0.0.1:8090/health > /dev/null; then echo "restored: $(curl -s http://127.0.0.1:8090/stock)"; exit 0; fi
  sleep 0.5
done
echo "restored, but the service does not answer: journalctl -u kfl-stock" >&2; exit 1
```

Save this as `files/etc/systemd/system/stock-backup.service`:

```ini
[Unit]
Description=Save the data of the stock service

[Service]
Type=oneshot
ExecStart=/usr/local/sbin/stock-backup
```

Save this as `files/etc/systemd/system/stock-backup.timer`:

```ini
[Unit]
Description=Save the stock every night

[Timer]
OnCalendar=*-*-* 02:15:00
Persistent=true

[Install]
WantedBy=timers.target
```

`Persistent=true`: if the machine was switched off at a quarter past two, the backup is made as soon as it is on again.

> A backup on the same disk dies together with the disk. On a real server a second step carries it to another place. The chapter about backups does that. Here **you** will carry it, by hand, in part 7.

## Part 5. The build

Save this as `build.sh`:

```bash
#!/usr/bin/env bash
# file: build.sh
# Makes the KFL stock server from this folder. May run as often as you like.
# Usage: sudo bash build.sh             build or repair
#        sudo CHECK=yes bash build.sh   only say what would be changed
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
. ./lib.sh
[ "$(id -u)" = 0 ] || stop "please run with sudo"
. /etc/os-release
[ "$VERSION_ID" = 24.04 ] || stop "made and tested for Ubuntu 24.04, this is $PRETTY_NAME"
version=$(cat app/VERSION)
unit=/etc/systemd/system

# 1. System
mapfile -t names < <(grep -vE '^\s*(#|$)' packages.txt | awk '{print $1}')
packages "${names[@]}"
link /usr/share/zoneinfo/Africa/Freetown /etc/localtime
file files/etc/apt/apt.conf.d/20auto-upgrades /etc/apt/apt.conf.d/20auto-upgrades 644 root:root
act install -d -m 755 /run/sshd
file files/etc/ssh/sshd_config.d/10-kfl.conf /etc/ssh/sshd_config.d/10-kfl.conf 644 root:root sshd -t -f FILE
service ssh.socket /etc/ssh/sshd_config.d/10-kfl.conf

# 2. The person that runs the service
service_person kfl-stock

# 3. The program: each version has its own folder, and "current" points to the one in use
app=/opt/kfl-stock
folder $app 755 root:root
folder $app/releases 755 root:root
folder "$app/releases/$version" 755 root:root
file app/stockd.py "$app/releases/$version/stockd.py" 644 root:root python3 -c 'import ast,sys; ast.parse(open(sys.argv[1]).read())' FILE
printf 'VERSION=%s\n' "$version" > /tmp/version.conf.$$
file /tmp/version.conf.$$ "$app/releases/$version/version.conf" 644 root:root
rm -f /tmp/version.conf.$$
link "releases/$version" $app/current

# 4. The service
folder /etc/kfl-stock 755 root:root
file files/etc/kfl-stock/stock.conf /etc/kfl-stock/stock.conf 644 root:root
file files$unit/kfl-stock.service $unit/kfl-stock.service 644 root:root
service kfl-stock.service $unit/kfl-stock.service /etc/kfl-stock/stock.conf $app/current "$app/releases/$version/stockd.py"

# 5. The counter
site=/etc/nginx/sites-available/kfl-stock
file files$site $site 644 root:root
absent /etc/nginx/sites-enabled/default
link $site /etc/nginx/sites-enabled/kfl-stock
if [ "$CHECK" != yes ]; then nginx -tq || stop "nginx does not accept its settings; it still runs with the old ones"; fi
service nginx.service $site /etc/nginx/sites-enabled/default /etc/nginx/sites-enabled/kfl-stock

# 6. Care
for tool in stock-backup stock-restore; do file files/usr/local/sbin/$tool /usr/local/sbin/$tool 755 root:root bash -n FILE; done
file files$unit/stock-backup.service $unit/stock-backup.service 644 root:root
file files$unit/stock-backup.timer $unit/stock-backup.timer 644 root:root
service stock-backup.timer $unit/stock-backup.timer

finish
```

Read section 3 twice. Each version lies in its own folder, `current` is a link, and `link` reports when it is turned to another version. So `service` restarts the program exactly when a new version comes, and never otherwise.

Now into the empty machine. **Not the working folder, but a fresh copy out of Git.** Only so will you notice what you forgot to commit:

```console
$ shellcheck -x -e SC1091,SC2086 build.sh files/usr/local/sbin/* && echo "no complaints"
no complaints
$ git add -A && git commit -qm "Settings, backup tools and the build"
$ [ -d /var/lib/machines/fresh ] || { sudo apt-get update > /dev/null; sudo apt-get install -y mmdebstrap systemd-container nftables > /dev/null 2>&1; sudo mmdebstrap --variant=apt --components=main,universe --include=systemd,systemd-sysv,dbus,libpam-systemd,ca-certificates,apt-utils noble /var/lib/machines/fresh 2> /dev/null; }; sudo du -sh /var/lib/machines/fresh
121M    /var/lib/machines/fresh
$ rm -rf /tmp/kfl-clone; git clone -q . /tmp/kfl-clone; ls /tmp/kfl-clone
app  build.sh  files  fresh.sh  inventory.sh  lib.sh  packages.txt
$ sudo bash fresh.sh new stock1 /tmp/kfl-clone
stock1 is ready
$ sudo bash fresh.sh run stock1 bash /repo/build.sh
changed   packages: cron curl iproute2 less nginx-light openssh-server procps python3-minimal sudo unattended-upgrades
changed   link /etc/localtime -> /usr/share/zoneinfo/Africa/Freetown
ok        file /etc/apt/apt.conf.d/20auto-upgrades
changed   file /etc/ssh/sshd_config.d/10-kfl.conf
changed   service ssh.socket: restarted, because /etc/ssh/sshd_config.d/10-kfl.conf is new
changed   service person kfl-stock
changed   folder /opt/kfl-stock (755 root:root)
changed   folder /opt/kfl-stock/releases (755 root:root)
changed   folder /opt/kfl-stock/releases/1.0 (755 root:root)
changed   file /opt/kfl-stock/releases/1.0/stockd.py
changed   file /opt/kfl-stock/releases/1.0/version.conf
changed   link /opt/kfl-stock/current -> releases/1.0
changed   folder /etc/kfl-stock (755 root:root)
changed   file /etc/kfl-stock/stock.conf
changed   file /etc/systemd/system/kfl-stock.service
changed   service kfl-stock.service: starts with the machine
changed   service kfl-stock.service: started
changed   file /etc/nginx/sites-available/kfl-stock
changed   removed /etc/nginx/sites-enabled/default
changed   link /etc/nginx/sites-enabled/kfl-stock -> /etc/nginx/sites-available/kfl-stock
changed   service nginx.service: restarted, because /etc/nginx/sites-available/kfl-stock is new
changed   file /usr/local/sbin/stock-backup
changed   file /usr/local/sbin/stock-restore
changed   file /etc/systemd/system/stock-backup.service
changed   file /etc/systemd/system/stock-backup.timer
changed   service stock-backup.timer: starts with the machine
changed   service stock-backup.timer: started
----
26 changes made
$ sudo bash fresh.sh run stock1 bash /repo/build.sh | tail -2
----
0 changes made
```

And from outside, as a shop would see it:

```console
$ S=http://$(sudo bash fresh.sh address stock1); echo "$S"
http://10.20.200.2
$ curl -s $S/health; curl -s $S/stock; curl -s -X POST $S/sell/rice/3
{"health": "ok", "version": "1.0"}
{"rice": 100, "oil": 40, "sugar": 60}
{"rice": 97}
$ curl -s -o /dev/null -w '%{http_code}\n' $S/admin
404
```

A server, from an empty machine, with one command.

## Part 6. The judge

Nine promises, and for each one a test, plus three that came to mind while building. The judge knows nothing about how the server was built. It only looks from outside.

Save this as `verify.sh`:

```bash
#!/usr/bin/env bash
# file: verify.sh
# Does this server keep its promises? Sells one bag of sugar and ends the program once by force.
# Usage: sudo bash verify.sh      Exit status: 0 all kept, 1 at least one broken
set -uo pipefail
cd "$(dirname "$(readlink -f "$0")")" || exit 2
kept=0 broken=0
promise() {                      # promise TEXT COMMAND...
  local text=$1; shift
  if "$@" > /dev/null 2>&1; then echo "kept    $text"; kept=$((kept + 1)); else echo "BROKEN  $text"; broken=$((broken + 1)); fi
}
get()        { curl -fs --max-time 5 "http://localhost$1"; }
code()       { curl -s -o /dev/null -w '%{http_code}' --max-time 5 "$@"; }
sugar()      { get /stock | python3 -c 'import json,sys; print(json.load(sys.stdin)["sugar"])'; }
pid()        { systemctl show kfl-stock -p MainPID --value; }

right_version() { grep -q "\"version\": \"$(cat app/VERSION)\"" <<< "$(get /health)"; }
not_root()      { [ "$(ps -o user= -p "$(pid)")" = kfl-stock ]; }
only_inside()   { [ "$(ss -ltnH 'sport = :8090' | awk '{print $4}')" = 127.0.0.1:8090 ]; }
selling()       { local a; a=$(sugar); curl -fs -X POST http://localhost/sell/sugar/1; [ "$(sugar)" = $((a - 1)) ]; }
strangers_out() {                # for a moment this machine also has a foreign address, and asks from there
  local ip a b; ip=$(hostname -I | awk '{print $1}'); ip addr add 203.0.113.7/32 dev lo 2> /dev/null
  a=$(code --interface 203.0.113.7 -X POST "http://$ip/sell/sugar/1"); b=$(code --interface 203.0.113.7 "http://$ip/stock")
  ip addr del 203.0.113.7/32 dev lo; [ "$a" = 403 ] && [ "$b" = 200 ]
}
unknown_404()   { [ "$(code http://localhost/admin)" = 404 ]; }
comes_back()    { local a; a=$(pid); kill -KILL "$a"; sleep 5; [ "$(pid)" != "$a" ] && get /health; }
starts_alone()  { for s in kfl-stock.service nginx.service ssh.socket stock-backup.timer; do systemctl is-enabled "$s" || return 1; done; }
no_root_login() { install -d -m 755 /run/sshd; [ "$(sshd -T | grep -cxE 'permitrootlogin no|passwordauthentication no')" = 2 ]; }
backup_reads()  { local f; f=$(stock-backup /tmp/verify-backup) && tar -tzf "$f" kfl-stock/stock.json; local r=$?; rm -rf /tmp/verify-backup; return $r; }
nothing_failed(){ [ "$(systemctl --failed --no-legend | wc -l)" = 0 ]; }
quiet()         { [ "$(bash build.sh | tail -1)" = '0 changes made' ]; }

promise "the health page names version $(cat app/VERSION)" right_version
promise "the service does not run as root" not_root
promise "port 8090 can be reached only from inside" only_inside
promise "selling works and the number falls" selling
promise "strangers may read and may not sell" strangers_out
promise "unknown addresses do not exist" unknown_404
promise "the program is back 5 seconds after a crash" comes_back
promise "everything starts with the machine" starts_alone
promise "SSH only with a key, never as root" no_root_login
promise "a backup can be made and read" backup_reads
promise "no service is in the state failed" nothing_failed
promise "a second build changes nothing" quiet
echo "----"; echo "$kept kept, $broken broken"
[ "$broken" -eq 0 ]
```

```console
$ shellcheck verify.sh && echo "no complaints"
no complaints
$ git add -A && git commit -qm "verify.sh: twelve promises" && git -C /tmp/kfl-clone pull -q
$ sudo bash fresh.sh run stock1 bash /repo/verify.sh
kept    the health page names version 1.0
kept    the service does not run as root
kept    port 8090 can be reached only from inside
kept    selling works and the number falls
kept    strangers may read and may not sell
kept    unknown addresses do not exist
kept    the program is back 5 seconds after a crash
kept    everything starts with the machine
kept    SSH only with a key, never as root
kept    a backup can be made and read
kept    no service is in the state failed
kept    a second build changes nothing
----
12 kept, 0 broken
```

If a line says `BROKEN`, repair the build, not the judge. **Is the judge awake?** Break something on purpose:

```console
$ sudo bash fresh.sh run stock1 bash -c "sed -i 's/deny all;//' /etc/nginx/sites-available/kfl-stock; systemctl reload nginx; sleep 2"
$ sudo bash fresh.sh run stock1 bash /repo/verify.sh | grep -E 'BROKEN|broken'
BROKEN  strangers may read and may not sell
BROKEN  a second build changes nothing
10 kept, 2 broken
$ sudo bash fresh.sh run stock1 bash /repo/verify.sh | tail -1
12 kept, 0 broken
```

(`sleep 2`, because right after a `reload` the old settings still answer for a moment: nginx lets running conversations finish.) Two broken promises: strangers may sell, and the build had to change something. But look at the second run: everything is good again! The last test **runs the build**, and the build repaired the damage. That is convenient, and you must know it. A judge that repairs hides faults. If you want to look only, use `CHECK=yes bash build.sh`.

Then the real restart:

```console
$ sudo bash fresh.sh restart stock1; sudo bash fresh.sh run stock1 bash /repo/verify.sh | tail -1
stock1 was restarted
12 kept, 0 broken
```

## Part 7. Friday at ten: the exam

Business goes on: things are sold, and a backup is made at night. We carry it away from the server, because the server will soon be gone.

```console
$ for i in 1 2 3; do curl -s -X POST $S/sell/rice/10; done
{"rice": 87}
{"rice": 77}
{"rice": 67}
$ mkdir -p ~/lil/linux/w04/offsite
$ name=$(sudo bash fresh.sh run stock1 stock-backup); echo "$name"
/var/backups/kfl-stock/stock-20261231-161049.tar.gz
$ sudo bash fresh.sh run stock1 cat "$name" > ~/lil/linux/w04/offsite/last.tar.gz; tar -tzf ~/lil/linux/w04/offsite/last.tar.gz
kfl-stock/
kfl-stock/stock.json
$ curl -s -X POST $S/sell/rice/5
{"rice": 62}
```

Remember the last sale. It came **after** the backup. Now Sorie pulls the plug:

```console
$ sudo bash fresh.sh end stock1
stock1 is gone
$ machinectl list --no-pager
No machines.
```

Nothing. The shops ring. The watch runs:

Save this as `rescue.sh`:

```bash
#!/usr/bin/env bash
# file: rescue.sh
# From nothing to a working stock server: new machine, build, data, test. Prints the time for each step.
# Usage: sudo bash rescue.sh NAME BACKUP-FILE [WHERE-THE-FOLDER-LIES]
set -euo pipefail
name=$1 backup=$(readlink -f "$2") from=${3:-/tmp/kfl-clone}
cd "$(dirname "$(readlink -f "$0")")"
start=$(date +%s)
step() { printf '%4s s  %s\n' "$(( $(date +%s) - start ))" "$1"; }
step "start"
bash fresh.sh new "$name" "$from" > /dev/null;                        step "an empty machine runs"
bash fresh.sh run "$name" bash /repo/build.sh > /tmp/rescue-build.log; step "the server is built: $(tail -1 /tmp/rescue-build.log)"
cp "$backup" "/var/lib/machines/$name/root/backup.tar.gz"
bash fresh.sh run "$name" stock-restore /root/backup.tar.gz;          step "the data is back"
bash fresh.sh run "$name" bash /repo/verify.sh | tail -1;             step "tested"
```

```console
$ sudo bash rescue.sh stock2 ~/lil/linux/w04/offsite/last.tar.gz
   0 s  start
  18 s  an empty machine runs
 208 s  the server is built: 26 changes made
restored: {"rice": 67, "oil": 40, "sugar": 55}
 212 s  the data is back
12 kept, 0 broken
 231 s  tested
$ S=http://$(sudo bash fresh.sh address stock2); curl -s $S/stock
{"rice": 67, "oil": 40, "sugar": 54}
```

Passed. (These times come from a slow, simulated computer. On yours it will take one or two minutes.) Now look honestly at the numbers. `rice` should be 62: a hundred, minus 3, minus 30, minus 5. The last sale is **missing**, because it came after the backup. (One sugar more is gone with each test: that was the judge.) This is the RPO from the concept, no longer as a word but as five bags of rice.

Write it down as one page, while the numbers are fresh:

Save this as `RECOVERY.md`:

```text
# If the stock server is gone

You need: this folder from Git, the newest backup, an empty Ubuntu 24.04, about ten minutes.

1. On the new machine:   git clone ADDRESS /srv/kfl-stock-server && cd /srv/kfl-stock-server
2.                       sudo bash build.sh
3. Copy the backup over, then:   sudo stock-restore FILE
4.                       sudo bash verify.sh       (it must say: 0 broken)
5. Point the name stock.kfl.example to the new address.
6. Ask the shops: what did you sell since the time of the backup? Enter it again.

Not in this folder: the data (backup, every night at 02:15), the keys for SSH, the name in the DNS.
We may lose at most one day of sales. Agreed with Sorie Kanu. Last tried: see the Git log of this file.
```

```console
$ git add -A && git commit -qm "Exam passed: server destroyed and brought back, see RECOVERY.md" && git log --oneline | head -3
d25b275 Exam passed: server destroyed and brought back, see RECOVERY.md
6427f0e verify.sh: twelve promises
554ac16 Settings, backup tools and the build
```

## Part 8. Version 1.1, and back again

The shops want to see at `/low` what is running out. A change now has a fixed way: folder, commit, build, judge.

```console
$ python3 - <<'END'
> p = "app/stockd.py"
> s = open(p).read()
> old = '        return self.answer(404, {"error": "unknown address"})\n'
> new = '        if self.path == "/low":\n            return self.answer(200, {k: v for k, v in stock.items() if v < 50})\n' + old
> assert s.count(old) == 1
> open(p, "w").write(s.replace(old, new))
> END
$ echo 1.1 > app/VERSION
$ sed -i 's#^    location = /stock .*#&\n    location = /low    { proxy_pass http://127.0.0.1:8090; }#' files/etc/nginx/sites-available/kfl-stock
$ git diff --stat; git add -A && git commit -qm "1.1: /low shows what is running out" && git -C /tmp/kfl-clone pull -q
 app/VERSION                               | 2 +-
 app/stockd.py                             | 2 ++
 files/etc/nginx/sites-available/kfl-stock | 1 +
 3 files changed, 4 insertions(+), 1 deletion(-)
$ sudo bash fresh.sh run stock2 env CHECK=yes bash /repo/build.sh | grep -v '^ok'
would     folder /opt/kfl-stock/releases/1.1 (755 root:root)
would     file /opt/kfl-stock/releases/1.1/stockd.py
would     file /opt/kfl-stock/releases/1.1/version.conf
would     link /opt/kfl-stock/current -> releases/1.1
would     service kfl-stock.service: restarted, because /opt/kfl-stock/current is new
would     file /etc/nginx/sites-available/kfl-stock
            @@ -7,6 +7,7 @@

                 location = /health { proxy_pass http://127.0.0.1:8090; }
                 location = /stock  { proxy_pass http://127.0.0.1:8090; }
            +    location = /low    { proxy_pass http://127.0.0.1:8090; }

                 location /sell/ {
                     allow 127.0.0.1;                     # tests on this machine
would     service nginx.service: restarted, because /etc/nginx/sites-available/kfl-stock is new
----
7 changes would be made
```

Stop and read what **would** happen. That is the last look before the shops notice something. Then do it:

```console
$ sudo bash fresh.sh run stock2 bash /repo/build.sh | grep -v '^ok'
changed   folder /opt/kfl-stock/releases/1.1 (755 root:root)
changed   file /opt/kfl-stock/releases/1.1/stockd.py
changed   file /opt/kfl-stock/releases/1.1/version.conf
changed   link /opt/kfl-stock/current -> releases/1.1
changed   service kfl-stock.service: restarted, because /opt/kfl-stock/current is new
changed   file /etc/nginx/sites-available/kfl-stock
changed   service nginx.service: restarted, because /etc/nginx/sites-available/kfl-stock is new
----
7 changes made
$ curl -s $S/health; curl -s $S/low; curl -s $S/stock
{"health": "ok", "version": "1.1"}
{"oil": 40}
{"rice": 67, "oil": 40, "sugar": 54}
```

The numbers have survived. Now assume that 1.1 makes trouble. Going back needs no new tool. **Git is the switch:**

```console
$ git revert --no-edit HEAD > /dev/null; cat app/VERSION; git -C /tmp/kfl-clone pull -q
1.0
$ sudo bash fresh.sh run stock2 bash /repo/build.sh | grep -v '^ok'
changed   link /opt/kfl-stock/current -> releases/1.0
changed   service kfl-stock.service: restarted, because /opt/kfl-stock/current is new
changed   file /etc/nginx/sites-available/kfl-stock
changed   service nginx.service: restarted, because /etc/nginx/sites-available/kfl-stock is new
----
4 changes made
$ curl -s $S/health; sudo bash fresh.sh run stock2 ls /opt/kfl-stock/releases
{"health": "ok", "version": "1.0"}
1.0  1.1
```

`revert` makes a **new** commit that undoes the last one. So the history tells the truth: we tried it, and we went back. Version 1.1 still lies in its folder and does not disturb anybody.

## Part 9. On your own: the document server

KFL wants a place for its documents: price lists, forms, manuals. Everybody with the password may read them, with a browser. Build it as a folder of its own, `kfl-docs-server`, from an empty machine. The promises:

1. `http://ADDRESS/` lists the files of `/srv/docs`, and a file can be fetched.
2. Without name and password there is only the answer 401.
3. **The password is not in Git.** The build makes a random one when there is none yet, and a second run does **not** change it.
4. The members of the group `editors` may add files. nginx may only read.
5. Every night a list with checksums is written into `/srv/docs/SHA256SUMS.txt`.
6. A backup and a way back, as in the stock server.
7. `verify.sh` with at least eight promises, on a fresh machine, after a restart, and a second build with 0 changes.

Hints: for the password file nginx takes the form that `openssl passwd -apr1` prints: `name:PRINTED-TEXT`. The lines in the nginx file are `auth_basic "KFL documents";` and `auth_basic_user_file /etc/nginx/kfl-docs.htpasswd;`, and `autoindex on;` makes the list.

Plan four hours, and write the promises first. The solution is at the end of the lesson.

## Hand in

```console
$ printf '%s\n' '# KFL stock server' '' 'The whole server as a folder. An empty Ubuntu 24.04 becomes the stock server with one command.' '' '| File | For |' '|---|---|' '| `build.sh` | builds and repairs. First look: `sudo CHECK=yes bash build.sh` |' '| `verify.sh` | twelve promises, tested |' '| `RECOVERY.md` | the server is gone: what now? |' '| `rescue.sh` | the exam, with a watch |' '| `packages.txt` | software, with reasons |' '| `files/`, `app/` | settings and the program |' '| `lib.sh`, `fresh.sh`, `inventory.sh` | bricks, test machines, comparison |' '' 'New version: change `app/`, raise `app/VERSION`, commit, build, verify. Back: `git revert`, build.' > README.md
$ git add -A && git commit -qm "README" && git ls-files
README.md
RECOVERY.md
app/VERSION
app/stockd.py
build.sh
files/etc/apt/apt.conf.d/20auto-upgrades
files/etc/kfl-stock/stock.conf
files/etc/nginx/sites-available/kfl-stock
files/etc/ssh/sshd_config.d/10-kfl.conf
files/etc/systemd/system/kfl-stock.service
files/etc/systemd/system/stock-backup.service
files/etc/systemd/system/stock-backup.timer
files/usr/local/sbin/stock-backup
files/usr/local/sbin/stock-restore
fresh.sh
inventory.sh
lib.sh
packages.txt
rescue.sh
verify.sh
```

Hand in the address of your repository and the answers to three questions: How long did your rescue take, step by step? What was lost, and why? What is still not in the folder?

## Common mistakes

| You see | Why | Do |
|---|---|---|
| `502 Bad Gateway` | nginx runs, the program behind it does not | `systemctl status kfl-stock`, then its journal |
| `bind() to 0.0.0.0:80 failed` | another program has port 80 | `sudo ss -ltnp 'sport = :80'` |
| the page of nginx itself appears | the site `default` is still switched on | `absent /etc/nginx/sites-enabled/default` |
| `403` where selling should be allowed | the address does not fit an `allow` line | `/var/log/nginx/error.log` names it |
| it works in the working folder, not from the clone | something was not committed | `git status`, always test the clone |
| after an update the old program answers | `current` points to the old folder, or no restart | `ls -l /opt/kfl-stock`, `curl localhost/health` |
| the new server has numbers from the beginning | nobody restored the data | `stock-restore`, step 3 of `RECOVERY.md` |

## Go deeper

**Why does nginx test its own settings?** `nginx -t` reads everything and changes nothing. Even if you forget the test, `systemctl reload nginx` keeps the old settings when the new ones are wrong. A `restart` does not forgive: then nginx is down. Our brick restarts, so the test before it is not a luxury.

**What about the time between stop and start?** During a restart of the program there is about a second in which nginx answers `502`. For KFL that is acceptable. If it is not, two copies of the program run on two ports, nginx knows both (`upstream`), and they are renewed one after the other. That is the subject of the chapter about reliability.

**Is a folder enough as documentation?** For the question "how", yes, and better than any document, because it cannot be out of date. For the question "why" it is not. Write reasons into comments and commit messages: not "deny all", which everybody can read, but "only shops may sell, wish of the auditors, November".

**From one server to many.** You have written by hand what bigger tools do: Ansible for the description (last lesson), Terraform for the machines themselves, images and containers for the program. When you meet them, look for the parts that you know: the goal and not the way, the look before the leap, the quiet second run, the judge.

## Check yourself

1. Why do we test with a clone and not with the working folder?
2. Why are `build.sh` and `verify.sh` two programs?
3. The program listens on 127.0.0.1. How can the shops reach it all the same?
4. RTO and RPO: what do they mean, and what are the values in your exam?
5. How does `service` know that it must restart the program for version 1.1?
6. Why does `stock-restore` unpack into a temporary folder first?
7. You go back with `git revert`. Why not `git reset`?
8. Name three things that this folder cannot bring back.

**Answers.** 1: only what is committed is in the clone; forgotten files show at once (part 5). 2: a builder does not judge himself; and you can judge a server that somebody else built (concept 3). 3: through nginx, which listens on port 80 and passes on (concept 2). 4: time until it runs again, and work that is lost; your minutes, and the sales since the backup (concept 4, part 7). 5: `link` puts `current` into `touched` when it turns it (part 5). 6: if the backup is bad, the living data has not been touched (part 4). 7: `revert` adds a commit, everybody who has a copy can follow; `reset` changes the past (part 8). 8: the data, the SSH keys, the entry in the DNS (`RECOVERY.md`).

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** Let `/health` also say since when the program has been running. Bring it out as version 1.2 in the usual way. *Hint: remember `time.time()` at the start.*
- **Medium.** `verify.sh --json` prints the result so that another program can read it. *Hint: collect the lines in an array, and let `python3 -c` make the JSON.*
- **Hard.** An update that goes back by itself: `update.sh` pulls the folder, builds, runs `verify.sh`, and if a promise is broken, it builds the commit from before. *Hint: remember `git rev-parse HEAD` first. Test it with a version that has a mistake.*

## Solution of part 9

```console
$ sudo bash fresh.sh end stock2
stock2 is gone
$ mkdir -p ~/lil/linux/w04/kfl-docs-server && cd ~/lil/linux/w04/kfl-docs-server
$ cp ../kfl-stock-server/{lib.sh,fresh.sh} . && mkdir -p files/etc/{nginx/sites-available,systemd/system} files/usr/local/sbin
$ printf '%s\n' 'curl               for the tests' 'nginx-light        shows the documents' 'openssl            makes the password and its safe form' > packages.txt
```

Save this as `files/etc/nginx/sites-available/kfl-docs`:

```nginx
server {
    listen 80 default_server;
    server_name _;
    server_tokens off;
    root /srv/docs;
    auth_basic "KFL documents";
    auth_basic_user_file /etc/nginx/kfl-docs.htpasswd;
    location / {
        limit_except GET { deny all; }
        autoindex on;
        autoindex_exact_size off;
    }
    location ~ /\. { deny all; }             # files whose name begins with a dot are not for readers
}
```

Save this as `files/usr/local/sbin/docs-sums`:

```bash
#!/usr/bin/env bash
# file: docs-sums
# Writes the checksums of all documents, so that a reader can test what he fetched.
set -euo pipefail
cd /srv/docs
new=$(mktemp); trap 'rm -f "$new"' EXIT
find . -type f ! -name 'SHA256SUMS.txt' ! -path '*/.*' -print0 | sort -z | xargs -0 -r sha256sum > "$new"
install -m 644 -o root -g editors "$new" SHA256SUMS.txt
echo "$(wc -l < SHA256SUMS.txt) documents"
```

Save this as `files/usr/local/sbin/docs-backup`:

```bash
#!/usr/bin/env bash
# file: docs-backup
# docs-backup save            saves the documents and the password file, prints the name
# docs-backup restore FILE    brings both back
set -euo pipefail
umask 077
case ${1:-} in
  save)
    install -d -m 700 /var/backups/kfl-docs
    name=/var/backups/kfl-docs/docs-$(date +%Y%m%d-%H%M%S).tar.gz
    tar -czf "$name.part" -C / srv/docs etc/nginx/kfl-docs.htpasswd
    tar -tzf "$name.part" > /dev/null && mv "$name.part" "$name" && echo "$name" ;;
  restore)
    tar -tzf "${2:?which file?}" srv/docs/ > /dev/null 2>&1 || { echo "this is no backup of the documents" >&2; exit 1; }
    tar -xzpf "$2" -C / && systemctl reload nginx && echo "restored: $(find /srv/docs -type f | wc -l) files" ;;
  *) echo "usage: docs-backup save | restore FILE" >&2; exit 2 ;;
esac
```

Save this as `files/etc/systemd/system/docs-care.service`:

```ini
[Unit]
Description=Checksums and backup of the KFL documents

[Service]
Type=oneshot
ExecStart=/usr/local/sbin/docs-sums
ExecStart=/usr/local/sbin/docs-backup save
```

Save this as `files/etc/systemd/system/docs-care.timer`:

```ini
[Unit]
Description=Every night: checksums and backup of the KFL documents

[Timer]
OnCalendar=*-*-* 02:40:00
Persistent=true

[Install]
WantedBy=timers.target
```

Save this as `build.sh`:

```bash
#!/usr/bin/env bash
# file: build.sh
# Makes the KFL document server from this folder. The password is made on the machine and is never in this folder.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
. ./lib.sh
[ "$(id -u)" = 0 ] || stop "please run with sudo"
unit=/etc/systemd/system

mapfile -t names < <(awk '{print $1}' packages.txt)
packages "${names[@]}"
if getent group editors > /dev/null; then ok "group editors"; else changed "group editors"; act groupadd editors; fi
folder /srv/docs 2775 root:editors

# The secret: made once, kept for ever, shown to root only.
pw=/root/kfl-docs-password; ht=/etc/nginx/kfl-docs.htpasswd
if [ -s $ht ]; then ok "password for the readers"; else
  changed "password for the readers (it is in $pw)"
  if [ "$CHECK" != yes ]; then
    (umask 077; openssl rand -base64 15 > $pw)
    printf 'reader:%s\n' "$(openssl passwd -apr1 -in $pw)" | install -m 640 -o root -g www-data /dev/stdin $ht
  fi
fi

site=/etc/nginx/sites-available/kfl-docs
file files$site $site 644 root:root
absent /etc/nginx/sites-enabled/default
link $site /etc/nginx/sites-enabled/kfl-docs
if [ "$CHECK" != yes ]; then nginx -tq || stop "nginx does not accept its settings"; fi
service nginx.service $site /etc/nginx/sites-enabled/default /etc/nginx/sites-enabled/kfl-docs

for tool in docs-sums docs-backup; do file files/usr/local/sbin/$tool /usr/local/sbin/$tool 755 root:root bash -n FILE; done
for f in docs-care.service docs-care.timer; do file files$unit/$f $unit/$f 644 root:root; done
service docs-care.timer $unit/docs-care.timer
finish
```

Save this as `verify.sh`:

```bash
#!/usr/bin/env bash
# file: verify.sh
# Does the document server keep its promises?   Exit status: 0 all kept, 1 at least one broken
set -uo pipefail
cd "$(dirname "$(readlink -f "$0")")" || exit 2
kept=0 broken=0
promise() { local t=$1; shift; if "$@" > /dev/null 2>&1; then echo "kept    $t"; kept=$((kept + 1)); else echo "BROKEN  $t"; broken=$((broken + 1)); fi; }
auth="reader:$(cat /root/kfl-docs-password 2> /dev/null)"
code() { curl -s -o /dev/null -w '%{http_code}' --max-time 5 "$@"; }
id test-editor > /dev/null 2>&1 || useradd -m -G editors test-editor
trap 'userdel -r test-editor 2> /dev/null; rm -f /srv/docs/test-*' EXIT

editor_adds()  { su test-editor -c 'umask 002; echo "rice 450" > "/srv/docs/test-price list.txt"'; }
reads()        { [ "$(curl -fs -u "$auth" 'http://localhost/test-price%20list.txt')" = "rice 450" ]; }
listed()       { grep -q 'test-price' <<< "$(curl -fs -u "$auth" http://localhost/)"; }
no_password()  { [ "$(code http://localhost/)" = 401 ] && [ "$(code -u reader:wrong http://localhost/)" = 401 ]; }
only_reading() { [ "$(code -u "$auth" -X PUT -d x http://localhost/test-x)" = 403 ] && ! su -s /bin/sh www-data -c 'touch /srv/docs/test-y'; }
secret_kept()  { ! su -s /bin/sh nobody -c 'cat /etc/nginx/kfl-docs.htpasswd' && ! grep -rqF "$(cat /root/kfl-docs-password)" . ; }
sums_right()   { docs-sums && (cd /srv/docs && sha256sum -c --quiet SHA256SUMS.txt); }
way_back()     { local f; f=$(docs-backup save) && rm /srv/docs/test-* && docs-backup restore "$f" && reads; }
starts_alone() { systemctl is-enabled nginx && systemctl is-enabled docs-care.timer; }
quiet()        { local a; a=$(cat /root/kfl-docs-password); [ "$(bash build.sh | tail -1)" = '0 changes made' ] && [ "$a" = "$(cat /root/kfl-docs-password)" ]; }

promise "an editor can add a document" editor_adds
promise "a reader with the password can fetch it" reads
promise "the list shows it" listed
promise "without the password there is only 401" no_password
promise "nobody can write through the web" only_reading
promise "the password is not in the folder and not readable for all" secret_kept
promise "the checksums are right" sums_right
promise "backup and way back work" way_back
promise "everything starts with the machine" starts_alone
promise "a second build changes nothing, not even the password" quiet
echo "----"; echo "$kept kept, $broken broken"; [ "$broken" -eq 0 ]
```

```console
$ shellcheck -x -e SC1091,SC2086 build.sh verify.sh files/usr/local/sbin/* && echo "no complaints"
no complaints
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add -A && git commit -qm "Document server from a folder" && rm -rf /tmp/docs-clone && git clone -q . /tmp/docs-clone
$ sudo bash fresh.sh new docs1 /tmp/docs-clone
docs1 is ready
$ sudo bash fresh.sh run docs1 bash /repo/build.sh
changed   packages: curl nginx-light
changed   group editors
changed   folder /srv/docs (2775 root:editors)
changed   password for the readers (it is in /root/kfl-docs-password)
changed   file /etc/nginx/sites-available/kfl-docs
changed   removed /etc/nginx/sites-enabled/default
changed   link /etc/nginx/sites-enabled/kfl-docs -> /etc/nginx/sites-available/kfl-docs
changed   service nginx.service: restarted, because /etc/nginx/sites-available/kfl-docs is new
changed   file /usr/local/sbin/docs-sums
changed   file /usr/local/sbin/docs-backup
changed   file /etc/systemd/system/docs-care.service
changed   file /etc/systemd/system/docs-care.timer
changed   service docs-care.timer: starts with the machine
changed   service docs-care.timer: started
----
14 changes made
$ sudo bash fresh.sh run docs1 bash /repo/verify.sh
kept    an editor can add a document
kept    a reader with the password can fetch it
kept    the list shows it
kept    without the password there is only 401
kept    nobody can write through the web
kept    the password is not in the folder and not readable for all
kept    the checksums are right
kept    backup and way back work
kept    everything starts with the machine
kept    a second build changes nothing, not even the password
----
10 kept, 0 broken
$ sudo bash fresh.sh restart docs1; sudo bash fresh.sh run docs1 bash /repo/verify.sh | tail -1
docs1 was restarted
10 kept, 0 broken
```

And once as a person: read the password, fetch the list:

```console
$ pw=$(sudo bash fresh.sh run docs1 cat /root/kfl-docs-password)
$ curl -s -u "reader:$pw" "http://$(sudo bash fresh.sh address docs1)/" | sed 's/<[^>]*>//g' | grep -v '^\s*$'
Index of /
Index of /../
SHA256SUMS.txt                                     31-Dec-2026 16:17      88
$ sudo bash fresh.sh end docs1
docs1 is gone
```

**Compare with yours.** The important questions are not the lines but the ideas. Is the secret outside Git? Does the second run leave it alone? Did you prove that `nobody` cannot read it? Does the way back bring the password file back too, so that the readers can keep theirs? One thing is **not** good yet: over `http://` the password travels in the open. On a real network this server needs `https://`. That comes in the chapter about running services.

## Quick reference

| I want | Way |
|---|---|
| build or repair | `sudo bash build.sh` |
| see it first | `sudo CHECK=yes bash build.sh` |
| judge | `sudo bash verify.sh` |
| test nginx settings | `sudo nginx -t` |
| who listens where | `sudo ss -ltnp` |
| save, bring back | `stock-backup`, `stock-restore FILE` |
| new version | change, raise `VERSION`, commit, build, verify |
| back | `git revert --no-edit HEAD`, build, verify |
| a secret that is not in Git | make it on the machine if it is missing, `umask 077` |
| everything lost | `RECOVERY.md` |

## Workplace note

Most companies have backups. Few have ever **brought one back**. And very few have done it with a watch, on an empty machine, in front of witnesses. The first exam nearly always fails, and that is its value: it fails on a Friday morning with coffee on the table, and not on a Sunday night with the shops closed. Offer it to your team. Say: "I would like to throw away our test server and build it again. May I have two hours?" You will learn more about your systems than in a year of looking after them.
