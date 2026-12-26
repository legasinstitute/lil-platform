---
id: m1-scanning
lang: en
title: "Scanning: discovering services and systems"
minutes: 150
outcomes:
  - "Scan for hosts, ports and services."
  - "Use nmap effectively."
  - "Interpret scan results."
kit: "lil-offensive-security@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Mustapha Sesay
**Subject:** Find the doors and what's behind them

Scanning turns recon into a concrete map: which hosts are up, which ports are open, and what services are behind them. Learn to scan effectively with nmap against your lab, and to interpret the results — the discovery that everything else builds on.

## Concept

**Scanning** actively probes targets to discover what's there: **host discovery** (which hosts are up), **port scanning** (which ports are open — open ports mean listening services), and **service/version detection** (what service and version is behind each port). **Nmap** is the standard tool. The result is a concrete map of the target's reachable services — the 'doors' and what's behind them — which drives vulnerability analysis (a specific service and version can be checked for known weaknesses). You learn to scan effectively against **your lab** (various scan types and when to use them) and, crucially, to **interpret** results (an open port, an unexpected service, a version with known issues). The defensive flip side: scanning shows what a target exposes, so defenders scan their own systems to find and close unnecessary exposure.

## Watch it done

Mustapha scans a lab target with nmap: host up, several open ports, and the service and version on each. He interprets — this old service version is worth investigating, that port shouldn't be open. 'Scanning maps the reachable services,' he says. 'The doors, and what's behind each. Then analysis asks which are weak. Defenders scan themselves too — to find the open doors they forgot about.'

## Lab

1. Scan a lab target with nmap: host discovery, open ports, service and version detection.
2. Use appropriate scan types and explain when each is used.
3. Interpret the results (open ports, services, versions of interest).
4. Commit the scan results and interpretation.

## Your variation

Note, defensively, which open ports/services on the target were unnecessary exposure that should be closed.

## Workplace note

Scanning and enumeration produce the concrete map of a target's reachable services that drives the rest of a test. Interpreting scan results — and knowing what to close defensively — is a core, daily offensive-and-defensive security skill.
