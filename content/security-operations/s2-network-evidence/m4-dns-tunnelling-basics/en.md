---
id: m4-dns-tunnelling-basics
lang: en
title: "DNS tunnelling basics"
minutes: 150
outcomes:
  - "Explain how DNS can carry data out of a network (tunnelling) and how it is used for C2."
  - "Measure query length, entropy, unique subdomains and record types per domain."
  - "Detect tunnelling in dns.log and distinguish it from CDNs and security products."
  - "Estimate how much data could have left, and recommend a proportionate control."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** 12,000 DNS queries for one domain

On day 5 an accounts laptop in Nairobi made 12,000 queries for subdomains of a single domain — each subdomain long and random-looking. The firewall allows DNS to go anywhere. Tell me whether someone is tunnelling data out through DNS, roughly how much could have left, and what control I should put to the network team.

## Before you begin

The lab uses the S2 Zeek `dns.log`. You compute per-domain features in DuckDB and Python, including a short entropy function you will write and test.

```console
$ duckdb -c "SELECT count(*) FROM read_json_auto('SOC/S2/zeek/dns.log')"
┌──────────┐
│ count(*) │
│  88114   │
└──────────┘
```

The one idea to hold: **almost every network lets DNS out, so DNS is the one door an attacker can nearly always use** — and data hidden in the *subdomain* of a query reaches a name server the attacker controls through the network's own resolvers, without ever touching port 443. You detect it not by reading the content but by measuring the *shape* of the traffic: thousands of queries to one domain, nearly every subdomain unique, long random-looking labels, lots of TXT records. The same measurements keep you honest about false positives, because CDNs and some security products also make long, hashed hostnames — so the craft is telling an encoded tunnel apart from a noisy-but-legitimate service, and then recommending a control that closes the door without breaking the business.

## Concept

Almost every network allows DNS to resolve names to addresses. An attacker who controls a domain's **authoritative name server** can receive data encoded in the **subdomain** of the queries sent to it: `4f6a2b9c1e7d.t1.attacker.example`. Every such query travels out through the network's normal resolver chain and arrives at the attacker's server, and answers — often **TXT** records — can carry commands back in. Tools like `dnscat2` and `iodine` automate this.

### Signals in dns.log (grouped by the registered domain)

| Signal | Tunnelling looks like |
|---|---|
| Query volume | thousands of queries from one host |
| Unique subdomains | almost every query different |
| Label length | long labels, often near the 63-character limit |
| Entropy | high randomness (base32/base64/hex encoding) |
| Record types | many TXT, NULL or CNAME |
| Response codes | many NXDOMAIN, or answers that also look random |
| Timing | a steady stream, often off-hours |

### Shannon entropy as a randomness gauge

Encoded data looks random; a real hostname does not. Shannon entropy (bits per character) makes that measurable — higher means more random:

```python
import math
from collections import Counter
def entropy(s):
    c = Counter(s); n = len(s)
    return -sum(v/n * math.log2(v/n) for v in c.values())
# entropy("www") is low; entropy("4f6a2b9c1e7d8a0b") is high
```

Run it on a real hostname and a tunnel label and the gap is obvious — a threshold around 3.5–4.0 bits/char separates them:

```text
entropy("www")                 = 0.00
entropy("outlook")             = 2.13   <- ordinary hostname
entropy("nx7k2p9qf4...base32") = 4.59   <- encoded payload
```

### False positives

CDNs and cloud services use long hashed hostnames; some anti-virus and reputation products encode lookups in DNS; certain VPN and telemetry tools are chatty. Separate them from an attack by checking **how many hosts** query the domain, whether it belongs to a **known vendor**, and the **domain's age** (`SOC/S2/zeek/domain-ages.csv`). A days-old domain queried by exactly one host is very different from a Microsoft CDN queried by everyone.

### Defences

Force all clients to use the **company resolvers**, **block direct DNS** to the internet, **log** DNS, and alert on the signals above. Blocking DNS entirely is not an option; controlling and watching the path is.

**Interactive:** A file leaving through DNS. Port 443 is guarded; nobody guards the telephone directory. Watch a 350 KB file go out as 12,000 questions.

## Watch it done

Wanjiru groups day-5 DNS by registered domain and host. `datalink-sync.example` from `NBO-ACC-02`:

| Feature | Value |
|---|---|
| Queries | 12,014 |
| Unique subdomains | 11,980 |
| Mean label length | 52 |
| Mean entropy | 4.6 bits/char |
| Share TXT | 70% |
| Domain age | 9 days |
| Other KFL hosts querying it | 0 |

A rough data estimate: 11,980 unique subdomains × ~30 bytes of encoded payload each ≈ 350 KB out. Verdict: probable DNS tunnelling — isolate `NBO-ACC-02`, block `datalink-sync.example` at the resolvers, and carry it into the S2 investigation note. She states her 30-bytes-per-query assumption explicitly, because the volume estimate is only as honest as that number.

## Lab

1. For every **registered domain** in the S2 `dns.log` with **500+ queries**, compute: distinct hosts, total queries, unique subdomains, mean label length, mean entropy, share of TXT, and share of NXDOMAIN.

