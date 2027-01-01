---
id: m1-net-config
lang: en
title: "Network configuration and diagnosis"
minutes: 480
outcomes:
  - "Read and set address, mask, gateway and name server of a Linux machine, by hand and permanently."
  - "Follow a packet from one machine to another, and see it with your own eyes."
  - "Build a small company network inside one machine: a shop, a router, a server."
  - "Find eight different network faults, always by the same way, from below to above."
  - "Build a finished tool that says in plain words where the connection ends."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** "The internet is down"

Three times this week I got the message "the internet is down". On Monday a cable was out. On Tuesday the stock service listened on the wrong address. On Thursday it was the name server. Three completely different things, and each time somebody restarted the router, the server and his own computer, one after the other, until it worked again, or until he gave up.

A network is not weather. It is a chain, and one link of it is broken. Whoever goes along the chain from one end finds the broken link, every time. I want you to be able to do that calmly while people are standing behind you. And I want a tool that does the walk for everybody else.

## Before you begin

You need the chapters before this one. If you know the course about networks, much here will be familiar; now you do it from the side of the server. Work in six sittings of about eighty minutes.

You will break networks on purpose. **Not your own:** you build one inside your machine, and it cannot harm anybody.

```console
$ mkdir -p ~/lil/linux/w06/net && cd ~/lil/linux/w06/net
$ sudo apt-get update > /dev/null; sudo apt-get install -y iproute2 iputils-ping dnsutils dnsmasq-base netcat-openbsd tcpdump traceroute nftables curl > /dev/null 2>&1; echo "status $?"
status 0
```

## Concept

### 1. Sending a letter

You want to send a letter to a house in another town. What do you need?

| For the letter | On the machine | Without it |
|---|---|---|
| a street that leads to your house | **link**: cable, Wi-Fi, `UP` | nothing leaves |
| your own address, for the answer | **IP address**, `10.20.1.10` | nobody can answer |
| the border of your own town: what do I carry there myself? | **mask**, `/24` | you look for neighbours in the wrong place |
| the post office for everything else | **gateway**, `10.20.1.1` | only the own town can be reached |
| the telephone book: which number has this name? | **name server**, DNS | numbers work, names do not |
| the right door in the house | **port**, 80 | "nobody is at home here" |
| somebody behind the door who opens | **service** | the same |

Seven links. "The internet is down" means: one of the seven is broken. The seven questions of this lesson go through them **from top to bottom**.

### 2. The mask, once and for all

`10.20.1.10/24` means: the first 24 bits (three of the four numbers) are the **town**, the rest is the **house**.

| Address | Town | From | To | Houses |
|---|---|---|---|---|
| `10.20.1.10/24` | `10.20.1.0` | `.1` | `.254` | 254 |
| `10.20.1.10/16` | `10.20.0.0` | `10.20.0.1` | `10.20.255.254` | 65,534 |
| `10.20.1.10/30` | `10.20.1.8` | `.9` | `.10` | 2 |

Is the target in my town? Then the machine asks into the street: "Who has 10.20.1.7?" (that is called ARP). Is it not? Then it gives the packet to the gateway. **That is the only decision that your machine makes.**

### 3. There and back

An answer needs a way, too. Beginners look only at the way there. If the server does not know the way back, the letter arrives, the answer is written, and it is thrown away. You see the same as if nobody were there. So always ask: **does the other side know the way to me?**

### 4. Three kinds of "no"

| You see | It means | Look here |
|---|---|---|
| nothing, for a long time (`timed out`) | the packet or the answer was lost, or a firewall swallowed it | way, way back, firewall |
| at once: `Connection refused` | **the machine is there** and says: nobody behind this door | service, port, address on which it listens |
| at once: `No route to host`, `unreachable` | somebody on the way says: I do not know how | route, neighbour, gateway |

Learn this table by heart. It saves you half of all searches. **"Refused" is good news:** the whole chain up to the machine is healthy.

## Watch it done

The shop cannot reach the stock server. Sorie does not touch anything yet. He asks seven questions, from below to above. We first build the network in which he does it.

Save this as `office.sh`:

```bash
#!/usr/bin/env bash
# file: office.sh
# A small company network inside one machine:
#
#   shop 10.20.1.10 ---- 10.20.1.1 router 10.20.9.1 ---- 10.20.9.5 server (names, web page on port 80)
#
# Usage: sudo bash office.sh up | down | break NUMBER | repair
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
in_() { ip netns exec "$@"; }                       # do something in one of the three machines
down() {
  for n in shop router server; do
    ip netns pids "$n" 2> /dev/null | xargs -r kill 2> /dev/null || true
    ip netns del "$n" 2> /dev/null || true
    rm -rf "/etc/netns/$n"
  done
  rm -rf /run/kfl-office
}
up() {
  down
  mkdir -p /run/kfl-office/web
  for n in shop router server; do ip netns add "$n"; in_ "$n" ip link set lo up; done
  # Two cables. Each has two ends.
  ip link add eth0 netns shop type veth peer name shops netns router
  ip link add eth0 netns server type veth peer name servers netns router
  in_ shop   ip addr add 10.20.1.10/24 dev eth0;    in_ shop ip link set eth0 up
  in_ router ip addr add 10.20.1.1/24 dev shops;    in_ router ip link set shops up
  in_ router ip addr add 10.20.9.1/24 dev servers;  in_ router ip link set servers up
  in_ server ip addr add 10.20.9.5/24 dev eth0;     in_ server ip link set eth0 up
  in_ shop   ip route add default via 10.20.1.1
  in_ server ip route add default via 10.20.9.1
  in_ router sysctl -qw net.ipv4.ip_forward=1       # this makes it a router: it passes on what is not for itself
  mkdir -p /etc/netns/shop /etc/netns/server
  echo "nameserver 10.20.9.5" | tee /etc/netns/shop/resolv.conf > /etc/netns/server/resolv.conf
  in_ server dnsmasq --no-resolv --no-hosts --local=/kfl.example/ --listen-address=10.20.9.5 --bind-interfaces --pid-file=/run/kfl-office/dns.pid \
      --host-record=stock.kfl.example,10.20.9.5 --host-record=router.kfl.example,10.20.9.1 --user=root
  echo "the stock service answers" > /run/kfl-office/web/index.html
  web 10.20.9.5
}
web() {                                              # (re)start the web page on this address
  if [ -f /run/kfl-office/web.pid ]; then kill "$(cat /run/kfl-office/web.pid)" 2> /dev/null || true; sleep 0.5; fi
  in_ server bash -c 'python3 -m http.server 80 --bind "$1" --directory /run/kfl-office/web < /dev/null > /dev/null 2>&1 & echo $! > /run/kfl-office/web.pid' - "$1"
  sleep 2
}
case ${1:-} in
  up|repair) up; echo "the office is open" ;;
  down) down; echo "the office is closed" ;;
  break) if [ -f faults.sh ]; then . ./faults.sh; fault "${2:?number}"; else echo "faults.sh comes in part D" >&2; exit 2; fi ;;
  *) sed -n '3,7s/^# \{0,1\}//p' "$0"; exit 2 ;;
esac
```

