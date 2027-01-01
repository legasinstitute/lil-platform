---
id: m3-access-project
lang: en
title: "Project: secure remote access and a host firewall"
minutes: 540
outcomes:
  - "Read and write firewall rules, and predict what happens to a packet."
  - "Build a firewall that forbids everything that is not wished for, from a table that Sorie can read."
  - "Test it from three places: administrator, shop, stranger."
  - "Bring it onto a distant server without locking yourself out, and prove that it survives a restart."
  - "Plan and build the firewall of a router between departments alone."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** What can a stranger see?

An auditor visited us. He did not ask a single question. He plugged in his laptop, waited two minutes, and showed me a list: on the stock server, eleven doors are open. I knew of three.

One was a database from a test in spring. No password. All sales of the year were in it.

I want a list, too, but a different one: which doors **shall** be open, for whom, and why. Everything else is closed. The machine makes itself like the list, and a second program checks from outside whether it is true. And next year I will invite the auditor myself.

## Before you begin

You need the two lessons before this one: the small office (`office.sh`) and SSH. The project takes about nine hours, in seven parts. You work in the office inside your machine, so you cannot lock yourself out of anything real. Only part 6 changes your own machine, with a rescue.

```console
$ mkdir -p ~/lil/linux/w06/firewall && cd ~/lil/linux/w06/firewall
$ sudo apt-get update > /dev/null; sudo apt-get install -y nftables ufw netcat-openbsd nmap dnsmasq-base dnsutils curl shellcheck > /dev/null 2>&1; sudo nft --version
nftables v1.0.9 (Old Doc Yak #3)
```

This project needs a street more than the office had. So here is a new small world, with everything in it:

Save this as `world.sh`:

```bash
#!/usr/bin/env bash
# file: world.sh
#   admin    10.20.5.10 --+
#   shop     10.20.1.10 --+-- router -- 10.20.9.5 server
#   stranger 41.223.7.7 --+
# The server has: web 80, SSH-like 22, a database 5432 (forgotten!), a test page 8000, names 53/udp.
# Usage: sudo bash world.sh up | down
set -euo pipefail
in_() { ip netns exec "$@"; }
all="admin shop stranger router server"
down() { for n in $all; do ip netns pids "$n" 2> /dev/null | xargs -r kill 2> /dev/null || true; ip netns del "$n" 2> /dev/null || true; done; }
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
down
[ "${1:-}" = up ] || { echo "the world is gone"; exit 0; }
for n in $all; do ip netns add "$n"; in_ "$n" ip link set lo up; done
house() {  # NAME ADDRESS GATEWAY
  ip link add eth0 netns "$1" type veth peer name "$1" netns router
  in_ "$1" ip addr add "$2/24" dev eth0; in_ "$1" ip link set eth0 up
  in_ router ip addr add "$3/24" dev "$1"; in_ router ip link set "$1" up
  in_ "$1" ip route add default via "$3"
}
house admin 10.20.5.10 10.20.5.1; house shop 10.20.1.10 10.20.1.1; house stranger 41.223.7.7 41.223.7.1; house server 10.20.9.5 10.20.9.1
in_ router sysctl -qw net.ipv4.ip_forward=1
cat > /run/kfl-doors.py <<'END'
import socket, sys, threading
def door(port, word):
    s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("0.0.0.0", port)); s.listen(50)
    while True:
        c, _ = s.accept()
        try: c.settimeout(3); c.sendall(word.encode())
        except OSError: pass
        c.close()
for port, word in ((22, "SSH-2.0-practice\r\n"), (80, "HTTP/1.0 200 OK\r\n\r\nstock page\n"), (5432, "all sales of the year\n"), (8000, "test page\n")):
    threading.Thread(target=door, args=(port, word)).start()
END
in_ server setsid python3 /run/kfl-doors.py < /dev/null > /dev/null 2>&1 &
in_ server dnsmasq --no-resolv --no-hosts --listen-address=10.20.9.5 --bind-interfaces --host-record=stock.kfl.example,10.20.9.5 --user=root --pid-file=/run/kfl-world-dns.pid
sleep 2; echo "the world is open"
```

```console
$ shellcheck world.sh && sudo bash world.sh up
the world is open
$ for n in admin shop stranger router server; do alias $n="sudo ip netns exec $n"; done
```

## Concept

### 1. The doorman

A firewall is a doorman with a list. For every packet he goes through the list from top to bottom. The **first** line that decides, counts.

There are two kinds of doormen:

| | Rule | What he does with something new |
|---|---|---|
| list of the forbidden | "everybody may enter, except these" | lets it in |
| **list of the allowed** | "nobody may enter, except these" | **keeps it out** |

Only the second one is any good. The forgotten database would have stayed invisible, although nobody thought of it. It is called **default deny**.

### 2. The doorman has a memory

If the server itself asks something outside, for example for updates, the answer must come in again. We cannot open all doors for that. The doorman remembers who went out and lets **his** answers in (`ct state established,related`). This one line at the top makes everything else simple.

### 3. Three ways of a packet

| Chain | For packets that | On a server | On a router |
|---|---|---|---|
| `input` | want to come **to this machine** | the important one | to protect itself |
| `forward` | only pass **through** | nothing | the important one |
| `output` | leave this machine | mostly open | mostly open |

### 4. Drop or reject?

