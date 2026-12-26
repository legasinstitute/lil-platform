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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** The VPN that opens websites but not files

Bo reaches our intranet through the provider's tunnel. Small pages open. Large documents start and hang for ever. The provider tested with ping and closed the ticket: "tunnel up, no loss".

They are right about the ping. Learn why that proves nothing here.

## Concept

### A tunnel is an envelope in an envelope

Take a whole packet, private addresses and all, and carry it as *data* inside a new packet between two public addresses. Routers on the way see only the outside. At the far end the outer packet is removed and the inner one continues as if the two sites were neighbours.

**Tunnelling and encryption are different things.** GRE and IP-in-IP tunnel without any protection. Everyone on the way can read the inside. A VPN adds three properties:

- **confidentiality**: nobody can read it;
- **integrity**: nobody can change it unnoticed;
- **authentication**: you know who is at the other end.

The third is the one people forget. Encrypting perfectly to an impostor helps nobody.

### Three families

| | WireGuard | IPsec with IKEv2 | TLS-based (OpenVPN and commercial clients) |
|---|---|---|---|
| Identity | a key pair for each device | certificates, shared keys or user login | certificates and user login |
| Choice of algorithms | none, fixed and modern | many, must be agreed | many |
| Runs over | UDP, one port | its own protocol, or UDP 4500 | UDP, or TCP 443, passes most firewalls |
| Strong point | small, fast, simple | built into routers and required by many partners | works from hotels, ties to company login |
| Weak point | user login and address handout need extra tools | complex; mismatched settings are common | slower; large, frequently attacked products |

There is no best one. For KFL's own sites and engineers we use WireGuard. For a bank that requires IPsec we use IPsec.

### Two shapes

**Site to site:** two routers hold the tunnel, and users do not know that it exists. **Remote access:** each laptop holds its own. In remote access you also choose between **full tunnel** (all traffic goes through the company, more control, more load and delay) and **split tunnel** (only company traffic does).

### The MTU trap

Envelopes have weight. If the line carries 1,500 bytes and the tunnel adds 60, only 1,440 are left. A machine that does not know this sends 1,500. The tunnel cannot fit it. It should answer with an ICMP message, "too big, use 1,440", which is **path MTU discovery**. If any firewall drops that message, the sender never learns. Small packets pass: handshake, ping, short pages. The first full-size packet disappears, again and again. The user sees a connection that opens and then hangs.

Remember this signature: **small works, large hangs.** It is nearly always MTU.

## Watch it done

```text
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

"WireGuard's tools set 1420 by default," says Aminata, "because that is safe for IPv6 outside too. Now Bo. A normal ping carries 56 bytes. I ask for a big one that may not be cut into pieces":

```bash
ping -M do -s 1472 10.20.2.20    # 1472 + 8 ICMP + 20 IP = 1500
ping -M do -s 1372 10.20.2.20    # 1400 in all
```

The first gets no answer, the second does. "Two pings, and the ticket is ours again. Correctly this time."

## Lab

**1. The calculator.**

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

Add IPsec in tunnel mode (assume 73 bytes) and a double tunnel, WireGuard inside VXLAN.

**2. An open tunnel, and why it is not a VPN.** With `routed-lab.sh` running, make a GRE tunnel between Freetown and Kenema:

```bash
sudo ip -n kfl-ftn tunnel add gre1 mode gre local 10.20.255.5 remote 10.20.255.4
sudo ip -n kfl-ken tunnel add gre1 mode gre local 10.20.255.4 remote 10.20.255.5
for s in ftn:1 ken:2; do sudo ip -n kfl-${s%:*} addr add 10.98.0.${s#*:}/30 dev gre1; sudo ip -n kfl-${s%:*} link set gre1 up; done
```

Capture on the link while you send text through the tunnel with `nc`. Read your own text in the capture.

**3. Reproduce the ticket.** Lower the MTU on the link between two routers to 1,300 at both ends, and drop ICMP "destination unreachable" leaving the router. Fetch a small file and a large one. Then find the largest ping that passes, by halving the interval each time.

**4. Fix it in three ways** and say when you would use each: allow the ICMP message (right), set the correct MTU on the tunnel (right), or clamp the TCP segment size on the router (`tcp option maxseg size set rt mtu` in nftables, which helps TCP only).

**5. Choose for four cases** and justify each: head office to branch; a bank partner; 40 sales staff in hotels; a machine supplier who needs one device twice a year.

**6. Write what a VPN does not do.** It does not make the user's laptop clean, does not limit what they may reach, and does not hide *that* you communicate, with whom, when and how much.

## Common mistakes

- "It is in a tunnel, so it is encrypted."
- Testing with default ping only.
- Giving the VPN user the whole internal network. The VPN is a door, not a policy.
- Overlapping addresses: the user's home network is 192.168.1.0/24 and so is the office.
- Running TCP inside a TCP-based tunnel over a lossy link. Both layers repeat lost data and the connection collapses.

## Go deeper

**Perfect forward secrecy.** Good protocols create fresh keys for each session with a Diffie-Hellman exchange and throw them away afterwards. If someone records your traffic today and steals the long-term key next year, the recording stays unreadable. Keep one more risk in view: a future quantum computer could break today's key exchanges, so recorded traffic is at risk later. Standards for post-quantum key exchange now exist, and products are adding them, usually together with the classical method. For data that must stay secret for ten years, ask vendors for their plan now.

**VPN gateways are targets.** They are on the internet by design, and several widely used products have had serious weaknesses that were exploited within days. Update them first, watch their logs, require a second factor, and limit what they reach inside.

**Think it through:** users complain that video calls are poor on the full tunnel. What are your options? (Send only the video provider's published addresses outside the tunnel, move the gateway closer, or give up inspection for that traffic. Write down the risk you accept.)

## Check yourself

1. What is the largest payload for `ping -M do -s` through a path with MTU 1,420?
2. Which of the three VPN properties is missing if both ends share one password with fifty people?

**Answers.** 1: 1,420 - 28 = 1,392. 2: useful authentication: you cannot know which of the fifty it is, nor remove one.

## Your variation

Write `pmtu.sh TARGET`, which finds the path MTU by binary search with `ping -M do` and says which tunnel in your table it suggests.

## Workplace note

"Small works, large hangs, try ping with 1472" has solved more hopeless tickets than any product. Engineers remember who taught it to them.
