---
id: m5-tls-metadata-and-investigation-note
lang: en
title: "TLS metadata and the network investigation note (Module S2 proof)"
minutes: 240
outcomes:
  - "Use TLS metadata (SNI, certificates, versions, client fingerprints) to judge encrypted connections."
  - "Combine Zeek, Wireshark, beacon and DNS evidence into one investigation."
  - "Write a network investigation note with evidence, confidence and recommendations."
  - "Separate fact from inference and state confidence and gaps honestly."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Module S2 proof — the Nairobi network investigation

Over the last four missions you have found a beacon, a DNS tunnel, a scanner and an odd internal TLS service. Some of these are linked; some may have nothing to do with each other. Bring it together into one network investigation note I can hand to the incident lead and, in its first half-page, to management. This is your Module S2 proof, and it is the document the rest of the path assumes you can produce.

## Before you begin

This mission is a **project**: it assembles the evidence from Missions 1–4 plus TLS/certificate metadata from `ssl.log` and `x509.log`, and produces one written deliverable. You will also use the kit's change-ticket log to clear one of your four leads.

```console
$ ls SOC/S2/zeek/ | grep -E 'ssl|x509|changes'
ssl.log
x509.log
changes.csv
```

The one idea to hold: **a SOC analyst is judged as much by the note as by the queries** — the incident lead, the lawyer and the executive all act on your writing, not on your SQL. A good note does three things the raw evidence cannot: it separates fact ("the host connected to X every 60 s") from inference ("the host is infected") and attaches a confidence level to each inference; it says plainly which leads are *linked* and which are *not*, with the evidence for both; and it states its gaps, so no one mistakes "we could not see it" for "it did not happen." TLS metadata is the last evidence source you need, because most of the suspicious traffic is encrypted — and the craft is extracting judgement from what encryption still leaves visible.

## Concept

### What TLS still reveals without decryption

- **SNI** (Server Name Indication, in the Client Hello): the site the client asked for. Look-alike and newly registered names are suspicious. (Where Encrypted Client Hello is used, the SNI is hidden — note that as a gap.)
- **Certificate** (Zeek `x509.log`, or Wireshark): subject, issuer, validity dates. A **self-signed** certificate, a **recently issued** free certificate on an odd port, or a certificate name that does **not match the SNI**, each deserves a look.
- **Version and cipher**: a very old version such as **TLS 1.0** on an internal service is a finding in itself, regardless of any attack.
- **Client fingerprints** (**JA3**, and the newer **JA4** family): a hash of *how* the client builds its Client Hello. The same malware family often produces the same fingerprint across different IPs, so a JA3 match can link two connections the IPs alone would not. (Check the licence of any fingerprinting tool before commercial use.)

### The investigation note (2–4 pages)

| Section | Contents |
|---|---|
| 1. Summary | plain language: what happened, impact, confidence, what to do now |
| 2. Scope and data | sources, time range, and gaps |
| 3. Findings | each with evidence (log lines, uids, frame numbers, query results), interpretation, and confidence (high/medium/low and why) |
| 4. Timeline | in UTC |
| 5. Indicators | IPs, domains, hashes, fingerprints — in a table |
| 6. Links and non-links | which findings belong together and which do not, and how you know |
| 7. Recommendations | containment, eradication, detection improvements — with owners |
| 8. Appendix | queries and methods, so others can reproduce |

**Separate facts from inferences.** "The host connected to X every 60 seconds" is a fact; "the host is infected" is an inference that carries a confidence level. The whole credibility of the note rests on keeping those two apart.

**Interactive:** Four leads, one story? A beacon, an upload, a DNS tunnel and a scanner — decide which belong together, and show how you know.

## Watch it done

Wanjiru reviews `ssl.log` and `x509.log` and pulls the threads together:

- The **beacon's** certificate (from Mission 1/3) was **issued 10 days ago** for the look-alike name `updates.cloudsync-cdn.example`, and its **JA3 hash matches** a hash seen from one Lagos laptop in the S1 data — a new lead that widens the incident. *Linked, high confidence.*
- The internal `NBO-SRV-APP:8443` service presents an old **self-signed certificate on TLS 1.0** — a real hygiene finding, but an old monitoring tool, **not** this attack. *Non-link, medium-high confidence.*
- The **day-4 scanner** turns out to be the IT lab's **authorised vulnerability scan**, matched to a row in `changes.csv`. *Non-link, high confidence.*

She shows how each verdict lands in the note with its confidence, and how the DNS tunnel (Mission 4) is recorded as *probably linked* to the same actor but at *medium* confidence because the timing overlaps but no single artifact ties them.

## Lab: Module S2 proof

1. Analyse `ssl.log` and `x509.log`: list SNIs, certificate issuers and ages, TLS versions, and JA3 hashes. Find the **internal service with an outdated configuration** and the **external certificate linked to the beacon**.

```sql
SELECT s."id.resp_h" AS server, s.server_name AS sni, s.version,
       x.certificate_subject AS subj, x.certificate_not_valid_before AS issued
FROM read_json_auto('SOC/S2/zeek/ssl.log') s
LEFT JOIN read_json_auto('SOC/S2/zeek/x509.log') x ON s.cert_chain_fuids[1] = x.id
ORDER BY issued DESC;
```

   The JA3 fingerprint is what links infrastructure the IPs would keep apart — the same hash on two different hosts/IPs is the same tooling:

```sql
SELECT ja3, count(DISTINCT "id.orig_h") AS hosts,
       string_agg(DISTINCT "id.resp_h", ', ') AS destinations
FROM read_json_auto('SOC/S2/zeek/ssl.log')
WHERE ja3 IS NOT NULL
GROUP BY ja3 HAVING count(DISTINCT "id.resp_h") >= 1
ORDER BY hosts DESC;
-- the beacon's JA3 also appears from a Lagos host in the S1 data: a new lead
```

   Your indicators table then collects everything an analyst or the ISAC can act on:

```text
type    value                              confidence  note
ip      198.51.100.199                     high        beacon C2
domain  updates.cloudsync-cdn.example      high        look-alike SNI, cert issued 10d ago
ja3     769,47-53-5-10-...,0-10-11-...      medium      same tooling on NBO-HR-03 and a Lagos host
```

2. Check the change-ticket log `SOC/S2/zeek/changes.csv` and explain the scanning activity.
3. Write `SOC/S2/network-investigation-note.md` following the **eight sections**. Include every finding from Missions 1–5, each with confidence, and a clear **links and non-links** section.
4. Include an **indicators table** and an **appendix** with your queries.
5. Run `lil-check soc-s2-proof`, then submit for tutor review against the S2 rubric.

**Try it yourself:** before writing the full note, write just the one-paragraph **Summary** (section 1) as if for the CFO. Then check it against this test: does every sentence either state a fact, or state an inference *with* its confidence? Rewrite any sentence that smuggles an inference in as if it were a fact ("the attacker stole HR data" → "we assess, with medium confidence, that HR data on this laptop was exposed; we cannot confirm exfiltration of specific files because the upload was encrypted").

## Common mistakes

- Writing inferences as facts. "The host is infected" with no confidence level is the single most common — and most damaging — error; it survives into executive decisions as certainty it never had.
- Leaving out the non-links. An investigation that only lists what *is* connected lets readers assume everything is one attack; stating what is *not* linked (and why) is as important as the links.
- Burying the answer. Management reads the summary and stops; if "what happened and what to do now" is not in the first half-page, the note has failed its most important reader.
- No gaps section. "We cannot see X because it was encrypted / not logged / rotated away" must be explicit, or silence reads as "nothing happened there".
- An appendix nobody can run. Queries with typos or missing file paths mean the work cannot be reproduced or defended; paste the exact, tested queries.

## Go deeper

The fact/inference discipline is not a writing nicety — it is how incident reporting stays honest under pressure and scrutiny. The strongest professional habit is to never write "the attacker did not do X"; write instead "we have no evidence the attacker did X, and here is what we could and could not have seen." That single reframing, backed by the gaps section and the log-source map from Module S1's proof, is what lets a note survive a regulator, a lawyer, or a post-incident review.

JA3/JA4 fingerprinting is worth understanding as the network echo of Module S1's encoded-command decoding: both find the attacker's *tooling* rather than their address. A JA3 hash that links the Nairobi beacon to a Lagos laptop is powerful precisely because the attacker can change IPs and domains cheaply but cannot easily change how their malware builds a TLS handshake — so the fingerprint ties together infrastructure the IPs alone would leave disconnected. That is also its limit: legitimate software shares fingerprints too, so a JA3 match is a strong lead that you confirm with the other evidence, never a standalone proof.

**Think it through:** your note must answer management's question "did the attacker get our data?" You have 1.9 GB uploaded to the beacon's server (high confidence, from conn.log byte counts) but the content was TLS-encrypted (you cannot see what was in it). What is the honest three-sentence answer? *(Something like: "About 1.9 GB was uploaded from the HR laptop to an attacker-controlled server on 6 June — this volume we can confirm with high confidence from the network logs. We cannot see the contents, because the transfer was encrypted, so we cannot confirm which specific files left. We are therefore treating the HR data resident on that laptop as exposed and are acting accordingly." — the volume is stated as fact, the contents as an explicit gap, and the decision follows from treating the gap conservatively.)*

## Check yourself

1. Name three things TLS metadata reveals even without decrypting the traffic.
2. What does a JA3 hash fingerprint, and why can it link connections that share no IP?
3. In an investigation note, how should "the host is infected" be written?
4. Why is the "links and non-links" section as important as the findings themselves?
5. Why should you never write "the attacker did not do X" in a note?

**Answers.**
1. The requested server name (SNI), the certificate (subject, issuer, validity/age), and the TLS version and cipher — plus client fingerprints like JA3.
2. How a client builds its TLS Client Hello; because the same tool produces the same fingerprint across different IPs, it links connections that changed address but not tooling.
3. As an inference with a confidence level and its basis (e.g. "we assess with high confidence the host is compromised, based on the beacon, the staging download and the matching JA3"), not as a bare fact.
4. Because without it readers assume every lead is one attack; stating which findings are unrelated (and the evidence) prevents a scanner or a hygiene issue from being mistaken for the intrusion.
5. Because you can almost never prove a negative from logs; the honest form is "we have no evidence of X, and here is what we could and could not have seen" — which respects the gaps in your visibility.

## Your variation

Management asks, "Did the attacker get our data?" Write the three-sentence answer you would actually give — stating what you can confirm as fact, what you cannot see and why, and the decision that follows — honest about confidence throughout.

## Workplace note

In a SOC, the investigation note is the product; the queries are just how you got there. A note that separates evidence from inference, states confidence and gaps, distinguishes linked from unrelated findings, and lets a colleague reproduce the work is precisely what incident leads, lawyers and executives rely on to make decisions — and being able to write one is what marks out an analyst a world-class organisation can put in front of its board.
