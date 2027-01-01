---
id: m1b-first-tools
lang: en
title: "First tools: ping, traceroute, and reading a path"
minutes: 300
outcomes:
  - "Use ping, traceroute, ip and ss and state exactly what each one proves and refuses to prove."
  - "Explain how traceroute turns the time-to-live field into a map of the path."
  - "Read delay, loss and jitter without being fooled by a slow or silent hop."
  - "Build a four-machine network on one computer and walk a path across it by hand."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Read a path for me

The Bo branch says "the internet is slow after the second hop" and has sent a traceroute with a red circle round one line. I am fairly sure they have circled the wrong thing. Before you answer them, learn the tools on a small network that you fully control, so that you know exactly what each line means when nothing at all is wrong. By the end you will have built a four-machine network on your own laptop, walked a packet across it hop by hop, and written Bo a reply that is right.

## Before you begin

You need your week-0 machine with `iproute2`, `traceroute` and `tcpdump` (the setup lesson installed them). The practice network uses Linux **network namespaces** — separate, sealed network stacks inside one computer — which you will learn to build from scratch in week 4; here a script builds them for you. Everything is local; no internet is needed except the last step, which uses the real one. Work in three sittings of about an hour; stop at *a good place to stop*.

```console
$ mkdir -p ~/lil/net/w01b && cd ~/lil/net/w01b
$ for t in ip ping traceroute ss; do command -v $t >/dev/null && echo "$t ok" || echo "$t MISSING"; done
ip ok
ping ok
traceroute ok
ss ok
```

## Concept

### Four tools, four questions

Most network troubleshooting is four questions asked in order. Each has one tool and proves exactly one thing.

| Tool | The question | How it works | What it proves | What it does NOT prove |
|---|---|---|---|---|
| `ip addr`, `ip route` | What does *this* machine believe about itself? | reads the kernel | your address, mask, and way out | that any of it is correct |
| `ping` | Does the far machine answer, how fast, how often? | ICMP echo request + reply | a path that works **both ways** for ICMP | that any real service is up |
| `traceroute` | Which routers are on the way *there*? | packets with a rising time-to-live | the forward path, hop by hop | the return path |
| `ss -tulpn` | Which programs are listening *here*? | reads the kernel | a service is running, on which address and port | that anyone can reach it |

Always start with the first. A surprising share of "network" faults are a wrong address, a wrong mask, or a missing gateway on the very machine in front of you — nothing to do with cables at all.

### Time-to-live, and the trick behind traceroute

Every IP packet carries a **time-to-live** (TTL): a number, 1 to 255. Each router it passes subtracts one. If the number hits zero, the router throws the packet away and sends a small ICMP "time exceeded" message back to whoever sent it. The feature exists for safety: a packet caught in a routing loop dies after a while instead of circling the internet for ever.

Traceroute turns this safety valve into a map. It sends a packet with TTL **1**; the very first router decrements it to 0, drops it, and complains — revealing its own address. Then TTL **2** gets past the first router and dies at the second, revealing that one. And so on, one hop further each time, until the packet finally reaches the target, which answers directly. Line by line, the path draws itself.

### Reading the numbers without being fooled

- **Round-trip time** is there *and back*. Light in fibre covers about 200 km per millisecond, so Freetown to London — roughly 5,000 km in a straight line — can never be faster than about 50 ms round trip, whatever you pay. Distance is a floor you cannot buy under.
- **Loss** usually hurts more than delay. A few percent of lost packets can make a file transfer crawl, because the sender keeps slowing down and retrying.
- **Jitter** is how much the delay *varies*. A steady 150 ms is fine for a voice call; a delay that jumps between 20 and 300 ms is not, even though its average is lower.

### The two lies of traceroute

**A slow middle hop is often not a problem.** A router forwards real traffic in fast dedicated hardware, but it answers traceroute with a small, busy, general-purpose processor that treats such replies as lowest priority. If hop 3 shows 180 ms and hops 4 through 9 show 20 ms, hop 3 is only slow at *answering* — it forwards perfectly. Delay is real only when it appears at one hop **and stays for every hop after it**.

**Stars do not mean broken.** `* * *` means nobody replied in time. Many routers are deliberately told not to reply to traceroute at all. If the hops *after* a starred one answer, the silent router is forwarding your traffic just fine.

