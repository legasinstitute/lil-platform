---
id: m2-virtual-networks
lang: en
title: "Build a virtual network with Linux namespaces"
minutes: 210
outcomes:
  - "Build hosts, switches, cables and routers from kernel features."
  - "Write a small library so that networks become repeatable code."
  - "Verify a network with tests rather than by eye."
  - "Relate what you built to containers and cloud networks."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Build me a lab I can throw away

I will not let anyone practise on the live network, and I cannot buy every trainee a rack of switches. So we build networks in software: real Linux switching and routing — no simulation — created in a second and deleted in another.

From this week on, every design at KFL is tested this way before a single live device is touched. Write me the small library we will all build on.

## Before you begin

You need root and the `iproute2` tools you have used all along. Everything runs on one machine; nothing leaves it.

```console
$ mkdir -p ~/lil/net/w04-switching && cd ~/lil/net/w04-switching
$ command -v ip sysctl >/dev/null && echo "tools present"
tools present
```

The one idea to hold: **a network built by hand is a one-off; a network built by a script is a description that runs — reviewable, repeatable, testable and reversible.** This week you stop typing networks and start *writing* them. The library you build (`lab.sh`) is reused by every later week, so the time you spend understanding it now pays back many times. And the habit that makes it trustworthy is the one professionals live by: a script should not tell you it *built* a network — it should tell you the network *works*, by testing itself.

## Concept

### Four building blocks

Everything in a network has a Linux equivalent you can create with one command:

| Real thing | Linux feature | Command |
|---|---|---|
| computer or router | network namespace: its own interfaces, addresses, routes, firewall | `ip netns add` |
| cable | veth pair: two interfaces; what enters one leaves the other | `ip link add A type veth peer name B` |
| switch | bridge: learns MACs and forwards (last lesson) | `ip link add br0 type bridge` |
| router | a namespace with forwarding turned on | `sysctl net.ipv4.ip_forward=1` |

This is not a toy. It is exactly how containers get their network: when Docker starts a container it creates a namespace, a veth pair and a bridge port. Kubernetes and many cloud platforms use the same parts at scale. Learn them here and container networking holds no mystery later.

### The lifecycle of an interface

An interface is useful only after five things are true, in order:

| Step | Requirement | Usual failure |
|---|---|---|
| 1 | the interface exists | typo in the name |
| 2 | it is in the right namespace | created in the wrong place |
| 3 | it has an address | forgot `addr` |
| 4 | it is **up** | moving it into a namespace set it down |
| 5 | the namespace has a route beyond its subnet | forgot the gateway/route |

When something fails, check those five in that order. Most mistakes are number 4 — an interface goes down when it is moved into a namespace, and you must bring it up again.

### Networks as code

You *could* type the commands. By the third network you would make a mistake, and you could not tell a colleague exactly what you built. A script is a description that runs: it can be reviewed, repeated, tested and rolled back. That idea — **infrastructure as code** — is how serious organisations run networks. Three habits make such scripts trustworthy:

- **Start clean.** Delete your previous lab first, so the result never depends on history.
- **Touch only what is yours.** Every name in our library starts with `kfl-`, so `clean` can never remove someone else's namespace.
- **Stop at the first error.** `set -euo pipefail` ends the script the moment a command fails, instead of building half a network and hiding the cause.

## Watch it done

Aminata's first version is long and repetitive. She turns the repeated parts into verbs — `node`, `switch`, `router`, `wire`, `addr`, `gw` — and then two offices with a router between them fit on one screen, ending in three lines that *prove* it works:

```console
$ bash first-net.sh up
ok    ama -> 10.20.1.11
ok    ama -> 10.20.2.10
ok    cat -> 10.20.1.11
```

"The last three lines are the important ones," she says. "The script does not tell me it *built* the network — it tells me the network *works*. I can change anything now and know in one second whether I broke it."

## Lab

### Part A. Once by hand

1. Build two machines and one cable with raw commands. Do not skip this — you need to have felt each step before you hide it behind a verb.

```bash
sudo ip netns add kfl-a; sudo ip netns add kfl-b
sudo ip link add va netns kfl-a type veth peer name vb netns kfl-b
sudo ip -n kfl-a addr add 10.0.0.1/24 dev va; sudo ip -n kfl-b addr add 10.0.0.2/24 dev vb
sudo ip -n kfl-a link set va up; sudo ip -n kfl-b link set vb up
sudo ip netns exec kfl-a ping -c 2 10.0.0.2
sudo ip netns del kfl-a; sudo ip netns del kfl-b
```

### Part B. Build your library

2. This is the library every later week uses. Type it and, as you go, write a one-line comment in your own words above each verb.

Save this as `lab.sh`:

```bash
# file: lab.sh
# KFL lab helpers: a few verbs for building networks out of Linux namespaces.
set -euo pipefail
[ "$(id -u)" = 0 ] || exec sudo -E bash "$0" "$@"
P=kfl-                                    # prefix: we only ever touch our own namespaces

node()   { ip netns add "$P$1"; ip -n "$P$1" link set lo up; }
router() { node "$1"; run "$1" sysctl -qw net.ipv4.ip_forward=1; }
switch() { node "$1"; ip -n "$P$1" link add br0 type bridge; ip -n "$P$1" link set br0 up; }
wire()   { ip link add "$2" netns "$P$1" type veth peer name "$4" netns "$P$3"
           ip -n "$P$1" link set "$2" up; ip -n "$P$3" link set "$4" up; }
port()   { ip -n "$P$1" link set "$2" master br0; }        # plug an interface into a switch
addr()   { ip -n "$P$1" addr add "$3" dev "$2"; }
gw()     { ip -n "$P$1" route replace default via "$2"; }
route()  { ip -n "$P$1" route replace "$2" via "$3"; }
run()    { local n=$1; shift; ip netns exec "$P$n" "$@"; }
clean()  { local n; for n in $(ip netns list | awk '{print $1}' | grep "^$P" || true); do
             ip netns pids "$n" | xargs -r kill 2>/dev/null || true; ip netns del "$n"; done; }
can()    { run "$1" ping -c1 -W1 "$2" >/dev/null 2>&1; }   # can A reach B?
say()    { printf '\n== %s\n' "$*"; }
```

