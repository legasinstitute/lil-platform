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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** The printer that answers for someone else

In Makeni, one printer's address works for some staff and opens a *different* printer for others. The technician changed the printer, the cable and the switch port. Nobody looked at the two tables that decide where a frame goes.

Learn to read them. Both live on every network you will ever work on.

## Concept

### Inside one network, IP is not enough

Your machine wants to send to 10.20.1.12, a neighbour on its own subnet. Ethernet does not understand IP. It delivers to **MAC addresses**, 48-bit numbers such as `02:00:00:00:00:02`, one per network interface. So two questions must be answered: *which MAC has this IP?* and *which cable leads to that MAC?* The first is answered by ARP, on your machine. The second is answered by the switch.

### ARP: asking the room

Your machine broadcasts "who has 10.20.1.12? Tell 10.20.1.11" to `ff:ff:ff:ff:ff:ff`. Everyone hears it. Only the owner answers, directly. Your machine remembers the answer in its **neighbour table** for a while. Read it with `ip neigh`:

| State | Meaning |
|---|---|
| REACHABLE | confirmed recently |
| STALE | known, will be checked when next used; this is normal |
| FAILED | asked and nobody answered: wrong address, wrong VLAN, or the machine is off |

`FAILED` is one of the most useful words in troubleshooting. It says that the fault is on *this* network, before any router.

IPv6 does the same job with Neighbour Discovery, using ICMPv6 and multicast in place of broadcast.

### How a switch thinks

A switch keeps one table: MAC address to port. It has four behaviours:

1. **Learn.** When a frame arrives, note its *source* MAC and the port it came in on.
2. **Forward.** If the *destination* MAC is known, send only to that port.
3. **Flood.** If it is unknown, or is a broadcast, send to every port except the one it came from.
4. **Forget.** Remove entries not seen for a while, usually 300 seconds, because devices move.

Nobody configures this. The switch learns from traffic. It also means that a device which only listens and never speaks is unknown, and frames for it are flooded to everyone.

### Broadcast domains

A broadcast reaches every device in the same layer 2 network. That area is the **broadcast domain**. Every machine must stop and look at every broadcast. With 50 machines you will never notice. With 2,000 it is a constant tax, and one faulty network card can disturb all of them. Routers do not forward broadcasts, so each subnet behind a router is its own domain. VLANs, two lessons from now, create the same border inside one switch.

### Loops are fatal

IP packets have a time-to-live. Ethernet frames do not. Connect two switches with two cables, and one broadcast circles for ever, copied at every pass, until the network carries nothing else. This is a **broadcast storm**, and it takes seconds. The **spanning tree protocol** prevents it: switches elect a root, find all paths, and block the spare ones. If an active link fails, a blocked one opens. This is also why a port may take many seconds to start after you plug in a cable, unless it is marked as an edge port.

## Watch it done

Aminata puts three PCs on one switch and pings from pc1 to pc2:

```text
$ sudo ip netns exec kfl-pc1 ip neigh
10.20.1.12 dev eth0 lladdr 02:00:00:00:00:02 REACHABLE

$ sudo ip netns exec kfl-sw bridge fdb show br br0 | grep -v permanent
02:00:00:00:00:01 dev port1 master br0
02:00:00:00:00:02 dev port2 master br0
02:00:00:00:00:03 dev port3 master br0
```

"Two tables. The PC knows which *MAC* has the address. The switch knows which *port* has the MAC. For Makeni I need both. If two staff machines show *different MACs* for the printer's address, two devices are claiming one IP. Then I ask the switch which ports those two MACs are on, walk there, and look at what is plugged in."

It was a new printer, copied from the settings of an old one that was still connected.

## Lab

**1. Build the switch.**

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

**2. Watch learning happen.** Clear the switch's memory with `sudo ip netns exec kfl-sw bridge fdb flush dev port1` (repeat for port2 and port3). Capture on pc3 with `sudo ip netns exec kfl-pc3 tcpdump -e -n -i eth0`. Ping from pc1 to pc2. pc3 sees the ARP broadcast. Does it see the ping? Explain from the four behaviours.

**3. Catch a flood.** Give pc1 a permanent, false neighbour: `sudo ip netns exec kfl-pc1 ip neigh replace 10.20.1.99 lladdr 02:00:00:00:00:99 dev eth0`, then ping 10.20.1.99. pc3 now sees *every* ping. Say why.

**4. Reproduce Makeni.** Give pc3 the same address as pc2: `sudo ip netns exec kfl-pc3 ip addr add 10.20.1.12/24 dev eth0`. On pc1, clear the neighbour table (`ip neigh flush all`) and ping 10.20.1.12 several times, flushing between attempts. Record which MAC wins each time. Then detect the conflict in the way a professional would: `sudo ip netns exec kfl-pc1 tcpdump -n -e arp` shows two different answers to one question.

**5. See a spoof, on your own lab only.** Put pc3's address back. Then make pc3 announce itself as pc2 without being asked:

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

Look at pc1's neighbour table before and after. Nothing was asked and nothing was checked: ARP trusts everybody. Write how each of these helps: DHCP snooping with dynamic ARP inspection on the switch, 802.1X port authentication, encryption such as HTTPS and SSH, and smaller broadcast domains.

**6. Write the runbook** "One IP address, two devices", for a technician, with the exact commands and what each answer means.

## Common mistakes

- Expecting a neighbour entry for a machine on another subnet. You will find only the router's MAC.
- Adding a second cable between two small switches "for speed". Without spanning tree or link aggregation, that is a storm.
- Clearing tables before writing down what they said. That destroys the evidence.

## Go deeper

Spanning tree avoids loops by wasting links. Modern designs avoid both. **Link aggregation** (LACP) joins several cables into one logical link. In data centres, every link is routed at layer 3 and used at the same time, and layer 2 networks are carried on top inside tunnels (VXLAN) with a routing protocol spreading the MAC addresses (EVPN). The reason is exactly what you saw: flooding and learning do not scale.

The table is also an attack surface. Fill it with invented addresses and a simple switch begins to flood everything, so an attacker can listen. **Port security** limits how many MACs one port may use.

**Think it through:** a camera on a quiet network stops being reachable about five minutes after its last traffic and returns when someone restarts it. What do you suspect? (Something forgets it and it never speaks. Perhaps a firewall or switch in the path does not flood unknown destinations. Fix it with a longer age time or a keep-alive.)

## Check yourself

1. A switch receives a frame for a MAC it has never seen. What does it do?
2. `ip neigh` says FAILED for the default gateway. Name three causes.
3. Does a router forward an ARP request?

**Answers.** 1: sends it out of every port except the incoming one, and learns the source. 2: wrong VLAN, gateway down or wrong gateway address, cable or Wi-Fi fault. 3: no.

## Your variation

Write `arpwatch.sh`: every ten seconds, save the neighbour table, and print a warning when the MAC of a known address changes. You have built a basic spoofing alarm. Decide how it should treat a legitimate replacement.

## Workplace note

When someone says "it works for some people", think of a table that differs between them. ARP, DNS and routing caches explain most of those mysteries.