```console
$ sudo bash office.sh up
the office is open
$ alias shop='sudo ip netns exec shop'; alias router='sudo ip netns exec router'; alias server='sudo ip netns exec server'
```

**What is that?** A **network namespace** is a part of your machine that has its own cables, addresses and routes, and sees nothing of the rest. Containers are built on it. For us each one is a complete computer. With `shop COMMAND` you sit in the shop, with `server COMMAND` in front of the server.

Sorie sits in the shop and asks:

```console
$ shop ip -br link
lo               UNKNOWN        00:00:00:00:00:00 <LOOPBACK,UP,LOWER_UP>
eth0@if2         UP             fa:70:c5:0f:09:1b <BROADCAST,MULTICAST,UP,LOWER_UP>
$ shop ip -br addr
lo               UNKNOWN        127.0.0.1/8 ::1/128
eth0@if2         UP             10.20.1.10/24 fe80::f870:c5ff:fe0f:91b/64
$ shop ip route
default via 10.20.1.1 dev eth0
10.20.1.0/24 dev eth0 proto kernel scope link src 10.20.1.10
$ shop ping -c 2 10.20.1.1 | tail -3
--- 10.20.1.1 ping statistics ---
2 packets transmitted, 2 received, 0% packet loss, time 1002ms
rtt min/avg/max/mdev = 0.344/3.038/5.732/2.694 ms
$ shop ping -c 2 10.20.9.5 | tail -3
--- 10.20.9.5 ping statistics ---
2 packets transmitted, 2 received, 0% packet loss, time 1003ms
rtt min/avg/max/mdev = 0.860/1.125/1.390/0.265 ms
$ shop dig +short stock.kfl.example
10.20.9.5
$ shop nc -zv stock.kfl.example 80
Connection to stock.kfl.example (10.20.9.5) 80 port [tcp/http] succeeded!
$ shop curl -s http://stock.kfl.example/
the stock service answers
```

"One: is the cable in? `UP`. Two: do I have an address? Three: do I know the post office? `default via`. Four: does the post office answer? Five: does the server answer? Six: does the telephone book work? Seven: is the door open, and does somebody answer? Seven times yes. So here nothing is broken. If one of them says no, **I stop there.** The broken link is that one, and not the ones after it."

## Lab

### Part A. Your own machine (sitting 1)

**A1. The tool of today is `ip`.** On old web pages you find `ifconfig` and `route`. They are no longer installed.

```console
$ ip -br link; ip -br addr
lo               UNKNOWN        00:00:00:00:00:00 <LOOPBACK,UP,LOWER_UP>
ens3             UP             52:54:00:12:34:56 <BROADCAST,MULTICAST,UP,LOWER_UP>
lo               UNKNOWN        127.0.0.1/8 ::1/128
ens3             UP             10.0.2.15/24 metric 1024 fec0::5054:ff:fe12:3456/64 fe80::5054:ff:fe12:3456/64
$ ip route
default via 10.0.2.2 dev ens3 proto dhcp src 10.0.2.15 metric 1024
10.0.2.0/24 dev ens3 proto kernel scope link src 10.0.2.15 metric 1024
10.0.2.2 dev ens3 proto dhcp scope link src 10.0.2.15 metric 1024
10.0.2.3 dev ens3 proto dhcp scope link src 10.0.2.15 metric 1024
$ ip route get 1.1.1.1
1.1.1.1 via 10.0.2.2 dev ens3 src 10.0.2.15 uid 1000
    cache
$ cat /etc/resolv.conf | grep -v '^#'
nameserver 203.0.113.53
nameserver 10.255.255.53
options timeout:2 attempts:3
```

| Command | Question |
|---|---|
| `ip -br link` | which cables, and is there a signal (`UP`)? |
| `ip -br addr` | which addresses do I have? |
| `ip route` | what do I carry myself, and who is the gateway? |
| `ip route get ADDRESS` | **which way would a packet to this address take?** The best question of all |
| `ip neigh` | whom do I know in my street? |

`lo` is the machine itself, `127.0.0.1`. What listens only there cannot be reached from outside.

On an ordinary Ubuntu you will find `nameserver 127.0.0.53` in `/etc/resolv.conf`. That is a small helper on your own machine, `systemd-resolved`. It knows the real name servers: `resolvectl status`.

**A2. Who listens?**

```console
$ sudo ss -ltnp
State     Recv-Q    Send-Q       Local Address:Port       Peer Address:Port    Process
LISTEN    0         4096                     *:22                    *:*        users:(("systemd",pid=1,fd=103))
$ server ss -ltn
State     Recv-Q    Send-Q       Local Address:Port       Peer Address:Port    Process
LISTEN    0         32               10.20.9.5:53              0.0.0.0:*
LISTEN    0         5                10.20.9.5:80              0.0.0.0:*
```

| Column | Says |
|---|---|
| `Local Address:Port` | **on which address** and which door. `0.0.0.0:80` or `*:80`: on all. `127.0.0.1:80`: only for itself |
| `Process` | who it is |

`-l` listening, `-t` TCP, `-n` numbers and not names, `-p` programs (needs `sudo`), `-u` for UDP.

**A3. Names.**

```console
$ shop dig stock.kfl.example | grep -vE '^;|^$'
stock.kfl.example.      0       IN      A       10.20.9.5
$ shop dig +short nonsense.kfl.example; shop dig nonsense.kfl.example | grep -oE 'status: [A-Z]+'
status: NXDOMAIN
$ shop dig @10.20.9.9 +time=1 +tries=1 stock.kfl.example | grep -E 'timed out|no servers'
;; communications error to 10.20.9.9#53: timed out
;; no servers could be reached
```

Two kinds of "no" here as well: `NXDOMAIN` means the telephone book is there and does not know the name. `timed out` means there is no telephone book. The `@` asks a certain name server.

**A4. The order in which a name is looked up.**

```console
$ grep ^hosts /etc/nsswitch.conf; getent hosts localhost
hosts:          files dns
::1             localhost ip6-localhost
```

First `files`, that is `/etc/hosts`, and then `dns`. `dig` asks **only** the name server, `getent` goes the way that programs go. If the two give different answers, look into `/etc/hosts`.

**Try it yourself, round 1.**

1. Which way does a packet from your machine to `10.20.9.5` take? (Careful: from **your** machine, not from the shop.)
2. Sit in the server. Who is its gateway, and whom does it know in its street?
3. Which programs on your machine can be reached from outside?

**Answers.**

