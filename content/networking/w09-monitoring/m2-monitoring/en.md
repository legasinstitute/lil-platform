---
id: m2-monitoring
lang: en
title: "Network monitoring and baselines"
minutes: 150
outcomes:
  - "Monitor network health."
  - "Establish a baseline."
  - "Alert on meaningful change."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** See problems before users do

You can't troubleshoot what you can't see, and you want to catch problems before users report them. Set up network monitoring on your environment: collect the right metrics, establish a baseline of 'normal', and alert when things deviate meaningfully.

## Concept

Network monitoring watches health over time: reachability/uptime, latency and loss, bandwidth/throughput, and the status of key services (DNS, DHCP, gateways). The crucial idea is a **baseline** — you must know what 'normal' looks like to recognise a problem, because an absolute number means little without context (is 50ms latency fine or bad? depends on the baseline). You then **alert on meaningful deviation** (latency doubled, a service down, loss climbing) — symptom-based, not noise. Monitoring turns troubleshooting from reactive (users complain) to proactive (you see it first), and gives you the data to diagnose faster when something does break.

## Watch it done

Aminata monitors her virtual network: reachability and latency to key hosts, service checks for DNS/DHCP, recorded over time to build a baseline. She sets alerts for a service going down or latency doubling. When she injects a fault, the alert fires before any 'user' notices. 'Know normal, watch for deviation,' she says. 'That's how you catch problems first.'

## Lab

1. Set up monitoring of network health (reachability, latency/loss, key services).
2. Record metrics over time to establish a baseline of normal.
3. Set alerts on meaningful deviations (service down, latency/loss spike).
4. Trigger a fault and show the alert firing; commit the monitoring setup.

## Your variation

Add one bandwidth/throughput measure and explain why saturation is a distinct problem from latency or loss.

## Workplace note

Monitoring with a baseline turns network operations from reactive firefighting into proactive management. Catching problems before users do — and having data to diagnose fast — is exactly what keeps a network reliable.
