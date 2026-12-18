---
id: m2-dns
lang: en
title: "DNS: names to addresses"
minutes: 120
outcomes:
  - "Explain how a DNS lookup works: resolver, root, TLD and authoritative servers, caching and TTL."
  - "Query A, AAAA, CNAME, MX and TXT records with nslookup, Resolve-DnsName and dig."
  - "Diagnose common DNS problems."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** "The website is down" (it isn't)

Staff in Freetown say kfl.example "is down", but it opens fine from Accra and on mobile data. Customers' emails to us are also bouncing. I suspect DNS. Learn how it works and find out what is going on.

## Concept

People use names; computers need addresses. **DNS** (Domain Name System) is the internet's directory.

**A lookup for `www.kfl.example`**

1. Your device asks its **resolver** (set by DHCP: the router, the provider, or a public resolver such as 1.1.1.1 or 8.8.8.8).
2. If the resolver has a fresh answer **cached**, it replies at once.
3. If not, it asks a **root server** → told where `.example` is handled (the **TLD** servers) → asks them → told which servers are **authoritative** for `kfl.example` → asks those → gets the answer.
4. The answer comes with a **TTL** (time to live, in seconds): how long it may be cached.

**Record types**

| Type | Meaning | Example |
|---|---|---|
| A | name → IPv4 address | `www.kfl.example A 203.0.113.10` |
| AAAA | name → IPv6 address | `2001:db8::10` |
| CNAME | alias to another name | `portal → www.kfl.example` |
| MX | mail servers for the domain | `10 mail.kfl.example` |
| TXT | text, used for email security (SPF, DMARC) and verification | `v=spf1 include:... -all` |
| NS | the domain's authoritative servers | |

**Tools**

```bash
nslookup www.kfl.example
nslookup -type=mx kfl.example 1.1.1.1    # ask a specific resolver
dig www.kfl.example +short               # Linux (dnsutils package)
dig kfl.example MX
```
```powershell
Resolve-DnsName www.kfl.example
Resolve-DnsName kfl.example -Type MX -Server 1.1.1.1
ipconfig /displaydns   # local cache;  ipconfig /flushdns  to clear it
```

**Common problems:** wrong or slow resolver, stale cache after a change (wait for TTL or flush), a typo in a record, an expired domain, missing or wrong MX records (mail bounces), and DNS hijacking on a compromised router (check which resolver you are using).

**Visual:** the step-through "A DNS lookup" animates the four questions from laptop to authoritative server and back, with the TTL counting down in the cache.

## Watch it done

Kwame compares answers:

```powershell
Resolve-DnsName www.kfl.example                     # office resolver: 198.51.100.7 (old server!)
Resolve-DnsName www.kfl.example -Server 1.1.1.1     # public resolver: 203.0.113.10 (new server)
Get-DnsClientServerAddress                          # the office router is the resolver
```

The office router has a manual DNS entry left from last year's migration. He removes it; the website works. `Resolve-DnsName kfl.example -Type MX` shows no MX records: a change last week deleted them. He restores the MX record at the DNS provider and notes the TTL before mail will flow everywhere.

## Lab

1. Look up A, AAAA, MX, TXT and NS records for two real organisations' domains of your choice (a bank, a university). Record command and result in `CC/W04/dns-lookups.md`.
2. Compare your normal resolver's answer with 1.1.1.1's for one name. Find your current resolver address.
3. Solve the three DNS cases in `CC/W04/dns-cases.md` (Lab Kit): explain the cause and the fix in `CC/W04/dns-answers.md`, one `## Case N` section per case.
4. Run `lil-check cc-w04-m2`.

## Your variation

A colleague changed the website's A record ten minutes ago, but half the office still sees the old site. Explain why and what (if anything) to do.

## Check

Answer the questions in this Mission's check.

## Workplace note

"It's always DNS" is a well-known joke among system administrators because so many outages are DNS mistakes. Email security (SPF, DKIM, DMARC) also lives in DNS TXT records, and attackers who change a company's DNS can redirect its website and email, so DNS provider accounts need MFA and change control.