| | What the visitor sees | Good for |
|---|---|---|
| `drop` | nothing, he waits | strangers |
| `reject` | at once "no" | your own people: programs do not hang, and searching for a fault takes a minute instead of an hour |

You know both answers from the lesson about networks: `timed out` and `refused`.

### 5. A firewall is the second lock

The first one is: **do not start what nobody needs, and let services listen only where they are needed.** A service on `127.0.0.1` needs no firewall. The firewall is for what you forgot, and for what may be reached by some and not by others.

## Watch it done

"First I look at myself as the auditor did," says Sorie. He sits down at the stranger's place:

```console
$ stranger nmap -Pn -n -p 1-10000 --open 10.20.9.5 | grep -E '^[0-9]|PORT'
PORT     STATE SERVICE
22/tcp   open  ssh
53/tcp   open  domain
80/tcp   open  http
5432/tcp open  postgresql
8000/tcp open  http-alt
$ stranger nc -w 2 10.20.9.5 5432
all sales of the year
```

"There it is, the forgotten database, and it talks to everybody. Now one single rule list, the smallest good one:"

```console
$ printf '%s\n' 'flush ruleset' 'table inet kfl {' '  chain input {' '    type filter hook input priority 0; policy drop;' '    ct state established,related accept' '    iif lo accept' '    tcp dport 80 accept' '  }' '}' > first.nft
$ sudo ip netns exec server nft -f first.nft
$ stranger nmap -Pn -n -p 1-10000 --open 10.20.9.5 | grep -E '^[0-9]|PORT'
PORT   STATE SERVICE
80/tcp open  http
$ stranger nc -w 2 10.20.9.5 5432   # fails
```

"Read it aloud. **Policy drop**: whatever is not named, is thrown away. Answers may come in. The machine may talk to itself. Port 80 is open. Six lines, and all the other doors are gone, also those that I do not know about."

He tries something from the admin's place, and frowns:

```console
$ admin nc -zv -w 2 10.20.9.5 22   # fails
nc: connect to 10.20.9.5 port 22 (tcp) timed out: Operation now in progress
```

"And now I have locked **myself** out. If this were the server in Bo, I would be on my way there now. Remember this moment. In part 6 you will see how one avoids it."

## Lab

## Part 1. The words of nftables

`nft` is the firewall tool of every modern Linux. (`iptables` is its predecessor. The command still exists and is translated.)

```console
$ server nft list ruleset
table inet kfl {
        chain input {
                type filter hook input priority filter; policy drop;
                ct state established,related accept
                iif "lo" accept
                tcp dport 80 accept
        }
}
$ server nft -a list chain inet kfl input
table inet kfl {
        chain input { # handle 1
                type filter hook input priority filter; policy drop;
                ct state established,related accept # handle 2
                iif "lo" accept # handle 3
                tcp dport 80 accept # handle 4
        }
}
```

| Word | Is |
|---|---|
| `table inet kfl` | a box with a name. `inet`: for IPv4 **and** IPv6 |
| `chain input` | the list of one doorman |
| `hook input` | where he stands |
| `priority 0` | who comes first if there are several |
| `policy drop` | what happens at the end of the list |

**A rule** consists of questions and an answer:

| Question | Example |
|---|---|
| from where | `ip saddr 10.20.5.0/24` |
| which door | `tcp dport 22`, `udp dport 53`, `tcp dport { 80, 443 }` |
| which cable | `iifname "eth0"` |
| which state | `ct state new` |
| not more often than | `limit rate 10/minute` |

| Answer | |
|---|---|
| `accept`, `drop`, `reject` | decides, the list ends here |
| `counter` | counts and goes on |
| `log prefix "..."` | writes into the kernel log and goes on |

**Add one by hand, count, take it away again:**

```console
$ server nft add rule inet kfl input ip saddr 10.20.5.0/24 tcp dport 22 counter accept
$ admin nc -zv -w 2 10.20.9.5 22; shop nc -zv -w 2 10.20.9.5 22   # fails
Connection to 10.20.9.5 22 port [tcp/ssh] succeeded!
nc: connect to 10.20.9.5 port 22 (tcp) timed out: Operation now in progress
$ server nft -a list chain inet kfl input | grep 'dport 22'
                ip saddr 10.20.5.0/24 tcp dport 22 counter packets 1 bytes 60 accept # handle 5
$ H=$(sudo ip netns exec server nft -a list chain inet kfl input | awk '/dport 22/ {print $NF}'); server nft delete rule inet kfl input handle "$H"; server nft list chain inet kfl input | grep -c 'dport 22'   # fails
0
```

The counter says how many packets this rule has caught. **A rule with 0 after a month is a question:** who still needs it?

What you type by hand is gone after a restart. It is for trying out. What stays, stands in a file.

**Try it yourself, round 1.** Predict first, then test. The list is: `1. established accept`, `2. ip saddr 10.20.0.0/16 drop`, `3. tcp dport 80 accept`, policy drop.

1. May the shop read the page?
2. May the stranger?
3. You exchange lines 2 and 3. What changes?

**Answers.**

