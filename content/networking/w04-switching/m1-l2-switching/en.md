---
id: m1-l2-switching
lang: en
title: "Layer 2: MAC, switching and broadcast domains"
minutes: 150
outcomes:
  - "Explain how a switch learns, forwards, floods and forgets."
  - "Follow ARP from question to answer and read the neighbour table."
  - "Explain broadcast domains, loops and why spanning tree exists."
  - "Recognise ARP spoofing and name the controls that stop it."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** The printer that answers for someone else

In Makeni, one printer's address works for some staff and opens a *different* printer for others. The technician changed the printer, the cable and the switch port. Nobody looked at the two tables that decide where a frame actually goes.

Learn to read them. Both live on every network you will ever work on, and together they explain almost every "it works for some people" mystery you will meet.

## Before you begin

You need root and network namespaces (the same tools as earlier weeks), plus `tcpdump` and the `bridge` command (from `iproute2`). No internet.

```console
$ mkdir -p ~/lil/net/w04-switching && cd ~/lil/net/w04-switching
$ command -v ip bridge tcpdump >/dev/null && echo "tools present"
tools present
```

The one idea to hold: **inside one network, IP is not enough — delivery happens by MAC address, and two separate tables decide where a frame goes.** Your machine's *neighbour table* answers "which MAC owns this IP?"; the switch's *forwarding table* answers "which port leads to that MAC?". Read either one alone and you get half the story. The Makeni fault, and most faults like it, live in the gap between the two tables — so you will learn to read both and line them up.

## Concept

### Inside one network, IP is not enough

Your machine wants to reach 10.20.1.12, a neighbour on its own subnet. Ethernet does not understand IP — it delivers to **MAC addresses**, 48-bit numbers such as `02:00:00:00:00:02`, one per interface. So two questions must be answered before a frame can move: *which MAC has this IP?* (answered by ARP, on your machine) and *which cable leads to that MAC?* (answered by the switch).

### ARP: asking the room

Your machine broadcasts "who has 10.20.1.12? Tell 10.20.1.11" to the broadcast MAC `ff:ff:ff:ff:ff:ff`. Everyone on the network hears it; only the owner answers, directly. Your machine caches the answer in its **neighbour table** and you read it with `ip neigh`:

| State | Meaning |
|---|---|
| REACHABLE | confirmed recently |
| STALE | known, will be re-checked when next used — this is normal, not a fault |
| DELAY / PROBE | in the middle of re-confirming |
| FAILED | asked and nobody answered: wrong address, wrong VLAN, or the machine is off |

`FAILED` is one of the most useful words in troubleshooting: it says the fault is on *this* network, before any router is involved. IPv6 does the same job with Neighbour Discovery, using ICMPv6 and multicast instead of broadcast.

### How a switch thinks

A switch keeps one table — MAC address to port — and has exactly four behaviours, none of them configured:

| Behaviour | Trigger | Action |
|---|---|---|
| Learn | any frame arrives | record its *source* MAC against the port it came in on |
| Forward | destination MAC is known | send only to that one port |
| Flood | destination unknown, or a broadcast | send to every port except the one it came from |
| Forget | entry unused for ~300 s | delete it, because devices move |

Because it learns only from traffic a device *sends*, a device that only listens and never speaks stays unknown — and frames for it are flooded to everyone. Keep that in mind; it is the root of a subtle fault in Go deeper.

### Broadcast domains

A broadcast reaches every device in the same layer-2 network — that area is the **broadcast domain**. Every machine must stop and inspect every broadcast. With 50 machines you never notice; with 2,000 it is a constant tax, and one faulty network card can disturb all of them. Routers do not forward broadcasts, so each subnet behind a router is its own domain. VLANs (two lessons from now) draw the same border *inside* one switch.

### Loops are fatal

IP packets carry a time-to-live; Ethernet frames do not. Connect two switches with two cables and one broadcast circles for ever, copied at every pass, until the network carries nothing else. That is a **broadcast storm**, and it takes seconds, not minutes. The **spanning tree protocol** prevents it: switches elect a root, map every path, and block the spare ones; if an active link fails, a blocked one opens. It is also why a port can take many seconds to come up after you plug in a cable, unless it is marked as an edge port.

