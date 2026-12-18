---
id: m4-dns-tunnelling-basics
lang: en
title: "DNS tunnelling basics"
minutes: 150
outcomes:
  - "Explain how DNS can carry data out of a network (tunnelling) and how it is used for C2."
  - "Measure query length, entropy, unique subdomains and record types per domain."
  - "Detect tunnelling in dns.log and distinguish it from CDNs and security products."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** 12,000 DNS queries for one domain

On day 5 an accounts laptop in Nairobi made 12,000 queries for subdomains of one domain, each subdomain long and random-looking. The firewall allows DNS everywhere. Is someone tunnelling data out through DNS?

## Concept

Almost every network allows DNS. An attacker who controls a domain's **authoritative name server** can receive data encoded in the **subdomain** of queries: `4f6a2b9c1e7d.t1.attacker.example`. Every query reaches the attacker's server through the normal resolver chain, and answers (often **TXT** records) can carry commands back. Tools like dnscat2 and iodine do this.

**Signals in dns.log** (grouped by the registered domain, e.g. `datalink-sync.example`):

| Signal | Tunnelling looks like |
|---|---|
| Query volume | thousands of queries from one host |
| Unique subdomains | almost every query different |
| Label length | long labels, often near the 63-character limit |
| Entropy | high randomness (base32/base64/hex) |
| Record types | many TXT, NULL or CNAME |
| Response codes | many NXDOMAIN, or answers that also look random |
| Timing | steady stream, often off-hours |

**Shannon entropy** of a string estimates randomness:

```python
import math
from collections import Counter
def entropy(s):
    c = Counter(s); n = len(s)
    return -sum(v/n * math.log2(v/n) for v in c.values())
```

**False positives**: CDNs and cloud services (long hashed hostnames), anti-virus and reputation lookups that encode hashes in DNS, some VPN and telemetry products. Check how many hosts query the domain, whether it belongs to a known vendor, and domain age.

**Defences**: force all DNS through company resolvers, block direct DNS to the internet, log DNS, and alert on the signals above.

**Visual:** the step-through "A file leaving through DNS" splits a small file into chunks, encodes each as a subdomain, and shows the queries arriving at the attacker's name server.

## Watch it done

Wanjiru groups day-5 DNS by registered domain and host: `datalink-sync.example` from `NBO-ACC-02`: 12,014 queries, 11,980 unique subdomains, mean label length 52, mean entropy 4.6 bits/char, 70% TXT. Domain registered 9 days ago. Nothing else in KFL queries it. Rough data estimate: 11,980 × ~30 bytes ≈ 350 KB. Verdict: probable DNS tunnelling; escalate with the host isolated and the domain blocked at the resolvers.

## Lab

1. For every registered domain in the S2 `dns.log` with 500+ queries, compute: hosts, queries, unique subdomains, mean label length, mean entropy, share of TXT, share of NXDOMAIN.
2. Rank and review the top five. Which is tunnelling, which are legitimate (name the vendor or service) and why?
3. Estimate how much data could have left through the tunnelling domain, and explain your assumption.
4. Save code and results in `SOC/S2/m4/`. Run `lil-check soc-s2-m4`.

## Your variation

The network team proposes blocking all TXT queries company-wide. What breaks, and what better control would you propose?

## Check

Answer the questions in this Mission's check.

## Workplace note

DNS logs are among the most valuable and most often missing SOC data sources. If you only remember one recommendation from this mission: all clients use company resolvers, and those resolvers log.