```console
$ printf '%s\n' 'flush ruleset' 'table inet kfl {' '  chain input {' '    type filter hook input priority 0; policy drop;' '    ct state established,related accept' '    ip saddr 10.20.0.0/16 drop' '    tcp dport 80 accept' '  }' '}' > order.nft; sudo ip netns exec server nft -f order.nft
$ shop curl -s --http0.9 --max-time 2 http://10.20.9.5/ || echo "shop: no"; stranger curl -s --max-time 2 http://10.20.9.5/ || echo "stranger: no"
shop: no
stock page
```

The own shop is locked out, and the stranger reads. Line 2 decides before line 3 is asked. If you exchange them, both can read, and line 2 has nothing left to do. **Order is everything.**

## Part 2. Sorie's table

Rules are for machines. The decision is made by people, in a table. This is the first document of the project:

Save this as `doors.txt`:

```text
# Doors of the stock server. What is not here is closed.
# door      from              why
22/tcp      10.20.5.0/24      administrators sign in with keys
80/tcp      any               the stock page is for everybody
53/udp      10.20.0.0/16      names for our own houses
53/tcp      10.20.0.0/16      names, long answers
ping        10.20.0.0/16      we want to see whether it is alive
```

Where is 5432? Nobody could say why it must be open. So it is not in the table. **"Why" is the most important column.** If you cannot fill it, the door is closed.

## Part 3. From the table to the rules

Save this as `make-rules.sh`:

```bash
#!/usr/bin/env bash
# file: make-rules.sh
# Turns doors.txt into a rule list for nft.   Usage: bash make-rules.sh doors.txt > kfl.nft
# Exit status: 0 good, 1 a line of the table is wrong (nothing is printed)
set -euo pipefail
table=${1:?table}
rules="" bad=0
while read -r door from why; do
  case $door in ''|\#*) continue ;; esac
  if [ -z "$why" ]; then echo "$door: there is no reason. So the door stays closed" >&2; bad=1; fi
  case $from in
    any) src="" ;;
    *) if [[ $from =~ ^([0-9]{1,3}\.){3}[0-9]{1,3}(/([0-9]|[12][0-9]|3[0-2]))?$ ]]; then src="ip saddr $from "; else echo "$door: I do not understand '$from'" >&2; bad=1; src=""; fi ;;
  esac
  why=${why//\"/}
  if [ "$door" = ping ]; then what="icmp type echo-request limit rate 20/second"
  elif [[ $door =~ ^([0-9]{1,5})(-[0-9]{1,5})?/(tcp|udp)$ ]] && [ "${BASH_REMATCH[1]}" -ge 1 ] && [ "${BASH_REMATCH[1]}" -le 65535 ]; then what="${door#*/} dport ${door%/*}"
  else echo "I do not understand the door '$door'" >&2; bad=1; continue; fi
  rules+="    $src$what counter accept comment \"${why:0:100}\""$'\n'
done < "$table"
[ "$bad" = 0 ] || { echo "no rules were made" >&2; exit 1; }
cat <<END
# Made by make-rules.sh from $(basename "$table"). Do not change it here.
table inet kfl
delete table inet kfl
table inet kfl {
  chain input {
    type filter hook input priority 0; policy drop;
    ct state established,related accept
    ct state invalid drop
    iif lo accept
    # IPv6 does not work without these, and errors on the way must be heard
    icmpv6 type { nd-neighbor-solicit, nd-neighbor-advert, nd-router-advert, packet-too-big, destination-unreachable, time-exceeded } accept
    icmp type { destination-unreachable, time-exceeded } accept
$rules    # Our own people get an answer at once, strangers get none. A few of them are written down.
    ip saddr 10.20.0.0/16 counter reject
    limit rate 5/minute burst 10 packets log prefix "kfl-closed: "
    counter drop
  }
}
END
```

**Two lines need an explanation.** `table inet kfl` and `delete table inet kfl` at the top: make it if it is missing, then delete it, then build it new. `nft -f` does this in **one single step**. There is no moment in which the machine stands open. And it touches only **our** table. `flush ruleset` would also throw away the rules of Docker and others.

```console
$ shellcheck make-rules.sh && bash make-rules.sh doors.txt > kfl.nft && sudo ip netns exec server nft -c -f kfl.nft && echo "nft understands it"
nft understands it
$ grep -E 'accept comment' kfl.nft
    ip saddr 10.20.5.0/24 tcp dport 22 counter accept comment "administrators sign in with keys"
    tcp dport 80 counter accept comment "the stock page is for everybody"
    ip saddr 10.20.0.0/16 udp dport 53 counter accept comment "names for our own houses"
    ip saddr 10.20.0.0/16 tcp dport 53 counter accept comment "names, long answers"
    ip saddr 10.20.0.0/16 icmp type echo-request limit rate 20/second counter accept comment "we want to see whether it is alive"
$ sudo ip netns exec server sh -c 'nft flush ruleset; nft -f kfl.nft'
$ printf '22/tcp any\n99999/tcp any x\n80/tcp ten.twenty y\n' > bad.txt; bash make-rules.sh bad.txt   # fails
22/tcp: there is no reason. So the door stays closed
I do not understand the door '99999/tcp'
80/tcp: I do not understand 'ten.twenty'
no rules were made
```

`nft -c` only checks. And the bad table gives three complaints and **no** rules.

## Part 4. The examiner

He does not know the rules. He knows only the **table**, goes to three places, and tries the doors, also those that are not in the table.

Save this as `examine.sh`:

