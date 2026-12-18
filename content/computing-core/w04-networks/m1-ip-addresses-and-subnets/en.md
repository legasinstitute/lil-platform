---
id: m1-ip-addresses-and-subnets
lang: en
title: "IP addresses and subnets"
minutes: 150
outcomes:
  - "Read an IPv4 address, subnet mask and CIDR prefix, and find the network, broadcast and usable range."
  - "Explain private and public addresses, NAT, DHCP and the default gateway."
  - "Plan a small office network with separate subnets."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** The new Makeni office network

Makeni opens next month: 12 staff laptops, 2 printers, CCTV cameras, and guest Wi-Fi for drivers. I do not want guests on the same network as the accounts laptops. Learn how addressing works, then propose the subnets.

## Concept

An **IPv4 address** is 32 bits, written as four numbers 0–255: `192.168.10.25`. It has two parts: the **network** and the **host**. The **prefix** (CIDR) says how many bits are the network: `/24` means the first 24 bits.

| Prefix | Mask | Addresses | Usable hosts |
|---|---|---|---|
| /24 | 255.255.255.0 | 256 | 254 |
| /25 | 255.255.255.128 | 128 | 126 |
| /26 | 255.255.255.192 | 64 | 62 |
| /27 | 255.255.255.224 | 32 | 30 |
| /28 | 255.255.255.240 | 16 | 14 |

In each subnet, the first address is the **network address** and the last is the **broadcast**; neither is given to a device. Example: `192.168.10.64/26` has network `.64`, broadcast `.127`, usable `.65`–`.126`.

**Private addresses** (RFC 1918) are used inside organisations and homes: `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`. They are not reachable from the internet. The router translates them to its **public** address (**NAT**) when devices go online.

**DHCP** hands out addresses automatically, with the **subnet mask**, **default gateway** (the router address used to leave the subnet) and **DNS servers**. Printers and servers usually get **fixed** (reserved) addresses.

**Subnets for safety:** separating staff, guests, cameras and servers into different subnets (often **VLANs** on one switch) lets the router or firewall control what talks to what. Guests should reach the internet only.

**IPv6** addresses are 128 bits (`2001:db8::25`), and providers increasingly use them; the same ideas of prefix and gateway apply.

**Visual:** the 3D model "KFL office network" shows the Freetown office: internet link, router/firewall, switch, staff, printer, camera and guest VLANs; click any device to see its address, subnet and gateway.

## Watch it done

Kwame reads his laptop's settings:

```powershell
ipconfig /all          # Windows: IPv4 address, subnet mask, default gateway, DHCP server, DNS servers
```
```bash
ip -4 addr show; ip route   # Linux: address with /prefix; 'default via' is the gateway
```

Then he plans Freetown's camera network: 20 cameras need 20 addresses, so `/27` (30 usable) fits: `192.168.30.0/27`, gateway `.1`, cameras `.10`–`.29`, broadcast `.31`.

## Lab

1. Record your own address, prefix, gateway and DNS servers, and say which are private (`CC/W04/my-network.md`).
2. Solve the 10 subnet questions in `CC/W04/subnet-quiz.csv` (Lab Kit): network, broadcast, first and last usable, number of usable hosts.
3. Design Makeni's network in `CC/W04/makeni-plan.md`: four subnets (staff, printers and servers, cameras, guests) inside `10.20.0.0/16`, each sized with room to grow, with gateway, DHCP range and which subnets may talk to which.
4. Run `lil-check cc-w04-m1`.

## Your variation

A driver connects to guest Wi-Fi and can open the printer's admin page. What does that tell you about the design, and what rule fixes it?

## Check

Answer the questions in this Mission's check.

## Workplace note

Network segmentation is one of the most effective defences against ransomware spreading and against compromised cameras or guest devices being used to reach business systems. Network engineers document address plans (IPAM) exactly like your Makeni plan.
