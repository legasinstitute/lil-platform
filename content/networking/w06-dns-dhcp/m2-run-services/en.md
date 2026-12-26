---
id: m2-run-services
lang: en
title: "Run your own DNS and DHCP"
minutes: 180
outcomes:
  - "Stand up a DNS server."
  - "Stand up a DHCP server."
  - "Verify clients get addresses and names."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Operate the services, don't just use them

Go from using these services to running them. On your virtual network, stand up a DHCP server that hands out addresses and a DNS server that resolves your internal names — and prove a client boots, gets an address, and can resolve names.

## Concept

**DHCP** automatically assigns hosts their IP, gateway and DNS server when they join — you configure the pool/range and options (e.g. with dnsmasq or isc-dhcp). **DNS** for internal names means running a resolver/authoritative server (dnsmasq or bind) so kfl-internal names resolve to your internal addresses. Running these yourself teaches what's really happening when a device 'just gets online', and they're services every network depends on. You verify the whole flow: a client joins, DHCP gives it an address and DNS server, and it resolves an internal name to the right host — end to end, on a network you built.

## Watch it done

Aminata runs dnsmasq on her virtual network: a DHCP range for a department and DNS records for internal hosts. She boots a client namespace with no static config — it gets an address from DHCP, learns the DNS server, and resolves `server.kfl-internal` to the right IP. 'Now you're running the services, not just using them,' she says. 'That's operating a network.'

## Lab

1. On your virtual network, configure a DHCP server with an address pool and options.
2. Configure a DNS server that resolves your internal names.
3. Boot a client with no static config and prove it gets an address and resolves internal names.
4. Commit the configs and a verification note.

## Your variation

Set a DHCP reservation so one host always gets the same address, and explain when you'd want that (servers, printers).

## Workplace note

Being able to run DNS and DHCP — not just use them — is what distinguishes someone who operates networks from someone who only consumes them. These services are foundational, and operating them is a core competency.