Two lines need care: the second line of code restarts the script with root when needed (the `exec sudo -E` line), and `clean` stops any programs running inside your namespaces before deleting them — otherwise a left-behind server holds the namespace open.

### Part C. Build and verify a network

3. Build two offices and a router with the library, ending in self-tests.

Save this as `first-net.sh`:

```bash
# file: first-net.sh
# Two offices and a router, built with your own helper library. Usage: bash first-net.sh up|down
source ./lab.sh
clean; [ "${1:-up}" = down ] && exit 0
router r1
switch sw1; wire r1 lan1 sw1 uplink; port sw1 uplink; addr r1 lan1 10.20.1.1/24
switch sw2; wire r1 lan2 sw2 uplink; port sw2 uplink; addr r1 lan2 10.20.2.1/24
for h in "ama sw1 10.20.1.10 10.20.1.1" "ben sw1 10.20.1.11 10.20.1.1" "cat sw2 10.20.2.10 10.20.2.1"; do
  set -- $h
  node "$1"; wire "$1" eth0 "$2" "$1"; port "$2" "$1"; addr "$1" eth0 "$3/24"; gw "$1" "$4"
done
for t in "ama 10.20.1.11" "ama 10.20.2.10" "cat 10.20.1.11"; do set -- $t
  can "$1" "$2" && echo "ok    $1 -> $2" || echo "FAIL  $1 -> $2"; done
```

```console
$ bash first-net.sh up
ok    ama -> 10.20.1.11
ok    ama -> 10.20.2.10
ok    cat -> 10.20.1.11
```

4. **Draw it from the script alone** — every namespace, interface, address and cable — then check your drawing against reality with `sudo ip netns exec kfl-r1 ip -br addr` and `sudo ip netns exec kfl-sw1 bridge link`.

5. **Extend it.** Add a third office, `10.20.3.0/24`, with two machines and tests for it. You should need about four new lines — that economy is the payoff of the library. **Try it yourself:** before running, predict how many of your new tests will pass on the first try, and if any fail, which of the five lifecycle steps you forgot.

### Part D. Break it, then relate it to the real world

6. **Break it five ways**, one per lifecycle step: remove an interface, create it in the wrong namespace, remove an address, take a link down, delete a default route. Record the exact symptom and the one command that revealed each. Keep this table — it is your best friend in week 9.
7. **Compare with a container.** If you have Docker or Podman, start a container and find its veth pair and bridge on your machine with `ip -br link` and `bridge link`. Name the parts you now recognise.

## Common mistakes

- Running `ip addr` in your normal terminal and wondering where the lab went — you must look *inside* the namespace (`ip -n kfl-... addr` or `ip netns exec`).
- Interface names longer than 15 characters; the kernel refuses them.
- Two machines with the same address, copied from the line above.
- Forgetting that a router needs forwarding turned on — Linux silently discards packets destined for others by default.

## Go deeper

A bridge can also carry an address of its own, making one box both switch and router — Docker does exactly this: `docker0` is a bridge *and* the containers' default gateway, with address translation taking them outside.

Performance is real: a veth pair moves several gigabits per second because no hardware is involved, only a kernel function call. Measure yours with `iperf3`. When even that is too slow, engineers bypass parts of the stack with eBPF, XDP and SR-IOV — you do not need them now, but you know what problem they solve.

**Think it through:** two containers on one computer reach the internet but not each other. Where do you look? *(Are they on the same bridge or two different ones? Same bridge → a firewall rule between bridge ports is dropping inter-container traffic. Different bridges → a missing route, or the deliberate isolation Docker places between separate networks.)*

## Check yourself

1. `ping: Network is unreachable` points to which of the five lifecycle steps?
2. Why does the script delete the old lab before building a new one?
3. You moved an interface into a namespace and it cannot be pinged, though the address is set. Which step did you most likely miss?
4. Why does every name in the library start with `kfl-`?
5. The tests print `ok ama -> 10.20.1.11` but `FAIL ama -> 10.20.2.10`. The offices are on different subnets. What is the single most likely cause?

**Answers.**
1. Step 5 (no route beyond the subnet) — or step 3, no address at all. "Unreachable" means the machine has no route to that destination.
2. So the result is identical every run, no matter what was built before; a lab that depends on history cannot be trusted or reproduced.
3. Step 4 — moving an interface into a namespace sets it *down*; you must bring it up again.
4. So `clean` can safely delete every lab namespace by prefix and can never remove a namespace that belongs to something else on the machine.
5. Within-office (same subnet) works, so addresses and links are fine; cross-office fails → the router is not forwarding (forwarding not enabled), or `cat`/`ama` lack a default route to `r1`.

## Your variation

Write `graph.sh` that reads the live namespaces and prints a diagram in Mermaid. A diagram generated from the running system can never drift out of date — which is more than can be said for most network diagrams in most companies.

## Workplace note

"I tested it in a copy of the network first — here is the script" is the sentence that gets a change approved without a meeting. Very few candidates for junior posts can say it, and it is almost entirely what this week teaches you to do.
