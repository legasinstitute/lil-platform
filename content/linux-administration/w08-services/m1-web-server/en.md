---
id: m1-web-server
lang: en
title: "Web server and reverse proxy with TLS"
minutes: 540
outcomes:
  - "Speak HTTP by hand and read every answer of a web server."
  - "Run several sites on one nginx, and predict which block answers a request."
  - "Put nginx in front of a program, and pass on who the visitor really is without being deceived."
  - "Make certificates, find the four usual certificate faults, and explain what Let's Encrypt automates."
  - "Find 403, 404, 413, 502 and 504 in minutes, and update a program without losing a single request."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** The shop goes online

From next month our customers are to see on their phones which rice is in stock. The program for it is ready. It is a small Python service that listens on port 8000. The developer said: "Just open the port to the internet."

No. A program that a colleague wrote in two weeks does not stand at the street. In front of it stands somebody who has done nothing else for twenty years: a web server. It takes the visitors, checks them, speaks in secret with them, hands the good ones on, and stays friendly when the program behind it falls over.

Learn nginx so well that you are not afraid of it. And when at some point the page says "502 Bad Gateway", I would like you to say: "One minute."

## Before you begin

You need services (chapter 2), networks (chapter 6) and the scripts of chapter 7. Work in seven sittings of about 75 minutes.

```console
$ mkdir -p ~/lil/linux/w08/web && cd ~/lil/linux/w08/web
$ sudo apt-get update > /dev/null; sudo apt-get install -y nginx curl netcat-openbsd openssl > /dev/null 2>&1; sudo sed -i '/\[::\]/d' /etc/nginx/sites-available/default; sudo systemctl restart nginx; nginx -v 2>&1; systemctl is-active nginx
nginx version: nginx/1.24.0 (Ubuntu)
active
$ printf '127.0.0.1 shop.kfl.test docs.kfl.test old.kfl.test\n' | sudo tee -a /etc/hosts
127.0.0.1 shop.kfl.test docs.kfl.test old.kfl.test
```

The names end in `.test`. This ending is reserved for practice and will never exist in the internet.

## Concept

### 1. The receptionist

Think of a large office building. Visitors never walk straight to a desk. They come to the **reception**:

| Receptionist | nginx |
|---|---|
| "Which company are you looking for?" | the name in the request chooses the site (`server_name`) |
| hands out the leaflet that lies on the counter | static files, very fast |
| "One moment, I'll call Mr Bangura" | passes the request on to a program (`proxy_pass`) |
| "Mr Bangura does not answer" | **502** Bad Gateway: nobody picks up |
| "He picked up but says nothing" | **504** Gateway Timeout |
| "You are not allowed in there" | **403** Forbidden |
| "Your parcel is too big for the lift" | **413** |
| speaks with each visitor in a closed room | TLS, the lock in the browser |

A receptionist who passes requests on to others is called a **reverse proxy**.

### 2. What a request is

Text. Really only text. A first line, a few lines about the visitor, an empty line. The answer looks the same:

```text
GET /rice HTTP/1.1               HTTP/1.1 200 OK
Host: shop.kfl.test              Content-Type: text/html
User-Agent: ...                  Content-Length: 21

                                 <h1>12 bags left</h1>
```

| Number | Whose fault? | Means |
|---|---|---|
| 200-299 | nobody's | it worked |
| 300-399 | nobody's | go over there |
| 400-499 | the **visitor's** | wrong address, not allowed, too big |
| 500-599 | **ours** | something is broken here |

### 3. TLS, in three sentences

The certificate says: "The holder of this key is really `shop.kfl.test`", and somebody whom the browser trusts has signed it. With the key both sides agree on a secret, and from then on nobody on the way can read or change anything. Certificate expired, wrong name, unknown signature: the browser refuses, and it is right.

## Watch it done

"Let me talk to nginx without a browser," says Sorie, "so that you lose your respect for it:"

```console
$ printf 'GET / HTTP/1.1\r\nHost: shop.kfl.test\r\nConnection: close\r\n\r\n' | nc 127.0.0.1 80 | head -12
HTTP/1.1 200 OK
Server: nginx/1.24.0 (Ubuntu)
Date: Thu, 31 Dec 2026 17:44:53 GMT
Content-Type: text/html
Content-Length: 615
Last-Modified: Thu, 31 Dec 2026 17:44:52 GMT
Connection: close
ETag: "6b369494-267"
Accept-Ranges: bytes

<!DOCTYPE html>
<html>
```

"That was a complete visit. I typed it. Now something rude:"

```console
$ printf 'HELLO THERE\r\n\r\n' | nc 127.0.0.1 80 | head -2; printf 'GET / HTTP/1.1\r\nConnection: close\r\n\r\n' | nc 127.0.0.1 80 | head -1
HTTP/1.1 400 Bad Request
Server: nginx/1.24.0 (Ubuntu)
HTTP/1.1 400 Bad Request
$ sudo tail -3 /var/log/nginx/access.log
127.0.0.1 - - [31/Dec/2026:17:44:53 +0000] "GET / HTTP/1.1" 200 615 "-" "-"
127.0.0.1 - - [31/Dec/2026:17:44:53 +0000] "HELLO THERE" 400 166 "-" "-"
127.0.0.1 - - [31/Dec/2026:17:44:53 +0000] "GET / HTTP/1.1" 400 166 "-" "-"
```

"400, twice: the first is no request, the second does not say which site it wants. And everything is in the log: who, when, what, which number, how many bytes. **A web server is the most honest witness that you have.** Whenever somebody tells you 'the page does not work', do not ask him what he sees. Look here."

## Lab

### Part A. Sites (sitting 1)

**A1. Where things are.**

| Place | What |
|---|---|
| `/etc/nginx/nginx.conf` | general settings. You rarely touch it |
| `/etc/nginx/sites-available/` | one file per site, all of them |
| `/etc/nginx/sites-enabled/` | links to those that are switched on |
| `/etc/nginx/conf.d/*.conf` | small additions for all sites |
| `/var/log/nginx/` | `access.log` and `error.log` |

And the most important habit, for life: **first test, then `reload`, never `restart`.**

```console
$ sudo nginx -t; sudo systemctl reload nginx; sudo nginx -T 2>/dev/null | grep -c .
nginx: the configuration file /etc/nginx/nginx.conf syntax is ok
nginx: configuration file /etc/nginx/nginx.conf test is successful
240
```

`reload` lets running visits finish. If the file is wrong, the old settings stay in force. `restart` with a wrong file means: closed. And `nginx -T` shows **everything** that is in force, out of all files.

**A2. Your first site.**

```console
$ sudo install -d -o "$USER" /srv/www/docs; echo "<h1>Manuals of the KFL shops</h1>" > /srv/www/docs/index.html; echo "price of rice" > /srv/www/docs/rice.txt
$ sudo tee /etc/nginx/sites-available/docs > /dev/null <<'END'
> server {
>     listen 80;
>     server_name docs.kfl.test;
>     root /srv/www/docs;
>     index index.html;
>     access_log /var/log/nginx/docs.log;
> 
>     location / {
>         try_files $uri $uri/ =404;
>     }
> }
> END
$ sudo ln -s /etc/nginx/sites-available/docs /etc/nginx/sites-enabled/; sudo nginx -t 2>&1 | tail -1; sudo systemctl reload nginx; sleep 2
nginx: configuration file /etc/nginx/nginx.conf test is successful
$ curl -s http://docs.kfl.test/; curl -s http://docs.kfl.test/rice.txt; curl -s -o /dev/null -w '%{http_code}\n' http://docs.kfl.test/beans.txt
<h1>Manuals of the KFL shops</h1>
price of rice
404
```

| Line | Means |
|---|---|
| `listen 80` | at this port |
| `server_name` | for this name |
| `root` | the folder. `/rice.txt` becomes `/srv/www/docs/rice.txt` |
| `try_files $uri $uri/ =404` | the file, or the folder, or 404 |

**A3. Who answers when nobody fits?**

```console
$ curl -s http://old.kfl.test/ | head -4; curl -s http://127.0.0.1/ | head -4 | tail -1
<!DOCTYPE html>
<html>
<head>
<title>Welcome to nginx!</title>
<title>Welcome to nginx!</title>
```

Nobody has made a site for `old.kfl.test`, and still somebody answers: the site that is marked `default_server`, or else the **first one in the alphabet**. In the internet that means: everybody who types your address or points his own name at it gets one of your sites. Close that:

```console
$ sudo rm /etc/nginx/sites-enabled/default
$ printf 'server {\n    listen 80 default_server;\n    server_name _;\n    return 444;      # hang up without a word\n}\n' | sudo tee /etc/nginx/sites-available/00-nobody > /dev/null; sudo ln -s /etc/nginx/sites-available/00-nobody /etc/nginx/sites-enabled/
$ sudo nginx -t 2>&1 | tail -1; sudo systemctl reload nginx; sleep 2; curl -sS http://old.kfl.test/   # fails
nginx: configuration file /etc/nginx/nginx.conf test is successful
curl: (52) Empty reply from server
$ curl -s http://docs.kfl.test/
<h1>Manuals of the KFL shops</h1>
```

