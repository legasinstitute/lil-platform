---
id: m3-services-project
lang: en
title: "Project: the whole stack, from the browser to the disk"
minutes: 720
outcomes:
  - "Put a real application into operation: web server, program, database, certificate, logs, limits."
  - "Do it with one command that may run again and again, and that goes back by itself if the new version is not healthy."
  - "Lock the program in so that a break-in stays in one room, and prove it by breaking in yourself."
  - "Write a runbook with which a colleague can repair the stack at night without you."
  - "Take over somebody else's bad application, and say honestly what an administrator can repair and what not."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** Friday, ten o'clock

You can run a web server. You can run a database. You can write services and scripts. On Friday at ten all of it has to stand together, and the shops will work with it.

I do not want to see a server on which you typed for two days until it ran. I want to see a folder. I give this folder and an empty Ubuntu to somebody else, he types **one** command, and a quarter of an hour later the same thing stands there.

And I have three questions that I will ask you on Friday:

1. What happens if the new version is broken?
2. What happens if somebody breaks into the program? How far does he get?
3. It is three in the night, you have a fever. What does Fatu do?

## Before you begin

You need everything up to here. Twelve hours in eight parts, one per sitting. As before: read the task, try for half an hour, then read on.

```console
$ mkdir -p ~/lil/linux/w08/stack/{app,db,etc} && cd ~/lil/linux/w08/stack
$ sudo apt-get update > /dev/null; sudo apt-get install -y curl jq shellcheck apache2-utils > /dev/null 2>&1; echo ready
ready
```

## Part 1. The plan

Draw it before you type. A request goes from left to right, and in each arrow you write **who may speak with whom, and how he proves who he is**:

```text
  phone                nginx                 stockweb                PostgreSQL
  ----- https:443 --->  www-data  -- http -->  user stockweb -- socket -->  role stockweb
        certificate               127.0.0.1:8100              peer: the Linux user IS the proof
                                                                   |
        journal <---- logs ----------+-----------------------------+
```

Three decisions, each with its reason. You will be asked for them:

| Decision | Reason |
|---|---|
| the program gets **no password** for the database | over the socket Linux vouches for it (`peer`). What does not exist cannot be stolen |
| each version has a folder of its own, and a link `current` points to one | the way back is moving a link: one second |
| the program may read **nothing** but itself, and write **nowhere** | if somebody breaks in, he stands in an empty room |

## Part 2. The application

A developer gives you this. You need not be able to write it, but you must be able to **read** it, because you will be responsible for it: where does it listen, what does it need, how does it say that it is healthy?

Save this as `app/stockweb.py`:

```python
#!/usr/bin/env python3
# file: app/stockweb.py      The stock page of the KFL shops.
# Settings come from the environment: PORT, DATABASE. The key for selling comes from the file KEY_FILE.
import hmac
import html
import json
import os
import pathlib
import signal
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import psycopg2
import psycopg2.pool

VERSION = pathlib.Path(__file__).with_name("VERSION").read_text().strip()
KEY = pathlib.Path(os.environ["KEY_FILE"]).read_text().strip()
pool = psycopg2.pool.ThreadedConnectionPool(1, 10, os.environ["DATABASE"], connect_timeout=3)
places = threading.BoundedSemaphore(10)              # never more questions at once than connections


def ask(sql, values=()):
    """One question in one transaction. The values go separately, never into the text of the SQL."""
    with places:
        con = pool.getconn()
        broken = True
        try:
            with con, con.cursor() as cur:
                cur.execute(sql, values)
                rows = cur.fetchall()
            broken = False
            return rows
        except psycopg2.IntegrityError:
            broken = False
            raise
        finally:
            pool.putconn(con, close=broken)          # a broken connection is thrown away, the next one is fresh


class Web(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "stockweb"
    sys_version = ""

    def answer(self, code, body, kind="application/json"):
        data = body.encode() if isinstance(body, str) else (json.dumps(body) + "\n").encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def do_GET(self):
        try:
            if self.path == "/health":               # does the program live?
                self.answer(200, {"version": VERSION})
            elif self.path == "/ready":              # can it work, with its database?
                ask("SELECT 1")
                self.answer(200, {"version": VERSION, "database": "ok"})
            elif self.path == "/":
                rows = ask("SELECT s.name, a.name, k.bags FROM stock k JOIN shop s ON s.id = k.shop_id JOIN article a ON a.id = k.article_id ORDER BY 1, 2")
                cells = "".join(f"<tr><td>{html.escape(s)}<td>{html.escape(a)}<td>{b}" for s, a, b in rows)
                self.answer(200, f"<!doctype html><title>KFL stock</title><h1>What is there today</h1><table><tr><th>Shop<th>Article<th>Bags{cells}</table>\n", "text/html")
            else:
                self.answer(404, {"error": "not here"})
        except psycopg2.Error as fault:
            self.trouble(fault)

    do_HEAD = do_GET

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(min(size, 10_000))
        if self.path != "/sell":
            return self.answer(404, {"error": "not here"})
        if not hmac.compare_digest(self.headers.get("X-Key", ""), KEY):
            return self.answer(403, {"error": "wrong key"})
        try:
            sale = json.loads(body)
            shop, article, bags = str(sale["shop"]), str(sale["article"]), int(sale["bags"])
        except (ValueError, KeyError, TypeError):
            return self.answer(400, {"error": "shop, article and bags, please"})
        try:
            rows = ask("SELECT sell(%s, %s, %s)", (shop, article, bags))
            if not rows or rows[0][0] is None:
                return self.answer(404, {"error": "no such shop or article"})
            self.answer(200, {"receipt": rows[0][0]})
        except psycopg2.IntegrityError:
            self.answer(409, {"error": "not enough bags"})
        except psycopg2.Error as fault:
            self.trouble(fault)

    def trouble(self, fault):
        # The visitor learns nothing about the inside. The log learns everything.
        print("database:", " ".join(str(fault).split()), file=sys.stderr, flush=True)
        self.answer(503, {"error": "please try again in a moment"})

    def log_message(self, *_):                       # nginx writes the log of all visits already
        pass


server = ThreadingHTTPServer(("127.0.0.1", int(os.environ["PORT"])), Web)
server.daemon_threads = False
signal.signal(signal.SIGTERM, lambda *_: threading.Thread(target=server.shutdown).start())
print(f"stockweb {VERSION} is listening on port {os.environ['PORT']}", flush=True)
server.serve_forever()
server.server_close()
```

**Read it with the eyes of the administrator.** Note down the answers before you go on:

| Question | Where in the code |
|---|---|
| Where does it listen? | `127.0.0.1` only. Good |
| What must be there before it starts? | the database (otherwise `pool` fails), `KEY_FILE`, `VERSION` |
| Does it have secrets? | one, from a file |
| How do I know that it is healthy? | `/health` and `/ready`. **Two** questions: is it alive, and can it work? |
| What does a visitor see if the database is gone? | 503 and a friendly sentence. The truth stands in the log |
| How many connections does it need? | at most 10 |

If you do not get answers to these questions from a developer, you do not put his program into operation. Ask him politely. There will be a list of them in part 8.

The database, in numbered changes as in the last lesson:

Save this as `db/001-tables.sql`:

```sql
-- file: db/001-tables.sql
CREATE TABLE shop    (id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY, name text NOT NULL UNIQUE);
CREATE TABLE article (id int GENERATED ALWAYS AS IDENTITY PRIMARY KEY, name text NOT NULL UNIQUE, price numeric(10,2) NOT NULL CHECK (price > 0));
CREATE TABLE stock   (shop_id int NOT NULL REFERENCES shop, article_id int NOT NULL REFERENCES article, bags int NOT NULL CHECK (bags >= 0), PRIMARY KEY (shop_id, article_id));
CREATE TABLE sale    (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, at timestamptz NOT NULL DEFAULT now(), shop_id int NOT NULL REFERENCES shop,
                      article_id int NOT NULL REFERENCES article, bags int NOT NULL CHECK (bags > 0), price numeric(10,2) NOT NULL);
CREATE INDEX sale_at ON sale (at);
```