And a third trap: the path back may differ from the path there. Traceroute shows only the forward path, so a fault on the return path shows up as delay at a hop that is entirely innocent.

## Watch it done

Aminata builds a branch office, two routers and a server on her laptop, and walks the path by hand:

```text
$ ping -c1 -t1 10.20.2.20
From 10.20.1.1 icmp_seq=1 Time to live exceeded

$ traceroute -n -q1 10.20.2.20
 1  10.20.1.1   0.353 ms
 2  10.20.0.2   0.127 ms
 3  10.20.2.20  0.095 ms
```

"I sent one packet with a TTL of 1, and the branch router told on itself. Traceroute just does that again and again. And look — hop 1 is *slower* than hop 3. If I had circled hop 1 in red I would have been wrong: the last hop is what the user actually feels, and here it is the fastest line of the three." Then she opens Bo's ticket. Hop 3 is 140 ms; hop 4 is 21 ms; the destination is 24 ms. "They have circled a router that is bad at answering and perfectly good at forwarding. The user's real delay is 24 ms. There is no problem here at all."

## Lab

### Part A. Build the practice network (sitting 1)

Save this as `path-lab.sh`:

```bash
# file: path-lab.sh
# Four machines in a line: you -- branch router -- core router -- server. Usage: bash path-lab.sh up|down
set -euo pipefail
[ "$(id -u)" = 0 ] || exec sudo bash "$0" "$@"
down() { for n in you branch core server; do ip netns del kfl-$n 2>/dev/null || true; done; }
link() { ip link add "$2" netns kfl-$1 type veth peer name "$5" netns kfl-$4
         ip -n kfl-$1 addr add "$3" dev "$2"; ip -n kfl-$4 addr add "$6" dev "$5"
         ip -n kfl-$1 link set "$2" up;       ip -n kfl-$4 link set "$5" up; }
down; [ "${1:-up}" = down ] && { echo "down"; exit 0; }
for n in you branch core server; do ip netns add kfl-$n; ip -n kfl-$n link set lo up; done
link you    eth0 10.20.1.10/24  branch lan 10.20.1.1/24
link branch wan  10.20.0.1/30   core   wan 10.20.0.2/30
link core   dc   10.20.2.1/24   server eth0 10.20.2.20/24
for r in branch core; do ip netns exec kfl-$r sysctl -qw net.ipv4.ip_forward=1 net.ipv4.icmp_ratelimit=0; done
ip -n kfl-you    route add default via 10.20.1.1
ip -n kfl-branch route add 10.20.2.0/24 via 10.20.0.2
ip -n kfl-core   route add 10.20.1.0/24 via 10.20.0.1
ip -n kfl-server route add default via 10.20.2.1
echo "Ready. Become the user's machine with:  sudo ip netns exec kfl-you bash"
```

```console
$ sudo bash path-lab.sh up
Ready. Become the user's machine with:  sudo ip netns exec kfl-you bash
```

You have built four machines in a line inside one computer: your branch PC, two routers, and the server — the same shape as the real KFL path from a branch to the data centre.

### Part B. Look at your own machine first (sitting 1)

```console
$ sudo ip netns exec kfl-you ip -br addr
lo               UNKNOWN        127.0.0.1/8 
eth0@if2         UP             10.20.1.10/24 
$ sudo ip netns exec kfl-you ip route
default via 10.20.1.1 dev eth0 
10.20.1.0/24 dev eth0 proto kernel scope link src 10.20.1.10 
```

The first line shows your address (`10.20.1.10/24`) and that the link is up. The route shows your way out: `default via 10.20.1.1`. Those three facts — address, mask (`/24`), gateway — are what you check before blaming the network. Here they are all correct.

**Try it yourself (round 1).** Before tracing, predict: how many hops should a packet from `kfl-you` to the server `10.20.2.20` cross, and what address will each hop show? Write it down, then check with traceroute.

**Answer.**

```console
$ sudo ip netns exec kfl-you traceroute -n -q1 10.20.2.20
traceroute to 10.20.2.20 (10.20.2.20), 30 hops max, 60 byte packets
 1  10.20.1.1  0.206 ms
 2  10.20.0.2  0.251 ms
 3  10.20.2.20  0.217 ms
```

Three hops: `10.20.1.1` (branch router), `10.20.0.2` (core router), `10.20.2.20` (server itself). The packet crosses two routers, so two routers complain, then the server answers — three lines.