```console
$ ip route get 10.20.9.5
10.20.9.5 via 10.0.2.2 dev ens3 src 10.0.2.15 uid 1000
    cache
$ server ip route; server ip neigh
default via 10.20.9.1 dev eth0
10.20.9.0/24 dev eth0 proto kernel scope link src 10.20.9.5
10.20.9.1 dev eth0 lladdr ee:d4:88:c3:f3:7e REACHABLE
$ sudo ss -Hltn | awk '{print $4}' | grep -vE '^(127\.|\[::1\])' | sort -u
*:22
```

1: to **your** gateway, out into the world! Your machine knows nothing of the office. The two are really separated.

### Part B. Look at a packet (sitting 2)

**B1. The post on the way.** `tcpdump` prints each packet that goes through a cable. We listen at the router while the shop asks:

```console
$ (sudo ip netns exec router timeout 6 tcpdump -ni shops -c 8 'icmp or arp' 2>/dev/null) & sleep 2; shop ping -c 2 10.20.9.5 > /dev/null; wait
[1] 1333
17:44:26.984733 IP 10.20.1.1 > 10.20.1.10: ICMP host 10.20.9.9 unreachable, length 94
17:44:28.510955 IP 10.20.1.10 > 10.20.9.5: ICMP echo request, id 1349, seq 1, length 64
17:44:28.511367 IP 10.20.9.5 > 10.20.1.10: ICMP echo reply, id 1349, seq 1, length 64
17:44:29.513359 IP 10.20.1.10 > 10.20.9.5: ICMP echo request, id 1349, seq 2, length 64
17:44:29.513778 IP 10.20.9.5 > 10.20.1.10: ICMP echo reply, id 1349, seq 2, length 64

[1]+  Exit 124                ( sudo ip netns exec router timeout 6 tcpdump -ni shops -c 8 'icmp or arp' 2> /dev/null )
```

`echo request` goes there, `echo reply` comes back. If you see only requests, the way **back** is broken, or the target is silent. Perhaps you also see `ARP, Request who-has`: the question into the street.

**B2. Which address goes where?** The router changes the envelope at each street, but never the address:

```console
$ (sudo ip netns exec router timeout 6 tcpdump -eni servers -c 2 icmp 2>/dev/null | cut -c1-140) & sleep 2; shop ping -c 1 10.20.9.5 > /dev/null; wait
[1] 1350
17:44:34.910245 ee:d4:88:c3:f3:7e > f6:ef:7e:61:a0:3f, ethertype IPv4 (0x0800), length 98: 10.20.1.10 > 10.20.9.5: ICMP echo request, id 135
17:44:34.910435 f6:ef:7e:61:a0:3f > ee:d4:88:c3:f3:7e, ethertype IPv4 (0x0800), length 98: 10.20.9.5 > 10.20.1.10: ICMP echo reply, id 1359,
[1]+  Done                    ( sudo ip netns exec router timeout 6 tcpdump -eni servers -c 2 icmp 2> /dev/null | cut -c1-140 )
$ shop ip -br link show eth0; router ip -br link show servers
eth0@if2         UP             fa:70:c5:0f:09:1b <BROADCAST,MULTICAST,UP,LOWER_UP>
servers@if2      UP             ee:d4:88:c3:f3:7e <BROADCAST,MULTICAST,UP,LOWER_UP>
```

With `-e` you see the **MAC addresses**, the numbers of the network cards. They hold only for one street. The sender's MAC is the one of the router, and the sender's IP is still the shop's.

**B3. A conversation over TCP.** Before the first letter is spoken, both shake hands:

```console
$ (sudo ip netns exec server timeout 6 tcpdump -ni eth0 -c 6 'tcp port 80' 2>/dev/null | cut -c1-120) & sleep 2; shop curl -s http://10.20.9.5/ > /dev/null; wait
[1] 1366
17:44:38.078590 IP 10.20.1.10.49158 > 10.20.9.5.80: Flags [S], seq 3801860252, win 32120, options [mss 1460,sackOK,TS va
17:44:38.078757 IP 10.20.9.5.80 > 10.20.1.10.49158: Flags [S.], seq 912067776, ack 3801860253, win 31856, options [mss 1
17:44:38.078986 IP 10.20.1.10.49158 > 10.20.9.5.80: Flags [.], ack 1, win 251, options [nop,nop,TS val 3721823309 ecr 31
17:44:38.083984 IP 10.20.1.10.49158 > 10.20.9.5.80: Flags [P.], seq 1:73, ack 1, win 251, options [nop,nop,TS val 372182
17:44:38.084088 IP 10.20.9.5.80 > 10.20.1.10.49158: Flags [.], ack 73, win 249, options [nop,nop,TS val 3117687780 ecr 3
17:44:38.091155 IP 10.20.9.5.80 > 10.20.1.10.49158: Flags [P.], seq 1:186, ack 73, win 249, options [nop,nop,TS val 3117
[1]+  Done                    ( sudo ip netns exec server timeout 6 tcpdump -ni eth0 -c 6 'tcp port 80' 2> /dev/null | cut -c1-120 )
```

| Letters | Says |
|---|---|
| `[S]` | "may I?" (SYN) |
| `[S.]` | "yes, and may I?" (SYN, ACK) |
| `[.]` | "yes" (ACK) |
| `[P.]` | here are data |
| `[F.]` | "I have finished" |
| `[R]`, `[R.]` | "**no!**" This is the `Connection refused` |

**B4. The stations on the way.**

```console
$ shop traceroute -n 10.20.9.5
traceroute to 10.20.9.5 (10.20.9.5), 30 hops max, 60 byte packets
 1  10.20.1.1  0.798 ms  0.173 ms  0.217 ms
 2  10.20.9.5  0.249 ms  0.284 ms  0.107 ms
```

Two stations: the router, the server. With a real address on the internet it is ten to twenty. Stars (`* * *`) mean only that this station does not answer such questions. The way may be all right.

**Try it yourself, round 2.** Ask for port 81 on the server, on which nobody listens, and look at the packets. What do you expect? Look first, then read on.

**Answer.**

```console
$ (sudo ip netns exec server timeout 6 tcpdump -ni eth0 -c 2 'tcp port 81' 2>/dev/null | cut -c1-110) & sleep 2; shop nc -zv -w 2 10.20.9.5 81; wait
[1] 1380
nc: connect to 10.20.9.5 port 81 (tcp) failed: Connection refused
17:44:42.020758 IP 10.20.1.10.55962 > 10.20.9.5.81: Flags [S], seq 2421231403, win 32120, options [mss 1460,sa
17:44:42.021368 IP 10.20.9.5.81 > 10.20.1.10.55962: Flags [R.], seq 0, ack 2421231404, win 0, length 0
[1]+  Done                    ( sudo ip netns exec server timeout 6 tcpdump -ni eth0 -c 2 'tcp port 81' 2> /dev/null | cut -c1-110 )
```

`[S]`, and at once `[R.]`. The server itself answered: nobody lives here.

*A good place to stop.*

### Part C. Set it, by hand and for ever (sitting 3)

