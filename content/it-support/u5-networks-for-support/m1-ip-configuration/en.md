---
id: m1-ip-configuration
lang: en
title: "IP configuration"
minutes: 180
outcomes:
  - "Read ipconfig and ip addr output."
  - "Explain IP address, mask, gateway, DNS and DHCP."
  - "Spot common misconfigurations."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Six PCs, six problems?

Several PCs could not reach the network this morning. I collected their IP settings in `ITS/M5/ipconfig/`. Our network is described in `network.txt`. What is wrong with each?

## Concept

Every device on a network needs four settings, usually given by **DHCP** (a server, often the router, that leases addresses automatically):
- **IP address**: the device's address, for example 10.20.0.121.
- **Subnet mask**: which part is the network. 255.255.255.0 (/24) means 10.20.0.x is local.
- **Default gateway**: the router that leads to other networks and the internet (KFL Accra: 10.20.0.1).
- **DNS server**: turns names into addresses (KFL Accra: 10.20.0.10, which also knows internal names).

**Reading**: Windows `ipconfig /all`; Linux `ip addr` and `ip route`; macOS `ifconfig` or System Settings.

**Common faults**
- `apipa`: 169.254.x.x means DHCP did not answer (cable, Wi-Fi, DHCP server).
- `wrong_gateway`: gateway not the router; local works, internet does not.
- `wrong_subnet_mask`: mask too big or small; some local devices unreachable.
- `wrong_dns`: a public DNS cannot resolve internal names such as the tracker server.
- `duplicate_ip`: two devices with the same address; both drop out (Windows warns "address conflict").
- `ok`: matches the plan (printers often have fixed addresses outside the DHCP range).

Fixes: `ipconfig /release` and `/renew`, set the adapter back to automatic (DHCP), or reserve an address on the DHCP server.

**Interactive:** Four settings. WS-12 has no internet. ipconfig shows four numbers, and one of them gives it away.

## Watch it done

Ama reads WS-12: 169.254.33.7, no gateway: APIPA, so DHCP never answered. The wall port link light is off: she replaces the patch cable, runs `ipconfig /renew`, and gets 10.20.0.163.

## Lab

1. Run `lil-check seed its-m5`. Read `network.txt` and every file in `ipconfig/`.
2. Write `ITS/M5/ipconfig-findings.csv` (`id,issue`) with: `ok`, `apipa`, `wrong_gateway`, `wrong_subnet_mask`, `wrong_dns`, `duplicate_ip`.
3. Run `lil-check its-m5-m1`.

## Your variation

Run `ipconfig /all` (Windows) or `ip addr; ip route` (Linux, WSL) on your own device. Write down your address, mask, gateway and DNS.

## Check

Answer the questions in this Mission's check.

## Workplace note

Most "the network is down" tickets are one PC's settings. Reading them in seconds makes you the calm person in an outage.