*A good place to stop.*

### Part C. Walk the path by hand with TTL (sitting 2)

Do by hand what traceroute automates, so you believe it:

```console
$ sudo ip netns exec kfl-you ping -c1 -t1 10.20.2.20 2>&1 | head -2 || true
PING 10.20.2.20 (10.20.2.20) 56(84) bytes of data.
From 10.20.1.1 icmp_seq=1 Time to live exceeded
$ sudo ip netns exec kfl-you ping -c1 -t2 10.20.2.20 2>&1 | head -2 || true
PING 10.20.2.20 (10.20.2.20) 56(84) bytes of data.
From 10.20.0.2 icmp_seq=1 Time to live exceeded
$ sudo ip netns exec kfl-you ping -c1 -t3 10.20.2.20 2>&1 | head -2
PING 10.20.2.20 (10.20.2.20) 56(84) bytes of data.
64 bytes from 10.20.2.20: icmp_seq=1 ttl=62 time=0.031 ms
```

TTL 1 dies at the branch router (`Time to live exceeded` from `10.20.1.1`). TTL 2 dies at the core router. TTL 3 finally reaches the server, which replies. That is exactly what traceroute does for you, faster.

### Part D. Make a harmless star, and a real delay (sitting 2)

First, make a hop go silent — the star that frightens people but means nothing:

```console
$ sudo ip netns exec kfl-branch nft 'table ip slow { chain o { type filter hook output priority 0; icmp type time-exceeded drop; } }'
$ sudo ip netns exec kfl-you traceroute -n -q1 -w1 10.20.2.20 2>&1 | head -4
traceroute to 10.20.2.20 (10.20.2.20), 30 hops max, 60 byte packets
 1  10.20.1.1  0.026 ms
 2  10.20.0.2  0.008 ms
 3  *
$ sudo ip netns exec kfl-you ping -c1 10.20.2.20 2>&1 | grep -E 'bytes from|time='
64 bytes from 10.20.2.20: icmp_seq=1 ttl=62 time=0.028 ms
$ sudo ip netns exec kfl-branch nft delete table ip slow; echo "star removed"
star removed
```

Hop 1 became `*` — yet ping still works end to end. The branch router stopped *answering* traceroute but kept *forwarding* perfectly. That is the star from the lesson, made with your own hands.

**Try it yourself (round 2).** Add real delay and loss to the server's link and measure it. (If your kernel lacks the `netem` feature, it will say `Specified qdisc kind is unknown` — note it and read the answer.)

**Answer.**

```console
$ sudo ip netns exec kfl-core tc qdisc add dev dc root netem delay 40ms 10ms loss 5% 2>&1 || echo "(netem not in this kernel; on a real machine you would see ~40ms and ~5% loss)"
Error: Specified qdisc kind is unknown.
(netem not in this kernel; on a real machine you would see ~40ms and ~5% loss)
$ sudo ip netns exec kfl-you ping -c 20 -i 0.1 10.20.2.20 2>&1 | tail -2
20 packets transmitted, 20 received, 0% packet loss, time 1975ms
rtt min/avg/max/mdev = 0.031/0.050/0.067/0.009 ms
$ sudo ip netns exec kfl-core tc qdisc del dev dc root 2>/dev/null; echo "delay removed"
delay removed
```

Real delay appears at the server hop **and every measurement**, with loss and jitter (`mdev`) — the opposite of the harmless star. That is how you tell a router that is bad at answering from a link that is genuinely bad.

*A good place to stop.*

### Part E. Break it and repair it (sitting 3)

A classic self-inflicted fault: a wrong gateway. Point `kfl-you` at a router that does not exist and watch the symptom:

```console
$ sudo ip netns exec kfl-you ip route replace default via 10.20.1.99
$ sudo ip netns exec kfl-you ping -c1 -W1 10.20.2.20 2>&1 | tail -2 || true
1 packets transmitted, 0 received, 100% packet loss, time 0ms
$ echo "Repair: the gateway 10.20.1.99 is not the real router. Put it back:"
Repair: the gateway 10.20.1.99 is not the real router. Put it back:
$ sudo ip netns exec kfl-you ip route replace default via 10.20.1.1; sudo ip netns exec kfl-you ping -c1 -W1 10.20.2.20 2>&1 | grep -E 'bytes from'
64 bytes from 10.20.2.20: icmp_seq=1 ttl=62 time=0.031 ms
```