**A4. Which `location` wins?** This is the question on which most people despair. The rule has only four steps:

1. `=` exactly equal: wins at once
2. otherwise nginx remembers the **longest** beginning that fits
3. if this one has `^~`, it wins
4. otherwise the patterns `~` are tried **in the order in the file**, the first one wins. If none fits: the one that was remembered

A site that only says who won:

```console
$ sudo tee /etc/nginx/sites-available/old > /dev/null <<'END'
> server {
>     listen 80;
>     server_name old.kfl.test;
>     default_type text/plain;
>     location /            { return 200 "A\n"; }
>     location = /          { return 200 "B\n"; }
>     location /images/     { return 200 "C\n"; }
>     location ^~ /images/small/ { return 200 "D\n"; }
>     location ~ \.png$     { return 200 "E\n"; }
>     location ~ ^/images/.*\.png$ { return 200 "F\n"; }
> }
> END
$ sudo ln -s /etc/nginx/sites-available/old /etc/nginx/sites-enabled/; sudo nginx -t 2>&1 | tail -1; sudo systemctl reload nginx; sleep 2
nginx: configuration file /etc/nginx/nginx.conf test is successful
```

**Try it yourself, round 1.** Write down your answer for each of these first: `/`, `/rice`, `/images/rice.jpg`, `/images/rice.png`, `/images/small/rice.png`, `/logo.png`. Why does `F` never win?

**Answer.**

```console
$ for p in / /rice /images/rice.jpg /images/rice.png /images/small/rice.png /logo.png; do printf '%-26s %s\n' "$p" "$(curl -s "http://old.kfl.test$p")"; done
/                          B
/rice                      A
/images/rice.jpg           C
/images/rice.png           E
/images/small/rice.png     D
/logo.png                  E
```

`F` never wins, because `E` stands above it and fits every `.png`. Patterns: order in the file. Beginnings: length, the order does not matter.

**A5. 403 and 404: the way through the folders.**

```console
$ mkdir -p /srv/www/docs/team && echo secret > /srv/www/docs/team/plan.txt && chmod 700 /srv/www/docs/team; curl -s -o /dev/null -w '%{http_code}\n' http://docs.kfl.test/team/plan.txt
404
$ sudo tail -1 /var/log/nginx/error.log | cut -c1-150; sudo -u www-data namei -l /srv/www/docs/team/plan.txt | tail -4
2026/12/31 17:45:00 [crit] 797#797: *17 stat() "/srv/www/docs/team/plan.txt" failed (13: Permission denied), client: 127.0.0.1, server: docs.kfl.test,
drwxr-xr-x root root www
drwxr-xr-x ama  root docs
drwx------ ama  ama  team
                      plan.txt - Permission denied
```

The number says 404, "does not exist". The log says the truth: `Permission denied`. `try_files` only asks "can I see it?", and what nginx may not see does not exist for it. (Without `try_files` it would be a 403.) **The number is for the visitor, the log is for you.**

nginx works as `www-data`. It must be allowed to walk through **every** folder on the way (`x`), and to read the file (`r`). `namei -l` shows the whole way at once: from the line with `drwx------` on it is over.

```console
$ chmod 755 /srv/www/docs/team; curl -s http://docs.kfl.test/team/plan.txt; curl -s -o /dev/null -w '%{http_code}\n' http://docs.kfl.test/team/
secret
403
```

Now the file can be read, but the folder itself gives 403: it has no `index.html`, and nginx does not list folders unless you say `autoindex on`. That is good.

*A good place to stop.*

### Part B. The program behind it (sitting 2)

**B1. The program.** It can do a few things that we need for practice:

Save this as `shopd.py`:

```python
#!/usr/bin/env python3
# file: shopd.py      The stock service for practice.   Usage: shopd.py PORT VERSION
import signal
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse


class Shop(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def answer(self, code, text):
        body = (text + "\n").encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/health":
            self.answer(200, "ok")
        elif url.path == "/slow":
            time.sleep(min(float(parse_qs(url.query).get("s", ["3"])[0]), 60))
            self.answer(200, "that took a while")
        elif url.path == "/crash":
            self.connection.close()                       # hangs up in the middle of the visit
        elif url.path == "/visitor":
            told = {h: self.headers.get(h, "-") for h in ("Host", "X-Real-IP", "X-Forwarded-For", "X-Forwarded-Proto")}
            self.answer(200, f"asked for {self.path}, connection from {self.client_address[0]}\n" + "\n".join(f"  {k}: {v}" for k, v in told.items()))
        elif url.path == "/rice":
            self.answer(200, "rice: 12 bags")
        elif url.path == "/":
            self.answer(200, f"KFL stock service, version {sys.argv[2]}, port {sys.argv[1]}")
        else:
            self.answer(404, f"the program does not know {self.path}")

    do_HEAD = do_GET

    def do_POST(self):
        size = int(self.headers.get("Content-Length", 0))
        self.rfile.read(size)
        self.answer(200, f"thank you for {size} bytes")

    def log_message(self, text, *values):
        print(self.address_string(), text % values, flush=True)


server = ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Shop)
server.daemon_threads = False                                     # let running visits finish at the end
signal.signal(signal.SIGTERM, lambda *_: threading.Thread(target=server.shutdown).start())
server.serve_forever()
server.server_close()
```

It becomes a proper service, and we make it a pattern with `@`, so that later we can start several of them:

```console
$ sudo install -D -m 644 shopd.py /opt/kfl/shopd.py; sudo useradd -r -s /usr/sbin/nologin shopd
$ sudo tee /etc/systemd/system/shopd@.service > /dev/null <<'END'
> [Unit]
> Description=KFL stock service on port %i
> [Service]
> User=shopd
> Environment=VERSION=1
> ExecStart=/usr/bin/python3 /opt/kfl/shopd.py %i ${VERSION}
> Restart=on-failure
> TimeoutStopSec=30
> NoNewPrivileges=yes
> ProtectSystem=strict
> ProtectHome=yes
> PrivateTmp=yes
> [Install]
> WantedBy=multi-user.target
> END
$ sudo systemctl daemon-reload; sudo systemctl enable -q --now shopd@8000; sleep 3; curl -s http://127.0.0.1:8000/; ss -ltnp 'sport = :8000' | cat
KFL stock service, version 1, port 8000
State  Recv-Q Send-Q Local Address:Port Peer Address:PortProcess
LISTEN 0      5          127.0.0.1:8000      0.0.0.0:*
```

It listens on `127.0.0.1` only. From outside nobody can go past the reception.

**B2. Pass it on.**

```console
$ sudo tee /etc/nginx/sites-available/shop > /dev/null <<'END'
> server {
>     listen 80;
>     server_name shop.kfl.test;
>     access_log /var/log/nginx/shop.log;
> 
>     location / {
>         proxy_pass http://127.0.0.1:8000;
>     }
> }
> END
$ sudo ln -s /etc/nginx/sites-available/shop /etc/nginx/sites-enabled/; sudo nginx -t 2>&1 | tail -1; sudo systemctl reload nginx; sleep 2; curl -s http://shop.kfl.test/; curl -s http://shop.kfl.test/visitor
nginx: configuration file /etc/nginx/nginx.conf test is successful
KFL stock service, version 1, port 8000
asked for /visitor, connection from 127.0.0.1
  Host: 127.0.0.1:8000
  X-Real-IP: -
  X-Forwarded-For: -
  X-Forwarded-Proto: -
```

It works. But look at what the program **sees**: `Host: 127.0.0.1:8000`, and each visitor comes from `127.0.0.1`. For the program there is only one single visitor in the world: nginx. It writes wrong logs, it makes wrong links, and if it blocks an attacker, it blocks everybody.

**B3. Pass on who it is.** Four lines that you will write for every proxy. They go into a file of their own:

```console
$ sudo tee /etc/nginx/snippets/kfl-proxy.conf > /dev/null <<'END'
> proxy_set_header Host              $host;
> proxy_set_header X-Real-IP         $remote_addr;
> proxy_set_header X-Forwarded-For   $remote_addr;
> proxy_set_header X-Forwarded-Proto $scheme;
> proxy_connect_timeout 3s;
> proxy_read_timeout    30s;
> END
$ sudo sed -i 's|^        proxy_pass.*|&\n        include snippets/kfl-proxy.conf;|' /etc/nginx/sites-available/shop; sudo nginx -t 2>&1 | tail -1; sudo systemctl reload nginx; sleep 2; curl -s http://shop.kfl.test/visitor
nginx: configuration file /etc/nginx/nginx.conf test is successful
asked for /visitor, connection from 127.0.0.1
  Host: shop.kfl.test
  X-Real-IP: 127.0.0.1
  X-Forwarded-For: 127.0.0.1
  X-Forwarded-Proto: http
```

**Now lie to it.** A visitor can send every header he likes:

```console
$ curl -s -H 'X-Forwarded-For: 8.8.8.8' -H 'X-Real-IP: 8.8.8.8' http://shop.kfl.test/visitor
asked for /visitor, connection from 127.0.0.1
  Host: shop.kfl.test
  X-Real-IP: 127.0.0.1
  X-Forwarded-For: 127.0.0.1
  X-Forwarded-Proto: http
$ sudo sed -i 's/X-Forwarded-For   $remote_addr/X-Forwarded-For   $proxy_add_x_forwarded_for/' /etc/nginx/snippets/kfl-proxy.conf; sudo systemctl reload nginx; sleep 2; curl -s -H 'X-Forwarded-For: 8.8.8.8' http://shop.kfl.test/visitor
asked for /visitor, connection from 127.0.0.1
  Host: shop.kfl.test
  X-Real-IP: 127.0.0.1
  X-Forwarded-For: 8.8.8.8, 127.0.0.1
  X-Forwarded-Proto: http
```

In the internet you will find the second form everywhere. It **adds** to what the visitor claims: `8.8.8.8, 127.0.0.1`. A program that takes the first one believes the liar. The rule: **the first proxy that you control overwrites, and only those behind it add.** We are the first one:

```console
$ sudo sed -i 's/$proxy_add_x_forwarded_for/$remote_addr/' /etc/nginx/snippets/kfl-proxy.conf; sudo systemctl reload nginx; sleep 2; curl -s -H 'X-Forwarded-For: 8.8.8.8' http://shop.kfl.test/visitor | grep Forwarded-For
  X-Forwarded-For: 127.0.0.1
```

**B4. The slash that costs an afternoon.** Two lines that differ in one character:

```console
$ sudo sed -i '/^    location \/ {/i\    location /a/ { proxy_pass http://127.0.0.1:8000;  }\n    location /b/ { proxy_pass http://127.0.0.1:8000/; }\n' /etc/nginx/sites-available/shop; sudo nginx -t 2>&1 | tail -1; sudo systemctl reload nginx; sleep 2
nginx: configuration file /etc/nginx/nginx.conf test is successful
$ curl -s http://shop.kfl.test/a/rice; curl -s http://shop.kfl.test/b/rice
the program does not know /a/rice
rice: 12 bags
```

Without the slash at the end the program gets the whole path, `/a/rice`, and does not know it. With the slash `/b/` is cut off, and it gets `/rice`. Neither is wrong. You only have to know which one you want.

**B5. 502, 504, 413.** Break it in three ways, and look into the error log each time:

```console
$ sudo sed -i '/location \/[ab]\//d' /etc/nginx/sites-available/shop; sudo sed -i 's/read_timeout    30s/read_timeout    2s/' /etc/nginx/snippets/kfl-proxy.conf; sudo systemctl reload nginx; sleep 2
$ code() { curl -s -o /dev/null -w '%{http_code} after %{time_total} s\n' "$@"; }; why() { sudo tail -1 /var/log/nginx/error.log | sed 's/^[^*]*\*[0-9]* //; s/, client.*//'; }
$ sudo systemctl stop shopd@8000; code http://shop.kfl.test/; why; sudo systemctl start shopd@8000; sleep 3
502 after 0.000610 s
connect() failed (111: Connection refused) while connecting to upstream
$ code http://shop.kfl.test/crash; why
502 after 0.001533 s
upstream prematurely closed connection while reading response header from upstream
$ code "http://shop.kfl.test/slow?s=5"; why
504 after 2.001861 s
upstream timed out (110: Connection timed out) while reading response header from upstream
$ head -c 3M /dev/zero > big.bin; code --data-binary @big.bin http://shop.kfl.test/upload; why; rm big.bin
413 after 0.000501 s
client intended to send too large body: 3145728 bytes
```

| Number | The log says | Means | Look at |
|---|---|---|---|
| 502 | `connect() failed (111: Connection refused)` | nobody listens there | `systemctl status`, the port |
| 502 | `prematurely closed connection` | the program died while working | the journal of the program |
| 504 | `upstream timed out` | it is too slow | the program, the database, **not** only the time limit |
| 413 | `client intended to send too large body` | more than `client_max_body_size` (1 MB) | allow more, only where it is needed |

**The error log tells you in one line which of them it is.** With 504 the temptation is great to set the limit to 300 seconds. Then the visitors wait for five minutes instead of 30 seconds, and all places are taken.

**Try it yourself, round 2.** Uploads of up to 5 MB are to be possible, but only below `/upload`. And `/slow` may take 10 seconds, all others 2. How do you test both, and that the rest did not change?

**Answer.**

```console
$ sudo sed -i '/^    location \/ {/i\    location /upload { client_max_body_size 5m; proxy_pass http://127.0.0.1:8000; include snippets/kfl-proxy.conf; }\n    location = /slow { proxy_pass http://127.0.0.1:8000; include snippets/kfl-proxy.conf; proxy_read_timeout 10s; }' /etc/nginx/sites-available/shop; sudo nginx -t 2>&1 | head -1 | cut -c1-120
2026/12/31 17:45:21 [emerg] 1041#1041: "proxy_read_timeout" directive is duplicate in /etc/nginx/sites-enabled/shop:8
```

nginx refuses: `"proxy_read_timeout" directive is duplicate`. The snippet has set it already in the same block. So the limits do not belong into the snippet, but one floor higher, into the `server` block. What stands above applies below, unless it is said again:

```console
$ sudo sed -i '/_timeout/d' /etc/nginx/snippets/kfl-proxy.conf; sudo sed -i 's|^    access_log.*|&\n    proxy_connect_timeout 3s;\n    proxy_read_timeout    2s;|' /etc/nginx/sites-available/shop; sudo nginx -t 2>&1 | tail -1; sudo systemctl reload nginx; sleep 2
nginx: configuration file /etc/nginx/nginx.conf test is successful
$ head -c 3M /dev/zero > big.bin; code --data-binary @big.bin http://shop.kfl.test/upload; code --data-binary @big.bin http://shop.kfl.test/other; code "http://shop.kfl.test/slow?s=4"; rm big.bin
200 after 0.006385 s
413 after 0.000450 s
200 after 4.001503 s
```

*A good place to stop.*

### Part C. The closed room: TLS (sitting 3)

**C1. Your own office for certificates.** In real life somebody signs whom all browsers know. For practice you are that office yourself:

```console
$ mkdir -p ca && cd ca && openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -days 3650 -subj "/CN=KFL Practice Office" -keyout office.key -out office.crt 2>/dev/null; ls
office.crt  office.key
```

A small tool, because you will need several certificates today, good ones and bad ones:

Save this as `make-cert.sh`:

```bash
#!/usr/bin/env bash
# file: make-cert.sh
# Makes a key and a certificate that is signed by our practice office.
# Usage: make-cert.sh FILENAME DAYS NAME [MORE-NAMES...]       DAYS may be negative: already expired
set -euo pipefail
out=${1:?"usage: make-cert.sh FILENAME DAYS NAME..."} days=${2:?days} main=${3:?name}; shift 2
names=$(printf 'DNS:%s,' "$@"); names=${names%,}
umask 077
openssl req -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -subj "/CN=$main" -keyout "$out.key" -out "$out.csr" 2> /dev/null
end=$(date -u -d "$days days" +%Y%m%d%H%M%SZ); begin=$(date -u -d "$((days < 0 ? days - 90 : -1)) days" +%Y%m%d%H%M%SZ)
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT; : > "$work/index.txt"
printf '%s\n' '[ca]' 'default_ca=o' '[o]' "database=$work/index.txt" "new_certs_dir=$work" 'default_md=sha256' 'policy=p' 'rand_serial=yes' '[p]' 'commonName=supplied' \
  '[e]' "subjectAltName=$names" 'basicConstraints=CA:FALSE' 'keyUsage=digitalSignature' 'extendedKeyUsage=serverAuth' > "$work/conf"
openssl ca -batch -config "$work/conf" -extensions e -cert office.crt -keyfile office.key -in "$out.csr" -out "$out.crt" -notext -startdate "$begin" -enddate "$end" 2> "$work/log" || { cat "$work/log" >&2; exit 1; }
rm "$out.csr"; echo "$out.crt: $names, until $(openssl x509 -noout -enddate -in "$out.crt" | cut -d= -f2)"
```

```console
$ shellcheck make-cert.sh; bash make-cert.sh shop 90 shop.kfl.test www.shop.kfl.test
shop.crt: DNS:shop.kfl.test,DNS:www.shop.kfl.test, until Mar 31 17:45:27 2027 GMT
$ openssl x509 -in shop.crt -noout -subject -issuer -dates -ext subjectAltName; ls -l shop.key | cut -c1-10
subject=CN = shop.kfl.test
issuer=CN = KFL Practice Office
notBefore=Dec 30 17:45:27 2026 GMT
notAfter=Mar 31 17:45:27 2027 GMT
X509v3 Subject Alternative Name:
    DNS:shop.kfl.test, DNS:www.shop.kfl.test
-rw-------
```

Four things that you must be able to read in every certificate: **for whom** (`subjectAltName`, the old `CN` does not count any more), **from whom** (`issuer`), **until when**, and that the key can be read by nobody else.

**C2. Into nginx.**