```bash
#!/usr/bin/env bash
# file: examine.sh
# Compares doors.txt with what is really open, seen from three places.   Usage: sudo bash examine.sh doors.txt SERVER
# Exit status: 0 everything as in the table, 1 differences
set -uo pipefail
table=${1:?table} server=${2:?server} wrong=0 tests=0
declare -A place=([admin]=10.20.5.10 [shop]=10.20.1.10 [stranger]=41.223.7.7)
in_net() { python3 -c 'import ipaddress,sys; sys.exit(ipaddress.ip_address(sys.argv[1]) not in ipaddress.ip_network(sys.argv[2], strict=False))' "$1" "$2"; }
shall() {     # DOOR ADDRESS: may this address use this door, by the table?
  local d f _
  while read -r d f _; do
    [ "$d" = "$1" ] || continue
    if [ "$f" = any ] || in_net "$2" "$f"; then return 0; fi
  done < <(grep -v '^#' "$table")
  return 1
}
is_open() {   # PLACE DOOR
  case $2 in
    ping) ip netns exec "$1" ping -c 1 -W 1 "$server" > /dev/null 2>&1 ;;
    53/udp) ip netns exec "$1" dig +time=1 +tries=1 "@$server" stock.kfl.example > /dev/null 2>&1 ;;
    */tcp) ip netns exec "$1" nc -z -w 1 "$server" "${2%/*}" > /dev/null 2>&1 ;;
  esac
}
judge() {     # PLACE DOOR
  local want=closed got=closed
  if shall "$2" "${place[$1]}"; then want=open; fi
  if is_open "$1" "$2"; then got=open; fi
  tests=$((tests + 1))
  if [ $want = $got ]; then printf 'good   %-9s %-9s %s\n' "$1" "$2" "$got"; else printf 'WRONG  %-9s %-9s is %s and shall be %s\n' "$1" "$2" "$got" "$want"; wrong=$((wrong + 1)); fi
}
for p in admin shop stranger; do
  for d in $(grep -v '^#' "$table" | awk '{print $1}' | sort -u); do judge "$p" "$d"; done
  # And doors that nobody told us about: everything that answers a stranger's scan
  for port in $(ip netns exec "$p" nmap -Pn -n -T4 --min-rate 2000 -p 1-10000 --open "$server" 2> /dev/null | awk -F/ '/^[0-9]+\/tcp/ {print $1}'); do
    grep -E "^$port/tcp" "$table" > /dev/null || judge "$p" "$port/tcp"
  done
done
echo "----"; echo "$tests tests, $wrong wrong"
[ "$wrong" = 0 ]
```

```console
$ shellcheck -e SC2013 examine.sh && echo "no complaints"
no complaints
$ sudo bash examine.sh doors.txt 10.20.9.5
good   admin     22/tcp    open
good   admin     53/tcp    open
good   admin     53/udp    open
good   admin     80/tcp    open
good   admin     ping      open
good   shop      22/tcp    closed
good   shop      53/tcp    open
good   shop      53/udp    open
good   shop      80/tcp    open
good   shop      ping      open
good   stranger  22/tcp    closed
good   stranger  53/tcp    closed
good   stranger  53/udp    closed
good   stranger  80/tcp    open
good   stranger  ping      closed
----
15 tests, 0 wrong
```

**Is the examiner awake?** We take the firewall away:

```console
$ server nft delete table inet kfl; sudo bash examine.sh doors.txt 10.20.9.5 | grep -vE '^good'
WRONG  admin     5432/tcp  is open and shall be closed
WRONG  admin     8000/tcp  is open and shall be closed
WRONG  shop      22/tcp    is open and shall be closed
WRONG  shop      5432/tcp  is open and shall be closed
WRONG  shop      8000/tcp  is open and shall be closed
WRONG  stranger  22/tcp    is open and shall be closed
WRONG  stranger  53/tcp    is open and shall be closed
WRONG  stranger  53/udp    is open and shall be closed
WRONG  stranger  ping      is open and shall be closed
WRONG  stranger  5432/tcp  is open and shall be closed
WRONG  stranger  8000/tcp  is open and shall be closed
----
21 tests, 11 wrong
$ sudo ip netns exec server nft -f kfl.nft
```

There they are, all the doors, also 5432 and 8000, which stand in no table. **An examiner who has never found a fault has not yet been tested.**

And what does the server write down about closed doors? In a namespace the kernel log stays silent; on a real machine you find it with `journalctl -k -g kfl-closed`. The counters speak everywhere:

```console
$ server nft list chain inet kfl input | grep counter | sed 's/^[[:space:]]*//' | cut -c1-120
ip saddr 10.20.5.0/24 tcp dport 22 counter packets 0 bytes 0 accept comment "administrators sign in with keys"
tcp dport 80 counter packets 0 bytes 0 accept comment "the stock page is for everybody"
ip saddr 10.20.0.0/16 udp dport 53 counter packets 0 bytes 0 accept comment "names for our own houses"
ip saddr 10.20.0.0/16 tcp dport 53 counter packets 0 bytes 0 accept comment "names, long answers"
ip saddr 10.20.0.0/16 icmp type echo-request limit rate 20/second burst 5 packets counter packets 0 bytes 0 accept comme
ip saddr 10.20.0.0/16 counter packets 0 bytes 0 reject with icmp port-unreachable
counter packets 0 bytes 0 drop
```