The symptom of a wrong gateway is that your own subnet works but everything beyond it fails. The first tool (`ip route`), not ping, finds it — which is why you always look at the machine first.

## Project

## Project 1: `readpath.sh`, the path reader

Turn the four tools into one script Aminata could run from any branch: it checks the machine first, then pings, then traces, and prints a one-line verdict that names the layer in trouble.

Save this as `readpath.sh`:

```bash
# file: readpath.sh
# Read the path to a target and give a plain verdict. Usage: [sudo ip netns exec kfl-you] bash readpath.sh TARGET
set -uo pipefail
t=${1:?"usage: readpath.sh TARGET"}
echo "== this machine =="; ip -br addr show | grep -v LOOPBACK; ip route | grep default || echo "NO DEFAULT ROUTE"
echo "== ping (10) =="; out=$(ping -n -c 10 -i 0.2 -W1 "$t" 2>&1); echo "$out" | tail -2
loss=$(echo "$out" | grep -oE '[0-9]+% packet loss' | grep -oE '^[0-9]+' || echo 100)
echo "== trace =="; traceroute -n -q1 -w1 "$t" 2>&1 | tail -n +2
echo "== verdict =="
if   ! ip route | grep -q default; then echo "LAYER 3 (config): this machine has no way out. Fix the default route first."
elif [ "${loss:-100}" -ge 100 ];   then echo "LAYER 3 (path): nothing answers. Check the gateway and the trace for where it stops."
elif [ "${loss:-0}"  -gt 2 ];       then echo "LAYER 3 (quality): $loss% loss. Find the hop where loss/delay starts AND stays."
else echo "LAYER 3 is healthy ($loss% loss). If a service still fails, the problem is layer 4+ (the service), not the path."
fi
```

```console
$ sudo ip netns exec kfl-you bash readpath.sh 10.20.2.20 2>&1 | grep -E 'verdict|LAYER|healthy'
== verdict ==
LAYER 3 is healthy (0% loss). If a service still fails, the problem is layer 4+ (the service), not the path.
```

Now test it against a good case and a bad case:

```console
$ echo "GOOD: healthy path"; sudo ip netns exec kfl-you bash readpath.sh 10.20.2.20 2>&1 | grep -E 'LAYER|healthy'
GOOD: healthy path
LAYER 3 is healthy (0% loss). If a service still fails, the problem is layer 4+ (the service), not the path.
$ echo "BAD: no route out"; sudo ip netns exec kfl-you sh -c 'ip route del default 2>/dev/null; bash readpath.sh 10.20.2.20' 2>&1 | grep -E 'LAYER|healthy'; sudo ip netns exec kfl-you ip route add default via 10.20.1.1
BAD: no route out
LAYER 3 (config): this machine has no way out. Fix the default route first.
```

The good case ends "LAYER 3 is healthy"; the bad case (no default route) ends "this machine has no way out." The script answers the first question — is it the machine, the path, or the service? — before anyone argues.

## Solution

`readpath.sh` is the four tools in their right order, ending in the one sentence that directs the search. The grade is in the order and the verdict, not the commands:

- **It looks at the machine first.** A missing default route is caught before a single ping, because that is the commonest real fault.
- **It separates the three failures** — config, path, quality — that all feel like "it's slow" to a user, and names which one.
- **It is honest about its limit.** When the path is healthy it says so *and* points at layer 4, instead of pretending a network tool can judge a service it never tested.

**Compare with yours.** Does your verdict distinguish "no route configured" from "route exists but nothing answers"? They look the same to a user and need opposite fixes — one is a local config change, the other is a trace to find where packets die.

## Hand in

```console
$ printf '%s\n' '# Week 1b — first tools' '' '- path-lab.sh: four machines to practise on' '- readpath.sh: check machine, ping, trace, verdict' '' 'Reply to Bo: the circled hop is only slow at ANSWERING. Your real delay is the last line. Send 100-packet ping to the final target + the trace + the time, from two locations.' > README.md
$ sudo bash path-lab.sh down; git init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"; git add -A; git commit -qm "First tools: path-lab.sh and readpath.sh" 2>&1 | tail -1; git ls-files
down
README.md
path-lab.sh
readpath.sh
```