```console
$ sudo install -d -m 700 /etc/ssl/kfl; sudo install -m 600 shop.key shop.crt /etc/ssl/kfl/
$ sudo tee /etc/nginx/snippets/kfl-tls.conf > /dev/null <<'END'
> ssl_protocols TLSv1.2 TLSv1.3;
> ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305;
> ssl_prefer_server_ciphers off;
> ssl_session_cache shared:kfl:10m;
> ssl_session_timeout 1d;
> END
$ cd ~/lil/linux/w08/web; sudo sed -i 's|^    listen 80;|    listen 443 ssl http2;\n    ssl_certificate     /etc/ssl/kfl/shop.crt;\n    ssl_certificate_key /etc/ssl/kfl/shop.key;\n    include snippets/kfl-tls.conf;|' /etc/nginx/sites-available/shop
$ printf '\nserver {\n    listen 80;\n    server_name shop.kfl.test;\n    return 301 https://$host$request_uri;\n}\n' | sudo tee -a /etc/nginx/sites-available/shop > /dev/null; sudo nginx -t 2>&1 | tail -1; sudo systemctl reload nginx; sleep 2
nginx: configuration file /etc/nginx/nginx.conf test is successful
$ curl -s -o /dev/null -w '%{http_code} -> %{redirect_url}\n' http://shop.kfl.test/rice; curl -sS https://shop.kfl.test/rice   # fails
301 -> https://shop.kfl.test/rice
curl: (60) SSL certificate problem: unable to get local issuer certificate
More details here: https://curl.se/docs/sslcerts.html

curl failed to verify the legitimacy of the server and therefore could not
establish a secure connection to it. To learn more about this situation and
how to fix it, please visit the web page mentioned above.
```

Port 80 only says: "Over there, please." And `curl` refuses, rightly: **it does not know our office.** Now you introduce the office to this one machine:

```console
$ sudo cp ca/office.crt /usr/local/share/ca-certificates/kfl-practice.crt; sudo update-ca-certificates 2>&1 | head -1; curl -sS https://shop.kfl.test/rice; curl -sS https://shop.kfl.test/visitor | grep Proto
Updating certificates in /etc/ssl/certs...
rice: 12 bags
  X-Forwarded-Proto: https
```

In many instructions in the internet you will read `curl -k`, "so that it works". `-k` means: *do not check who is speaking.* You could leave the lock off the door in the same way. Use `-k` for looking, never in a script.

**C3. The four faults.** Build each of them once, so that you recognise it for ever:

```console
$ cd ca; bash make-cert.sh expired -5 shop.kfl.test; bash make-cert.sh wrongname 90 www.other.test; openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -days 90 -subj "/CN=shop.kfl.test" -addext "subjectAltName=DNS:shop.kfl.test" -keyout selfmade.key -out selfmade.crt 2>/dev/null; cd ..
expired.crt: DNS:shop.kfl.test, until Dec 26 17:45:30 2026 GMT
wrongname.crt: DNS:www.other.test, until Mar 31 17:45:30 2027 GMT
$ use() { sudo install -m 600 "ca/$1.key" /etc/ssl/kfl/shop.key; sudo install -m 600 "ca/$2.crt" /etc/ssl/kfl/shop.crt; }
$ for c in expired wrongname selfmade; do use $c $c; sudo systemctl reload nginx; sleep 2; printf '%-10s ' $c; curl -sS https://shop.kfl.test/ 2>&1 | head -1; done
expired    curl: (60) SSL certificate problem: certificate has expired
wrongname  curl: (60) SSL: no alternative certificate subject name matches target host name 'shop.kfl.test'
selfmade   curl: (60) SSL certificate problem: self-signed certificate
$ use expired shop; sudo nginx -t 2>&1 | grep emerg | cut -c1-110; use shop shop; sudo nginx -t 2>&1 | tail -1; sudo systemctl reload nginx
2026/12/31 17:45:37 [emerg] 2248#2248: SSL_CTX_use_PrivateKey("/etc/ssl/kfl/shop.key") failed (SSL: error:0580
nginx: configuration file /etc/nginx/nginx.conf test is successful
```

| Message | Fault |
|---|---|
| `certificate has expired` | nobody renewed it, or it was renewed and nginx was **not reloaded** |
| `no alternative certificate subject name matches` | the name is missing in the certificate, often `www.` |
| `self-signed certificate` | nobody has signed it |
| `key values mismatch` | key and certificate do not belong together |

There is a fifth one, the meanest: **the missing link.** Real offices sign with an office in between, and its certificate must be in the file as well (`fullchain.pem`). If it is missing, the page works in most browsers, because they have already seen it elsewhere, but not in `curl` or on old phones. "It works on my machine."

**C4. Let's Encrypt.** Since 2016 there is an office that signs without money and without a form. A program proves that the name belongs to you, by putting a file on your web server that the office then fetches. With a real name and a machine that can be reached from the internet these are the only commands (they cannot work on your practice machine, because `.test` does not exist in the internet):

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d shop.example.com --dry-run      # first a rehearsal: the office has limits per week
sudo certbot --nginx -d shop.example.com
systemctl list-timers certbot                           # renews by itself, twice a day it has a look
```

Certificates are valid for only 90 days, and they will become shorter still. **So the renewal must run by itself, and somebody must notice if it does not:** your job `certificates` from the last chapter.

**Try it yourself, round 3.** Two people report: "The certificate has expired." You look at the file on the server: valid for another 80 days. What has happened, how do you prove it, and what is missing in the renewal?

**Answer.** The file is new, but nginx still holds the old one in its memory. Compare the file with what comes over the line:

```console
$ (cd ca && bash make-cert.sh renewed 120 shop.kfl.test) ; sudo install -m 600 ca/renewed.key /etc/ssl/kfl/shop.key; sudo install -m 600 ca/renewed.crt /etc/ssl/kfl/shop.crt
renewed.crt: DNS:shop.kfl.test, until Apr 30 17:45:37 2027 GMT
$ online() { openssl s_client -connect 127.0.0.1:443 -servername shop.kfl.test < /dev/null 2>/dev/null | openssl x509 -noout -enddate; }
$ echo "file:   $(sudo openssl x509 -noout -enddate -in /etc/ssl/kfl/shop.crt)"; echo "online: $(online)"; sudo systemctl reload nginx; sleep 2; echo "online: $(online)"
file:   notAfter=Apr 30 17:45:37 2027 GMT
online: notAfter=Mar 31 17:45:27 2027 GMT
online: notAfter=Apr 30 17:45:37 2027 GMT
```

The `reload` is missing after the renewal. With certbot: `--deploy-hook "systemctl reload nginx"`.

*A good place to stop.*

### Part D. Faster, safer, and readable (sitting 4)

**D1. Small and remembered.**

```console
$ seq 1 20000 | sed 's/^/rice and beans number /' > /srv/www/docs/list.txt; printf 'gzip on;\ngzip_types text/plain text/css application/json application/javascript image/svg+xml;\ngzip_min_length 1000;\ngzip_vary on;\n' | sudo tee /etc/nginx/conf.d/kfl-gzip.conf > /dev/null
$ sudo nginx -t 2>&1 | grep -E 'emerg|ok' | cut -c1-120
2026/12/31 17:45:39 [emerg] 2303#2303: "gzip" directive is duplicate in /etc/nginx/conf.d/kfl-gzip.conf:1
```

"Duplicate": the general `nginx.conf` of Ubuntu already says `gzip on`. Read before you write:

```console
$ grep -n gzip /etc/nginx/nginx.conf; sudo sed -i '/^gzip on;/d' /etc/nginx/conf.d/kfl-gzip.conf; sudo nginx -t 2>&1 | tail -1; sudo systemctl reload nginx; sleep 2
46:     gzip on;
48:     # gzip_vary on;
49:     # gzip_proxied any;
50:     # gzip_comp_level 6;
51:     # gzip_buffers 16 8k;
52:     # gzip_http_version 1.1;
53:     # gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;
nginx: configuration file /etc/nginx/nginx.conf test is successful
$ for e in identity gzip; do curl -s -o /dev/null -H "Accept-Encoding: $e" -w "$e: %{size_download} bytes\n" http://docs.kfl.test/list.txt; done
identity: 548894 bytes
gzip: 54468 bytes
```

For a customer with a slow phone in Kabala that is a second instead of ten. And with `expires 7d;` in a `location` for pictures and styles the phone does not ask for them again for a week.

**D2. Headers that protect, and a trap.**

```console
$ sudo sed -i 's|^    access_log /var/log/nginx/docs.log;|&\n    add_header X-Content-Type-Options nosniff always;\n    add_header X-Frame-Options DENY always;\n\n    location /pictures/ { add_header Cache-Control "public, max-age=604800"; }|' /etc/nginx/sites-available/docs; sudo nginx -t 2>&1 | tail -1; sudo systemctl reload nginx; sleep 2; mkdir -p /srv/www/docs/pictures; echo x > /srv/www/docs/pictures/a.png
nginx: configuration file /etc/nginx/nginx.conf test is successful
$ for p in / /pictures/a.png; do echo "$p"; curl -sI "http://docs.kfl.test$p" | grep -iE '^(x-|cache)'; done
/
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
/pictures/a.png
Cache-Control: public, max-age=604800
```

For the picture the two protecting headers are **gone**. As soon as a block has one `add_header` of its own, it inherits **none** from above. Nothing warns you. So put them all into one snippet and `include` it in each block that has its own.

| Header | Protects against |
|---|---|
| `X-Content-Type-Options: nosniff` | an uploaded "picture" that is run as a program |
| `X-Frame-Options: DENY` | your page inside the page of a deceiver |
| `Content-Security-Policy` | foreign scripts. The strongest, and the one that needs most care |
| `Strict-Transport-Security` | the first visit without TLS. **Careful:** browsers remember it for months. Begin with `max-age=300` |

**D3. Not so greedy.** One visitor must not take all places:

```console
$ echo 'limit_req_zone $binary_remote_addr zone=perip:10m rate=5r/s;' | sudo tee /etc/nginx/conf.d/kfl-limit.conf > /dev/null; sudo sed -i 's|^    proxy_connect_timeout 3s;|    limit_req zone=perip burst=10 nodelay;\n    limit_req_status 429;\n&|' /etc/nginx/sites-available/shop; sudo nginx -t 2>&1 | tail -1; sudo systemctl reload nginx; sleep 2
nginx: configuration file /etc/nginx/nginx.conf test is successful
$ seq 40 | xargs -P 20 -I{} curl -s -o /dev/null -w '%{http_code}\n' https://shop.kfl.test/rice | sort | uniq -c
     13 200
     27 429