## Part 5. Slow down the guessers

Whoever knocks at SSH ten times a minute is no colleague. A **set** with a memory keeps the addresses:

```console
$ printf '%s\n' 'table inet kfl {' '  set guessers { type ipv4_addr; flags dynamic, timeout; timeout 10m; }' '  chain early {' '    type filter hook input priority -10; policy accept;' '    ip saddr @guessers drop' '    tcp dport 22 ct state new limit rate over 6/minute burst 6 packets add @guessers { ip saddr } drop' '  }' '}' > guessers.nft
$ sudo ip netns exec server nft -f guessers.nft
$ for i in $(seq 9); do admin nc -z -w 1 10.20.9.5 22 2>/dev/null && printf 'in ' || printf 'closed '; done; echo
in in in in in in closed closed closed
$ server nft list set inet kfl guessers | grep elements
                elements = { 10.20.5.10 timeout 10m expires 9m56s47ms }
$ server nft delete element inet kfl guessers '{ 10.20.5.10 }'; server nft delete chain inet kfl early; server nft delete set inet kfl guessers
```

After some attempts the door closes for this address, for ten minutes. Careful: this limit counts **all** visitors together, not each one alone. It is a simple brake. Beside it, keys only (last lesson) is the real protection. And think of yourself: a script that signs in twenty times will catch itself.

## Part 6. Onto a real, distant server

Now your own machine. The firewall must be there after a restart, and you must not lock yourself out. Do you remember the rescue from the SSH lesson?

Save this as `install-firewall.sh`:

```bash
#!/usr/bin/env bash
# file: install-firewall.sh
# Puts the rules of a table into force, with a rescue: if you do not confirm, the old state comes back.
# Usage: sudo bash install-firewall.sh doors.txt [SECONDS]
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
table=${1:?table} wait=${2:-120} conf=/etc/nftables.conf
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
if systemctl is-active -q ufw 2> /dev/null && ufw status | grep 'Status: active' > /dev/null; then echo "ufw is active. Two doormen quarrel: choose one (sudo ufw disable)" >&2; exit 2; fi

new=$(mktemp); trap 'rm -f "$new"' EXIT
{ echo '#!/usr/sbin/nft -f'; bash make-rules.sh "$table"; } > "$new"
nft -c -f "$new"
# Is the way on which you are sitting here still open afterwards?
if [ -n "${SSH_CONNECTION:-}" ]; then
  read -r from _ _ port <<< "$SSH_CONNECTION"
  grep -E "^$port/tcp" "$table" > /dev/null || { echo "you are here over port $port, and the table closes it" >&2; exit 1; }
  echo "you are here from $from over port $port"
fi

old=$(mktemp /root/firewall-before.XXXXXX); { echo 'flush ruleset'; nft list ruleset; } > "$old"
systemctl stop kfl-rescue.timer 2> /dev/null || true
systemd-run --quiet --on-active="$wait" --timer-property=AccuracySec=1s --unit=kfl-rescue nft -f "$old"
nft -f "$new"
echo "The rules are in force. Open a NEW connection now. If it works, type: yes"
if read -r -t "$wait" answer && [ "$answer" = yes ]; then
  systemctl stop kfl-rescue.timer
  install -m 755 "$new" "$conf"
  systemctl enable -q nftables
  echo "kept, also after a restart"
else
  nft -f "$old"; systemctl stop kfl-rescue.timer 2> /dev/null || true
  echo "not confirmed: the old state is back"; exit 1
fi
```

Test both ends, first silence, then `yes`:

```console
$ shellcheck install-firewall.sh && echo "no complaints"
no complaints
$ sudo bash install-firewall.sh doors.txt 8 < /dev/null   # fails
The rules are in force. Open a NEW connection now. If it works, type: yes
not confirmed: the old state is back
$ sudo nft list tables; echo yes | sudo bash install-firewall.sh doors.txt 60
The rules are in force. Open a NEW connection now. If it works, type: yes
kept, also after a restart
$ sudo reboot
$ sudo nft list tables; sudo nft list chain inet kfl input | grep -c 'accept comment'; systemctl is-active nftables
table inet kfl
5
active
```

And the worst case: your connection breaks off, and nobody can type anything. The rescue comes from systemd and does not need you. (`AccuracySec=1s` is important: without it, systemd may be up to a minute late, because it likes to do several things together.)

```console
$ cd ~/lil/linux/w06/firewall; sudo sh -c '{ echo "flush ruleset"; nft list ruleset; } > /root/good.nft'
$ sudo systemd-run --quiet --on-active=10 --timer-property=AccuracySec=1s --unit=kfl-rescue nft -f /root/good.nft; sudo nft add chain inet kfl input '{ policy drop; }'; sudo nft flush chain inet kfl input; sudo nft list chain inet kfl input | grep -c accept   # fails
0
$ sleep 15; sudo nft list chain inet kfl input | grep -c 'accept comment'
5
```

For ten seconds the machine was closed for everybody. Then it opened again by itself.

**The other way: `ufw`.** Ubuntu's simple doorman. For a single server with three doors he is quite enough. The same table:

```console
$ sudo nft delete table inet kfl; sudo systemctl disable -q --now nftables
$ sudo ufw default deny incoming > /dev/null; sudo ufw allow from 10.20.5.0/24 to any port 22 proto tcp comment 'administrators' > /dev/null
$ sudo ufw allow 80/tcp comment 'stock page' > /dev/null; sudo ufw allow from 10.20.0.0/16 to any port 53 comment 'names' > /dev/null
$ sudo ufw --force enable; sudo ufw status numbered
Firewall is active and enabled on system startup
Status: active

     To                         Action      From
     --                         ------      ----
[ 1] 22/tcp                     ALLOW IN    10.20.5.0/24               # administrators
[ 2] 80/tcp                     ALLOW IN    Anywhere                   # stock page
[ 3] 53                         ALLOW IN    10.20.0.0/16               # names
[ 4] 80/tcp (v6)                ALLOW IN    Anywhere (v6)              # stock page

$ sudo ufw --force reset > /dev/null; sudo ufw status
Status: inactive
```

| | `ufw` | `nft` from a table |
|---|---|---|
| learned in | ten minutes | a day |
| good for | one server, few doors | many servers, sets, limits, routers |
| safe change from afar | `ufw allow 22` **before** `enable` | our rescue |
| describes itself | `ufw status` | the table with reasons |

**Never both at the same time.** And remember: Docker writes its own rules **past** ufw. A container with `-p 5432:5432` is open to the world, although ufw says "deny". Use `-p 127.0.0.1:5432:5432`.

## Part 7. The page for the auditor

Save this as `ACCESS.md`:

```text
# Access to the stock server

Rule: everything is closed. Open is only what stands in doors.txt, with a reason and for the named network.

| Door | For whom | Why | Second lock |
|---|---|---|---|
| 22 | administrators, 10.20.5.0/24 | looking after the server | only keys, no root, group ssh-people |
| 80 | everybody | stock page | nginx passes on only named addresses |
| 53 | our houses | names | answers only for kfl.example |
| ping | our houses | is it alive? | 20 a second |

Closed on purpose: 5432 (the database listens only on 127.0.0.1), 8000 (test page, switched off).

How do we know? examine.sh, every Monday, from three places. Last result: see the Git log.
How is it changed? One line in doors.txt, somebody else reads it, install-firewall.sh with the rescue.

What this does not do: a stranger who takes over an administrator's laptop comes from the right network with a good key.
Against that: passphrase, screen lock, and the log of the sign-ins. Nobody checks what the server sends OUT.
```

The restart has also cleared our small world. Build it again, put the rules in, and examine it once more for the page:

```console
$ sudo bash world.sh up; sudo ip netns exec server nft -f kfl.nft; sudo bash examine.sh doors.txt 10.20.9.5 | tail -1
the world is open
15 tests, 0 wrong
```

## Part 8. On your own: the router between the departments

KFL moves into a house with four departments. Between them stands **one Linux router**, and everything goes through it. Sorie's wishes:

| From | To | May |
|---|---|---|
| office `10.40.1.0/24` | servers `10.40.9.0/24` | web 80, names 53 |
| warehouse `10.40.2.0/24` | servers | only web 80 |
| guests `10.40.3.0/24` | servers | **nothing** |
| guests, office, warehouse | outside (`41.223.7.0/24`) | everything, but the outside sees only the address of the router |
| outside | everywhere | nothing |
| servers | outside | only port 80 (updates) |
| everybody | the router itself | only names 53; signing in only from the office |

Deliver: `house.sh` (the network in namespaces), `router.nft` (chain `forward`, chain `input`, and NAT), `examine-house.sh` with at least twelve tests, among them forbidden ones, and a page like `ACCESS.md`.

Hints: `iifname` and `oifname` name the cables. The NAT stands in a chain of its own: `type nat hook postrouting priority 100;` with `oifname "out" masquerade`. Plan three to four hours. Draw the network first.

## Hand in

```console
$ rm -f bad.txt first.nft order.nft; printf '%s\n' '# Firewall of the stock server' '' '- `doors.txt`: which doors, for whom, why. The only file that people change' '- `make-rules.sh`: makes the rules for nft from it' '- `examine.sh`: is it true? From three places' '- `install-firewall.sh`: into force, with a rescue' '- `ACCESS.md`: the page for the auditor' '- `world.sh`: the network for the tests' '- `router/`: the router between the departments' > README.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add -A && git commit -qm "Firewall from a table, examiner, rescue" && git ls-files
ACCESS.md
README.md
doors.txt
examine.sh
guessers.nft
install-firewall.sh
kfl.nft
make-rules.sh
world.sh
```

## Common mistakes

| You see | Why | Do |
|---|---|---|
| locked out | policy drop before the SSH rule was there | rescue, part 6. Load everything in one step with `nft -f` |
| the server cannot fetch updates any more | the line `established,related` is missing | first line of the list |
| some programs hang for a minute | they wait for an answer that is dropped | `reject` for your own networks |
| IPv6 is open although IPv4 is closed | `table ip` instead of `table inet` | always `inet` |
| IPv6 stops after a while | the neighbour messages were dropped | the `icmpv6` line |
| after a restart everything is open | the rules were only typed in | `/etc/nftables.conf`, `systemctl enable nftables` |
| a rule has no effect | another one above it decides first | read from above, look at the counters |
| a container can be reached all the same | Docker's own rules | bind to `127.0.0.1` |

## Go deeper