**C1. By hand.** We give the shop a second address, as if it moved. It holds until the next restart:

```console
$ shop ip addr add 10.20.1.77/24 dev eth0; shop ip -br addr show eth0
eth0@if2         UP             10.20.1.10/24 10.20.1.77/24 fe80::f870:c5ff:fe0f:91b/64
$ shop ip addr del 10.20.1.77/24 dev eth0
$ shop ip route del default; shop ping -c 1 10.20.9.5   # fails
ping: connect: Network is unreachable
$ shop ip route add default via 10.20.1.1; shop ping -c 1 10.20.9.5 | tail -2 | head -1
1 packets transmitted, 1 received, 0% packet loss, time 0ms
```

This is how you **try** something. If you make a mistake, a restart brings the old state back.

**C2. For ever: netplan.** Ubuntu servers describe their network in `/etc/netplan/*.yaml`. A complete example for a server with a fixed address:

```yaml
network:
  version: 2
  ethernets:
    ens18:
      dhcp4: false
      addresses: [10.20.9.5/24]
      routes:
        - to: default
          via: 10.20.9.1
      nameservers:
        addresses: [10.20.9.2, 1.1.1.1]
        search: [kfl.example]
```

| Line | Is |
|---|---|
| `ens18` | the name of the card, from `ip -br link` |
| `dhcp4: false` | do not ask for an address, we give one. `true` is right for most other machines |
| `addresses` | **with the mask**. Without `/24` it means `/32`: a town with one house |
| `routes` | the gateway |
| `nameservers` | always two, so that one may fail |

It is YAML: two spaces for each step, never a tab. We test it on a card that nobody needs, a `dummy`:

```console
$ printf '%s\n' 'network:' '  version: 2' '  dummy-devices:' '    kfltest0:' '      addresses: [10.20.77.5/24]' '      routes:' '        - to: 10.99.0.0/16' '          via: 10.20.77.1' | sudo tee /etc/netplan/90-kfltest.yaml > /dev/null
$ sudo chmod 600 /etc/netplan/90-kfltest.yaml; sudo netplan generate && echo "netplan understands it"
netplan understands it
$ sudo ls /run/systemd/network/ | grep kfl; sudo networkctl reload; sleep 3; ip -br addr show kfltest0; ip route | grep 10.99
10-netplan-kfltest0.netdev
10-netplan-kfltest0.network
kfltest0         UNKNOWN        10.20.77.5/24 fe80::e80d:b6ff:fe23:f8b0/64
10.99.0.0/16 via 10.20.77.1 dev kfltest0 proto static
```

`generate` only checks and translates. On a real server you then use **one** command and no other:

> `sudo netplan try`: puts it into force and asks. If you do not answer within two minutes, because you have locked yourself out, **the old state comes back by itself.**

`netplan apply` does not ask. If you make a mistake with it over SSH, you drive to Makeni.

```console
$ sudo ip link del kfltest0; sudo rm /etc/netplan/90-kfltest.yaml; sudo netplan generate; sudo networkctl reload
```

**C3. Break it and repair it: a typing mistake.**

```console
$ printf '%s\n' 'network:' '  version: 2' '  dummy-devices:' '    kfltest0:' '      addresses: [10.20.77.5]' | sudo tee /etc/netplan/90-kfltest.yaml > /dev/null; sudo chmod 600 /etc/netplan/90-kfltest.yaml
$ sudo netplan generate   # fails
/etc/netplan/90-kfltest.yaml:5:18: Error in network definition: address '10.20.77.5' is missing /prefixlength
      addresses: [10.20.77.5]
                 ^
$ sudo rm /etc/netplan/90-kfltest.yaml; sudo netplan generate && echo "clean again"
clean again
```

It names the file, the line and the reason: the mask is missing.

**C4. The name of the machine, and names without DNS.**

```console
$ hostnamectl --static; grep "$(hostname)" /etc/hosts
kfl-lab01
127.0.1.1 kfl-lab01
```

`sudo hostnamectl set-hostname NAME` changes it. Change it in `/etc/hosts` as well, otherwise `sudo` waits for some seconds each time.

**Try it yourself, round 3.** Open a second shop, `shop2`, with the address `10.20.2.10/24` on a new cable to the router (`10.20.2.1`). It must reach the page of the server by its **name**. Which part must also change on the server's side? Think about the way back first.

**One good answer:**

```console
$ sudo ip netns add shop2; sudo ip link add eth0 netns shop2 type veth peer name shops2 netns router
$ alias shop2='sudo ip netns exec shop2'
$ shop2 ip link set lo up; shop2 ip addr add 10.20.2.10/24 dev eth0; shop2 ip link set eth0 up
$ router ip addr add 10.20.2.1/24 dev shops2; router ip link set shops2 up; shop2 ip route add default via 10.20.2.1
$ sudo mkdir -p /etc/netns/shop2; echo "nameserver 10.20.9.5" | sudo tee /etc/netns/shop2/resolv.conf > /dev/null
$ shop2 curl -s --max-time 5 http://stock.kfl.example/
the stock service answers
$ sudo ip netns del shop2; sudo rm -r /etc/netns/shop2
```

Nothing must change on the server. It gives every answer to its gateway, and the router knows the new street, because it lives in it.

### Part D. Eight faults (sittings 4 and 5)

Here are the faults that you will meet in your working life. Save the file, **and do not read it closely**.

Save this as `faults.sh`:

```bash
# file: faults.sh
# Eight faults for office.sh. Do not read this. Find them.
fault() {
  case $1 in
    1) in_ shop ip link set eth0 down ;;
    2) in_ shop ip addr flush dev eth0; in_ shop ip addr add 10.20.1.10/30 dev eth0; in_ shop ip route add default via 10.20.1.1 onlink dev eth0
       in_ shop ip neigh flush all; in_ router ip addr flush dev shops; in_ router ip addr add 10.20.1.129/24 dev shops ;;
    3) in_ shop ip route del default ;;
    4) in_ router sysctl -qw net.ipv4.ip_forward=0 ;;
    5) in_ server ip route del default ;;
    6) web 127.0.0.1 ;;
    7) in_ router nft 'add table ip f; add chain ip f passing { type filter hook forward priority 0; }; add rule ip f passing tcp dport 80 drop' ;;
    8) kill "$(cat /run/kfl-office/dns.pid)" ;;
    *) echo "1 to 8" >&2; exit 2 ;;
  esac
  echo "somebody rings: the stock page does not work"
}
```

**The way, always the same.** Copy it onto a piece of paper:

| | Question | Command in the shop | If no |
|---|---|---|---|
| 1 | is the cable in? | `ip -br link` | cable, switch, `ip link set ... up` |
| 2 | do I have the right address and mask? | `ip -br addr` | netplan, DHCP |
| 3 | do I know the gateway? | `ip route` | netplan |
| 4 | does the gateway answer? | `ping GATEWAY`, `ip neigh` | address, mask, router |
| 5 | does the target answer? | `ping TARGET`, `traceroute` | router, way back |
| 6 | does the name work? | `dig NAME` | name server |
| 7 | is the door open? | `nc -zv TARGET PORT` | service, its address, firewall |