```

Less than half get through: ten places in the waiting room (`burst`), and five more for each second that the storm lasts. The others are told 429, "too many". The waiting room is needed: a page with ten pictures comes with ten requests at once, and that is normal.

**D4. A log that can count.** The ordinary log does not say how long something took. Yours does:

```console
$ sudo tee /etc/nginx/conf.d/kfl-log.conf > /dev/null <<'END'
> log_format kfl '$time_iso8601 $remote_addr $status $request_time $upstream_response_time $body_bytes_sent "$request_method $uri" "$http_user_agent"';
> END
$ sudo sed -i 's|access_log /var/log/nginx/shop.log;|access_log /var/log/nginx/shop.log kfl;|; s/burst=10/burst=500/' /etc/nginx/sites-available/shop; sudo nginx -t 2>&1 | tail -1; sudo systemctl reload nginx; sleep 2; sudo truncate -s 0 /var/log/nginx/shop.log
nginx: configuration file /etc/nginx/nginx.conf test is successful
$ for i in $(seq 60); do curl -s https://shop.kfl.test/rice; done > /dev/null; for i in 1 2 3; do curl -s "https://shop.kfl.test/slow?s=1.$i"; curl -s https://shop.kfl.test/beans; done > /dev/null; sudo tail -2 /var/log/nginx/shop.log
2026-12-31T17:45:54+00:00 127.0.0.1 200 1.301 1.301 18 "GET /slow" "curl/8.5.0"
2026-12-31T17:45:54+00:00 127.0.0.1 404 0.002 0.002 33 "GET /beans" "curl/8.5.0"
```

`$uri` and not `$request`: what stands behind the `?` may hold names and passwords, and they have no place in a log.

Save this as `weblog.sh`:

```bash
#!/usr/bin/env bash
# file: weblog.sh
# Reads a log in our format, and says what a person wants to know.   Usage: weblog.sh LOGFILE
set -euo pipefail
log=${1:?"usage: weblog.sh LOGFILE"}
[ -s "$log" ] || { echo "$log is empty" >&2; exit 1; }
echo "requests: $(wc -l < "$log")   from $(awk '{print $2}' "$log" | sort -u | wc -l) address(es)"
echo; echo "answers:"; awk '{n[$3]++} END {for (s in n) printf "  %s  %d\n", s, n[s]}' "$log" | sort
echo; echo "pages: requests, middle time, slowest 5 percent, faults of ours"
awk '{print $8, $4, $3}' "$log" | tr -d '"' | sort -k1,1 -k2,2n | awk '
  function show() { if (n) { m = t[int((n + 1) / 2)]; p = t[int(n * 0.95 + 0.9999)]; printf "  %-16s %5d  %6.3f s  %6.3f s  %4d\n", page, n, m, p, bad } }
  $1 != page { show(); page = $1; n = 0; bad = 0 }
  { t[++n] = $2; if ($3 >= 500) bad++ }
  END { show() }' | sort -k5,5 -rn
```

```console
$ shellcheck weblog.sh; sudo cat /var/log/nginx/shop.log > sample.log; bash weblog.sh sample.log
requests: 66   from 1 address(es)

answers:
  200  63
  404  3

pages: requests, middle time, slowest 5 percent, faults of ours
  /slow                3   1.201 s   1.301 s     0
  /beans               3   0.001 s   0.002 s     0
  /rice               60   0.001 s   0.001 s     0
```

**The middle and the slowest five percent, not the average.** One visit of 60 seconds spoils the average of a thousand good ones, and hides behind it at the same time.

*A good place to stop.*

### Part E. The doctor (sitting 5)

## Project 1: `web-doctor.sh`

From the inside to the outside, as in chapter 6. Each question only makes sense if the one before it was answered with yes.

Save this as `web-doctor.sh`:

```bash
#!/usr/bin/env bash
# file: web-doctor.sh
# Finds out why a page does not come. Runs on the web server itself.   Usage: sudo web-doctor.sh https://NAME/PATH
# Exit status: 0 healthy, 1 a fault was found, 2 wrong use
set -uo pipefail
url=${1:-}; [[ $url =~ ^(https?)://([a-z0-9.-]+)(/.*)?$ ]] || { sed -n '3s/^# //p' "$0" >&2; exit 2; }
scheme=${BASH_REMATCH[1]} name=${BASH_REMATCH[2]} path=${BASH_REMATCH[3]:-/}
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
port=80; [ "$scheme" = http ] || port=443
yes()  { echo "yes   $*"; }
stop() { echo "NO    $1"; echo; echo "DO    $2"; exit 1; }

nginx -t > /tmp/doctor.$$ 2>&1 || { m=$(grep -m1 emerg /tmp/doctor.$$ | sed 's/.*\[emerg\] //; s/^[0-9#: ]*//'); rm -f /tmp/doctor.$$; stop "the settings are wrong: $m" "repair this line. Until then nobody may restart nginx: it would not come back"; }
rm -f /tmp/doctor.$$; yes "the settings are correct"
systemctl is-active -q nginx || stop "nginx is not running" "journalctl -u nginx -n 20; often another program holds port $port: ss -ltnp"
yes "nginx is running"
ss -ltnH "sport = :$port" | grep . > /dev/null || stop "nobody listens on port $port" "is there a 'listen $port' in an ENABLED site? ls -l /etc/nginx/sites-enabled"
yes "somebody listens on port $port"
nginx -T 2> /dev/null | grep -E "^[[:space:]]*server_name[^;]*[[:space:]]${name//./\\.}[ ;]" > /dev/null || stop "no enabled site has the name $name" "server_name, or the link in sites-enabled is missing"
yes "a site feels responsible for $name"

if [ "$scheme" = https ]; then
  shown=$(openssl s_client -connect 127.0.0.1:443 -servername "$name" < /dev/null 2> /dev/null | openssl x509 2> /dev/null)
  [ -n "$shown" ] || stop "no certificate comes over the line" "ssl_certificate in the site? journalctl -u nginx"
  openssl x509 -noout -checkend 0 <<< "$shown" > /dev/null || {
    file=$(nginx -T 2> /dev/null | awk -v n="$name" '/^[[:space:]]*server[[:space:]]*\{/ {hit = 0; c = ""} /server_name/ && index($0, n) {hit = 1} /ssl_certificate[[:space:]]/ {gsub(";", "", $2); c = $2} hit && c != "" {print c; exit}')
    if [ -n "$file" ] && openssl x509 -noout -checkend 0 -in "$file" > /dev/null; then stop "an expired certificate comes over the line, but the file is new" "systemctl reload nginx, and add the reload to the renewal"; fi
    stop "the certificate expired: $(openssl x509 -noout -enddate <<< "$shown" | cut -d= -f2)" "renew it, and find out why nobody noticed"; }
  openssl x509 -noout -checkhost "$name" <<< "$shown" | grep "does match" > /dev/null || stop "the certificate is for somebody else: $(openssl x509 -noout -ext subjectAltName <<< "$shown" | tail -1 | xargs)" "a certificate that also has the name $name"
  message=$(curl -sS -o /dev/null --resolve "$name:443:127.0.0.1" "https://$name/" 2>&1) || case $message in *certificate*) stop "the signature is not trusted: ${message##*: }" "is the certificate in between missing (fullchain)? Or is it self-made?" ;; esac
  yes "the certificate is good for $(( ($(date -d "$(openssl x509 -noout -enddate <<< "$shown" | cut -d= -f2)" +%s) - $(date +%s)) / 86400 )) days"
fi

mark=$(wc -l < /var/log/nginx/error.log)
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 70 --resolve "$name:$port:127.0.0.1" "$scheme://$name$path")
reason=$(tail -n "+$((mark + 1))" /var/log/nginx/error.log | tail -1 | sed 's/^[^*]*\*[0-9]* //')
upstream=$(sed -n 's/.*upstream: "\(http[^"]*\)".*/\1/p' <<< "$reason")
case $code in
  2??|304) yes "the answer is $code"; echo; echo "Healthy, seen from here. If a visitor still has trouble: name (DNS), firewall, his own network" ;;
  3??) yes "the answer is $code, on to $(curl -s -o /dev/null -w '%{redirect_url}' --resolve "$name:$port:127.0.0.1" "$scheme://$name$path")" ;;
  403) case $reason in *"Permission denied"*) f=${reason#*\"}; f=${f%%\"*}; stop "403: nginx (www-data) may not read $f" "namei -l $f    and give x on the folders, r on the file" ;; *) stop "403: ${reason%%, client*}" "no index file in the folder, or a 'deny' in the site" ;; esac ;;
  404) if [[ $reason == *"Permission denied"* ]]; then f=${reason#*\"}; f=${f%%\"*}; stop "404, but the file is there: nginx (www-data) may not look at $f" "namei -l $f    and give x on the folders, r on the file"
       elif [ -n "$reason" ]; then stop "404: ${reason%%, client*}" "root and path together must give the name of the file"; else stop "404, and nginx has nothing to complain about" "the answer comes from the PROGRAM behind it (or from try_files). Look at the slash at the end of proxy_pass"; fi ;;
  413) stop "413: too large" "client_max_body_size, only in the location that needs it" ;;
  502) case $reason in *refused*) stop "502: nobody picks up at $upstream" "systemctl status of the program; does the port agree? ss -ltnp" ;; *prematurely*) stop "502: the program hung up in the middle of the work ($upstream)" "journalctl of the program, at this second" ;; *) stop "502: ${reason%%, client*}" "read this line slowly" ;; esac ;;
  504) stop "504: $upstream picked up but did not answer in time" "why is it slow? Look at the program and its database first, and only then at proxy_read_timeout" ;;
  000) stop "hung up without an answer" "return 444, or the site is not the one you think: nginx -T" ;;
  *) stop "$code: ${reason%%, client*}" "the error log and the journal of the program" ;;
