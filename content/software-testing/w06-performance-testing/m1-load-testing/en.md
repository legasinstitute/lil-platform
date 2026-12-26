---
id: m1-load-testing
lang: en
title: "Load testing"
minutes: 180
outcomes:
  - "Write and run a load test against an API."
  - "Read latency, throughput and error rate."
  - "Find where an app breaks under load."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Will it survive Monday morning?

On Monday mornings every driver and customer hits the portal at once, and it slows to a crawl. We need to know how much load it can take before it breaks, and where. Write a **load test** that simulates many users and measures how the API behaves as load rises.

## Concept

**Performance testing** measures behaviour under load. Key terms:

- **Throughput**: requests per second served.
- **Latency / response time**: how long requests take — report **percentiles** (p50, p95, p99), not just the average, because the slow tail is what users feel.
- **Error rate**: the share of requests that fail under load.
- **Saturation**: the load at which latency spikes and errors climb — the breaking point.

Load-test types: a **load test** (expected peak), a **stress test** (push past the limit to find where it breaks), a **soak test** (sustained load over time to find leaks). Use **Locust** (Python): define user behaviour, ramp up virtual users, watch the live metrics:

```python
from locust import HttpUser, task, between
class Driver(HttpUser):
    wait_time = between(1, 3)
    @task
    def list_parcels(self): self.client.get("/parcels")
    @task
    def track(self): self.client.get("/parcels/KFL-1")
```

Run against a **test environment that resembles production**, never production itself, and never a shared live system. Ramp users up gradually and watch where p95 latency and errors turn bad.

## Watch it done

Patrick writes a Locust file modelling a driver's behaviour, ramps from 10 to 500 users against the staging API, and watches: throughput rises then plateaus at ~300 users, p95 latency jumps from 80ms to 4s, errors appear — the breaking point. He drills in: a missing database index on a hot query (ties to the Web Dev performance week). He reports the number ("degrades past ~300 concurrent users") with the evidence.

## Lab

1. Write a Locust load test modelling realistic user behaviour against the portal API in a **test** environment.
2. Ramp users up; record throughput, p50/p95/p99 latency and error rate as load rises. Find the saturation point.
3. Write `LOAD-TEST.md`: the setup, the numbers, the breaking point, and a hypothesis for the cause. Commit.

## Your variation

Add a second scenario (a stress test pushing well past the breaking point) and describe how the system fails — does it slow gracefully, error cleanly, or fall over?

## Workplace note

Knowing — with numbers — how much load a system takes and where it breaks is what lets a team plan capacity and fix the right bottleneck before a Monday-morning outage. A tester who can model load, read percentiles and find the saturation point gives engineering the evidence it needs.
