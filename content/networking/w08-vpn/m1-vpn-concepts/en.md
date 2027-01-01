---
id: m1-vpn-concepts
lang: en
title: "VPNs and tunnels: secure connections over untrusted networks"
minutes: 150
outcomes:
  - "Explain a tunnel as one packet inside another, and separate tunnelling from encryption."
  - "Compare WireGuard, IPsec and TLS-based VPNs for a stated need."
  - "Calculate overhead and MTU, and diagnose the \"small works, large hangs\" fault."
  - "State what a VPN does not protect against."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** The VPN that opens websites but not files

Bo reaches our intranet through the provider's tunnel. Small pages open; large documents start and hang for ever. The provider tested with ping and closed the ticket: "tunnel up, no loss".

They are right about the ping. Learn why that proves nothing here — and how two pings reopen the ticket, correctly this time.

## Before you begin

You need Python 3 for the calculator, and root with namespaces (and the week-5 `routed-lab.sh`) for the tunnel lab.

```console
$ mkdir -p ~/lil/net/w08-vpn && cd ~/lil/net/w08-vpn
$ python3 --version
Python 3.12.3
```

The one idea to hold: **tunnelling and encryption are different, and the overhead of the tunnel is what breaks large transfers.** A tunnel is one packet carried as data inside another; that is all GRE does, and everyone on the path can read it. A *VPN* adds confidentiality, integrity and authentication on top. Separately, wrapping a packet in another makes it bigger, so less room is left for your data — and when a firewall eats the "packet too big" message that would teach the sender to shrink, small packets sail through while the first full-size one vanishes, again and again. "Small works, large hangs" is the signature, and by the end you will diagnose it with two pings and a calculator.

## Concept

### A tunnel is an envelope in an envelope

Take a whole packet — private addresses and all — and carry it as *data* inside a new packet between two public addresses. Routers on the way see only the outside; at the far end the outer wrapper is removed and the inner packet continues as if the two sites were neighbours.

**Tunnelling and encryption are different things.** GRE and IP-in-IP tunnel with no protection at all. A VPN adds three properties:

| Property | Means |
|---|---|
| confidentiality | nobody on the path can read it |
| integrity | nobody can change it unnoticed |
| authentication | you know who is really at the other end |

The third is the one people forget: encrypting perfectly *to an impostor* protects nothing.

### Three families

| | WireGuard | IPsec (IKEv2) | TLS-based (OpenVPN, commercial) |
|---|---|---|---|
| Identity | a key pair per device | certificates, shared keys, or user login | certificates and user login |
| Algorithm choice | none — fixed and modern | many, must be agreed | many |
| Runs over | UDP, one port | its own protocol, or UDP 4500 | UDP, or TCP 443 (passes most firewalls) |
| Strong point | small, fast, simple | built into routers; required by many partners | works from hotels; ties to company login |
| Weak point | user login/address handout need extra tools | complex; mismatched settings common | slower; large, frequently attacked products |

There is no single best. For KFL's own sites and engineers: WireGuard. For a bank that mandates IPsec: IPsec.

### Two shapes

**Site-to-site:** two routers hold the tunnel and users never know it exists. **Remote access:** each laptop holds its own. In remote access you also choose **full tunnel** (all traffic via the company — more control, more load and delay) or **split tunnel** (only company traffic).

### The MTU trap

Envelopes have weight. If the line carries 1,500 bytes and the tunnel adds 60, only 1,440 remain. A machine that does not know this sends 1,500; the tunnel cannot fit it and should reply with an ICMP "too big, use 1,440" (**path MTU discovery**). If a firewall drops that message, the sender never learns: small packets pass (handshake, ping, short pages) and the first full-size packet disappears, over and over. The user sees a connection that opens and then hangs. Remember the signature: **small works, large hangs** — it is nearly always MTU.

## Watch it done

```console
$ python3 mtu.py
tunnel                           overhead inner MTU  TCP MSS efficiency
plain Ethernet                          0      1500     1460      94.9%
GRE over IPv4                          24      1476     1436      93.4%
IP-in-IP                               20      1480     1440      93.6%
VXLAN over IPv4                        50      1450     1410      91.7%
WireGuard over IPv4                    60      1440     1400      91.0%
WireGuard over IPv6                    80      1420     1380      89.7%
WireGuard over IPv4, PPPoE line        68      1432     1392      90.5%
```

"WireGuard's tools set 1420 by default," says Aminata, "because that is safe even for IPv6 on the outside. Now Bo — a normal ping carries 56 bytes, so I ask for a big one that may not be fragmented":

```bash
ping -M do -s 1472 10.20.2.20    # 1472 + 8 ICMP + 20 IP = 1500
ping -M do -s 1372 10.20.2.20    # 1400 in all
```

The first gets no answer, the second does. "Two pings, and the ticket is ours again."

## Lab

### Part A. The calculator

1. Type it. It prints the overhead, the room left inside, the TCP segment size and the efficiency for each common tunnel.

Save this as `mtu.py`:

```python
# file: mtu.py
"""What is left for data inside a tunnel? Usage: python3 mtu.py [outer MTU]"""
import sys
LAYERS = {"plain Ethernet": 0, "GRE over IPv4": 20 + 4, "IP-in-IP": 20, "VXLAN over IPv4": 20 + 8 + 8 + 14,
          "WireGuard over IPv4": 20 + 8 + 32, "WireGuard over IPv6": 40 + 8 + 32, "WireGuard over IPv4, PPPoE line": 20 + 8 + 32 + 8}
mtu = int((sys.argv + ["1500"])[1])
print(f"{'tunnel':32} {'overhead':>8} {'inner MTU':>9} {'TCP MSS':>8} {'efficiency':>10}")
for name, o in LAYERS.items():
    inner = mtu - o; mss = inner - 40                                  # 20 bytes IPv4 + 20 bytes TCP
    print(f"{name:32} {o:8} {inner:9} {mss:8} {mss / (mtu + 38):10.1%}")   # 38: Ethernet header, checksum, preamble, gap
```

```console
$ python3 mtu.py
tunnel                           overhead inner MTU  TCP MSS efficiency
plain Ethernet                          0      1500     1460      94.9%
WireGuard over IPv6                    80      1420     1380      89.7%
```

**Try it yourself:** run `python3 mtu.py 1492` (a PPPoE line) and predict the WireGuard-over-IPv4 inner MTU before you read it. Then add IPsec tunnel mode (≈73 bytes) and a double tunnel (WireGuard inside VXLAN) to the table.

### Part B. An open tunnel, and the MTU fault

2. **An open tunnel is not a VPN.** With `routed-lab.sh` running, build a GRE tunnel between Freetown and Kenema, send text through it with `nc`, and read your own text in a capture on the link:

```bash
sudo ip -n kfl-ftn tunnel add gre1 mode gre local 10.20.255.5 remote 10.20.255.4
sudo ip -n kfl-ken tunnel add gre1 mode gre local 10.20.255.4 remote 10.20.255.5
for s in ftn:1 ken:2; do sudo ip -n kfl-${s%:*} addr add 10.98.0.${s#*:}/30 dev gre1; sudo ip -n kfl-${s%:*} link set gre1 up; done
```

3. **Reproduce the ticket.** Lower the link MTU to 1,300 at both ends and drop the ICMP "too big" message leaving the router. Fetch a small file and a large one; then find the largest ping that passes by binary search.
4. **Fix it three ways** and say when each applies: allow the ICMP message (the right fix), set the correct MTU on the tunnel (right), or clamp the TCP segment size on the router (`tcp option maxseg size set rt mtu`, TCP only).

### Part C. Choose, and name the limits

5. **Choose for four cases** and justify each: head office ↔ branch; a bank partner; 40 sales staff in hotels; a machine supplier who needs one device reachable twice a year.
6. **Write what a VPN does *not* do:** it does not clean the user's laptop, does not limit what they may reach (that is segmentation), and does not hide *that* you communicate — with whom, when and how much.

## Common mistakes

- "It is in a tunnel, so it is encrypted." GRE and IP-in-IP are not.
- Testing with default ping only — small packets hide the MTU fault.
- Giving the VPN user the whole internal network. The VPN is a door, not a policy.
- Overlapping addresses: the user's home LAN is `192.168.1.0/24` and so is the office.
- Running TCP inside a TCP-based tunnel over a lossy link — both layers retransmit and the connection collapses.

## Go deeper

**Perfect forward secrecy.** Good protocols derive a fresh key per session with a Diffie-Hellman exchange and discard it afterwards, so a recording made today stays unreadable even if the long-term key is stolen next year. One more risk: a future quantum computer could break today's key exchanges, so recorded traffic is at risk *later*. Post-quantum key-exchange standards now exist and products are adding them (usually alongside the classical method); for data that must stay secret ten years, ask vendors for their plan now.

**VPN gateways are targets.** They sit on the internet by design, and several widely used products have had serious flaws exploited within days of disclosure. Patch them first, watch their logs, require a second factor, and limit what they can reach inside.

**Think it through:** users say video calls are poor on the full tunnel. Options? *(Send only the video provider's published addresses outside the tunnel (split), move the gateway closer, or drop inspection for that traffic — and write down the risk you accept with whichever you choose.)*

## Check yourself

1. What is the largest `ping -M do -s` payload through a path with MTU 1,420?
2. Fifty people share one VPN password at both ends. Which of the three VPN properties is effectively missing?
3. "Small works, large hangs." What is the single most likely cause, and the two-ping test?
4. A GRE tunnel carries your traffic between sites. Is it a VPN? Why or why not?
5. `mtu.py` shows WireGuard-over-IPv6 inner MTU as 1420 while WireGuard's tools also default to 1420. Coincidence?

**Answers.**
1. 1,420 − 28 = 1,392 (28 = 20 IP + 8 ICMP).
2. Useful authentication — you cannot tell which of the fifty is connected, nor revoke one without changing it for all.
3. MTU/path-MTU-discovery failure (a dropped "too big" ICMP). Test with `ping -M do -s 1472` (fails) and `-s 1372` (works) to bracket the real limit.
4. No — GRE tunnels but does not encrypt, authenticate or protect integrity; anyone on the path reads it, as you proved with `nc` and a capture.
5. No — 1420 is chosen precisely so the inner MTU stays safe even when the outer path is IPv6 (40-byte header), which is the worst common case; the default is conservative on purpose.

## Your variation

Write `pmtu.sh TARGET` that finds the path MTU by binary search with `ping -M do` and reports which tunnel in the table that MTU would support — turning the manual bracketing of step 3 into a tool.

## Workplace note

"Small works, large hangs — try `ping -M do -s 1472`" has solved more hopeless tickets than any product, and engineers remember who taught it to them. Keep the calculator and the two-ping test within reach; they turn a week-long provider argument into a five-minute proof.
