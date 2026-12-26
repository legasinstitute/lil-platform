---
id: m1-net-config
lang: en
title: "Network configuration and diagnosis"
minutes: 120
outcomes:
  - "Configure a server's networking."
  - "Diagnose connectivity from the server."
  - "Understand server-side networking."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Sorie Kanu
**Subject:** Configure and fix server networking

A server must be reachable and able to reach what it needs. Learn to configure a server's network (addresses, routes, DNS), and diagnose connectivity problems from the server's side — the networking an admin actually does.

## Concept

Server networking is practical: set the server's **IP/route/DNS** (via the distro's network config), confirm it's reachable and can reach its dependencies, and **diagnose** from the server when it can't (is it an address/route problem? DNS? a firewall? is the service even listening?). Tools: `ip` (addresses/routes), `ss` (listening ports/connections), `ping`/`dig`, and reading the config. An admin doesn't design networks (that's the networking course) but must configure a server's networking correctly and troubleshoot it from the box — 'the server can't reach the database' is a daily kind of problem.

## Watch it done

Sorie's server can't reach the database. From the server he checks: it has an IP and route (ip), DNS resolves the name (dig), but `ss` shows nothing connecting — then finds the firewall is blocking it. 'Work it from the server outward,' he says. 'Address, route, DNS, is it listening, is something blocking. Methodical, not magic.'

## Lab

1. Configure a server's networking (address, route, DNS) via the distro's config.
2. Inspect it with ip and ss (addresses, routes, listening ports).
3. Diagnose a server-side connectivity problem methodically.
4. Commit a note on server networking and your diagnosis.

## Your variation

Use ss to list exactly which services are listening on which ports — a key security and troubleshooting check.

## Workplace note

Configuring and diagnosing server networking is daily admin work. Being able to methodically work a 'can't connect' problem from the server — address, route, DNS, listening, firewall — resolves a huge share of server issues.
