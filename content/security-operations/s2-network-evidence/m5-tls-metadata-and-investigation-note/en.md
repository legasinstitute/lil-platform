---
id: m5-tls-metadata-and-investigation-note
lang: en
title: "TLS metadata and the network investigation note (Module S2 proof)"
minutes: 240
outcomes:
  - "Use TLS metadata (SNI, certificates, versions, client fingerprints) to judge encrypted connections."
  - "Combine Zeek, Wireshark, beacon and DNS evidence into one investigation."
  - "Write a network investigation note with evidence, confidence and recommendations."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Module S2 proof: the Nairobi network investigation

You have found a beacon, a DNS tunnel, a scanner and an odd TLS service. Some are linked, some may not be. Bring it together: one network investigation note I can hand to the incident lead and to management. This is your Module S2 proof.

## Concept

**What TLS still reveals** without decryption:

- **SNI** (server name in the Client Hello): which site the client asked for. Look-alike and newly registered names are suspicious. (Encrypted Client Hello, where used, hides it.)
- **Certificate** (Zeek `x509.log`, Wireshark): subject, issuer, validity dates. **Self-signed** or recently issued free certificates on odd ports, or a certificate name that does not match the SNI, deserve a look.
- **Version and cipher**: very old versions (TLS 1.0) on internal services are findings in themselves.
- **Client fingerprints** (JA3, and the newer JA4 family): hashes of how the client builds its Client Hello. The same malware family often has the same fingerprint, whatever IP it uses. Check the licence of fingerprint tools for commercial use.

**The investigation note** (2–4 pages):

1. **Summary** in plain language: what happened, impact, confidence, what to do now.
2. **Scope and data**: sources, time range, gaps.
3. **Findings**, each with evidence (log lines, uids, frame numbers, query results), interpretation and **confidence** (high, medium, low and why).
4. **Timeline** in UTC.
5. **Indicators** (IPs, domains, hashes, fingerprints) in a table.
6. **Links and non-links**: which findings belong together and which do not, and how you know.
7. **Recommendations**: containment, eradication, detection improvements, owners.
8. **Appendix**: queries and methods, so others can reproduce.

**Separate facts from inferences**: "the host connected to X every 60 s" is a fact; "the host is infected" is an inference with a confidence level.

**Visual:** the step-through "Four leads, one story" connects the beacon, the exfiltration upload, the DNS tunnel and the scanner on a timeline, and shows which links are proven and which are not.

## Watch it done

Wanjiru reviews `ssl.log` and `x509.log`: the beacon's certificate was issued 10 days ago for the look-alike name; the JA3 hash matches the same hash seen from one Lagos laptop in S1 data (a new lead). The internal `NBO-SRV-APP:8443` self-signed certificate is an old monitoring tool: a hygiene finding, not an attack. The scanner on day 4 was the IT lab's authorised vulnerability scan (change ticket found). She shows how each verdict appears in the note with its confidence.

## Lab: Module S2 proof

1. Analyse `ssl.log` and `x509.log`: SNIs, certificate issuers and ages, versions, JA3 hashes. Find the internal service with an outdated configuration and the external certificate linked to the beacon.
2. Check the kit's change-ticket log `SOC/S2/zeek/changes.csv` for the scanning activity.
3. Write `SOC/S2/network-investigation-note.md` following the eight sections. Include every finding from Missions 1–5, with confidence and links and non-links.
4. Include an indicators table and an appendix with your queries.
5. Run `lil-check soc-s2-proof`, then submit for tutor review against the S2 rubric.

## Your variation

Management asks: "Did the attacker get our data?" Write the three-sentence answer you would give, honest about confidence.

## Check

Answer the questions in this Mission's check.

## Workplace note

SOC analysts are judged by their writing as much as their queries. A note that clearly separates evidence from inference, states confidence and gaps, and lets others reproduce the work is what incident leads, lawyers and executives rely on.
