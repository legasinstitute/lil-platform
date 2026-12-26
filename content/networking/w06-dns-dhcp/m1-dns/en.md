---
id: m1-dns
lang: en
title: "DNS: how names become addresses"
minutes: 120
outcomes:
  - "Explain DNS resolution."
  - "Read DNS records."
  - "Diagnose name-resolution issues."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Understand the internet's phone book

Almost everything starts with a name lookup. Learn how DNS turns a name into an address — the resolution process, the record types, the caching — and how to diagnose the name-resolution problems that cause a surprising share of 'the internet is down' reports.

## Concept

**DNS** resolves names (kfl.example) to addresses. Resolution walks a hierarchy: your **resolver** asks the root, then the TLD (.example), then the authoritative server for the domain, caching results along the way (with TTLs). Key **record types**: A/AAAA (name to IPv4/IPv6), CNAME (alias), MX (mail), NS (nameservers), TXT. You diagnose with `dig`/`nslookup`: is the name resolving at all? to the right address? is it a caching/TTL issue? A huge fraction of 'it's broken' incidents are DNS, so reading a resolution and its records is a high-leverage troubleshooting skill.

## Watch it done

Aminata runs `dig` on a domain and walks the answer: the A record and its TTL, then queries the authoritative server directly. She diagnoses a 'site down' that's really a DNS misconfiguration — the name resolves to an old address. 'It's always DNS,' she says, half-joking. 'Learn to read a resolution and you'll solve problems everyone else is stuck on.'

## Lab

1. Explain the DNS resolution process (resolver, root, TLD, authoritative, caching/TTL).
2. Use dig/nslookup to read A, CNAME, MX, NS and TXT records for a domain.
3. Diagnose a name-resolution problem (wrong/missing record, stale cache).
4. Commit the explainer and your dig investigations.

## Your variation

Show the effect of TTL: query, note the TTL counting down, and explain why a low TTL helps during a planned change.

## Workplace note

DNS underlies nearly everything, and a large share of outages are DNS problems. An engineer who understands resolution and can read records with dig diagnoses issues that leave others guessing.