For each number: `sudo bash office.sh break 1`, walk the way, **write down your finding in one sentence**, then compare, then `sudo bash office.sh repair`. Do at least four alone before you read on.

**Fault 1.**

```console
$ sudo bash office.sh break 1
somebody rings: the stock page does not work
$ shop ip -br link; shop ping -c 1 -W 1 10.20.1.1   # fails
lo               UNKNOWN        00:00:00:00:00:00 <LOOPBACK,UP,LOWER_UP>
eth0@if2         DOWN           fa:70:c5:0f:09:1b <BROADCAST,MULTICAST>
ping: connect: Network is unreachable
$ sudo bash office.sh repair > /dev/null
```

Question 1: `DOWN`. "Network is unreachable" comes from your own machine: without a cable there is no way at all.

**Fault 2.**

```console
$ sudo bash office.sh break 2
somebody rings: the stock page does not work
$ shop ip -br link show eth0; shop ip -br addr show eth0; shop ip route
eth0@if2         UP             1a:9b:21:e2:b6:20 <BROADCAST,MULTICAST,UP,LOWER_UP>
eth0@if2         UP             10.20.1.10/30
default via 10.20.1.1 dev eth0 onlink
10.20.1.8/30 dev eth0 proto kernel scope link src 10.20.1.10
$ shop ping -c 1 -W 1 10.20.1.1; shop ip neigh
PING 10.20.1.1 (10.20.1.1) 56(84) bytes of data.

--- 10.20.1.1 ping statistics ---
1 packets transmitted, 0 received, 100% packet loss, time 1ms

10.20.1.1 dev eth0 INCOMPLETE
$ router ip -br addr show shops
shops@if2        UP             10.20.1.129/24
$ sudo bash office.sh repair > /dev/null
```

The cable is good, an address is there, and yet the gateway is silent. `ip neigh` says `FAILED` or `INCOMPLETE`: "I called into the street, and nobody answered." So the shop and the router are not in the same town: here somebody gave the router another number (`.129`), and the shop has the wrong mask (`/30`). Compare **both** ends.

**Fault 3.**

```console
$ sudo bash office.sh break 3
somebody rings: the stock page does not work
$ shop ping -c 1 -W 1 10.20.1.1 | tail -2 | head -1; shop ping -c 1 -W 1 10.20.9.5   # fails
1 packets transmitted, 1 received, 0% packet loss, time 1ms
ping: connect: Network is unreachable
$ shop ip route; sudo bash office.sh repair > /dev/null
10.20.1.0/24 dev eth0 proto kernel scope link src 10.20.1.10
```

In the own street everything works, nothing beyond it. `ip route` has no line `default`.

**Fault 4 and fault 5** look exactly the same from the shop:

```console
$ sudo bash office.sh break 4; shop ping -c 1 -W 1 10.20.9.5 | tail -2 | head -1; sudo bash office.sh repair > /dev/null
somebody rings: the stock page does not work
1 packets transmitted, 0 received, 100% packet loss, time 1ms
$ sudo bash office.sh break 5; shop ping -c 1 -W 1 10.20.9.5 | tail -2 | head -1
somebody rings: the stock page does not work
1 packets transmitted, 0 received, 100% packet loss, time 0ms
```

The gateway answers, the server does not. Is the way there broken or the way back? **You cannot see that from the shop.** You must listen at the server:

```console
$ (sudo ip netns exec server timeout 5 tcpdump -ni eth0 -c 2 icmp 2>/dev/null) & sleep 2; shop ping -c 2 -W 1 10.20.9.5 > /dev/null; wait
[1] 1916
17:45:54.338239 IP 10.20.1.10 > 10.20.9.5: ICMP echo request, id 1923, seq 1, length 64
17:45:55.367344 IP 10.20.1.10 > 10.20.9.5: ICMP echo request, id 1923, seq 2, length 64
[1]+  Done                    ( sudo ip netns exec server timeout 5 tcpdump -ni eth0 -c 2 icmp 2> /dev/null )
$ server ip route; server ping -c 1 10.20.1.10   # fails
10.20.9.0/24 dev eth0 proto kernel scope link src 10.20.9.5
ping: connect: Network is unreachable
$ sudo bash office.sh repair > /dev/null
```

The requests **arrive** at the server, and no answer leaves. So the way there is healthy, and the server does not know the way back (fault 5). If nothing had arrived, it would be the router (fault 4): `router sysctl net.ipv4.ip_forward`.

**Fault 6 and fault 7.** The server answers a ping, but the page does not come:

```console
$ sudo bash office.sh break 6; shop ping -c 1 10.20.9.5 | tail -2 | head -1; shop nc -zv -w 2 10.20.9.5 80   # fails
somebody rings: the stock page does not work
1 packets transmitted, 1 received, 0% packet loss, time 0ms
nc: connect to 10.20.9.5 port 80 (tcp) failed: Connection refused
$ server ss -ltn | grep ':80 '; sudo bash office.sh repair > /dev/null
LISTEN 0      5          127.0.0.1:80        0.0.0.0:*
$ sudo bash office.sh break 7; shop nc -zv -w 2 10.20.9.5 80   # fails
somebody rings: the stock page does not work
nc: connect to 10.20.9.5 port 80 (tcp) timed out: Operation now in progress
$ server ss -ltn | grep ':80 '; server curl -s http://10.20.9.5/; router nft list ruleset | grep drop
LISTEN 0      5          10.20.9.5:80        0.0.0.0:*
the stock service answers
                tcp dport 80 drop
$ sudo bash office.sh repair > /dev/null
```

Look at the difference! **6: `refused`, at once.** The machine is there, and nobody is at this door: the service listens only on `127.0.0.1`. **7: `timed out`.** The service listens correctly and answers on the server itself. So somebody on the way swallows the packets: a firewall. The table of the three kinds of "no" has told you both.

**Fault 8.**

```console
$ sudo bash office.sh break 8
somebody rings: the stock page does not work
$ shop curl -s --max-time 12 http://stock.kfl.example/ || echo "status $?"; shop curl -s http://10.20.9.5/
status 6
the stock service answers
$ sudo bash office.sh repair > /dev/null
```

With the number it works, with the name it does not. DNS. "Status 6" of `curl` says the same: could not resolve host. This is the most frequent case of "the internet is down".

**Break and repair, once more, without numbers.** Let the machine choose, and take the time:

```bash
sudo bash office.sh break $((RANDOM % 8 + 1))
```

You are good enough for a real server when you need less than three minutes, three times in a row.

## Project: the net doctor (sitting 6)

The seven questions as a tool. It stops at the first broken link and says what to look at.

Save this as `net-doctor.sh`:

```bash
#!/usr/bin/env bash
# file: net-doctor.sh
# Goes along the chain from this machine to a service and says where it ends. Changes nothing.
# Usage: bash net-doctor.sh NAME-OR-ADDRESS PORT
# Exit status: 0 the whole chain is healthy, 1 it ends somewhere, 2 wrong use
set -uo pipefail
export LC_ALL=C
[ $# = 2 ] || { sed -n '4s/^# //p' "$0" >&2; exit 2; }
target=$1 port=$2
yes_() { printf '  yes  %s\n' "$1"; }
end()  { printf '  NO   %s\n\n%s\n' "$1" "$2"; exit 1; }
answers() { ping -c 1 -W 2 "$1" > /dev/null 2>&1; }

# 1 and 2: cable and address
cards=$(ip -br link | awk '$1 != "lo" && $2 == "UP"' | wc -l)
[ "$cards" -gt 0 ] || end "1. is a cable in?" "No card is UP. Look at the cable or the Wi-Fi:  ip -br link"
yes_ "1. is a cable in? $(ip -br link | awk '$1 != "lo" && $2 == "UP" {sub("@.*", "", $1); print $1}' | xargs)"
addr=$(ip -br -4 addr | awk '$1 != "lo" && $3 {print $3}' | xargs)
[ -n "$addr" ] || end "2. do I have an address?" "No address. Is DHCP silent, or is one missing in /etc/netplan?"
case $addr in 169.254.*) end "2. do I have a good address? $addr" "169.254... means: nobody gave me one. The DHCP server does not answer." ;; esac
yes_ "2. do I have an address? $addr"

# The name, if it is one. It is question 6, but without it we do not know where to go.
if [[ $target =~ ^[0-9.]+$ ]]; then ip=$target name_ok=number; else
  ip=$(getent ahostsv4 "$target" | awk 'NR == 1 {print $1}'); name_ok=yes; [ -n "$ip" ] || name_ok=no
fi

# 3 and 4: the way, and the first station
to=${ip:-$(awk '/^nameserver/ {print $2; exit}' /etc/resolv.conf)}
if ! route=$(ip route get "$to" 2>&1); then end "3. do I know a way to $to?" "No route ($route). Is there a line 'default' in:  ip route"; fi
gw=$(awk '{for (i = 1; i < NF; i++) if ($i == "via") print $(i + 1)}' <<< "$route")
yes_ "3. do I know a way to $to? ${gw:+through the gateway $gw}${gw:-it is in my own street}" | sed "s/$gw$gw$/$gw/"
if [ -n "$gw" ]; then
  if answers "$gw"; then yes_ "4. does the gateway $gw answer?"
  elif ip neigh show "$gw" | grep -E 'REACHABLE|STALE|DELAY' > /dev/null; then yes_ "4. is the gateway $gw there? (it does not answer a ping, but it is in the street)"
  else end "4. does the gateway $gw answer?" "Nobody in my street has this address. Compare address and mask on both ends:  ip -br addr;  ip neigh"; fi
fi

# 6: the name
if [ "$name_ok" = no ]; then
  ns=$(awk '/^nameserver/ {print $2; exit}' /etc/resolv.conf)
  if command -v dig > /dev/null && dig +time=2 +tries=1 "@$ns" "$target" 2> /dev/null | grep NXDOMAIN > /dev/null
  then end "6. does the name $target exist?" "The name server $ns answers and does not know this name. A typing mistake, or an entry is missing."
  else end "6. does the name server answer?" "$ns is silent. With numbers it may work. Look at the name server, or at /etc/resolv.conf"; fi
fi
if [ "$name_ok" = yes ]; then yes_ "6. does the name work? $target is $ip"; fi

# 5 and 7: the target and the door
there=no; if answers "$ip"; then there=yes; yes_ "5. does $ip answer?"; else printf '  ?    %s\n' "5. $ip does not answer a ping. That alone proves nothing"; fi
said=$(nc -zv -w 4 "$ip" "$port" 2>&1); status=$?
if [ "$status" = 0 ]; then yes_ "7. is door $port open?"; printf '\nThe whole chain is healthy. If it still does not work, look at the program itself:  its log, curl -v\n'; exit 0; fi
case $said in
  *refused*) end "7. is door $port open?" "'Refused': the machine is there, and nobody is behind this door. On the server:  ss -ltnp | grep :$port   Does the service run? Does it listen only on 127.0.0.1?" ;;
  *) if [ "$there" = yes ]
     then end "7. is door $port open?" "The machine answers a ping, but this door swallows everything. That is a firewall, on the server or on the way."
     else end "7. is door $port open?" "No sign of life at all. The way there or the way BACK is broken. Listen on the server:  tcpdump -ni any host $(awk '{for (i = 1; i < NF; i++) if ($i == "src") print $(i + 1)}' <<< "$route")   Does anything arrive?"; fi ;;
esac
```

**The examination:** once healthy, and then all eight faults. The tool must say something different, and right, for each:

```console
$ shellcheck -e SC1091,SC2016 net-doctor.sh office.sh && echo "no complaints"
no complaints
$ shop bash net-doctor.sh stock.kfl.example 80
  yes  1. is a cable in? eth0
  yes  2. do I have an address? 10.20.1.10/24
  yes  3. do I know a way to 10.20.9.5? through the gateway 10.20.1.1
  yes  4. does the gateway 10.20.1.1 answer?
  yes  6. does the name work? stock.kfl.example is 10.20.9.5
  yes  5. does 10.20.9.5 answer?
  yes  7. is door 80 open?

The whole chain is healthy. If it still does not work, look at the program itself:  its log, curl -v
$ for i in 1 2 3 4 5 6 7 8; do echo "=== fault $i"; sudo bash office.sh repair > /dev/null; sudo bash office.sh break $i > /dev/null; shop bash net-doctor.sh $([ $i = 8 ] && echo stock.kfl.example || echo 10.20.9.5) 80 | tail -3; done; sudo bash office.sh repair
=== fault 1
  NO   1. is a cable in?

No card is UP. Look at the cable or the Wi-Fi:  ip -br link
=== fault 2
  NO   4. does the gateway 10.20.1.1 answer?

Nobody in my street has this address. Compare address and mask on both ends:  ip -br addr;  ip neigh
=== fault 3
  NO   3. do I know a way to 10.20.9.5?

No route (RTNETLINK answers: Network is unreachable). Is there a line 'default' in:  ip route
=== fault 4
  NO   7. is door 80 open?

No sign of life at all. The way there or the way BACK is broken. Listen on the server:  tcpdump -ni any host 10.20.1.10   Does anything arrive?
=== fault 5
  NO   7. is door 80 open?

No sign of life at all. The way there or the way BACK is broken. Listen on the server:  tcpdump -ni any host 10.20.1.10   Does anything arrive?
=== fault 6
  NO   7. is door 80 open?

'Refused': the machine is there, and nobody is behind this door. On the server:  ss -ltnp | grep :80   Does the service run? Does it listen only on 127.0.0.1?
=== fault 7
  NO   7. is door 80 open?

The machine answers a ping, but this door swallows everything. That is a firewall, on the server or on the way.
=== fault 8
  NO   6. does the name server answer?

10.20.9.5 is silent. With numbers it may work. Look at the name server, or at /etc/resolv.conf
the office is open
```