## Watch it done

Aminata puts three PCs on one switch and pings pc1 → pc2, then reads both tables:

```console
$ sudo ip netns exec kfl-pc1 ip neigh
10.20.1.12 dev eth0 lladdr 02:00:00:00:00:02 REACHABLE
$ sudo ip netns exec kfl-sw bridge fdb show br br0 | grep -v permanent
02:00:00:00:00:01 dev port1 master br0
02:00:00:00:00:02 dev port2 master br0
02:00:00:00:00:03 dev port3 master br0
```

"Two tables. The PC knows which *MAC* owns the address; the switch knows which *port* has the MAC. For Makeni I need both. If two staff machines show *different MACs* for the printer's address, then two devices are claiming one IP. I ask the switch which ports those two MACs are on, walk there, and look at what is plugged in." It was a new printer, cloned from the settings of an old one that was still connected.

## Lab

### Part A. Build the switch and watch it learn

1. Type the lab. Three PCs hang off one Linux bridge acting as a switch.

Save this as `switch-lab.sh`:

```bash
# file: switch-lab.sh
# Three PCs on one switch. Usage: bash switch-lab.sh up|down
set -euo pipefail
[ "$(id -u)" = 0 ] || exec sudo bash "$0" "$@"
for n in pc1 pc2 pc3 sw; do ip netns del kfl-$n 2>/dev/null || true; done
[ "${1:-up}" = down ] && exit 0
ip netns add kfl-sw; ip -n kfl-sw link add br0 type bridge; ip -n kfl-sw link set br0 up
for i in 1 2 3; do
  ip netns add kfl-pc$i; ip -n kfl-pc$i link set lo up
  ip link add eth0 netns kfl-pc$i address 02:00:00:00:00:0$i type veth peer name port$i netns kfl-sw
  ip -n kfl-sw  link set port$i master br0;  ip -n kfl-sw link set port$i up
  ip -n kfl-pc$i addr add 10.20.1.1$i/24 dev eth0; ip -n kfl-pc$i link set eth0 up
done
echo "Ready: pc1 10.20.1.11, pc2 10.20.1.12, pc3 10.20.1.13"
```

2. **Watch learning happen.** Flush the switch's memory (`sudo ip netns exec kfl-sw bridge fdb flush dev port1`, and the same for port2, port3), capture on pc3 (`sudo ip netns exec kfl-pc3 tcpdump -e -n -i eth0`), then ping pc1 → pc2. pc3 sees the ARP broadcast. Does it see the ping itself? Explain from the four behaviours. **Try it yourself:** predict, before you run it, whether pc3 sees the *first* ping reply differently from the *second*, and why (hint: learning happens on the first frame).

### Part B. Flood, conflict, spoof

3. **Catch a flood.** Give pc1 a permanent false neighbour and ping it:

```console
$ sudo ip netns exec kfl-pc1 ip neigh replace 10.20.1.99 lladdr 02:00:00:00:00:99 dev eth0
$ sudo ip netns exec kfl-pc1 ping -c2 10.20.1.99
```

pc3 now sees *every* ping to .99. Say why, using "Flood".

4. **Reproduce Makeni.** Give pc3 pc2's address (`sudo ip netns exec kfl-pc3 ip addr add 10.20.1.12/24 dev eth0`). On pc1, flush the neighbour table and ping 10.20.1.12 several times, flushing between attempts; record which MAC wins each time. Then detect it the professional way — `sudo ip netns exec kfl-pc1 tcpdump -n -e arp` shows two different answers to the one question. Two answers to "who has 10.20.1.12?" **is** the fault.

5. **See a spoof — your own lab only.** Put pc3's address back, then have pc3 announce itself as pc2 unasked:

```python
# file: gratuitous.py
"""Send one unrequested ARP reply. For your own lab only: on a real network this is an attack.
Usage: python3 gratuitous.py IFACE CLAIMED_IP"""
import fcntl, socket, struct, sys
iface, ip = sys.argv[1], socket.inet_aton(sys.argv[2])
s = socket.socket(socket.AF_PACKET, socket.SOCK_RAW); s.bind((iface, 0))
mac = s.getsockname()[4]; everyone = b"\xff" * 6
s.send(everyone + mac + b"\x08\x06" + struct.pack("!HHBBH", 1, 0x0800, 6, 4, 2) + mac + ip + everyone + ip)
print(f"{mac.hex(':')} now claims {sys.argv[2]}")
```

Look at pc1's neighbour table before and after. Nothing was asked and nothing was verified — ARP trusts everyone. Write one sentence each on how these four controls help: DHCP snooping with dynamic ARP inspection, 802.1X port authentication, encryption (HTTPS/SSH) above it, and smaller broadcast domains.

6. **Write the runbook** "One IP address, two devices", for a technician: the exact commands (`ip neigh`, `tcpdump -e arp`, `bridge fdb show`) and what each answer means.

## Common mistakes

- Expecting a neighbour entry for a machine on another subnet. You will only ever see the *router's* MAC for off-subnet destinations.
- Adding a second cable between two small switches "for speed". Without spanning tree or link aggregation, that is a storm, not a speed-up.
- Clearing a table before you write down what it said. That destroys the evidence you are trying to gather.
- Reading STALE as a fault. It is normal — the entry is simply due for a re-check.

## Go deeper

Spanning tree avoids loops by *wasting* links. Modern designs avoid both. **Link aggregation** (LACP) bonds several cables into one logical link used all at once. In data centres, every link is routed at layer 3 and used simultaneously, and layer-2 networks ride on top inside tunnels (VXLAN) with a routing protocol spreading the MAC information (EVPN). The reason is exactly what you saw in the lab: flooding and learning do not scale.

The forwarding table is also an attack surface. Flood it with invented source MACs and a simple switch, its table full, begins to flood *everything* — so an attacker on any port can listen to all traffic. **Port security** limits how many MACs one port may learn, which is the defence.

**Think it through:** a camera on a quiet network stops being reachable about five minutes after its last traffic and returns when someone restarts it. What do you suspect? *(It speaks rarely, so something along the path forgets its MAC after the ~300 s age timer and — if that device does not flood unknown destinations — frames for it are dropped rather than flooded. Fix with a longer age time, a static entry, or a keep-alive that makes the camera speak.)*

## Check yourself

1. A switch receives a frame for a MAC it has never seen. What does it do?
2. `ip neigh` shows FAILED for the default gateway. Name three distinct causes.
3. Does a router forward an ARP request from one subnet to another?
4. pc3 (passive, never sends) should receive a frame, but the switch has forgotten its MAC. What happens to the frame, and why did the switch forget?
5. Two machines show different MACs for one printer's IP. Which command proves it, and what is the likely cause?

**Answers.**
1. It floods the frame out of every port except the one it arrived on, and learns the source MAC against the incoming port.
2. Wrong VLAN (you cannot ARP across a VLAN boundary); the gateway is down or its address is wrong; a cable/Wi-Fi fault on this segment.
3. No. ARP is layer 2 and stays within one broadcast domain; the router answers for itself but does not relay the broadcast.
4. It is flooded to all ports (unknown destination) — unless a device in the path declines to flood, in which case it is dropped. The switch forgot because pc3 never sent a frame to refresh its entry before the ~300 s age timer.
5. `tcpdump -n -e arp` (or comparing each machine's `ip neigh`) shows two different answers to "who has <IP>?". The likely cause is a duplicate address — two devices configured with the same IP, as in Makeni.

## Your variation

Write `arpwatch.sh`: every ten seconds save the neighbour table and print a warning when the MAC behind a known IP changes. You have built a basic spoofing alarm. Decide how it should treat a *legitimate* replacement (a swapped network card) versus an attack — a hard, real problem with no perfect answer.

## Workplace note

When someone says "it works for some people", think of a table that differs between them. ARP, DNS and routing caches explain most of those mysteries, and the engineer who reaches for the table instead of swapping the cable is the one who fixes it before lunch.