**And outwards?** We control only what comes in. If somebody takes over the web server, he usually fetches his tools from outside. A chain `output` that allows only updates and names makes his life hard. It also makes yours harder, because every new program needs a line. For servers with important data it is worth it.

**Why is a scan not the whole truth?** `nmap` sees what is open **now** and **from here**. A service that starts tomorrow, or a door that is open only for one address, stays invisible. So: the scan **and** the table **and** `ss -ltnp` on the machine itself.

**Drop or reject, the quarrel.** Some say that `drop` hides the machine. It does not: a scan recognises a silent door as "filtered", and that also says that somebody is there. `drop` makes scans slow, `reject` makes your own work quick. That is all.

**The firewall of the cloud.** Every provider has one in front of the machine (security groups). Use it **as well**: it also works when your machine is badly set up. But describe it in the same table, or in a year nobody will know which of the two closes a door.

## Check yourself

1. What does "default deny" mean, and why is the other way worse?
2. Which line lets the answers come back in?
3. A packet fits rule 3 (`drop`) and rule 7 (`accept`). What happens?
4. Why does `make-rules.sh` print nothing if one line is wrong?
5. When `drop`, when `reject`?
6. Your SSH connection breaks off while you change the rules. What happens now?
7. What does `examine.sh` find that `nft list ruleset` does not show you?
8. Which chain counts on a router for packets from the shop to the server?

**Answers.** 1: closed is everything that is not named; otherwise everything that you forgot is open (concept 1). 2: `ct state established,related accept` (concept 2). 3: dropped, the first one decides (part 1). 4: half a rule list is worse than the old one (part 3). 5: strangers, own people (concept 4). 6: after the time has run out, systemd brings the old state back (part 6). 7: what is really open, seen from outside, also with mistakes in thinking (part 4). 8: `forward` (concept 3).

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** A column "until" in `doors.txt`: doors for a visitor that close by themselves. *Hint: `make-rules.sh` leaves out lines whose day has passed; a timer runs it every night.*
- **Medium.** Let `examine.sh` write its result as a table for `ACCESS.md`. *Hint: places as columns, doors as rows.*
- **Hard.** The brake from part 5, for each address on its own. *Hint: `add @meter { ip saddr limit rate over 6/minute }` with a dynamic set. Prove that a guesser does not brake the administrator.*

## Solution of part 8

```console
$ sudo bash world.sh down; mkdir -p router && cd router
the world is gone
```

Save this as `house.sh`:

```bash
#!/usr/bin/env bash
# file: house.sh      Four departments and one router.   Usage: sudo bash house.sh up | down
set -euo pipefail
in_() { ip netns exec "$@"; }
all="office ware guest srv outside rt"
for n in $all; do ip netns pids "$n" 2> /dev/null | xargs -r kill 2> /dev/null || true; ip netns del "$n" 2> /dev/null || true; done
[ "${1:-}" = up ] || { echo "the house is empty"; exit 0; }
for n in $all; do ip netns add "$n"; in_ "$n" ip link set lo up; done
room() {
  ip link add eth0 netns "$1" type veth peer name "$2" netns rt
  in_ "$1" ip addr add "$3.10/24" dev eth0; in_ "$1" ip link set eth0 up
  in_ rt ip addr add "$3.1/24" dev "$2"; in_ rt ip link set "$2" up
}
room office office 10.40.1; room ware ware 10.40.2; room guest guest 10.40.3; room srv srv 10.40.9; room outside out 41.223.7
for n in office ware guest srv; do in_ $n ip route add default via "$(in_ $n ip -br -4 addr show eth0 | awk '{print $3}' | cut -d. -f1-3).1"; done
in_ rt sysctl -qw net.ipv4.ip_forward=1                 # the outside gets NO route to 10.40...: like the real internet
serve() { in_ "$1" setsid python3 -c '
import http.server, sys
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(s): s.send_response(200); s.end_headers(); s.wfile.write(("you are " + s.client_address[0] + "\n").encode())
    def log_message(s, *a): pass
http.server.ThreadingHTTPServer(("0.0.0.0", int(sys.argv[1])), H).serve_forever()' "$2" < /dev/null > /dev/null 2>&1 & }
for p in 80 53 22 5432; do serve srv $p; done
for p in 80 443; do serve outside $p; done
for p in 53 22; do serve rt $p; done
in_ rt nft -f "$(dirname "$(readlink -f "$0")")/router.nft"
sleep 3; echo "the house is open"
```

Save this as `router.nft`:

```text
# file: router.nft      What may go from room to room. Everything else: no.
table inet house
delete table inet house
table inet house {
  chain forward {
    type filter hook forward priority 0; policy drop;
    ct state established,related accept
    ct state invalid drop
    iifname "office" oifname "srv" tcp dport { 53, 80 } accept comment "office: web and names"
    iifname "office" oifname "srv" udp dport 53 accept comment "office: names"
    iifname "ware" oifname "srv" tcp dport 80 accept comment "warehouse: web only"
    iifname { "office", "ware", "guest" } oifname "out" accept comment "everybody may go out"
    iifname "srv" oifname "out" tcp dport 80 accept comment "servers: updates only"
    iifname { "office", "ware", "guest", "srv" } counter reject
    counter drop
  }
  chain input {
    type filter hook input priority 0; policy drop;
    ct state established,related accept
    iif lo accept
    iifname { "office", "ware", "guest", "srv" } meta l4proto { tcp, udp } th dport 53 accept comment "names for all rooms"
    iifname "office" tcp dport 22 accept comment "looking after the router"
    iifname { "office", "ware", "guest", "srv" } icmp type echo-request accept
    iifname { "office", "ware", "guest", "srv" } counter reject
    counter drop
  }
  chain nat {
    type nat hook postrouting priority 100;
    oifname "out" masquerade comment "outside sees only the router"
  }
}
```