4 and 5 get the same answer. That is honest: from the shop nobody can tell them apart, and the tool says where to look next. **A tool that says "I do not know, but look there" is a good tool.**

## On your own: the second project

KFL opens an office in Kenema. Write `kenema.sh`, a network of your own with **five** machines:

- two computers in the office `10.30.1.0/24`, one of them gets its address by itself (DHCP; `dnsmasq` can do that, too)
- a router in Kenema and a router in Freetown, with a small street of their own between them (`10.30.0.0/30`)
- a server in Freetown (`10.20.9.0/24`) with a web page

Each router must know the street of the other one. Then add: `check.sh` proves that everybody reaches the page, and that both ways work. Then write three faults of your own that `net-doctor.sh` **cannot** explain well, and improve the tool for one of them. Plan three hours.

## Solution

Save this as `kenema.sh`:

```bash
#!/usr/bin/env bash
# file: kenema.sh
#   pc1 (DHCP) --+
#                +-- 10.30.1.0/24 -- rk ==10.30.0.0/30== rf -- 10.20.9.0/24 -- srv 10.20.9.5
#   pc2 .1.20  --+
# Usage: sudo bash kenema.sh up | down
set -euo pipefail
all="pc1 pc2 rk rf srv" run=/run/kfl-kenema dhcp=/usr/local/lib/kfl-dhcp.sh
in_() { ip netns exec "$@"; }
down() { for n in $all; do ip netns pids "$n" 2> /dev/null | xargs -r kill 2> /dev/null || true; ip netns del "$n" 2> /dev/null || true; rm -rf "/etc/netns/$n"; done; rm -rf $run $dhcp; }
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
case ${1:-} in down) down; echo closed; exit ;; up) ;; *) echo "up or down" >&2; exit 2 ;; esac
down; mkdir -p $run/web
for n in $all; do ip netns add "$n"; in_ "$n" ip link set lo up; done

# The street in Kenema has three houses, so it needs a switch. A bridge is a switch inside the router.
in_ rk ip link add street type bridge; in_ rk ip link set street up; in_ rk ip addr add 10.30.1.1/24 dev street
for pc in pc1 pc2; do
  ip link add eth0 netns $pc type veth peer name $pc netns rk
  in_ rk ip link set $pc master street up; in_ $pc ip link set eth0 up
done
# The long way between the towns, and the street in Freetown
ip link add far netns rk type veth peer name far netns rf
in_ rk ip addr add 10.30.0.1/30 dev far; in_ rk ip link set far up
in_ rf ip addr add 10.30.0.2/30 dev far; in_ rf ip link set far up
ip link add eth0 netns srv type veth peer name srvs netns rf
in_ rf ip addr add 10.20.9.1/24 dev srvs; in_ rf ip link set srvs up
in_ srv ip addr add 10.20.9.5/24 dev eth0; in_ srv ip link set eth0 up; in_ srv ip route add default via 10.20.9.1
for r in rk rf; do in_ $r sysctl -qw net.ipv4.ip_forward=1; done
# The heart of the matter: each router must know the other's street
in_ rk ip route add 10.20.9.0/24 via 10.30.0.2
in_ rf ip route add 10.30.1.0/24 via 10.30.0.1

in_ pc2 ip addr add 10.30.1.20/24 dev eth0; in_ pc2 ip route add default via 10.30.1.1
in_ rk dnsmasq --no-resolv --no-hosts --interface=street --bind-interfaces --dhcp-range=10.30.1.100,10.30.1.150,1h --user=root \
    --dhcp-leasefile=$run/leases --host-record=stock.kfl.example,10.20.9.5 --pid-file=$run/dns.pid
for pc in pc1 pc2; do mkdir -p /etc/netns/$pc; echo "nameserver 10.30.1.1" > /etc/netns/$pc/resolv.conf; done
# pc1 asks for its address. busybox has a small DHCP client; its script puts the answer into force.
# The script must not lie in /run: on Ubuntu no program may be started from there (mount option noexec).
printf '#!/bin/sh\n[ "$1" = bound ] || exit 0\nip addr add "$ip/$mask" dev "$interface"; ip route add default via "$router"\n' > $dhcp; chmod 755 $dhcp
in_ pc1 busybox udhcpc -i eth0 -n -q -t 15 -s $dhcp > /dev/null 2>&1
echo "the stock service answers Kenema" > $run/web/index.html
# The web program asks for its own name when it starts. Without this line it would wait for a name server that is not there.
mkdir -p /etc/netns/srv; echo "10.20.9.5 stock.kfl.example" > /etc/netns/srv/hosts
in_ srv setsid python3 -m http.server 80 --bind 10.20.9.5 --directory $run/web < /dev/null > /dev/null 2>&1 &
sleep 2; echo "Kenema is open"
```

Save this as `check.sh`:

```bash
#!/usr/bin/env bash
# file: check.sh      Does Kenema work?
bad=0
try() { if "${@:2}" > /dev/null 2>&1; then echo "good  $1"; else echo "BAD   $1"; bad=1; fi; }
in_() { ip netns exec "$@"; }
try "pc1 got an address from the range" sh -c 'ip netns exec pc1 ip -br addr show eth0 | grep -E "10\.30\.1\.1[0-5][0-9]/24"'
for pc in pc1 pc2; do try "$pc reads the page by its name" in_ $pc curl -fs --max-time 5 http://stock.kfl.example/; done
try "the two PCs reach each other" in_ pc2 ping -c 1 -W 2 "$(ip netns exec pc1 ip -br -4 addr show eth0 | awk '{print $3}' | cut -d/ -f1)"
try "the server reaches pc2 (way back)" in_ srv ping -c 1 -W 2 10.30.1.20
try "three stations from pc2 to the server" sh -c '[ "$(ip netns exec pc2 traceroute -nI -q 1 10.20.9.5 | tail -n +2 | wc -l)" = 3 ]'
exit $bad
```

```console
$ sudo bash office.sh down; sudo apt-get install -y busybox > /dev/null 2>&1; shellcheck -e SC2016,SC2317,SC2329 kenema.sh check.sh && echo "no complaints"
the office is closed
no complaints
$ sudo bash kenema.sh up; sudo bash check.sh
Kenema is open
good  pc1 got an address from the range
good  pc1 reads the page by its name
good  pc2 reads the page by its name
good  the two PCs reach each other
good  the server reaches pc2 (way back)
good  three stations from pc2 to the server
$ sudo ip netns exec pc2 traceroute -nI -q 1 10.20.9.5
traceroute to 10.20.9.5 (10.20.9.5), 30 hops max, 60 byte packets
 1  10.30.1.1  0.598 ms
 2  10.30.0.2  0.240 ms
 3  10.20.9.5  0.091 ms
```

