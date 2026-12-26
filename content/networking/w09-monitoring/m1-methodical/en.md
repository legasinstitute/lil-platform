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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Stop guessing

Two engineers worked on the same fault yesterday. One restarted things for three hours. The other asked four questions and fixed it in twelve minutes. The second is not cleverer. She has a method.

I have built a small network that breaks in eight ways. Users always say the same sentence: "I cannot use the portal." Learn to find out which of the eight it is.

## Concept

### The method

1. **Define** the problem precisely. Who, what, since when, what still works? "Nobody" and "I" are different faults.
2. **Ask what changed.** Most faults follow a change.
3. **Form theories**, more than one.
4. **Choose the test that splits them best.** Not the easiest, and not your favourite.
5. **Test, write down the result, cross out theories.**
6. **Change one thing.** If it does not help, *put it back*.
7. **Confirm with the user's own action**, not with ping.
8. **Record** the cause and prevent it.

### Splitting beats walking

There are about seven things between a user and a page: address, local link, gateway, route there, route back, name, service. Checking from the bottom up takes up to seven tests. A test in the *middle* removes half at once. For example `curl http://10.20.2.20/` by address, from the user's machine: if it works, layers 1 to 4 *and* the service are proven, and only the name is left. One test, six theories gone.

Good middle tests:

| Test from the user's machine | If it works, you know |
|---|---|
| fetch the page by **address** | everything except DNS and large transfers |
| ping the **server** | path both ways for small packets |
| ping the **gateway** | your address, mask, cable, VLAN |
| a **different service** on the same server | the path; the fault is in the first service |
| the same service from a **different user** | the service; the fault is near the first user |

### Reading the exact error

Users say "it does not work". Programs are more precise:

| Message | Meaning |
|---|---|
| Network is unreachable | this machine has no route |
| No route to host | the neighbour did not answer ARP, or a router said so |
| Connection refused | the host answered: nothing listens there |
| Connection timed out | silence: filter, black hole or no return path |
| Could not resolve host | DNS |
| starts, then hangs | MTU, loss, or a slow server |

### Evidence before cure

Restarting often "fixes" a fault and destroys the evidence of its cause, so it returns. If the business needs a restart *now*, spend 60 seconds first: save addresses, routes, neighbour table, sockets and the last logs. Then restart.

## Watch it done

```text
$ bash break.sh break
Ticket: 'I cannot use the portal.' Your move.
$ bash break.sh test
ok    small page by address
ok    small page by name
FAIL  large file
```

Aminata thinks aloud. "By address works, by name works. So not DNS, not routing, not the service. Only *size* differs. My theory is MTU, and the competing theory is loss. One test separates them: twenty large pings that may not be split. Loss would lose some. MTU loses all."

```bash
sudo ip netns exec kfl-pc ping -M do -s 1400 -c 20 10.20.2.20    # none return
sudo ip netns exec kfl-pc ping -M do -s 1100 -c 20 10.20.2.20    # all return
```

"All or nothing, so it is MTU. Time: three minutes. Restarts: none."

## Lab

**1. Build the breaking network.** Do not read the `break_` function. Copy the file without looking.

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

**2. Learn what healthy looks like.** Run `bash break.sh up`. Record from the user's machine: `ip -br addr`, `ip route`, `ip neigh`, `cat /etc/resolv.conf`, and a successful `curl -v`. Without this page you cannot say what is *different* later.

**3. Solve ten random faults.** `bash break.sh break` picks one. For each, keep a record:

| Step | Theory list | Test chosen, and why | Result | Theories left |
|---|---|---|---|---|

Name the cause *and* the evidence, repair it by hand, and confirm with `bash break.sh test`. Only then run `reveal`.

**4. Improve your tree.** Draw a decision tree with at most four tests that separates all eight faults. (With four yes-or-no questions you can separate sixteen.) Try it on new faults and count your average number of tests.

**5. Two at once.** Modify the script so that it plants *two* faults. Explain why "change one thing at a time and put it back" now matters even more.

**6. Hand over.** Stop in the middle of a fault and give another learner only your record. Can they continue without asking you anything?

## Common mistakes

- Testing from your own desk, not the user's.
- Changing three things and not knowing which one helped.
- Falling in love with the first theory and looking only for proof of it. Look for the test that would *kill* it.
- Believing "nothing changed". Ask "what was done yesterday, by anyone, including providers?"

## Go deeper

Choosing the best test is information theory. If eight faults are equally likely, you need at least three yes-or-no answers, because 2 x 2 x 2 = 8. A test that is "yes" for four of them gives one full bit. A test that is "yes" for one of them gives much less on average. When some faults are far more common, you ask about those first, for the same reason that frequent letters are short in Morse code. In your organisation the frequencies are known: count the causes in last year's tickets.

People reason badly under stress in predictable ways: **anchoring** on the first idea, and **confirmation bias**, seeing only what fits. Pilots and surgeons use checklists because knowing about these errors does not prevent them. Your record table is a checklist with the same purpose.

**Think it through:** a fault disappears while you investigate. The manager says "good, close it". What do you do? (Close the incident and open a problem record. State what is known, which evidence was collected, and what will be captured automatically the next time. A fault that repairs itself also comes back by itself.)

## Check yourself

1. By address works, by name fails. How many of the seven areas remain?
2. "No route to host" for a machine on your own subnet: what do you check first?
3. The page works for everyone except one user. Where do you *not* look?

**Answers.** 1: one, the name. 2: the neighbour table, for FAILED. 3: at the server, its firewall in general and the route in the core.

## Your variation

Add two new faults of your own to `break.sh`, choosing ones that your decision tree cannot separate. Then repair the tree.

## Workplace note

Say your method aloud during incidents: "I am testing by address because it removes six causes at once." It calms the room, invites good ideas, and teaches the junior next to you.