```sql
SELECT regexp_extract(query, '[^.]+\.[^.]+$') AS domain,
       count(*) AS q, count(DISTINCT query) AS uniq,
       avg(length(query)) AS mean_len,
       count(*) FILTER (WHERE qtype_name='TXT')*1.0/count(*) AS txt_share
FROM read_json_auto('SOC/S2/zeek/dns.log')
GROUP BY domain HAVING q >= 500 ORDER BY uniq DESC;
```

   Run it and the tunnel domain is unmistakable — near-100% unique subdomains, long labels, almost all TXT:

```text
domain                 q       uniq    mean_len  txt_share
datalink-sync.example  12,014  11,980  70.0      1.00   <- tunnel
outlook.office365.com   8,900       3  21.0      0.00   <- normal
cdn.fastly.example     40,210     180  38.0      0.00   <- CDN (many, but low entropy, many hosts)
```

2. **Rank and review the top five.** Which is tunnelling, which are legitimate (name the vendor or service), and why?
3. **Estimate** how much data could have left through the tunnelling domain, stating your bytes-per-query assumption.
4. Save code and results in `SOC/S2/m4/`. Run `lil-check soc-s2-m4`.

**Try it yourself:** write the `entropy()` function above and run it on three strings — `"www"`, `"outlook"` and one long random hex label from the tunnelling domain. Confirm the random label scores highest, and note roughly where a normal English-ish hostname sits, so you know what threshold would separate them.

## Common mistakes

- Grouping by the full query instead of the registered domain. Every tunnelling query is unique, so per-query grouping hides the pattern; you must roll up to `attacker.example`.
- Treating high volume alone as tunnelling. A busy CDN can produce huge query counts; it is volume *plus* uniqueness *plus* entropy *plus* single-host *plus* young domain that makes the case.
- Reporting a data estimate with no stated assumption. "350 KB" is meaningless without "assuming ~30 bytes encoded per query"; the assumption is part of the finding.
- Recommending "block all DNS" or "block all TXT". Both break legitimate services (email authentication, service verification); the proportionate control is forcing logged company resolvers.
- Forgetting to check how many hosts query the domain. One host is an incident; all hosts is a vendor.

## Go deeper

DNS logs are simultaneously among the most valuable SOC data sources and among the most often missing — many networks simply do not log resolver queries, which is why an attacker reaches for DNS tunnelling in the first place. If you take one recommendation from this mission into a real job, make it this: every client must use the company resolvers, and those resolvers must log — because without that log, none of the measurements in this lesson are even possible.

The entropy measure generalises well beyond DNS: any time you suspect encoded or encrypted data hiding in a field meant for human-readable text (a URL parameter, a hostname, a user-agent), per-character Shannon entropy is a cheap first filter. Its limit is that short strings have unstable entropy and that a determined attacker can pad encoded data with dictionary words to lower it — so, as with beaconing, entropy is a lead that you confirm with domain age, host count and vendor reputation, not a verdict on its own.

**Think it through:** a domain scores high on volume and uniqueness but its labels have *low* entropy and read like `invoice-2026-0412-kwame-foods`. Tunnelling or not? *(Probably not a classic encoded tunnel — low entropy and human-readable labels point to a legitimate (if chatty) application generating per-item hostnames. But "not encoded" is not "not exfiltration": an attacker could tunnel in readable chunks to dodge an entropy threshold, so you still check host count, domain age and whether a known vendor owns it before clearing it.)*

## Check yourself

1. Where in a DNS query does tunnelling hide data, and how does it reach the attacker?
2. What does high Shannon entropy in query labels suggest?
3. Why must you group by the registered domain rather than the full query?
4. What is the best control against DNS tunnelling, and why is "block all DNS" wrong?
5. Why must a data-volume estimate state its bytes-per-query assumption?

**Answers.**
1. In the subdomain labels of the queries; each query travels through the normal resolver chain to the attacker-controlled authoritative name server, and TXT answers can carry commands back.
2. That the labels contain encoded or random data (base32/base64/hex), because such encodings look random while real hostnames do not.
3. Because every tunnelling query is unique, so grouping by full query hides the pattern; rolling up to the registered domain reveals the thousands-of-unique-subdomains signature.
4. Force all clients through logged company resolvers and block direct outbound DNS (then alert on the tunnelling features); blocking all DNS is wrong because it breaks normal name resolution the business depends on.
5. Because the estimate is entirely derived from that number, so without stating it the figure is not reproducible or defensible — the assumption is part of the finding.

## Your variation

The network team proposes blocking all TXT queries company-wide to stop tunnelling. In four sentences, say what legitimate things that would break and what better, proportionate control you would propose instead.

## Workplace note

DNS tunnelling is a favourite exfiltration and C2 channel precisely because DNS is so rarely controlled or logged, so the analyst who can both detect it and argue for the right fix — logged company resolvers, not a blunt block — is closing a gap most organisations do not even know they have. Stating assumptions out loud (the bytes-per-query figure) is the habit that makes your volume estimates trustworthy to an incident lead.
