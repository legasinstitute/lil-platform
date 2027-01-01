---
id: m1-methodical
lang: en
title: "Methodical troubleshooting"
minutes: 180
outcomes:
  - "Follow a method that narrows a fault with each test."
  - "Choose the next test by how much it will tell you."
  - "Diagnose eight different faults that share similar symptoms."
  - "Record work so that others can continue it."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Stop guessing

Two engineers worked the same fault yesterday. One restarted things for three hours; the other asked four questions and fixed it in twelve minutes. The second is not cleverer — she has a method.

I have built a small network that breaks in eight ways. Users always say the same sentence: "I cannot use the portal." Learn to find out which of the eight it is, in three tests, not thirty restarts.

## Before you begin

You need root, the `lab.sh` library, and `nftables`, `dnsmasq-base`, `curl`. Everything runs in namespaces.

```console
$ mkdir -p ~/lil/net/w09-monitoring && cd ~/lil/net/w09-monitoring
$ ls lab.sh >/dev/null 2>&1 && echo "lab.sh present" || echo "copy lab.sh from w04"
$ command -v nft dnsmasq curl >/dev/null 2>&1 && echo "tools present"
tools present
```

The one idea to hold: **split the path in the middle; do not walk it end to end.** There are about seven things between a user and a page — address, link, gateway, route there, route back, name, service — and checking them bottom-up costs up to seven tests. One well-chosen test in the *middle* (fetch the page *by address* from the user's machine) removes half the possibilities at once: if it works, everything but DNS and large transfers is proven. You will meet eight faults that all produce the identical user sentence, and the skill is choosing, each time, the single test that kills the most theories — and writing down the result so someone else can take over mid-fault.

## Concept

### The method

1. **Define** precisely: who, what, since when, what still works? ("Nobody" and "I" are different faults.)
2. **Ask what changed** — most faults follow a change.
3. **Form theories** — more than one.
4. **Choose the test that splits them best** — not the easiest, not your favourite.
5. **Test, record the result, cross out theories.**
6. **Change one thing.** If it does not help, *put it back.*
7. **Confirm with the user's own action**, not with ping.
8. **Record** the cause and prevent it.

### Splitting beats walking

One test in the middle removes half the theories. The best middle tests, all run from the user's machine:

| Test | If it works, you know |
|---|---|
| fetch the page by **address** | everything except DNS and large transfers |
| ping the **server** | the path both ways for small packets |
| ping the **gateway** | your address, mask, cable, VLAN |
| a **different service** on the same server | the path is fine; the fault is in the first service |
| the same service from a **different user** | the service is fine; the fault is near the first user |

### Reading the exact error

Users say "it does not work"; programs are precise, and the exact words name the layer:

| Message | Meaning |
|---|---|
| Network is unreachable | this machine has no route |
| No route to host | the neighbour did not answer ARP, or a router said so |
| Connection refused | the host answered — nothing listens there |
| Connection timed out | silence: a filter, a black hole, or no return path |
| Could not resolve host | DNS |
| starts, then hangs | MTU, loss, or a slow server |

### Evidence before cure

Restarting often "fixes" a fault and destroys the evidence of its cause, so it returns. If the business needs a restart *now*, spend 60 seconds first: save addresses, routes, the neighbour table, sockets and the last logs. Then restart.

## Watch it done

```console
$ bash break.sh break
Ticket: 'I cannot use the portal.' Your move. (bash break.sh test shows the symptoms)
$ bash break.sh test
ok    small page by address
ok    small page by name
FAIL  large file
```

Aminata thinks aloud. "By address works, by name works — so not DNS, not routing, not the service. Only *size* differs. Theory: MTU; competing theory: loss. One test separates them — twenty large pings that may not be split. Loss loses *some*; MTU loses *all*."

```bash
sudo ip netns exec kfl-pc ping -M do -s 1400 -c 20 10.20.2.20    # none return
sudo ip netns exec kfl-pc ping -M do -s 1100 -c 20 10.20.2.20    # all return
```

"All or nothing, so it is MTU. Time: three minutes. Restarts: none."

## Lab

### Part A. Build the breaking network

1. Copy the file **without reading the `break_` function** — you want to diagnose the faults, not recognise them.

Save this as `break.sh`:

```bash
# file: break.sh
# A working network that breaks on request. Usage: bash break.sh up | break [1-8] | reveal | test | down
source ./lab.sh
F=/tmp/kfl-fault
build() { clean; rm -f $F; switch sw; router r1; router r2; node pc; node srv
  wire pc eth0 sw pc; port sw pc; wire r1 lan sw r1; port sw r1; wire r1 wan r2 wan; wire r2 dc srv eth0
  addr pc eth0 10.20.1.10/24; addr r1 lan 10.20.1.1/24; addr r1 wan 10.20.0.1/30; addr r2 wan 10.20.0.2/30; addr r2 dc 10.20.2.1/24; addr srv eth0 10.20.2.20/24
  gw pc 10.20.1.1; route r1 10.20.2.0/24 10.20.0.2; route r2 10.20.1.0/24 10.20.0.1; gw srv 10.20.2.1
  mkdir -p /etc/netns/${P}pc; echo "nameserver 10.20.2.20" > /etc/netns/${P}pc/resolv.conf
  run srv dnsmasq --no-resolv --no-hosts --address=/portal.kfl.example/10.20.2.20 --pid-file= --user=root
  (cd /tmp && mkdir -p kfl-www && head -c 200000 /dev/zero > kfl-www/report.pdf && cd kfl-www && run srv python3 -m http.server 80 >/dev/null 2>&1 &) ; sleep 1; }
t() { local n=$1; shift; if "$@" >/dev/null 2>&1; then echo "ok    $n"; else echo "FAIL  $n"; fi; }
check() { t "small page by address" run pc curl -sf -m 3 http://10.20.2.20/; t "small page by name" run pc curl -sf -m 3 http://portal.kfl.example/
          t "large file" run pc curl -sf -m 4 -o /dev/null http://10.20.2.20/report.pdf; }
break_() { case $1 in
  1) ip -n ${P}pc route del default;;
  2) ip -n ${P}pc addr flush dev eth0; addr pc eth0 10.20.1.10/29;;
  3) ip -n ${P}r2 route del 10.20.1.0/24;;
  4) echo "nameserver 10.20.2.99" > /etc/netns/${P}pc/resolv.conf;;
  5) run srv nft 'table inet h { chain i { type filter hook input priority 0; tcp dport 80 drop; }; }';;
  6) ip netns pids ${P}srv | while read p; do tr '\0' ' ' < /proc/$p/cmdline | grep -q http.server && kill $p; done; true;;
  7) ip -n ${P}r1 link set wan mtu 1200; ip -n ${P}r2 link set wan mtu 1200; run r2 nft 'table inet h { chain o { type filter hook output priority 0; icmp type destination-unreachable drop; }; }';;
  8) ip -n ${P}sw link set pc down;;
  esac; echo $1 > $F; }
case "${1:-}" in
  up) build; check;;
  break) n=${2:-$((RANDOM % 8 + 1))}; build; break_ $n; echo "Ticket: 'I cannot use the portal.' Your move. (bash break.sh test shows the symptoms)";;
  test) check;;
  reveal) sed -n "s/^  $(cat $F)) /fault $(cat $F): /p" "$0";;
  down) clean; rm -rf $F /etc/netns/${P}pc /tmp/kfl-www;;
  *) echo "usage: break.sh up|break [1-8]|test|reveal|down";;
esac
```

2. **Learn what healthy looks like.** Run `bash break.sh up` and record, from the user's machine: `ip -br addr`, `ip route`, `ip neigh`, `/etc/resolv.conf`, and a successful `curl -v`. Without this page you cannot say what is *different* later.

### Part B. Solve, then systematise

3. **Solve ten random faults.** `bash break.sh break` picks one; for each, keep a record:

| Step | Theory list | Test chosen, and why | Result | Theories left |
|---|---|---|---|---|

Name the cause *and* the evidence, repair by hand, confirm with `bash break.sh test`, and only then run `reveal`. **Try it yourself:** before your first test on each fault, write the one test you expect to remove the most theories, and afterwards note whether it did.

4. **Improve your tree.** Draw a decision tree of at most four yes/no tests that separates all eight faults (four bits separate sixteen). Run it on fresh faults and track your average number of tests.

### Part C. Harder

5. **Two at once.** Modify the script to plant *two* faults, and explain why "change one thing and put it back" matters even more now.
6. **Hand over.** Stop mid-fault and give another learner only your record. Can they continue without asking you anything? Fix the record wherever they had to.

## Common mistakes

- Testing from your own desk, not the user's.
- Changing three things and not knowing which helped.
- Falling in love with the first theory and seeking only proof of it — look for the test that would *kill* it.
- Believing "nothing changed" — ask "what was done yesterday, by anyone, including providers?"

## Go deeper

Choosing the best test is information theory. With eight equally likely faults you need at least three yes/no answers (2×2×2 = 8); a test that is "yes" for four of them gives a full bit, one that is "yes" for a single fault gives little on average. When some faults are far more common, ask about those first — the same reason frequent letters are short in Morse code. Your organisation's frequencies are knowable: count the causes in last year's tickets.

People reason badly under stress in predictable ways — **anchoring** on the first idea and **confirmation bias**, seeing only what fits. Pilots and surgeons use checklists because knowing about these errors does not prevent them; your record table is a checklist with the same purpose.

**Think it through:** a fault disappears while you investigate and the manager says "good, close it". What do you do? *(Close the incident but open a problem record: what is known, which evidence was gathered, and what will be captured automatically next time. A fault that repairs itself also returns by itself.)*

## Check yourself

1. By address works, by name fails. How many of the seven areas remain?
2. "No route to host" for a machine on your own subnet — what do you check first?
3. The page works for everyone except one user. Where do you *not* look?
4. `test` shows the small page fine (by address and name) but the large file failing. Which two theories remain, and what single test separates them?
5. Why copy the health baseline *before* breaking anything?

**Answers.**
1. One — the name (DNS). By-address success already cleared address, link, gateway, routing and the service.
2. The neighbour table (`ip neigh`) for `FAILED` — on your own subnet it is an ARP/link/VLAN problem, not routing.
3. At the server itself, its firewall in general, or the core route — those would break it for everyone, not one user; look near that one user (their address, VLAN, cache).
4. MTU and loss. Send twenty large, do-not-fragment pings: loss loses *some*, MTU loses *all* — all-or-nothing means MTU.
5. So you can say what is *different* during the fault. "Different from healthy" is the fastest route to a theory, and you cannot compute it without the healthy snapshot.

## Your variation

Add two new faults to `break.sh` chosen so your decision tree cannot tell them apart — then repair the tree. Designing a fault your method misses is the fastest way to improve the method.

## Workplace note

Say your method aloud during incidents: "I am testing by address because it removes six causes at once." It calms the room, invites good ideas, and teaches the junior beside you how to think instead of how to restart.