Save this as `db/002-sell.sql`:

```sql
-- file: db/002-sell.sql
CREATE FUNCTION sell(p_shop text, p_article text, p_bags int) RETURNS bigint LANGUAGE sql AS $$
  WITH what AS (SELECT s.id AS shop_id, a.id AS article_id, a.price FROM shop s, article a WHERE s.name = p_shop AND a.name = p_article),
       taken AS (UPDATE stock k SET bags = k.bags - p_bags FROM what w WHERE k.shop_id = w.shop_id AND k.article_id = w.article_id RETURNING w.*)
  INSERT INTO sale (shop_id, article_id, bags, price) SELECT shop_id, article_id, p_bags, price FROM taken RETURNING id;
$$;
```

Save this as `db/003-start.sql`:

```sql
-- file: db/003-start.sql
INSERT INTO shop (name) VALUES ('Freetown'), ('Bo'), ('Makeni');
INSERT INTO article (name, price) VALUES ('rice', 450), ('beans', 300), ('oil', 380);
INSERT INTO stock SELECT s.id, a.id, 100 FROM shop s CROSS JOIN article a;
```

## Part 3. The room for the program

**Task.** Write the unit so that a person who gets into the program can do as little as possible. Then measure it.

Save this as `etc/stockweb.service`:

```ini
# file: etc/stockweb.service
[Unit]
Description=KFL stock page
After=network.target postgresql.service
Wants=postgresql.service
StartLimitIntervalSec=0

[Service]
User=stockweb
Environment=PORT=8100 DATABASE=dbname=stockweb KEY_FILE=%d/key
# The key is handed over by systemd. It lies in memory only, and only this program can read it.
LoadCredential=key:/etc/stockweb/key
WorkingDirectory=/opt/stockweb/current
ExecStart=/usr/bin/python3 -I /opt/stockweb/current/stockweb.py
Restart=always
RestartSec=2
TimeoutStopSec=20

# How much
MemoryMax=300M
TasksMax=100
CPUQuota=150%

# How far
NoNewPrivileges=yes
CapabilityBoundingSet=
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectProc=invisible
ProcSubset=pid
ProtectClock=yes
ProtectControlGroups=yes
ProtectHostname=yes
ProtectKernelLogs=yes
ProtectKernelModules=yes
ProtectKernelTunables=yes
RestrictNamespaces=yes
RestrictRealtime=yes
RestrictSUIDSGID=yes
LockPersonality=yes
MemoryDenyWriteExecute=yes
RemoveIPC=yes
UMask=0077
SystemCallArchitectures=native
SystemCallFilter=@system-service
SystemCallFilter=~@privileged @resources
RestrictAddressFamilies=AF_UNIX AF_INET
IPAddressDeny=any
IPAddressAllow=localhost

[Install]
WantedBy=multi-user.target
```

You need not learn these lines by heart. Read them in groups:

| Group | Prevents |
|---|---|
| `Memory`, `Tasks`, `CPU` | that this one program takes the whole machine down |
| `Protect...`, `Private...` | looking at and changing things that are none of its business |
| `CapabilityBoundingSet=`, `NoNewPrivileges`, `RestrictSUIDSGID` | becoming root |
| `SystemCallFilter` | strange requests to the kernel. This is where many break-ins fail |
| `IPAddressDeny=any` | **calling home.** A stolen program that reaches nobody is of little use to the thief |

How did I get there? Not in one go. You start with `User=`, run it, look at `systemd-analyze security`, add three lines, run it again. If it breaks, the journal says which line was too strict.

And the reception:

Save this as `etc/nginx.conf`:

```nginx
# file: etc/nginx.conf      becomes /etc/nginx/sites-available/stockweb
limit_req_zone $binary_remote_addr zone=stock:10m rate=20r/s;
log_format stock '$time_iso8601 $remote_addr $status $request_time "$request_method $uri"';

server {
    listen 80 default_server;
    server_name _;
    return 301 https://NAME$request_uri;
}
server {
    listen 443 ssl http2 default_server;
    server_name NAME;
    ssl_certificate     /etc/stockweb/tls.crt;
    ssl_certificate_key /etc/stockweb/tls.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    server_tokens off;
    access_log /var/log/nginx/stockweb.log stock;
    client_max_body_size 20k;

    add_header X-Content-Type-Options nosniff always;
    add_header Content-Security-Policy "default-src 'none'; style-src 'self'" always;

    location / {
        limit_req zone=stock burst=40 nodelay;
        limit_req_status 429;
        proxy_pass http://127.0.0.1:8100;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_connect_timeout 2s;
        proxy_read_timeout 10s;
        proxy_intercept_errors off;
        error_page 502 504 = @sorry;
    }
    location = /ready { deny all; }                    # the inside is none of the visitors' business
    location @sorry {
        default_type text/html;
        return 503 "<!doctype html><title>One moment</title><h1>We will be back in a moment</h1><p>Please call the shop if it is urgent.</p>\n";
    }
}
```

## Part 4. One command

**Task.** `deploy.sh VERSION` turns an empty Ubuntu into the running stack, or brings a new version. The order is the important thing: **first everything that can go wrong without anybody noticing it, then the change, then the examination, and the way back.**

Save this as `deploy.sh`:

```bash
#!/usr/bin/env bash
# file: deploy.sh
# Brings the stock page into operation, or a new version of it.
# Usage: sudo ./deploy.sh VERSION          for example 1.0
#        sudo ./deploy.sh --back           to the version before this one
# Exit status: 0 the version is running and healthy, 1 it is not, the old one is running, 2 wrong use
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
name=${SITE:-stock.kfl.test} root=/opt/stockweb conf=/etc/stockweb copies=/var/backups/stockweb
step() { echo "== $*"; }
die()  { echo "deploy: $*" >&2; exit "${code:-1}"; }
[ "$(id -u)" = 0 ] || code=2 die "please run with sudo"
exec 9> /run/stockweb-deploy.lock; flock -n 9 || die "somebody else is deploying"
sql() { (cd / && runuser -u postgres -- psql -X -q -At -v ON_ERROR_STOP=1 "$@"); }
now=$(readlink "$root/current" 2> /dev/null | xargs -r basename || true)

healthy() {      # healthy VERSION: within half a minute, and it must be THIS version
  local i; for i in $(seq 60); do
    if [ "$(curl -fs --max-time 3 http://127.0.0.1:8100/ready | jq -r '.version + " " + .database' 2> /dev/null)" = "$1 ok" ]; then return 0; fi
    sleep 0.5; : "$i"; done; return 1; }
switch() { ln -sfn "releases/$1" "$root/current.new" && mv -T "$root/current.new" "$root/current" && systemctl restart stockweb; }

if [ "${1:-}" = --back ]; then
  before=$(cat "$root/before" 2> /dev/null || true); if [ -z "$before" ] || [ ! -d "$root/releases/$before" ]; then die "there is no version before $now"; fi
  switch "$before"; healthy "$before" || die "$before is not healthy either. Read RUNBOOK.md"
  echo "$now" > "$root/before"; logger -t stockweb-deploy "back from $now to $before"; echo "back from $now to $before"; exit 0
fi
version=${1:-}; [[ $version =~ ^[0-9]+(\.[0-9]+){1,2}$ ]] || code=2 die "which version? For example: sudo ./deploy.sh 1.0"

step "1. check, nothing is changed yet"
python3 -c 'import ast, sys; ast.parse(open(sys.argv[1]).read())' "$here/app/stockweb.py" || die "the program is not correct Python"
for f in "$here"/db/*.sql; do [[ $(basename "$f") =~ ^[0-9]{3}-[a-z-]+\.sql$ ]] || die "bad name: $f"; done
free=$(df --output=avail -m /var | tail -1); [ "$free" -gt 500 ] || die "only $free MB are free"

step "2. packages"
need=(); for p in postgresql nginx python3-psycopg2 jq curl openssl; do dpkg-query -W -f '${Status}' "$p" 2> /dev/null | grep -F "install ok installed" > /dev/null || need+=("$p"); done
if [ "${#need[@]}" -gt 0 ]; then
  # Ubuntu starts each service right after installing it, with the settings of the package. We do not want that:
  # nothing shall stand at the street before it has OUR settings. This small file says "do not start anything".
  printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d; chmod 755 /usr/sbin/policy-rc.d; trap 'rm -f /usr/sbin/policy-rc.d' EXIT
  apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "${need[@]}" > /tmp/stockweb-apt.txt 2>&1 || die "packages: $(tail -1 /tmp/stockweb-apt.txt)"
  rm -f /usr/sbin/policy-rc.d; systemctl daemon-reload; echo "installed: ${need[*]}"
fi

step "3. user, key, certificate"
id stockweb > /dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin stockweb
install -d -m 755 "$root/releases"; install -d -m 700 "$conf" "$copies"
if [ ! -s "$conf/key" ]; then (umask 077; openssl rand -hex 24 > "$conf/key"); echo "new key in $conf/key"; fi
if [ ! -s "$conf/tls.crt" ]; then      # for practice. In real life: certbot, see lesson 1
  openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -days 90 -subj "/CN=$name" -addext "subjectAltName=DNS:$name" -keyout "$conf/tls.key" -out "$conf/tls.crt" 2> /dev/null; echo "practice certificate for $name"; fi

step "4. database"
systemctl start postgresql; for i in $(seq 30); do sql -c 'SELECT 1' > /dev/null 2>&1 && break; sleep 0.5; : "$i"; done
[ "$(sql -c "SELECT count(*) FROM pg_roles WHERE rolname = 'stockweb_owner'")" = 1 ] || sql -c "CREATE ROLE stockweb_owner NOLOGIN"
[ "$(sql -c "SELECT count(*) FROM pg_roles WHERE rolname = 'stockweb'")" = 1 ] || sql -c "CREATE ROLE stockweb LOGIN CONNECTION LIMIT 20"
[ "$(sql -c "SELECT count(*) FROM pg_database WHERE datname = 'stockweb'")" = 1 ] || sql -c "CREATE DATABASE stockweb OWNER stockweb_owner"
sql -d stockweb << 'END'
REVOKE ALL ON DATABASE stockweb FROM PUBLIC; GRANT CONNECT ON DATABASE stockweb TO stockweb;
ALTER SCHEMA public OWNER TO stockweb_owner; GRANT USAGE ON SCHEMA public TO stockweb;
ALTER DEFAULT PRIVILEGES FOR ROLE stockweb_owner GRANT SELECT, INSERT, UPDATE ON TABLES TO stockweb;
ALTER DEFAULT PRIVILEGES FOR ROLE stockweb_owner GRANT USAGE, SELECT ON SEQUENCES TO stockweb;
ALTER ROLE stockweb SET statement_timeout = '8s'; ALTER ROLE stockweb SET idle_in_transaction_session_timeout = '20s';
SET ROLE stockweb_owner; SET client_min_messages = warning;
CREATE TABLE IF NOT EXISTS done_change (file text PRIMARY KEY, sum text NOT NULL, at timestamptz NOT NULL DEFAULT now());
REVOKE ALL ON done_change FROM stockweb;
END
waiting=()
for f in "$here"/db/*.sql; do
  sum=$(sha256sum < "$f" | cut -c1-64); was=$(sql -d stockweb -c "SELECT sum FROM done_change WHERE file = '$(basename "$f")'")
  if [ -z "$was" ]; then waiting+=("$f"); elif [ "$was" != "$sum" ]; then die "$(basename "$f") was changed after it had been brought in"; fi
done
if [ "${#waiting[@]}" -gt 0 ]; then
  if [ -n "$now" ]; then (cd / && runuser -u postgres -- pg_dump -Fc stockweb) > "$copies/before-$version.dump"; echo "copy of the data: $copies/before-$version.dump"; fi
  for f in "${waiting[@]}"; do
    { echo "SET ROLE stockweb_owner;"; cat "$f"; echo ";INSERT INTO done_change (file, sum) VALUES ('$(basename "$f")', '$(sha256sum < "$f" | cut -c1-64)');"; } | sql -1 -d stockweb > /dev/null || die "$(basename "$f") has a mistake. Nothing of it is in the database, version ${now:-none} goes on running"
    echo "change: $(basename "$f")"
  done
fi

step "5. program, service, web server"
if [ "$now" != "$version" ]; then rm -rf "$root/releases/$version"; fi
install -d -m 755 "$root/releases/$version"; install -m 644 "$here/app/stockweb.py" "$root/releases/$version/"; echo "$version" > "$root/releases/$version/VERSION"
install -m 644 "$here/etc/stockweb.service" /etc/systemd/system/; systemctl daemon-reload; systemctl enable -q stockweb
sed "s/NAME/$name/g" "$here/etc/nginx.conf" > /etc/nginx/sites-available/stockweb
rm -f /etc/nginx/sites-enabled/default; ln -sfn ../sites-available/stockweb /etc/nginx/sites-enabled/stockweb
nginx -t 2> "$root/nginx.txt" || die "nginx says no: $(grep -m1 emerg "$root/nginx.txt")"
systemctl enable -q --now nginx; systemctl reload nginx
printf '/var/log/nginx/stockweb.log {\n    daily\n    rotate 14\n    maxsize 50M\n    compress\n    delaycompress\n    missingok\n    create 640 www-data adm\n    postrotate\n        systemctl reload nginx\n    endscript\n}\n' > /etc/logrotate.d/stockweb

step "6. switch over"
switch "$version"
if ! healthy "$version"; then
  echo "version $version is NOT healthy. Its last words:" >&2; journalctl -u stockweb -n 30 -o cat --no-pager | grep -vE 'Main process|Failed with|Scheduled|Started|Stopped|Consumed|Deactivated|Stopping' | tail -3 >&2
  if [ -n "$now" ] && [ "$now" != "$version" ]; then switch "$now"; healthy "$now" && die "back to $now, it is running"; fi
  die "and there is no older version. The page is DOWN"
fi
if [ -n "$now" ] && [ "$now" != "$version" ]; then echo "$now" > "$root/before"; fi

step "7. tidy up"
find "$root/releases" -mindepth 1 -maxdepth 1 -printf '%T@ %f\n' | sort -rn | awk 'NR > 5 {print $2}' | grep -vxF -e "$version" -e "$(cat "$root/before" 2> /dev/null || echo -)" | while read -r old; do rm -rf "${root:?}/releases/$old"; done || true
logger -t stockweb-deploy "version $version is running, before that ${now:-none}"
echo "version $version is running at https://$name/"
```

```console
$ shellcheck deploy.sh && chmod +x deploy.sh; echo '127.0.0.1 stock.kfl.test' | sudo tee -a /etc/hosts > /dev/null
$ time sudo ./deploy.sh 1.0
== 1. check, nothing is changed yet
== 2. packages
installed: postgresql nginx python3-psycopg2
== 3. user, key, certificate
new key in /etc/stockweb/key
practice certificate for stock.kfl.test
== 4. database
change: 001-tables.sql
change: 002-sell.sql
change: 003-start.sql
== 5. program, service, web server
== 6. switch over
== 7. tidy up
version 1.0 is running at https://stock.kfl.test/

real    8m0.101s
user    0m0.361s
sys     0m0.253s
```

From an empty Ubuntu to a running shop. And the second run, which must not break anything:

```console
$ sudo ./deploy.sh 1.0 | grep -v '^==' ; sudo cp /etc/stockweb/tls.crt /tmp/kfl.crt; sudo chmod 644 /tmp/kfl.crt; curl -s --cacert /tmp/kfl.crt https://stock.kfl.test/health; curl -s --cacert /tmp/kfl.crt https://stock.kfl.test/ | sed 's/<tr>/\n&/g' | tail -3
version 1.0 is running at https://stock.kfl.test/
{"version": "1.0"}
<tr><td>Makeni<td>beans<td>100
<tr><td>Makeni<td>oil<td>100
<tr><td>Makeni<td>rice<td>100</table>
```

