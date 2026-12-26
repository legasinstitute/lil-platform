---
id: m2-ping-dns-and-trace
lang: en
title: "Ping, DNS and trace"
minutes: 180
outcomes:
  - "Test connectivity layer by layer."
  - "Use ping, nslookup, tracert and port tests."
  - "Name the fault and who should fix it."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Six network tickets

Six network complaints came in today. I ran the tests; results are in `ITS/M5/cases/`. Tell me where each fault is, so we fix what is ours and escalate the rest.

## Concept

**Test from near to far** and stop at the first failure:
1. **Link**: cable connected or Wi-Fi joined? (`ipconfig` "Media disconnected", link lights).
2. **Gateway**: `ping 10.20.0.1`.
3. **Internet by address**: `ping 8.8.8.8`.
4. **DNS**: `nslookup tracker.kfl-lagos.example` (does the name resolve?).
5. **Path**: `tracert` (Windows) or `traceroute` (Linux) shows each hop; where replies stop is where the problem is.
6. **Service**: `Test-NetConnection host -Port 443` (PowerShell) or `nc -vz host 443`: is the port reachable?

**Faults and owners**
- `cable_or_wifi`: no link. Fix locally.
- `gateway`: router down or unreachable; affects everyone. Local or network team.
- `isp`: gateway fine, nothing beyond it; WAN down. Escalate to the internet provider.
- `dns`: internet by address works, names fail. Check the DNS server.
- `firewall_blocks_port`: host reachable, the service port is blocked by a rule. Network or security team.
- `remote_site_down`: our side is fine; the other site is down. Inform users, wait for their IT.

Note: some servers ignore ping; a failed ping alone does not prove a host is down.

**Interactive:** Near to far. 'The tracker does not open.' Six tests from the cable to the service. Stop at the first one that fails.

## Watch it done

Ama reads N3: gateway replies, 8.8.8.8 times out, tracert dies after hop 1, router says WAN link down: isp. She calls the provider with the circuit number and sends users an update with the next update time.

## Lab

1. Read every case in `ITS/M5/cases/`.
2. Write `ITS/M5/network-diagnosis.csv` (`id,fault`) with: `cable_or_wifi`, `gateway`, `isp`, `dns`, `firewall_blocks_port`, `remote_site_down`.
3. Run `lil-check its-m5-m2`.

## Your variation

From your device, run ping, nslookup and tracert (or traceroute) to legasinstitute.com. Describe each step.

## Check

Answer the questions in this Mission's check.

## Workplace note

Knowing which team owns a fault saves hours in outages. Clear evidence makes escalations to providers fast.