Now a fault that the tool cannot explain well. The router in Freetown forgets the way to Kenema:

```console
$ sudo ip netns exec rf ip route del 10.30.1.0/24; sudo bash check.sh; sudo ip netns exec pc2 bash net-doctor.sh stock.kfl.example 80 | tail -1
good  pc1 got an address from the range
BAD   pc1 reads the page by its name
BAD   pc2 reads the page by its name
good  the two PCs reach each other
BAD   the server reaches pc2 (way back)
BAD   three stations from pc2 to the server
No sign of life at all. The way there or the way BACK is broken. Listen on the server:  tcpdump -ni any host 10.30.1.20   Does anything arrive?
$ sudo ip netns exec pc2 traceroute -nI -q 1 -w 1 -m 4 10.20.9.5
traceroute to 10.20.9.5 (10.20.9.5), 4 hops max, 60 byte packets
 1  10.30.1.1  0.637 ms
 2  *
 3  *
 4  *
$ sudo bash kenema.sh down
closed
```

The tool only says "no sign of life". `traceroute` knows more: the first station answers, and then silence. So behind the first router the way there or back ends. An improvement: when nothing answers, let the tool print the last station that did answer. That is one line:

```bash
traceroute -n -w 1 -q 1 -m 12 "$ip" | awk '$2 != "*" {last = $2} END {print "the last station that answered: " last}'
```

## Hand in

```console
$ printf '%s\n' '# Networks' '' '- `office.sh`, `faults.sh`: a small company network with eight faults, for practice' '- `net-doctor.sh`: where does the chain end?' '- `kenema.sh`, `check.sh`: two towns, two routers, DHCP and names' '- `FINDINGS.md`: how I found the eight faults' > README.md
$ printf '%s\n' '| Fault | First question that said no | What I saw | Cause |' '|---|---|---|---|' '| 1 | 1, cable | DOWN | the cable was out |' > FINDINGS.md
$ git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"
$ git add -A && git commit -qm "Networks: office, eight faults, net doctor, Kenema" && git ls-files
FINDINGS.md
README.md
check.sh
faults.sh
kenema.sh
net-doctor.sh
office.sh
```

Fill `FINDINGS.md` with your own eight lines. Only what **you** saw.

## Common mistakes

| You see | Why | Do |
|---|---|---|
| numbers work, names do not | DNS | `dig`, `/etc/resolv.conf`, `resolvectl status` |
| `Connection refused` | nobody listens there, or only on `127.0.0.1` | `ss -ltnp` on the server |
| after a restart the address is gone | it was set by hand with `ip` | netplan |
| only the own street works | no gateway, or a wrong one | `ip route` |
| locked out after a change over SSH | `netplan apply` | always `netplan try` |
| `ping` fails, the page works | many machines do not answer a ping | ask for the port: `nc -zv` |
| it works on the server and not from outside | wrong listening address, or a firewall | refused or timed out? |
| two machines work by turns | the same address twice | `ip neigh`: does the MAC change? |

## Go deeper

**IPv6.** Everything here exists for IPv6, too. The addresses are longer, `ip -6 route`, `ping -6`, and a machine nearly always has an address that begins with `fe80::`, only for the own street. If something is slow at first and then works, IPv6 is often half set up: the program tries it first, waits, and then takes IPv4. `curl -4` and `curl -6` show it.

**NAT: many houses, one number.** At home and in most offices the router replaces your inner address by its own, and remembers whom the answer belongs to. That is why `10.…` addresses can use the internet, although nobody out there knows them. And that is why nobody can reach you from outside without a rule in the router.

**The small envelope (MTU).** Some ways, above all tunnels, only carry smaller packets than usual. If the message "too large" gets lost, you see something strange: `ping` works, small pages work, large pages hang. Test: `ping -M do -s 1472 TARGET`. If that fails and `-s 1300` works, it is this.

**Why does `ip netns` work at all?** The kernel keeps several complete sets of cards, routes and rules, and each program belongs to one of them. Docker does nothing else: a namespace, a cable (`veth`), a switch (`bridge`), and a bit of NAT. You have just built by hand what `docker network create` does.

## Check yourself

1. Name the seven links of the chain.
2. Is `10.20.1.200` in the same town as `10.20.1.10/25`?
3. What is the difference between `refused` and `timed out`?
4. The gateway answers, the server does not. Name two different causes. How do you tell them apart?
5. A service listens on `127.0.0.1:5432`. Who can reach it?
6. Why `netplan try`?
7. `dig` finds the name, the program does not. Where do you look?
8. Which question do you ask first if somebody says "the internet is down"?

**Answers.** 1: cable, address, mask, gateway, name server, port, service (concept 1). 2: no; /25 ends at .127 (concept 2). 3: refused: the machine is there, nobody at the door; timed out: something is lost or swallowed (concept 4). 4: the router does not pass on, or the server does not know the way back; `tcpdump` on the server (D, faults 4 and 5). 5: only programs on the same machine (A2). 6: it takes the change back if you lock yourself out (C2). 7: `/etc/hosts`, `getent hosts` (A4). 8: the first one: is the cable in? (D)

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** Let `net-doctor.sh` measure how long each step takes. *Hint: `date +%s%N` before and after. A name that needs five seconds is a finding, too.*
- **Medium.** Build fault 9: two machines with the same address. How do you recognise it? *Hint: a second namespace on the same street needs a bridge, as in `kenema.sh`. Look at `ip neigh` several times.*
- **Hard.** Give the office a second way to the server, over a second router, and let it take over when the first one fails. *Hint: two `default` routes with different `metric`. Does it switch by itself when the cable is pulled out? And when only the far side is dead?*

## Quick reference

| I want | Command |
|---|---|
| cards, addresses | `ip -br link`, `ip -br addr` |
| the way to a target | `ip route get ADDRESS` |
| whom do I know in the street? | `ip neigh` |
| who listens? | `sudo ss -ltnp` |
| a name | `dig +short NAME`, `getent hosts NAME` |
| a door | `nc -zv ADDRESS PORT` |
| the stations | `traceroute -n ADDRESS` |
| see packets | `sudo tcpdump -ni any host ADDRESS` |
| change for ever, safely | `/etc/netplan/*.yaml`, `sudo netplan try` |
| try something out | `sudo ip addr add`, `sudo ip route add` |
| a network for practice | `ip netns add NAME` |

## Workplace note

When a connection does not work, people blame each other: the server team says "the network", the network team says "the server", and both restart things. Whoever can say "the packets arrive at the server, and the answer does not leave; the default route is missing" ends the discussion in one sentence. This is not genius. It is the habit of going along a chain, one link after the other, and of writing down what one **saw** and not what one believes.