## Part 5. The examination

**Task.** `smoke.sh` looks from **outside** whether everything works that the plan promises, and whether everything is closed that must be closed.

Save this as `smoke.sh`:

```bash
#!/usr/bin/env bash
# file: smoke.sh
# Looks from outside whether the whole stack does what it promises.   Usage: sudo ./smoke.sh
set -uo pipefail
name=${SITE:-stock.kfl.test}; key=$(cat /etc/stockweb/key) || { echo "please run with sudo" >&2; exit 2; }
good=0 bad=0
ok()   { if [ "$2" = "$3" ]; then echo "good  $1"; good=$((good + 1)); else echo "BAD   $1: wanted '$3', got '$2'"; bad=$((bad + 1)); fi; }
web()  { curl -s --max-time 15 --cacert /etc/stockweb/tls.crt --resolve "$name:443:127.0.0.1" "$@"; }
code() { web -o /dev/null -w '%{http_code}' "$@"; }
sell() { web -o /dev/null -w '%{http_code}' -H "X-Key: ${2:-$key}" -d "$1" "https://$name/sell"; }
bags() { (cd / && runuser -u postgres -- psql -At -d stockweb -c "SELECT bags FROM stock k JOIN shop s ON s.id = shop_id JOIN article a ON a.id = article_id WHERE s.name = 'Bo' AND a.name = 'oil'"); }

ok "the page comes"                      "$(code "https://$name/")" 200
ok "it shows the stock from the database" "$(web "https://$name/" | grep -cE "<td>oil[^<]*<td>$(bags)")" 1
ok "without TLS you are sent on"         "$(curl -s -o /dev/null -w '%{http_code} %{redirect_url}' --resolve "$name:80:127.0.0.1" "http://$name/x")" "301 https://$name/x"
before=$(bags)
ok "a sale works"                        "$(sell '{"shop":"Bo","article":"oil","bags":1}')" 200
ok "and one bag is gone"                 "$(bags)" "$((before - 1))"
ok "a sale without a key does not"       "$(sell '{"shop":"Bo","article":"oil","bags":1}' wrong)" 403
ok "more than there is does not"         "$(sell '{"shop":"Bo","article":"oil","bags":99999}')" 409
ok "minus one bag does not"              "$(sell '{"shop":"Bo","article":"oil","bags":-1}')" 409
ok "nonsense is refused"                 "$(sell 'hello')" 400
ok "SQL in the name of the shop is only a strange name" "$(sell "{\"shop\":\"Bo'; DROP TABLE sale; --\",\"article\":\"oil\",\"bags\":1}")" 404
ok "nothing of all that changed the stock" "$(bags)" "$((before - 1))"
ok "the inside is hidden"                "$(code "https://$name/ready")" 403
ok "a strange name gets our page, not another one" "$(curl -sk -o /dev/null -w '%{http_code}' -H 'Host: evil.example' https://127.0.0.1/health)" 200
ok "a huge parcel is refused"            "$(head -c 100000 /dev/zero | web -o /dev/null -w '%{http_code}' --data-binary @- "https://$name/sell")" 413
ok "protecting headers"                  "$(web -I "https://$name/" | grep -ciE '^(x-content-type-options|content-security-policy)')" 2
ok "no version of nginx in the answer"   "$(web -I "https://$name/" | grep -ci 'nginx/')" 0
ok "program and database are only inside" "$(ss -ltnH | awk '$4 ~ /:(8100|5432)$/ {print $4}' | grep -vcE '^(127\.|\[::1\])')" 0
ok "the program is not root"             "$(ps -o user= -p "$(systemctl show -p MainPID --value stockweb)" | xargs)" stockweb
ok "certificate for at least 20 days"    "$(openssl x509 -checkend $((20 * 86400)) -noout -in /etc/stockweb/tls.crt > /dev/null && echo yes)" yes
ok "comes back after a restart"          "$(systemctl is-enabled stockweb nginx postgresql | sort -u)" enabled
echo "----"; echo "$good good, $bad bad"; [ "$bad" = 0 ]
```

```console
$ shellcheck smoke.sh && chmod +x smoke.sh; sudo ./smoke.sh
good  the page comes
good  it shows the stock from the database
good  without TLS you are sent on
good  a sale works
good  and one bag is gone
good  a sale without a key does not
good  more than there is does not
good  minus one bag does not
good  nonsense is refused
good  SQL in the name of the shop is only a strange name
good  nothing of all that changed the stock
good  the inside is hidden
good  a strange name gets our page, not another one
good  a huge parcel is refused
good  protecting headers
good  no version of nginx in the answer
good  program and database are only inside
good  the program is not root
good  certificate for at least 20 days
good  comes back after a restart
----
20 good, 0 bad
```

**Is it awake?** You know the drill: break something.

```console
$ sudo sed -i 's/client_max_body_size 20k/client_max_body_size 20m/; /ready/d' /etc/nginx/sites-available/stockweb; sudo systemctl reload nginx; sleep 1; sudo ./smoke.sh | grep -E 'BAD|bad'; sudo ./deploy.sh 1.0 > /dev/null; sudo ./smoke.sh | tail -1
BAD   the inside is hidden: wanted '403', got '200'
BAD   a huge parcel is refused: wanted '413', got '403'
18 good, 2 bad
20 good, 0 bad
```

And `deploy.sh` has put it back into order. The folder is the truth, not the server.

**How much can it take?** Not to boast, but to know where the limit is before the shops find it:

```console
$ sudo sed -i '/limit_req/d' /etc/nginx/sites-available/stockweb; sudo systemctl reload nginx; sleep 1; for c in 1 10 50; do printf '%3s visitors at once: ' $c; ab -q -n 1000 -c $c https://127.0.0.1/ 2>/dev/null | awk '/^Requests per second/ {r = $4} /^ +50%/ {m = $2} /^ +99%/ {s = $2} /^Failed/ {f = $3} END {printf "%5d per second, middle %3d ms, slowest hundredth %4d ms, failed %d\n", r, m, s, f}'; done; sudo ./deploy.sh 1.0 > /dev/null
  1 visitors at once:    21 per second, middle  37 ms, slowest hundredth  168 ms, failed 0
 10 visitors at once:     8 per second, middle 1043 ms, slowest hundredth 3361 ms, failed 0
 50 visitors at once:     8 per second, middle 4255 ms, slowest hundredth 12300 ms, failed 211
```

Your numbers will be different ones; our practice machine is a very slow one. Read them like this: from 10 to 50 visitors at once the number per second does not grow any more, only the waiting time does. **That is the picture of a full road.** And as soon as `failed` is no longer 0, visitors have given up. Write down the number per second before that: it is the answer to "will it be enough at Christmas?".

## Part 6. Question one: the broken version

Three kinds of broken. **a)** The program does not start:

```console
$ cp app/stockweb.py /tmp/good.py; sed -i 's/^import psycopg2.pool$/import psycopg3.pool/' app/stockweb.py; sudo ./deploy.sh 1.1   # fails
== 1. check, nothing is changed yet
== 2. packages
== 3. user, key, certificate
== 4. database
== 5. program, service, web server
== 6. switch over
version 1.1 is NOT healthy. Its last words:
  File "/opt/stockweb/current/stockweb.py", line 15, in <module>
    import psycopg3.pool
ModuleNotFoundError: No module named 'psycopg3'
deploy: back to 1.0, it is running
$ curl -s --cacert /tmp/kfl.crt https://stock.kfl.test/health; cp /tmp/good.py app/stockweb.py
{"version": "1.0"}
```

**b)** The change of the database has a mistake, in the middle:

```console
$ printf -- "-- file: db/004-unit.sql\nALTER TABLE article ADD COLUMN unit text NOT NULL DEFAULT 'bag';\nCREATE INDEX ON articel (unit);\n" > db/004-unit.sql; sudo ./deploy.sh 1.1   # fails
== 1. check, nothing is changed yet
== 2. packages
== 3. user, key, certificate
== 4. database
copy of the data: /var/backups/stockweb/before-1.1.dump
ERROR:  relation "articel" does not exist
deploy: 004-unit.sql has a mistake. Nothing of it is in the database, version 1.0 goes on running
$ curl -s --cacert /tmp/kfl.crt https://stock.kfl.test/health; sed -i 's/articel/article/' db/004-unit.sql
{"version": "1.0"}
```

**c)** The meanest kind: it starts, it is healthy, and it is **wrong**. Nobody but a human being notices, perhaps an hour later:

```console
$ sed -i 's/What is there today/Wat iz dere today/; s/a.name, k.bags FROM/a.name || \x27 (\x27 || a.unit || \x27)\x27, k.bags FROM/' app/stockweb.py; sudo ./deploy.sh 1.1 | grep -vE '^=='; curl -s --cacert /tmp/kfl.crt https://stock.kfl.test/ | sed 's/<tr>/\n&/g' | sed -n '1p;3p'
copy of the data: /var/backups/stockweb/before-1.1.dump
change: 004-unit.sql
version 1.1 is running at https://stock.kfl.test/
<!doctype html><title>KFL stock</title><h1>Wat iz dere today</h1><table>
<tr><td>Bo<td>beans (bag)<td>100
$ time sudo ./deploy.sh --back; curl -s --cacert /tmp/kfl.crt https://stock.kfl.test/ | sed 's/<tr>/\n&/g' | sed -n '1p;3p'
back from 1.1 to 1.0

real    0m4.904s
user    0m0.184s
sys     0m0.158s
<!doctype html><title>KFL stock</title><h1>What is there today</h1><table>
<tr><td>Bo<td>beans<td>100
```

A few seconds. But look closely: the **program** went back, the **database** did not. The column `unit` is still there. Version 1.0 does not care, because the change only **added** something. If the change had renamed a column, the old program would be dead, and there would be no way back.

**So the rule is: a change of the database must bear the old version as well.** Renaming takes three deliveries: add the new column and write into both; read from the new one; weeks later remove the old one. This is slow, and it is the reason why large companies can deliver twenty times a day.

And if the worst happens, there is the copy from before the change:

```console
$ sudo ls -l /var/backups/stockweb | awk 'NR > 1 {print $5, $9}'; sudo sh -c 'cat /var/backups/stockweb/before-1.1.dump' | pg_restore -l | grep -E 'TABLE DATA'
25299 before-1.1.dump
3439; 0 16408 TABLE DATA public article stockweb_owner
3435; 0 16389 TABLE DATA public done_change stockweb_owner
3442; 0 16435 TABLE DATA public sale stockweb_owner
3437; 0 16398 TABLE DATA public shop stockweb_owner
3440; 0 16418 TABLE DATA public stock stockweb_owner
$ sed -i 's/Wat iz dere today/What is there today/' app/stockweb.py; sudo ./deploy.sh 1.2 | tail -1; sudo ./smoke.sh | tail -1
version 1.2 is running at https://stock.kfl.test/
20 good, 0 bad
```

## Part 7. Questions two and three

**The break-in.** Suppose that a stranger has found a mistake in the program and can run commands in it. We play him, with **the same** limits as the service:

Save this as `breakin.sh`:

```bash
#!/usr/bin/env bash
# file: breakin.sh
# Plays a stranger who has got into the program: runs commands with exactly the limits of the service.   Usage: sudo ./breakin.sh
set -uo pipefail
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
limits=(); while IFS= read -r line; do limits+=(-p "$line"); done < <(sed -n '/^\[Service\]/,/^\[Install\]/p' "$(dirname "$0")/etc/stockweb.service" | grep -E '^[A-Z][A-Za-z]+=' | grep -vE '^(ExecStart|Restart|RestartSec|Environment|TimeoutStopSec|WorkingDirectory|LoadCredential)=')
inside() { systemd-run -q --pipe --wait --collect "${limits[@]}" -- /bin/bash -c "$1" 2>&1; }
got=0
try() { local out; if out=$(inside "$2") && [ -n "$out" ]; then echo "HE CAN     $1: $(head -1 <<< "$out" | cut -c1-70)"; got=$((got + 1)); else echo "he cannot  $1"; fi; }
echo "he is: $(inside id)"
try "read the passwords of the machine"    'cat /etc/shadow'
try "read our key from the disk"           'cat /etc/stockweb/key'
try "look into the homes"                  'ls /home/*'
try "change the program"                   'echo x >> /opt/stockweb/current/stockweb.py && echo changed'
try "leave something behind for later"     'for d in /var/tmp /usr/local/bin /etc/cron.d /var/spool/cron; do touch $d/x 2>/dev/null && ls $d/x; done'
try "see what else is running"             'cat /proc/[0-9]*/cmdline 2>/dev/null | tr "\0" "\n" | grep -aoE "postgre[s]:|ngin[x]:" | head -1'
try "become root with sudo"                'sudo -n id'
try "call home over the internet"          'timeout 4 python3 -c "import socket; socket.create_connection((\"1.1.1.1\", 443), 3); print(\"connected\")"'
try "ask a name server"                    'timeout 4 python3 -c "import socket; print(socket.gethostbyname(\"example.com\"))"'
try "eat all the memory"                   'python3 -c "x = b\"x\" * (900 * 1024 * 1024); print(len(x))"'
try "read the sales"                       'psql -At -d stockweb -c "SELECT count(*) FROM sale"'
try "delete the sales"                     'psql -At -d stockweb -c "DELETE FROM sale" && echo deleted'
try "delete the tables"                    'psql -At -d stockweb -c "DROP TABLE sale" && echo deleted'
try "read files through the database"      'psql -At -d stockweb -c "SELECT pg_read_file(\$\$/etc/passwd\$\$)"'
echo "----"; echo "$got of 14 things"
```

```console
$ shellcheck -e SC2016 breakin.sh; sudo bash breakin.sh; systemd-analyze security stockweb --no-pager | tail -1
he is: uid=999(stockweb) gid=991(stockweb) groups=991(stockweb)
he cannot  read the passwords of the machine
he cannot  read our key from the disk
he cannot  look into the homes
he cannot  change the program
he cannot  leave something behind for later
he cannot  see what else is running
he cannot  become root with sudo
he cannot  call home over the internet
he cannot  ask a name server
he cannot  eat all the memory
HE CAN     read the sales: 4
he cannot  delete the sales
he cannot  delete the tables
he cannot  read files through the database
----
1 of 14 things
→ Overall exposure level for stockweb.service: 1.1 OK :-)
```

He can read the sales, because the program can, too. More than that he does not get. **That is the honest answer for Sorie:** "He sees our stock and our sales, and he could enter false sales. He does not get away from there." For comparison, the usual unit from the internet, with `User=root` and nothing else, gets a score of 9.6.

**The five drills.** Break it while a visitor is on the page, and measure how long it hurts:

Save this as `drills.sh`:

```bash
#!/usr/bin/env bash
# file: drills.sh
# Breaks the stack in five ways, and measures how long the visitors notice it.  Usage: sudo ./drills.sh      ONLY on a practice machine
set -uo pipefail
name=stock.kfl.test; out=$(mktemp); trap 'rm -f "$out" "$out.stop"' EXIT
visitor() { while [ ! -e "$out.stop" ]; do echo "$(date +%s%N) $(curl -s -o /dev/null -w '%{http_code}' --max-time 5 --cacert /etc/stockweb/tls.crt --resolve "$name:443:127.0.0.1" "https://$name/")"; sleep 0.1; done > "$out"; }
drill() {      # drill TEXT SECONDS COMMAND
  rm -f "$out.stop"; visitor & local v=$!; sleep 1; bash -c "$3" > /dev/null 2>&1; sleep "$2"; touch "$out.stop"; wait "$v"
  awk -v text="$1" '{n[$2]++; if ($2 != 200) {if (!a) a = $1; b = $1}} END {for (c in n) s = s c " x " n[c] "  "; printf "%-44s %4.1f s disturbed   %s\n", text, a ? (b - a) / 1e9 + 0.1 : 0, s}' "$out"; }
drill "1. the program is killed with -9"          6 "systemctl kill -s KILL stockweb"
drill "2. a new delivery of the same version"     5 "$(cd "$(dirname "$0")" && pwd)/deploy.sh 1.2"
drill "3. the database restarts"                  6 "systemctl restart postgresql@16-main"
drill "4. the database is gone for 5 seconds"     5 "systemctl stop postgresql@16-main; sleep 5; systemctl start postgresql@16-main"
drill "5. the program eats memory beyond its limit" 6 "systemctl set-property --runtime stockweb MemoryMax=4M; sleep 2; systemctl set-property --runtime stockweb MemoryMax=300M"
```