Save this as `examine-house.sh`:

```bash
#!/usr/bin/env bash
# file: examine-house.sh      Every wish of the table is a test, the forbidden ones too.
bad=0 n=0
t() {  # WANT FROM ADDRESS PORT TEXT
  local got=no; n=$((n + 1))
  if ip netns exec "$2" curl -s --max-time 2 "http://$3:$4/" > /tmp/answer 2> /dev/null; then got=yes; fi
  if [ "$got" = "$1" ]; then echo "good   $5"; else echo "WRONG  $5 (is $got)"; bad=$((bad + 1)); fi
}
S=10.40.9.10 O=41.223.7.10
t yes office  $S 80 "office reads the page";            t yes office $S 53 "office asks for names"
t no  office  $S 5432 "office does not reach the database"
t yes ware    $S 80 "warehouse reads the page";         t no  ware   $S 53 "warehouse asks for no names there"
t no  guest   $S 80 "guests do not reach the servers";  t no  guest  $S 22 "guests do not sign in"
t no  guest   10.40.1.10 80 "guests do not reach the office"
t yes guest   $O 443 "guests may go out";               t yes office $O 80 "the office may go out"
grep -x "you are 41.223.7.1" /tmp/answer > /dev/null && echo "good   outside sees only the router" || { echo "WRONG  outside sees $(cat /tmp/answer)"; bad=$((bad + 1)); }
t yes srv     $O 80 "servers fetch updates";            t no  srv    $O 443 "servers go nowhere else"
t yes office  10.40.1.1 22 "the office signs in to the router"; t no guest 10.40.3.1 22 "guests do not"
t yes guest   10.40.3.1 53 "guests get names";          t no  outside 41.223.7.1 53 "the outside gets none"
echo "----"; echo "$((n + 1)) tests, $bad wrong"; [ $bad = 0 ]
```

```console
$ shellcheck -e SC2015 house.sh examine-house.sh && sudo bash house.sh up && sudo bash examine-house.sh
the house is open
good   office reads the page
good   office asks for names
good   office does not reach the database
good   warehouse reads the page
good   warehouse asks for no names there
good   guests do not reach the servers
good   guests do not sign in
good   guests do not reach the office
good   guests may go out
good   the office may go out
good   outside sees only the router
good   servers fetch updates
good   servers go nowhere else
good   the office signs in to the router
good   guests do not
good   guests get names
good   the outside gets none
----
17 tests, 0 wrong
$ sudo ip netns exec guest curl -s --max-time 2 http://10.40.9.10/ || echo "status $?"; sudo ip netns exec guest curl -s --max-time 2 http://10.40.1.1:22/ || echo "status $?"
status 7
status 7
$ sudo ip netns exec rt nft list chain inet house forward | grep -E 'reject|drop$' | sed 's/^[[:space:]]*//'
ct state invalid drop
iifname { "srv", "ware", "guest", "office" } counter packets 7 bytes 420 reject
counter packets 0 bytes 0 drop
```

**A hole that many overlook:** the guest asks for the address of the router **in the office street**, `10.40.1.1`. That is not `forward` but `input`, because the router itself is meant. Because our `input` asks for the cable (`iifname`) and not for the address, it is closed. Did yours stand the test?

```console
$ sudo bash house.sh down; cd ..; git add -A && git commit -qm "Router between four departments, with 17 tests" && git log --oneline | cat
the house is empty
e12d2f6 Router between four departments, with 17 tests
136b326 Firewall from a table, examiner, rescue
```

**Compare with yours:** Is there a test for each wish, and for each **forbidden** thing? Does the outside see only the router? Do your own people get an answer at once (`status 7`), or do they wait (`status 28`)?

## Quick reference

| I want | Command |
|---|---|
| see all rules, with numbers | `sudo nft -a list ruleset` |
| only check a file | `sudo nft -c -f FILE` |
| put into force, in one step | `sudo nft -f FILE` |
| permanent | `/etc/nftables.conf`, `systemctl enable nftables` |
| simple | `sudo ufw allow from NET to any port 22 proto tcp`, `sudo ufw enable` |
| what is open, from outside | `nmap -Pn -p- ADDRESS` |
| what listens, from inside | `sudo ss -ltnup` |
| rescue | `sudo systemd-run --on-active=120 --unit=kfl-rescue nft -f OLD` |
| closed doors in the log | `journalctl -k -g kfl-closed` |

## Workplace note

Firewalls are seldom broken by attackers. They are worn out by colleagues: "open this for me quickly, I need it until Friday". Three years later the list has four hundred lines, and nobody dares to delete one. The column "why" and the examiner on Monday are the cure. When you take over a firewall, first add a counter to every rule, wait a month, and then ask about everything that shows 0. You will be surprised how much may go, and the company will be safer, although you have only **removed** something.