esac
```

Now eight faults, one after the other. **For each one say first what the doctor will find.**

```console
$ shellcheck web-doctor.sh; sudo bash web-doctor.sh https://shop.kfl.test/rice
yes   the settings are correct
yes   nginx is running
yes   somebody listens on port 443
yes   a site feels responsible for shop.kfl.test
yes   the certificate is good for 119 days
yes   the answer is 200

Healthy, seen from here. If a visitor still has trouble: name (DNS), firewall, his own network
$ d() { sudo bash web-doctor.sh "$1" | grep -E '^(NO|DO)' ; echo; }; again() { sudo systemctl reload nginx; sleep 2; }; S=/etc/nginx/sites-available
$ echo "--1"; sudo systemctl stop shopd@8000; d https://shop.kfl.test/; sudo systemctl start shopd@8000; sleep 3
--1
NO    502: nobody picks up at http://127.0.0.1:8000/
DO    systemctl status of the program; does the port agree? ss -ltnp

$ echo "--2"; d https://shop.kfl.test/crash; echo "--3"; d "https://shop.kfl.test/slow?s=15"; echo "--4"; chmod 700 /srv/www/docs/team; d http://docs.kfl.test/team/plan.txt; chmod 755 /srv/www/docs/team
--2
NO    502: the program hung up in the middle of the work (http://127.0.0.1:8000/crash)
DO    journalctl of the program, at this second

--3
NO    504: http://127.0.0.1:8000/slow?s=15 picked up but did not answer in time
DO    why is it slow? Look at the program and its database first, and only then at proxy_read_timeout

--4
NO    404, but the file is there: nginx (www-data) may not look at /srv/www/docs/team/plan.txt
DO    namei -l /srv/www/docs/team/plan.txt    and give x on the folders, r on the file

$ echo "--5"; sudo rm /etc/nginx/sites-enabled/docs; again; d http://docs.kfl.test/; sudo ln -s $S/docs /etc/nginx/sites-enabled/; again
--5
NO    no enabled site has the name docs.kfl.test
DO    server_name, or the link in sites-enabled is missing

$ echo "--6"; use wrongname wrongname; again; d https://shop.kfl.test/; echo "--7"; use expired expired; again; use shop shop; d https://shop.kfl.test/; again
--6
NO    the certificate is for somebody else: DNS:www.other.test
DO    a certificate that also has the name shop.kfl.test

--7
NO    an expired certificate comes over the line, but the file is new
DO    systemctl reload nginx, and add the reload to the renewal

$ echo "--8"; sudo sed -i 's/listen 80;/listen 80/' $S/docs; d http://docs.kfl.test/; sudo sed -i 's/listen 80$/listen 80;/' $S/docs; sudo bash web-doctor.sh http://docs.kfl.test/ | tail -1
--8
NO    the settings are wrong: invalid parameter "server_name" in /etc/nginx/sites-enabled/docs:3
DO    repair this line. Until then nobody may restart nginx: it would not come back

Healthy, seen from here. If a visitor still has trouble: name (DNS), firewall, his own network
```

Number 8 is the most dangerous one: **the pages still work**, because nginx keeps the old settings in its memory. Only at the next restart, perhaps at night after an update, it does not come back. That is why the doctor asks about the settings **first**.

And the forgotten semicolon can be meaner still. Take it away one line lower, after `server_name`:

```console
$ sudo sed -i 's/server_name docs.kfl.test;/server_name docs.kfl.test/' $S/docs; sudo nginx -t 2>&1 | tail -1; again; curl -s http://docs.kfl.test/ | grep -i title; sudo nginx -T 2>/dev/null | grep -A1 'server_name docs'
nginx: configuration file /etc/nginx/nginx.conf test is successful
<title>Welcome to nginx!</title>
    server_name docs.kfl.test
    root /srv/www/docs;
$ sudo sed -i 's/server_name docs.kfl.test$/server_name docs.kfl.test;/' $S/docs; again; curl -s http://docs.kfl.test/
<h1>Manuals of the KFL shops</h1>
```

"Test is successful." For nginx the command only ends at the next semicolon, so it reads: *this site has three names, `docs.kfl.test`, `root` and `/srv/www/docs`.* It has no folder any more, and takes the one that was built in. No tool finds that. Only somebody who **asks the page** after each change.

## Project 2: the update that nobody notices (sitting 6)

Version 2 of the stock service is ready. "At two o'clock at night," says the developer. "Now," says Sorie. "At eleven in the morning, and nobody will notice."

**First measure how bad it is without a plan.** A visitor who asks all the time, and counts:

Save this as `visitor.sh`:

```bash
#!/usr/bin/env bash
# file: visitor.sh
# Asks again and again until the file STOP exists, and counts the answers.   Usage: visitor.sh URL
set -uo pipefail
rm -f STOP
while [ ! -e STOP ]; do curl -s -o /dev/null -w '%{http_code}\n' --max-time 10 "$1"; done | sort | uniq -c | awk '{printf "%s x %s   ", $1, $2} END {print ""}'
```

```console
$ sudo sed -i 's/ExecStart=.*/ExecStart=\/usr\/bin\/python3 \/opt\/kfl\/shopd.py %i ${VERSION}\nEnvironmentFile=-\/etc\/default\/shopd/' /etc/systemd/system/shopd@.service; sudo systemctl daemon-reload; sudo systemctl restart shopd@8000; sleep 3
$ bash visitor.sh https://shop.kfl.test/rice > count.txt & sleep 2; echo VERSION=2 | sudo tee /etc/default/shopd > /dev/null; sudo systemctl restart shopd@8000; sleep 2; touch STOP; wait; cat count.txt; curl -s https://shop.kfl.test/
[1] 3080
166 x 200   2 x 502
KFL stock service, version 2, port 8000
```

A few 502. Each one is a customer who thinks: "Broken again."

Our visitor is faster than any human being, and would only run into the brake of D3 the whole time. For the measurement we take the brake away.

**The plan:** two copies of the program, on 8001 and 8002. nginx knows both. One is updated while the other works.

```console
$ sudo systemctl enable -q --now shopd@8001 shopd@8002; sudo tee /etc/nginx/conf.d/kfl-shop-upstream.conf > /dev/null <<'END'
> upstream shop {
>     server 127.0.0.1:8001 max_fails=1 fail_timeout=5s;
>     server 127.0.0.1:8002 max_fails=1 fail_timeout=5s;
>     keepalive 16;
> }
> END
$ sudo sed -i '/limit_req/d; s|http://127.0.0.1:8000|http://shop|' /etc/nginx/sites-available/shop; printf 'proxy_http_version 1.1;\nproxy_set_header Connection "";\nproxy_next_upstream error timeout http_502;\n' | sudo tee -a /etc/nginx/snippets/kfl-proxy.conf > /dev/null; sudo nginx -t 2>&1 | tail -1; sudo systemctl reload nginx; sudo systemctl disable -q --now shopd@8000; sleep 3
nginx: configuration file /etc/nginx/nginx.conf test is successful
$ for i in 1 2 3 4; do curl -s https://shop.kfl.test/; done
KFL stock service, version 2, port 8001
KFL stock service, version 2, port 8001
KFL stock service, version 2, port 8002
KFL stock service, version 2, port 8001
```

Both answer, but not strictly in turn: nginx has several workers, and each of them counts for itself.

`proxy_next_upstream`: if one does not pick up, nginx quietly asks the other. The visitor notices nothing. (Only for `GET`. With a `POST` nginx does not try a second time, because otherwise somebody might pay twice.)

Save this as `rolling-update.sh`:

```bash
#!/usr/bin/env bash
# file: rolling-update.sh
# Brings a new version to all copies, one after the other, and goes back if the first one is not healthy.
# Usage: sudo rolling-update.sh VERSION
set -euo pipefail
new=${1:?"usage: sudo rolling-update.sh VERSION"} ports="8001 8002" settings=/etc/default/shopd
[[ $new =~ ^[0-9a-z.-]+$ ]] || { echo "no good version: $new" >&2; exit 2; }
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
exec 9> /run/shopd-update.lock; flock -n 9 || { echo "another update is running" >&2; exit 1; }
old=$(cat "$settings" 2> /dev/null || echo VERSION=1)
healthy() {     # up to 15 seconds, and it must really be the new version
  local i; for i in $(seq 30); do
    if [ "$(curl -fs --max-time 2 "http://127.0.0.1:$1/health")" = ok ] && curl -fs --max-time 2 "http://127.0.0.1:$1/" | grep -F "version $2," > /dev/null; then return 0; fi
    sleep 0.5; : "$i"
  done; return 1
}
for p in $ports; do healthy "$p" "${old#VERSION=}" || { echo "port $p is not healthy even before the update. I do not begin" >&2; exit 1; }; done
echo "VERSION=$new" > "$settings"
for p in $ports; do
  systemctl restart "shopd@$p"
  if healthy "$p" "$new"; then echo "port $p has version $new"; else
    echo "port $p is NOT healthy with $new. Back to ${old#VERSION=}" >&2
    echo "$old" > "$settings"; for q in $ports; do systemctl restart "shopd@$q"; healthy "$q" "${old#VERSION=}" || echo "port $q does not come back either!" >&2; done
    exit 1
  fi
  sleep 6      # longer than fail_timeout, so that nginx asks this one again before the next one goes
done
```

```console
$ shellcheck rolling-update.sh; bash visitor.sh https://shop.kfl.test/rice > count.txt & sleep 1; sudo bash rolling-update.sh 3; touch STOP; wait; cat count.txt; curl -s https://shop.kfl.test/
[1] 3701
port 8001 has version 3
port 8002 has version 3
2991 x 200
KFL stock service, version 3, port 8001
```

**Only 200.** At eleven in the morning. Now the case that counts: the new version is broken and does not even start:

```console
$ sudo cp /opt/kfl/shopd.py /tmp/good.py; sudo sed -i 's/^import sys$/import sys\nif sys.argv[2] == "4": sys.exit("version 4 has a mistake")/' /opt/kfl/shopd.py
$ bash visitor.sh https://shop.kfl.test/rice > count.txt & sleep 1; sudo bash rolling-update.sh 4   # fails
[1] 9753
port 8001 is NOT healthy with 4. Back to 3
$ touch STOP; wait; cat count.txt; curl -s https://shop.kfl.test/; sudo cp /tmp/good.py /opt/kfl/shopd.py
2761 x 200
KFL stock service, version 3, port 8001
```

The update failed, the developer has his homework, and **not one customer noticed**. That is the difference between "we have problems with the new version" and "the shop is down".

*A good place to stop.*

## Project 3, on your own: sites from a table (sitting 7)

KFL will have ten sites. Nobody shall write nginx files by hand any more. Write `make-sites.sh TABLE`:

```text
# name            kind     goal                      limits
docs.kfl.test     files    /srv/www/docs             -
shop.kfl.test     proxy    127.0.0.1:8001            upload=5m,rate=10
old.kfl.test      goto     https://docs.kfl.test     -
```

1. Each line becomes one site with TLS, the redirect from port 80, the protecting headers (**in each block**, think of the trap), and its own log in our format.
2. The certificate comes from your practice office, only if it is missing or ends within 20 days.
3. Before anything changes, the whole table is checked: name, kind, does the folder exist, is there a name twice?
4. Then: write, `nginx -t`, and if that says no, **everything back to what it was**.
5. The second run changes nothing. A line that is gone removes the site.
6. At the end the tool asks each site and shows the answer.

Plan three hours. Test the way back with a line that passes your check but not that of nginx. Can you find one?

## Solution

Save this as `make-sites.sh`:

```bash
#!/usr/bin/env bash
# file: make-sites.sh
# Makes all nginx sites from one table.   Usage: sudo make-sites.sh TABLE      (run it where the folder ca/ is)
# A line:  NAME  files|proxy|goto  GOAL  LIMITS      LIMITS is - or upload=5m,rate=10
# Exit status: 0 done, 1 mistake (nothing was changed), 2 wrong use
set -euo pipefail
table=${1:-}; [ -r "$table" ] || { sed -n '3s/^# //p' "$0" >&2; exit 2; }
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
sites=/etc/nginx/sites-enabled mark="# made by make-sites.sh" office=$PWD/ca
new=$(mktemp -d); trap 'rm -rf "$new"' EXIT
line=0 mistakes=0; wrong() { echo "line $line: $*" >&2; mistakes=$((mistakes + 1)); }

headers='        add_header X-Content-Type-Options nosniff always;
        add_header X-Frame-Options DENY always;'
while read -r name kind goal limits more || [ -n "$name" ]; do
  line=$((line + 1)); case $name in ''|\#*) continue ;; esac
  if [ -z "$limits" ] || [ -n "$more" ]; then wrong "four columns, please"; continue; fi
  [[ $name =~ ^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9-]+)+$ ]] || wrong "'$name' is no name for a site"
  [ ! -e "$new/$name" ] || wrong "$name stands there twice"
  upload="" rate="" zone=""
  if [ "$limits" != - ]; then
    IFS=, read -r -a parts <<< "$limits"
    for part in "${parts[@]}"; do case $part in
      upload=*) if [[ ${part#*=} =~ ^[1-9][0-9]*[mk]$ ]]; then upload="    client_max_body_size ${part#*=};"; else wrong "upload: such as 5m"; fi ;;
      rate=*) if [[ ${part#*=} =~ ^[1-9][0-9]*$ ]]; then id=${name//[.-]/_}; zone="limit_req_zone \$binary_remote_addr zone=$id:5m rate=${part#*=}r/s;"; rate="    limit_req zone=$id burst=$((${part#*=} * 4)) nodelay; limit_req_status 429;"; else wrong "rate: a number"; fi ;;
      *) wrong "I do not know the limit '$part'" ;; esac; done
  fi
  case $kind in
    files) [ -d "$goal" ] || wrong "$name: there is no folder $goal"; body="        root $goal; try_files \$uri \$uri/index.html =404;" ;;
    proxy) [[ $goal =~ ^[a-z0-9.-]+:[0-9]+$ ]] || wrong "$name: proxy wants ADDRESS:PORT"; body="        proxy_pass http://$goal; include snippets/kfl-proxy.conf;" ;;
    goto)  [[ $goal =~ ^https?://[a-z0-9.-]+$ ]] || wrong "$name: goto wants http(s)://NAME"; body="        return 301 $goal\$request_uri;" ;;
    *) wrong "$name: files, proxy or goto, not '$kind'"; continue ;;
  esac
  printf '%s\n' "$mark" ${zone:+"$zone"} 'server {' '    listen 80;' "    server_name $name;" "    return 301 https://\$host\$request_uri;" '}' \
    'server {' '    listen 443 ssl http2;' "    server_name $name;" "    ssl_certificate     /etc/ssl/kfl/$name.crt;" "    ssl_certificate_key /etc/ssl/kfl/$name.key;" \
    '    include snippets/kfl-tls.conf;' "    access_log /var/log/nginx/$name.log kfl;" ${upload:+"$upload"} ${rate:+"$rate"} '    location / {' "$headers" "$body" '    }' '}' > "$new/$name"
done < "$table"
[ "$mistakes" = 0 ] || { echo "$mistakes mistake(s), nothing was changed" >&2; exit 1; }
[ -n "$(ls "$new")" ] || { echo "no site in the table, nothing was changed" >&2; exit 1; }

changes=0
for f in "$new"/*; do
  n=$(basename "$f")
  if ! openssl x509 -noout -checkend $((20 * 86400)) -in "/etc/ssl/kfl/$n.crt" > /dev/null 2>&1; then
    (cd "$office" && bash make-cert.sh "$n" 90 "$n" > /dev/null) && install -m 600 "$office/$n.key" "$office/$n.crt" /etc/ssl/kfl/ && rm "$office/$n.key" "$office/$n.crt"; echo "certificate for $n"; changes=$((changes + 1))
  fi
done
before=$(mktemp -d); trap 'rm -rf "$new" "$before"' EXIT; cp -a "$sites/." "$before/"
for old in "$sites"/*; do
  if [ -e "$old" ] && [ "$(head -1 "$old")" = "$mark" ] && [ ! -e "$new/$(basename "$old")" ]; then rm "$old"; echo "removed $(basename "$old")"; changes=$((changes + 1)); fi
done
for f in "$new"/*; do n=$(basename "$f"); if ! cmp -s "$f" "$sites/$n"; then install -m 644 "$f" "$sites/$n"; echo "wrote $n"; changes=$((changes + 1)); fi; done
if ! complaint=$(nginx -t 2>&1); then
  find "$sites" -mindepth 1 -delete; cp -a "$before/." "$sites/"
  echo "nginx says no: $(grep -m1 emerg <<< "$complaint" | sed 's/.*\[emerg\] [0-9#: ]*//')" >&2
  nginx -t > /dev/null 2>&1 && echo "everything is back as it was" >&2; exit 1
fi
[ "$changes" = 0 ] || { systemctl reload nginx; sleep 2; }
echo "$changes change(s)"
for f in "$new"/*; do n=$(basename "$f"); printf '%-20s %s\n' "$n" "$(curl -s -o /dev/null -w '%{http_code} %{redirect_url}' --max-time 5 --resolve "$n:443:127.0.0.1" "https://$n/")"; done
```

```console
$ sudo rm /etc/nginx/sites-enabled/{docs,old,shop}; shellcheck make-sites.sh
$ printf '%s\n' '# name kind goal limits' 'docs.kfl.test files /srv/www/docs -' 'shop.kfl.test proxy 127.0.0.1:8001 upload=5m,rate=10' 'old.kfl.test goto https://docs.kfl.test -' > sites.table
$ sudo bash make-sites.sh sites.table; sudo bash make-sites.sh sites.table | head -1
certificate for docs.kfl.test
certificate for old.kfl.test
certificate for shop.kfl.test
wrote docs.kfl.test
wrote old.kfl.test
wrote shop.kfl.test
6 change(s)
docs.kfl.test        200
old.kfl.test         301 https://docs.kfl.test/
shop.kfl.test        200
0 change(s)
$ printf '%s\n' 'Docs files /srv/www/docs -' 'a.kfl.test files /srv/nowhere rate=fast' 'b.kfl.test proxy 8001 -' 'b.kfl.test magic x' > bad.table; sudo bash make-sites.sh bad.table   # fails
line 1: 'Docs' is no name for a site
line 2: rate: a number
line 2: a.kfl.test: there is no folder /srv/nowhere
line 3: b.kfl.test: proxy wants ADDRESS:PORT
line 4: four columns, please
5 mistake(s), nothing was changed
$ (cat sites.table; echo 'new.kfl.test proxy no-such-host.test:80 -') > tricky.table; sudo bash make-sites.sh tricky.table   # fails
certificate for new.kfl.test
wrote new.kfl.test
nginx says no: host not found in upstream "no-such-host.test" in /etc/nginx/sites-enabled/new.kfl.test:17
everything is back as it was
$ curl -s https://docs.kfl.test/; curl -s https://shop.kfl.test/rice; sed -i '/^old/d' sites.table; sudo bash make-sites.sh sites.table
<h1>Manuals of the KFL shops</h1>
rice: 12 bags
removed old.kfl.test
1 change(s)
docs.kfl.test        200
shop.kfl.test        200
$ curl -sI https://docs.kfl.test/pictures/a.png | grep -ci '^x-'; curl -s -o /dev/null -w '%{http_code} -> %{redirect_url}\n' http://docs.kfl.test/rice.txt
2
301 -> https://docs.kfl.test/rice.txt
```

The tricky line: a name that does not exist. For your check it looks good, but nginx wants to look it up when it starts, and says no. **This is worth remembering: if a name in `proxy_pass` cannot be found, nginx does not start at all**, not even for the other nine sites.

**Compare with yours.** Does your tool go back completely? Does the removed site really disappear? Are the headers there for the picture as well?

## Hand in

```console
$ rm -f STOP count.txt sample.log bad.table tricky.table; printf '%s\n' 'ca/*.key' '*.key' > .gitignore; printf '%s\n' '# Web server' '' '- `web-doctor.sh`: why does a page not come? From the settings to the program' '- `rolling-update.sh`: a new version without one lost request' '- `make-sites.sh`, `sites.table`: all sites from one table' '- `weblog.sh`: what the log knows' '- `ca/make-cert.sh`: certificates for practice. **No key is in Git.**' > README.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"; git add -A && git commit -qm "Web: doctor, rolling update, sites from a table" && git ls-files
.gitignore
README.md
ca/expired.crt
ca/make-cert.sh
ca/office.crt
ca/renewed.crt
ca/selfmade.crt
ca/shop.crt
ca/wrongname.crt
make-sites.sh
rolling-update.sh
shopd.py
sites.table
visitor.sh
web-doctor.sh
weblog.sh
```

Add `FAULTS.md`: the eight faults of the doctor, for each one the number that the visitor sees, the line in the log, and the cause, in your own words. This is piece 22 of your portfolio.

## Common mistakes

| You see | Why | Do |
|---|---|---|
| your change does nothing | no `reload`, or the file is not in `sites-enabled` | `nginx -T \| grep` |
| always the wrong site | the name does not fit, the first in the alphabet answers | `server_name`, a `default_server` with 444 |
| 502 after an update | the program has another port, or is not running | `ss -ltnp` |
| 404 from the program | the slash in `proxy_pass` | B4 |
| all visitors have the same address | the headers are missing | B3 |
| the headers are missing for some pages | `add_header` in a lower block | D2 |
| "certificate expired" although it is new | no `reload` | C3 |
| works in the browser, not in `curl` | the certificate in between is missing | `fullchain.pem` |
| `bind() to 0.0.0.0:80 failed` | another web server is running | `ss -ltnp 'sport = :80'` |

## Go deeper

**Apache, Caddy, Traefik, HAProxy.** You will meet all of them. The words are different (`VirtualHost` instead of `server`), the picture of the reception is the same. Caddy fetches certificates by itself, Traefik finds its programs in containers by itself.

**HTTP/2 and HTTP/3.** With `http2` one connection carries many requests at the same time. HTTP/3 no longer uses TCP but UDP on port 443: it is quicker on bad mobile networks. Newer versions of nginx can do it. For your settings little changes, but think of the firewall.

**How many visitors can it take?** One nginx on a small server easily handles thousands of requests per second for files. The limit is nearly always the program behind it, or its database. That is the next lesson.

**Blue and green.** Our update is called a *rolling update*. The other well-known way is to build the whole new version beside the old one and then move the switch once. It needs double the space, but the way back takes one second.

## Check yourself

1. What does 502 tell you, and what 504? Which one means "nobody picks up"?
2. Four `location` blocks fit. Which one wins?
3. Why must the first proxy overwrite `X-Forwarded-For`?
4. What does the slash at the end of `proxy_pass http://x/` do?
5. The certificate file is new, but visitors see the old one. Why?
6. Why is `reload` better than `restart`?
7. You write one `add_header` into a `location`. What happens to those of the `server` block?
8. Why does the rolling update check the health **before** it begins?

**Answers.** 1: 502 nobody picks up or it hung up, 504 too slow (B5). 2: `=`, then `^~` on the longest beginning, then the first pattern, then the longest beginning (A4). 3: otherwise the visitor can lie (B3). 4: the part in `location` is cut off (B4). 5: no reload (C3). 6: running visits go on, and with a fault the old settings stay (A1). 7: they are gone for this block (D2). 8: if one copy is already ill, the update would take away the only healthy one (project 2).

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** A friendly page instead of the grey "502 Bad Gateway". *Hint: `error_page 502 504 /sorry.html;` and a `location = /sorry.html` with `internal`.*
- **Medium.** A site that only the office may see: password with `auth_basic`, and only from `10.20.0.0/16`. Test all four cases. *Hint: `satisfy all;` or `satisfy any;`, what is the difference?*
- **Hard.** Let nginx answer `/rice` from its memory for 10 seconds (`proxy_cache`), and from an **old** answer if the program is dead (`proxy_cache_use_stale`). Measure how many requests still reach the program with 500 visits. *Hint: `add_header X-Cache $upstream_cache_status;` shows HIT and MISS.*

## Quick reference

| I want | Way |
|---|---|
| test and put into force | `sudo nginx -t && sudo systemctl reload nginx` |
| see everything in force | `sudo nginx -T` |
| ask a certain server | `curl --resolve NAME:443:ADDRESS https://NAME/` |
| only number and time | `curl -s -o /dev/null -w '%{http_code} %{time_total}\n' URL` |
| look at a certificate online | `openssl s_client -connect NAME:443 -servername NAME < /dev/null \| openssl x509 -noout -dates -ext subjectAltName` |
| which folder blocks? | `namei -l /path/to/file` |
| why? | `sudo tail /var/log/nginx/error.log` |

## Workplace note

When a page is down, everybody asks at the same time: the boss, the shop, the developer. Say one sentence at once: "I am on it, I will report in ten minutes." Then open the error log and not the settings. In nine out of ten cases the last line tells you the answer. And afterwards write three lines to all: what it was, since when, and what will make sure that it does not happen again. After the third such message people stop asking. They wait for your ten minutes.