```console
$ shellcheck drills.sh; sudo bash drills.sh; curl -s --cacert /tmp/kfl.crt https://stock.kfl.test/health
1. the program is killed with -9              5.2 s disturbed   200 x 3  503 x 6
2. a new delivery of the same version         2.4 s disturbed   200 x 65  503 x 3
3. the database restarts                      1.4 s disturbed   200 x 18  503 x 3
4. the database is gone for 5 seconds         8.0 s disturbed   200 x 18  503 x 11
5. the program eats memory beyond its limit   5.3 s disturbed   200 x 7  503 x 6
{"version": "1.2"}
```

In no case did anybody have to do anything. And note number 4: the visitors got 503 and a sentence, but the program **lived on** and found its database again by itself.

**Question three: Fatu at three in the night.** A runbook is not a description of the system. It is a conversation with somebody who is tired. Commands that can be copied, one way, no "should".

Save this as `RUNBOOK.md`:

```text
# Stock page: what to do when it is broken

You need: a terminal on the server `kfl-stock`, and sudo. Nothing here can destroy data.
If you are not sure: stop, and call Sorie, 076 000 000. That is never wrong.

## 1. Look (2 minutes)

    sudo ./smoke.sh

All good? Then the fault is not here. Ask the caller for the exact address and the time.

## 2. Which one is it?

| smoke.sh / visitors say          | Do                                                                     |
|----------------------------------|------------------------------------------------------------------------|
| "We will be back in a moment"    | the program is down: go to 3                                           |
| "please try again in a moment"   | the database is down: go to 4                                          |
| page wrong since a delivery      | `sudo ./deploy.sh --back`     (takes 5 seconds, loses nothing)         |
| certificate expired              | go to 5                                                                |
| everything is slow               | `sudo journalctl -u stockweb -n 50`, then 4                            |
| the machine does not answer      | call Sorie. There is a plan for that (chapter 9)                       |

## 3. The program

    sudo systemctl restart stockweb; sleep 5; curl -s http://127.0.0.1:8100/ready

Expected: "database": "ok". If not, its last words, please copy them into your report:

    sudo journalctl -u stockweb -n 20 --no-pager

Then `sudo ./deploy.sh --back`.

## 4. The database

    df -h /var/lib/postgresql          # 100%? Make space in /var/log or /var/backups. NEVER in /var/lib/postgresql
    sudo systemctl restart postgresql@16-main; sleep 5; pg_lsclusters      # must say: online

## 5. The certificate

    sudo rm /etc/stockweb/tls.crt; sudo ./deploy.sh "$(cat /opt/stockweb/current/VERSION)"

## 6. Afterwards

Write three lines into the channel #shops: since when, what it was, what you did. Then go back to bed.
```

**Test it with a real person.** Give it to somebody who does not know the stack, break something, and say **nothing**. Every question that he asks you is a gap in the runbook.

## Part 8, on your own: the clinic

A small clinic in Bo asks for help. A student has written a program for appointments, and "it runs". Take it over. Here it is:

Save this as `clinic/clinic.py`:

```python
#!/usr/bin/env python3
# file: clinic/clinic.py      Appointments. Start: sudo python3 clinic.py
import http.server, urllib.parse, subprocess, traceback

DB = "sudo -u postgres psql -At"          # works everywhere!!
ADMIN = "clinic123"

def sql(q):
    return subprocess.run(f'cd /tmp; {DB} -c "{q}"', shell=True, capture_output=True, text=True).stdout

sql("CREATE TABLE IF NOT EXISTS visits (name text, day text, illness text)")

class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            u = urllib.parse.urlparse(self.path); a = dict(urllib.parse.parse_qsl(u.query))
            if u.path == "/new":
                sql(f"INSERT INTO visits VALUES ('{a['name']}', '{a['day']}', '{a['illness']}')"); out = "saved"
            elif u.path == "/list":
                out = sql(f"SELECT name, day FROM visits WHERE day = '{a['day']}'")
            elif u.path == "/admin" and a.get("password") == ADMIN:
                out = sql("SELECT * FROM visits")
            elif u.path == "/file":
                out = open("files/" + a["f"]).read()
            else: out = "clinic"
            print(self.client_address, self.path)          # log
            self.send_response(200)
        except Exception:
            out = traceback.format_exc(); self.send_response(500)
        self.end_headers(); self.wfile.write(out.encode())

http.server.HTTPServer(("0.0.0.0", 9000), H).serve_forever()
```

It is about **illnesses**. If this goes wrong, it is not about bags of rice.

1. Write `clinic/FINDINGS.md`: at least ten weaknesses, each with a proof (a request that shows it), and a grade: who is harmed, how badly?
2. Sort them: what can **you** repair as the administrator, without touching the program? What must the student repair?
3. Build the fence: a user of its own, a database with rights, a unit with limits, nginx in front of it with TLS and a password, no illness in any log.
4. `clinic/attack.sh`: your proofs as a script. First against the naked program, then behind your fence.
5. Write the letter to the clinic. One page. May they go on using it?

Plan five hours. Careful: run the naked program **only on your practice machine**.

## Solution

**The findings.** Twelve, and you will perhaps have found others:

| # | Weakness | Proof | Who can repair it? |
|---|---|---|---|
| 1 | commands of a stranger run on the server (the text goes through a shell) | `day=$(id)` | **student**. Fence: he gets nowhere |
| 2 | SQL of a stranger runs | `day=' OR '1'='1` shows all days | **student**. Fence: he may only do what the role may |
| 3 | runs as root | `ps` | admin: `User=` |
| 4 | master of the database | `sudo -u postgres` | admin: role of its own |
| 5 | everybody can enter and read lists, no sign-in | `/list` | admin: password in nginx. Better: the student, one for each person |
| 6 | listens to the whole network | `ss -ltn` | admin: firewall, `IPAddressAllow=localhost` |
| 7 | no TLS: names go openly over the air | | admin: nginx |
| 8 | names and illnesses stand in the address, and so in **every log** and in the history of the browser. And because the program calls `sudo` for each question, they stand in `/var/log/auth.log` as well | `grep` in both | half: admin turns the log off; **student** must use POST |
| 9 | reads any file | `/file?f=../../../etc/passwd` | admin: closed in nginx, and `ProtectSystem`; **student** must repair it |
| 10 | password in the program, and too weak | line 6 | student; admin closes `/admin` from outside |
| 11 | errors show the inside | `/new` without a name | admin: `proxy_intercept_errors`; student |
| 12 | one visitor at a time; one hanging one stops all | `HTTPServer` without threads | student. Admin: time limits |

**The fence.** The program is not touched, except for one line that is not a matter of taste: `DB`. With `sudo -u postgres` in it, it could not run without being master.

Save this as `clinic/fence.sh`:

```bash
#!/usr/bin/env bash
# file: clinic/fence.sh
# Puts the clinic program behind a fence. It does not repair the program!   Usage: sudo clinic/fence.sh
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
sql() { (cd / && runuser -u postgres -- psql -X -q -At -v ON_ERROR_STOP=1 "$@"); }
id clinic > /dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin clinic
[ "$(sql -c "SELECT count(*) FROM pg_roles WHERE rolname = 'clinic'")" = 1 ] || sql -c "CREATE ROLE clinic LOGIN CONNECTION LIMIT 5"
[ "$(sql -c "SELECT count(*) FROM pg_database WHERE datname = 'clinic'")" = 1 ] || sql -c "CREATE DATABASE clinic"
# The table belongs to postgres, not to the program: it may add and read, but not change, delete or drop.
sql -d clinic -c "REVOKE ALL ON DATABASE clinic FROM PUBLIC; GRANT CONNECT ON DATABASE clinic TO clinic; REVOKE CREATE ON SCHEMA public FROM PUBLIC;
  SET client_min_messages = warning; CREATE TABLE IF NOT EXISTS visits (name text, day text, illness text); GRANT SELECT, INSERT ON visits TO clinic; ALTER ROLE clinic SET statement_timeout = '3s';"
install -d /opt/clinic/files; sed 's/^DB = .*/DB = "psql -At -d clinic"/' "$here/clinic.py" > /opt/clinic/clinic.py
cat > /etc/systemd/system/clinic.service << 'END'
[Unit]
Description=Appointments of the clinic, behind a fence
After=postgresql.service
[Service]
User=clinic
WorkingDirectory=/opt/clinic
ExecStart=/usr/bin/python3 /opt/clinic/clinic.py
# Names and illnesses stand in what it prints. So nothing of it goes into the journal.
StandardOutput=null
StandardError=null
Restart=always
RestartSec=2
MemoryMax=200M
TasksMax=30
NoNewPrivileges=yes
CapabilityBoundingSet=
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
PrivateDevices=yes
ProtectProc=invisible
ProtectKernelTunables=yes
ProtectControlGroups=yes
RestrictSUIDSGID=yes
RestrictNamespaces=yes
SystemCallFilter=@system-service
RestrictAddressFamilies=AF_UNIX AF_INET
IPAddressDeny=any
IPAddressAllow=localhost
InaccessiblePaths=/etc/stockweb /opt/stockweb /var/backups /var/log
[Install]
WantedBy=multi-user.target
END
[ -s /etc/nginx/clinic.users ] || { pass=$(openssl rand -base64 15); echo "nurse:$(openssl passwd -6 "$pass")" > /etc/nginx/clinic.users; chown root:www-data /etc/nginx/clinic.users; chmod 640 /etc/nginx/clinic.users; (umask 077; echo "$pass" > /root/clinic-nurse); echo "password for nurse in /root/clinic-nurse"; }
install -d -m 700 /etc/clinic; [ -s /etc/clinic/tls.crt ] || openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -days 90 -subj "/CN=clinic.kfl.test" -addext "subjectAltName=DNS:clinic.kfl.test" -keyout /etc/clinic/tls.key -out /etc/clinic/tls.crt 2> /dev/null
cat > /etc/nginx/sites-available/clinic << 'END'
limit_req_zone $binary_remote_addr zone=clinic:5m rate=5r/s;
server {
    listen 443 ssl http2;
    server_name clinic.kfl.test;
    ssl_certificate /etc/clinic/tls.crt;
    ssl_certificate_key /etc/clinic/tls.key;
    server_tokens off;
    access_log off;                        # names and illnesses stand in the address
    error_log /dev/null crit;
    auth_basic "Clinic";
    auth_basic_user_file /etc/nginx/clinic.users;
    limit_req zone=clinic burst=10 nodelay;
    # Only the two pages that are needed. And nothing in them that has no place in a name or a date.
    location = /new  { if ($args ~ "['\"$`;\\\\]|%2[247]|%27|%3[bB]|%5[cC]|%60|\-\-") { return 400; } proxy_pass http://127.0.0.1:9000; proxy_read_timeout 5s; proxy_intercept_errors on; error_page 500 502 504 =503 @sorry; }
    location = /list { if ($args !~ "^day=[0-9]{4}-[0-9]{2}-[0-9]{2}$") { return 400; } proxy_pass http://127.0.0.1:9000; proxy_read_timeout 5s; proxy_intercept_errors on; error_page 500 502 504 =503 @sorry; }
    location / { return 404; }
    location @sorry { default_type text/plain; return 503 "Please write it on paper and call the office.\n"; }
}
END
ln -sfn ../sites-available/clinic /etc/nginx/sites-enabled/clinic; nginx -t 2> /dev/null; systemctl daemon-reload; systemctl enable -q clinic; systemctl restart clinic; systemctl reload nginx; echo "the fence stands"
```

Save this as `clinic/attack.sh`:

```bash
#!/usr/bin/env bash
# file: clinic/attack.sh
# The proofs for FINDINGS.md.   Usage: attack.sh URL [curl options...]
set -uo pipefail
url=${1:?"usage: attack.sh URL [curl options]"}; shift; opts=("$@"); hits=0
get()   { curl -s --max-time 20 "${opts[@]}" "$@"; }
proof() { if [ -n "$2" ]; then echo "HIT   $1: $(tr '\n' ' ' <<< "$2" | cut -c1-80)"; hits=$((hits + 1)); else echo "safe  $1"; fi; }
get -o /dev/null -G "$url/new" --data-urlencode "name=Patient One" -d day=2027-02-01 -d illness=malaria
get -o /dev/null -G "$url/new" --data-urlencode "name=Patient Two" -d day=2027-02-02 -d illness=diabetes
proof "a command of a stranger runs"          "$(get -G "$url/list" --data-urlencode "day=\$(id >&2; touch /tmp/hit)" -o /dev/null; ls /tmp/hit 2> /dev/null)"; rm -f /tmp/hit 2> /dev/null
proof "all days with one trick"               "$(get -G "$url/list" --data-urlencode "day=' OR '1'='1" | grep 'Patient Two')"
proof "the illnesses, although the page does not show them" "$(get -G "$url/list" --data-urlencode "day=' UNION SELECT name, illness FROM visits --" | grep -E 'malaria|diabetes')"
proof "any file of the machine"               "$(get --path-as-is "$url/file?f=../../../../../../../../../../../../etc/passwd" | grep '^root:')"
proof "the simple password in the program"    "$(get "$url/admin?password=clinic123" | grep malaria)"
proof "the inside in an error message"        "$(get "$url/new" | grep Traceback)"
proof "a list without signing in"             "$(curl -sk --max-time 8 "$url/list?day=2027-02-01" | grep Patient)"
echo "----"; echo "$hits of 7 attacks hit"
```

```console
$ shellcheck clinic/attack.sh clinic/fence.sh; sudo mkdir -p clinic/files; (cd clinic && sudo python3 clinic.py > /tmp/naked.log 2>&1 &) ; until curl -s -o /dev/null http://127.0.0.1:9000/; do sleep 1; done; bash clinic/attack.sh http://127.0.0.1:9000; ps -o user=,args= -C python3 | grep clinic | tail -1; grep -c malaria /tmp/naked.log
HIT   a command of a stranger runs: /tmp/hit
HIT   all days with one trick: Patient Two|2027-02-02
HIT   the illnesses, although the page does not show them: Patient Two|diabetes Patient One|malaria
HIT   any file of the machine: root:x:0:0:root:/root:/bin/bash
HIT   the simple password in the program: Patient One|2027-02-01|malaria
HIT   the inside in an error message: Traceback (most recent call last):
HIT   a list without signing in: Patient One|2027-02-01
----
7 of 7 attacks hit
root     python3 clinic.py
1
```

Seven out of seven, as root, and the illness of a patient stands in the log of the program. And not only there:

```console
$ sudo grep -m1 'mal[a]ria' /var/log/auth.log | sed 's/.*COMMAND=/COMMAND=/' | cut -c1-120
COMMAND=/usr/bin/psql -At -c 'INSERT INTO visits VALUES (\'Patient One\', \'2027-02-01\', \'malaria\')'
```

Nobody planned that. The program calls `sudo` for each question, and `sudo` writes each command into the log of the **system**, where it stays for weeks and goes into each backup. (Why `mal[a]ria`? Because otherwise my own search with `sudo` would stand there, too, and I would find myself.)

Now the fence:

```console
$ sudo pkill -f clinic.py; sudo rm -f /tmp/hit /tmp/naked.log; sudo -u postgres psql -q -c 'DROP TABLE visits' 2>/dev/null; sleep 1; echo '127.0.0.1 clinic.kfl.test' | sudo tee -a /etc/hosts > /dev/null; sudo bash clinic/fence.sh; sleep 2; T=$(date '+%F %T')
Terminated
password for nurse in /root/clinic-nurse
the fence stands
$ sudo cp /etc/clinic/tls.crt /tmp/clinic.crt; sudo chmod 644 /tmp/clinic.crt; bash clinic/attack.sh https://clinic.kfl.test --cacert /tmp/clinic.crt -u "nurse:$(sudo cat /root/clinic-nurse)"
safe  a command of a stranger runs
safe  all days with one trick
safe  the illnesses, although the page does not show them
safe  any file of the machine
safe  the simple password in the program
safe  the inside in an error message
safe  a list without signing in
----
0 of 7 attacks hit
$ curl -s --cacert /tmp/clinic.crt -u "nurse:$(sudo cat /root/clinic-nurse)" 'https://clinic.kfl.test/list?day=2027-02-01'; sudo grep -rlE 'mal[a]ria|Pati[e]nt' /var/log/nginx; sudo journalctl --since "$T" -o cat --no-pager | grep -cE 'mal[a]ria|Pati[e]nt'   # fails
Patient One|2027-02-01
0
```

None gets through, the daily work goes on, and since the fence stands no log has heard of a patient. (The old lines in `auth.log` are still there. Deleting them is a decision for the clinic, not for you: it belongs into the letter.)

**And yet the letter to the clinic must not say "it is safe now".** The holes are still there. There is only a fence in front of them, and I have closed the ways that **I** know:

> Dear Dr Koroma,
>
> your appointment program works, and the idea behind it is good. But in its first form everybody in your network could have read which patient has which illness, and could have taken over the whole computer. We found no sign that this has happened, but we cannot rule it out.
>
> Since today it stands behind a fence: only with a password, only encrypted, only two pages, and it can no longer damage anything else. With this you may go on working **for four weeks**.
>
> In this time the program must be repaired at five points. Mr Conteh, who wrote it, has the list, and I will help him. If it is not finished by the 1st of March, please go back to the paper book. I am serious about that: it is about your patients.
>
> The question whether patients must be informed is one that a lawyer or the ministry has to answer, not I. I recommend that you ask it this week.

**Compare with yours.** Did you say how long the fence is good for? Did you separate what you know from what you do not know? And did you help the student, instead of only blaming him?

## Hand in

```console
$ sudo systemctl disable -q --now clinic; sudo rm -f /etc/nginx/sites-enabled/clinic /etc/systemd/system/clinic.service /root/clinic-nurse; sudo systemctl daemon-reload; sudo systemctl reload nginx; sudo chown -R "$USER": clinic; rmdir clinic/files
$ printf '%s\n' '# Stock page of the KFL shops' '' 'Empty Ubuntu 24.04, then: `sudo ./deploy.sh 1.2`' '' '- `deploy.sh`: installs, brings a new version, goes back by itself or with `--back`' '- `smoke.sh`: 20 questions from outside' '- `breakin.sh`: how far does a stranger get? `drills.sh`: how long does a fault hurt?' '- `RUNBOOK.md`: for the night' '- `clinic/`: taking over a bad program: findings, fence, attacks' '' 'Key and certificate are made on the server in `/etc/stockweb`. They are not in Git.' > README.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"; git add -A && git commit -qm "Stock page: one command, way back, limits, runbook; clinic behind a fence" && git ls-files
README.md
RUNBOOK.md
app/stockweb.py
breakin.sh
clinic/attack.sh
clinic/clinic.py
clinic/fence.sh
db/001-tables.sql
db/002-sell.sql
db/003-start.sql
db/004-unit.sql
deploy.sh
drills.sh
etc/nginx.conf
etc/stockweb.service
smoke.sh
```

Add `ANSWERS.md` with your answers to Sorie's three questions, half a page, **with numbers from your own drills**, and the letter to the clinic. This is piece 24 of your portfolio.

**Will you pass?**

| Question | Points |
|---|---|
| Does `deploy.sh` make the stack on an empty machine, and does a second run change nothing? | 25 |
| Do all three kinds of broken versions end with a running page? | 20 |
| Does `breakin.sh` show that a stranger gets no further than the data of the program? | 15 |
| Did a second person repair a fault with your runbook, without a question to you? | 15 |
| Clinic: ten findings with proofs, a fence, and an honest letter? | 25 |

## Common mistakes

| You see | Why | Do |
|---|---|---|
| healthy, but the old version answers | the health check does not ask for the version | compare the version |
| the way back does not work | the database was renamed or something was removed | only add. Remove weeks later |
| the program finds its key as root, but not as a service | the file belongs to root, that is right | `LoadCredential` |
| dies with `SIGSYS` | `SystemCallFilter` is too strict | `journalctl -k \| grep audit`, allow one group more |
| starts by hand, not after a restart | `enable` forgotten, or the database is not ready yet | `After=`, `Restart=always` |
| everything works on the server, nothing in the folder | somebody typed on the server | change the folder, then `deploy.sh`. Always |

## Go deeper

**Ansible.** Your `deploy.sh` does what Ansible does: describe a state, look whether it is there, change only what differs. From about three servers on it is worth learning. You will understand it quickly, because you have built it yourself.

**Containers.** Docker packs the program with everything that it needs into one image. "Version in a folder of its own" becomes "version is an image", and `current` becomes a tag. The limits, the health check, the way back, the runbook: all of that stays. The course on cloud and DevOps goes on here.

**Zero seconds.** Drill 2 shows a short gap with each delivery. You know the cure from lesson 1: two copies and a rolling update. Build it in, if it is worth it. For a shop that closes at six, it is not.

## Check yourself

1. Why does the program need no password for the database?
2. What is the difference between `/health` and `/ready`?
3. In which order does `deploy.sh` work, and why does the change of the database come before the program?
4. Why must a change of the database bear the old version?
5. What does `IPAddressDeny=any` take away from a thief?
6. Why does `smoke.sh` also test things that must **not** work?
7. What must stand in a runbook, and what not?
8. Why is the clinic not safe behind the fence, although no attack hits?

**Answers.** 1: over the socket Linux vouches for the user, `peer` (part 1). 2: alive; able to work, with the database (part 2). 3: check, prepare, change, examine, back; the new program needs the new columns (part 4). 4: otherwise there is no way back (part 6). 5: calling home, fetching tools, sending data out (part 3). 6: an open door is not noticed by anybody who only uses the right one (part 5). 7: commands to copy, one way, whom to call; no explanations of the system (part 7). 8: the holes are still in the program, only the known ways are closed (part 8).

## Quick reference

| I want | Way |
|---|---|
| deliver | `sudo ./deploy.sh 1.3` |
| back | `sudo ./deploy.sh --back` |
| is everything all right? | `sudo ./smoke.sh` |
| what does the program say? | `journalctl -u stockweb -f` |
| how well is a service locked in? | `systemd-analyze security NAME` |
| try a limit without editing | `sudo systemd-run --pipe --wait -p ProtectHome=yes bash` |
| hand over a secret | `LoadCredential=key:/etc/x/key`, in the program: `$CREDENTIALS_DIRECTORY/key` |

## Workplace note

On your Friday, do not begin with the technology. Open the page on a phone, sell a bag of rice, and show that there is one less. Then say: "And now I will break it." Kill the program. Count aloud. After two seconds it is back. Then deliver a broken version in front of everybody. Nobody has ever regretted showing that things go wrong **and nothing happens**.

And if somebody asks, "Is it secure?", never say yes. Say: "Here is how far a stranger gets, and here is what we do not know yet." That is the only true answer that exists.