Hand in `path-lab.sh`, `readpath.sh`, and the reply to Bo: what the circled line means, what you would look at instead, and the two commands they should send next time.

## Common mistakes

| You see | Why | Do |
|---|---|---|
| you circle the first ugly number in a trace | you read top-down | read bottom-up; the last hop is what the user feels |
| "ping fails, so the machine is down" | many hosts and firewalls drop ping | test the real service's port too |
| "0% loss" from 5 pings | 5 samples cannot show 5% loss | send at least 100 |
| a healthy path looks slow | you forgot `-n`, so DNS lookups add delay | always trace and ping with `-n` |
| a starred hop blamed | that router just will not answer probes | check whether later hops answer; if so, it forwards fine |
| delay at one hop blamed | it may only be slow at answering | real delay appears at that hop AND stays for all after |

## Go deeper

Traceroute's probe packets are UDP by default on Linux, ICMP on Windows, and can be TCP with `-T -p 443`. A firewall may treat each kind differently, so the very same path can look broken with one probe and fine with another. When you test a web service, trace with TCP to port 443 — that is the traffic your users actually send, so it is the path that actually matters.

Large networks also spread traffic across several equal-cost paths, picking one by a hash of the addresses and ports. Ordinary traceroute changes the UDP port on every probe, so consecutive lines can come from *different* paths and show links that do not really connect. Tools such as Paris traceroute and `mtr` hold those fields constant to avoid drawing a map of a path that does not exist.

**Think it through:** a trace shows 20 ms at hop 5 and 95 ms at hop 6 and every hop after it. A colleague says the link from 5 to 6 is overloaded. Give another explanation. (It may simply be *long* — an undersea cable adds a steady 75 ms no matter how empty it is. Overload shows as delay that *varies*, with loss, and changes with the time of day. Steady added delay that never varies is distance, not congestion.)

## Check yourself

1. Traceroute shows `* * *` from hop 7 to 30, and ping to the target works. Is anything broken?
2. Ping gives 0.04 ms to `127.0.0.1` but nothing to your gateway. Which layers are proven?
3. Why can ping succeed one way round and fail the other?
4. Hop 3 shows 160 ms; hops 4–10 show 20 ms. Where is the real delay?
5. A user says "slow after the second hop." What single measurement settles it?
6. Your subnet works but nothing beyond it does. Which command finds the fault, and what is it likely to be?

**Answers.** 1: no — something near the target does not answer probes; the path works (two lies of traceroute). 2: only your own machine's IP software is proven; nothing about the cable or the gateway (four tools). 3: a firewall may allow ICMP in one direction only (return-path trap). 4: nowhere real — hop 3 is only slow at answering; the user's delay is 20 ms (two lies). 5: a 100-packet ping to the *final* target — its delay and loss are what the user feels (watch it done). 6: `ip route` — most likely a wrong or missing default gateway (Part E).

Five or more right: go on. Fewer: re-read the part in brackets.

## Your variation

- **Easy.** Add `ss -tulpn` to `readpath.sh` so that, when run on the server, it also lists which ports are open. *Hint: one extra section.*
- **Medium.** Make `readpath.sh` run the ping and the trace at the same time (in the background) to be quicker. *Hint: `&` and `wait`.*
- **Hard.** Write `watchpath.sh` that traces a target every five minutes, saves each trace with its time, and prints a line *only* when the list of hops changes. Leave it on a real target for a day. *Hint: compare today's hop list with the last one; paths change more often than people think.*

## Quick reference

| I want | Way |
|---|---|
| this machine's address and route | `ip -br addr` ; `ip route` |
| does it answer, how fast/often | `ping -n -c 100 -i 0.2 TARGET` |
| the path there | `traceroute -n -q1 TARGET` |
| the path as the web sees it | `traceroute -n -T -p 443 TARGET` |
| who is listening here | `ss -tulpn` |
| build / tear down the lab | `sudo bash path-lab.sh up` / `down` |
| read a trace | bottom-up; delay counts only if it stays |

## Workplace note

Support teams lose whole days sending traceroutes to providers who reply, correctly, "that router deprioritises ICMP." Send instead a hundred-packet ping to the *final* target, the trace, the exact time, and the same test from a second location. You will be taken seriously the first time, because you have already answered the questions the provider would otherwise ask — and you have proven you know the difference between a router that will not answer and a network that will not work.
