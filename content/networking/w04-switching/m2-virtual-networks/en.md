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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Build me a lab I can throw away

I will not let anyone practise on the live network, and I cannot buy every trainee a rack. So we build networks in software: real Linux switching and routing, no simulation, created in a second and deleted in another.

From this week on, every design at KFL is tested this way before a single live device is touched.

## Concept

### Four building blocks

| Real thing | Linux feature | Command |
|---|---|---|
| computer or router | network namespace: a separate copy of interfaces, addresses, routes and firewall | `ip netns add` |
| cable | veth pair: two interfaces, and what enters one leaves the other | `ip link add A type veth peer name B` |
| switch | bridge: learns MACs and forwards, as in the last lesson | `ip link add br0 type bridge` |
| router | a namespace with forwarding turned on | `sysctl net.ipv4.ip_forward=1` |

This is not a teaching toy. It is how containers get their network. When Docker starts a container it makes a namespace, a veth pair and a bridge port. Kubernetes and many cloud platforms use the same parts at large scale. Learn them here, and container networking will hold no mystery.

### The lifecycle of an interface

An interface must (1) exist, (2) be in the right namespace, (3) have an address, and (4) be **up**. Then the namespace needs (5) a route to anywhere beyond its own subnet. When something fails, check those five in order. Most mistakes are number 4, usually because an interface goes down when it is moved into a namespace.

### Networks as code

You could type the commands. By the third network you would make a mistake, and you could not tell a colleague exactly what you built. A script is a description that runs. It can be reviewed, repeated, tested and rolled back. This idea, **infrastructure as code**, is how serious organisations run networks.

Three habits make such scripts trustworthy:

- **Start clean.** Delete your previous lab first, so the result never depends on history.
- **Touch only what is yours.** Every name in our library starts with `kfl-`.
- **Stop at the first error.** `set -euo pipefail` ends the script when a command fails, rather than building half a network.

## Watch it done

Aminata's first version is long and repetitive. She turns the repeated parts into verbs, and then the whole of two offices with a router fits on a screen:

```text
$ bash first-net.sh up
ok    ama -> 10.20.1.11
ok    ama -> 10.20.2.10
ok    cat -> 10.20.1.11
```

"The last three lines are the important ones," she says. "The script does not tell me that it *built* the network. It tells me that the network *works*. I can change anything now, and I will know in one second if I broke it."

## Lab

**1. Once by hand.** Build two machines and one cable with raw commands. Do not skip this. You need to have felt each step.

```bash
sudo ip netns add kfl-a; sudo ip netns add kfl-b
sudo ip link add va netns kfl-a type veth peer name vb netns kfl-b
sudo ip -n kfl-a addr add 10.0.0.1/24 dev va; sudo ip -n kfl-b addr add 10.0.0.2/24 dev vb
sudo ip -n kfl-a link set va up; sudo ip -n kfl-b link set vb up
sudo ip netns exec kfl-a ping -c 2 10.0.0.2
sudo ip netns del kfl-a; sudo ip netns del kfl-b
```

**2. Build your library.** Save this as `lab.sh`. All later weeks use it.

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

Read each function and write a one-line comment in your own words. Two lines need care: the second line of code restarts the script with administrator rights when needed, and `clean` stops programs running inside your namespaces before it deletes them.

**3. Build the first network.**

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

**4. Draw it** from the script alone: every namespace, interface, address and cable. Then check your drawing with `sudo ip netns exec kfl-r1 ip -br addr` and `sudo ip netns exec kfl-sw1 bridge link`.

**5. Extend it.** Add a third office, 10.20.3.0/24, with two machines, and tests for it. You should need about four new lines.

**6. Break it five ways**, one for each step of the lifecycle: remove an interface, put it in the wrong namespace, remove an address, take a link down, delete a default route. Record the symptom and the one command that revealed each. This table will be your best friend in week 9.

**7. Compare with a container.** If you have Docker or Podman, start a container and find its veth pair and bridge on your machine with `ip -br link` and `bridge link`. Name the parts you recognise.

## Common mistakes

- Running `ip addr` in your normal terminal and wondering where the lab went. You must look *inside* the namespace.
- Interface names longer than 15 characters. The kernel refuses them.
- Two machines with the same address, copied from the line above.
- Forgetting that a router needs forwarding switched on. Linux throws away packets for others by default, silently.

## Go deeper

A bridge can also have an address of its own, which makes one box both switch and router. Docker does this: `docker0` is a bridge and also the containers' default gateway, and address translation takes them to the outside.

Performance is real too. A veth pair moves several gigabits per second because no hardware is involved, only a function call in the kernel. Measure yours with `iperf3`. When that is still too slow, engineers skip parts of the stack with technologies such as eBPF, XDP and SR-IOV. You do not need them now, but you know what they are avoiding.

**Think it through:** two containers on one computer cannot reach each other, though both reach the internet. Where do you look? (Same bridge or two different ones? If the same, a firewall rule between bridge ports. If different, a missing route or the isolation that Docker adds between networks on purpose.)

## Check yourself

1. Which of the five lifecycle steps does `ping: Network is unreachable` point to?
2. Why does the script delete the old lab before building?

**Answers.** 1: number 5, no route; or no address at all. 2: so that the result is the same every time, whatever happened before.

## Your variation

Write `graph.sh`, which reads the live namespaces and prints a diagram in the Mermaid language. A diagram drawn from the running system can never be out of date.

## Workplace note

"I tested it in a copy of the network first, here is the script" is a sentence that gets a change approved. Few candidates for junior posts can say it.
