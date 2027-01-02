---
id: m2-week-2-insider-data-theft
lang: en
title: "Week 2: insider data theft"
minutes: 1800
outcomes:
  - "Handle a sensitive insider case discreetly with HR."
  - "Combine proxy, USB and file-share evidence."
  - "Ship a tested detection for uploads to unsanctioned storage."
  - "Keep to facts and route a leaver case correctly, without speculating about motive."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau (shift lead)
**Subject:** Week 2 rota

A Lagos operations employee has resigned. The alerts about him this week need careful, discreet handling. Everything else is business as usual. Facts only — no guessing about why — and everything routed through me to HR, never in open channels.

## Before you begin

Another full SOC week — five shifts, ~60 alerts, handovers, check-in, Friday review. The theme is **insider risk** around a leaver, which adds a handling dimension the other weeks do not have: discretion and the HR route.

```console
$ grep -iE 'sanctioned|sharepoint|personal-drive|leaver' SOC/RES/context.md
Sanctioned storage: KFL SharePoint/OneDrive tenant only
k.boateng (Lagos ops): resignation effective end of month (HR-sensitive)
```

The one idea to hold: **an insider case is investigated like any other — proxy, USB and file-share evidence combined — but handled differently: discreetly, factually, through the shift lead to HR, with no speculation about motive.** The technical work is familiar: a leaver copying data shows up as uploads to *unsanctioned* personal storage (a POST, not browsing), USB writes, and unusual reads of shares they do not normally touch. What is new is the professional handling — insider cases touch employment, privacy and law, so they go only to the shift lead and the HR route, never the team chat, and your write-up records *what the evidence shows*, never a guess at intent. You still ship a detection: uploads to unsanctioned storage, tested so it fires on the exfiltration and not on normal use of the sanctioned tenant.

## This week's focus

Insider risk: leavers, unusual access, uploads to personal cloud storage, removable media. Facts only, no speculation about motives; route through the shift lead to HR.

## Your shifts

Five shifts of about six hours (Monday to Friday). Each shift: start with the previous handover, work the queue in priority order, investigate what needs it, write your handover. Midweek, your shift lead (tutor) holds a 15-minute check-in; on Friday a 30-minute review of your week.

## Concept

### The insider evidence picture

Insider data theft rarely uses malware; it uses ordinary access turned to the wrong end. You build the picture from three sources:

| Source | Signal of exfiltration |
|---|---|
| Proxy | `POST` (upload) to an unsanctioned storage site, not `GET` browsing |
| USB / removable media | a write of many files to a removable device |
| File share | reads of shares the person does not normally access (e.g. Contracts) |

The direction matters (as in S2): a `POST` with a large body is an upload; a `GET` is browsing. And "unsanctioned" is defined by the context file — KFL's storage is its own SharePoint/OneDrive tenant; `personal-drive.example` is not.

```sql
-- uploads (POST) to unsanctioned storage, by the leaver, with volume
SELECT host, dest_domain, count(*) AS uploads, round(sum(bytes_out)/1e9, 2) AS gb_out
FROM read_json_auto('proxy.jsonl')
WHERE method = 'POST' AND dest_domain NOT ILIKE '%sharepoint.com'
  AND dest_domain NOT ILIKE '%kfl.example'
GROUP BY host, dest_domain ORDER BY gb_out DESC;
-- k.boateng -> personal-drive.example, 2.3 GB: exfiltration (a GET here would be browsing)
```

```text
1. Proxy: POST uploads by the leaver to non-sanctioned domains, with bytes.
2. Removable media: file-write events to USB around the same period.
3. File share: access to sensitive shares outside the person's normal pattern.
```

### The two decoys

An upload to KFL's *own* SharePoint/OneDrive tenant is sanctioned — benign. A **YubiKey** (or similar security key) triggering a "removable storage" alert is a benign true positive: it is an authentication device, not mass storage, so it cannot carry files.

### Handling: discretion and facts

Insider cases go to the **shift lead only**, through the **HR route**, never in open channels and never to the user. Your write-up states the evidence — "2.3 GB uploaded to `personal-drive.example`; 140 files written to a USB device; Contracts share accessed for the first time" — and stops there. You do **not** write why you think he did it; motive is for HR, legal and due process, not the SOC, and speculation in a record can be both wrong and legally damaging.

## Watch it done

The method, not your week's answer. Wanjiru shows how she handles a leaver case. The moment she sees the alert concerns a resigning employee, she moves the thread out of the open channel and to the shift lead — "insider cases are handled discreetly, always." She builds the picture from three sources: proxy POSTs to a personal storage site (with the byte totals, measured), USB write events in the same window, and first-time reads of the Contracts share. She checks the decoys: the other "upload" alerts are to KFL's own SharePoint (sanctioned), and one removable-media alert is a YubiKey (an auth device, not storage). Her incident write-up is strictly factual — what was accessed, uploaded and copied, with evidence — and routes to HR via the shift lead with a containment recommendation (disable access on the last working day, preserve the device). She writes no sentence about motive.

## Deliverables

1. `SOC/RES/w2/triage.csv`: all 60 alerts of the week (`alert_id,verdict,priority,action,reason`), using `SOC/RES/context.md`.
2. `SOC/RES/w2/shift-log.md`: one `## Day N` section per shift with what you did, decisions, and a **Handover** (open items, owner, next step). Keep the sensitive thread's detail appropriate for a record that HR may read.
3. `SOC/RES/w2/incident.md`: the week's incident — what happened (facts only), scope, impact, actions, recommendations.
4. `SOC/RES/w2/rules/`: one new or tuned Sigma rule for the week's attack, tested against `detection-data/attack.jsonl` and `normal.jsonl`. For example:

```yaml
title: Upload to Unsanctioned Personal Storage
logsource: {category: proxy}
detection:
  selection: {method: 'POST', dest_domain: 'personal-drive.example'}
  condition: selection
level: medium
```

5. Run `lil-check soc-res-w2` before the Friday review.

**Try it yourself:** write the upload detection to match `POST` (upload) but not `GET` (browsing) to the unsanctioned site, and test it against `normal.jsonl`. Then explain in one line why matching on the domain alone (any method) would flag someone merely *reading* a document on that site — which is not exfiltration and not your finding.

## Common mistakes

- Discussing the case in an open channel. Insider/leaver cases are HR-sensitive; they go to the shift lead and the HR route only — an open-channel mention can breach privacy and prejudice a process.
- Writing about motive. "He was angry about being passed over" is speculation, not evidence, and has no place in a SOC record; state what the logs show and stop.
- Treating a SharePoint upload as exfiltration. Uploads to the sanctioned KFL tenant are normal; only unsanctioned destinations are the signal.
- Flagging a YubiKey as data theft. It is an authentication device, not storage — a benign true positive on a removable-media rule.
- Matching the detection on domain alone. A `GET` to the site is browsing; the exfiltration signal is a `POST` (upload), so the rule must distinguish direction or it flags reading as theft.

## Go deeper

Insider cases are where the SOC's professional conduct matters as much as its technical findings, because the "suspect" is a colleague with employment rights and a presumption of innocence, and the investigation can feed a disciplinary or legal process. That is why the rules are strict: discretion (to protect the person and the process), facts-only (because a SOC record can be disclosed in proceedings, and a speculative line about motive can be both wrong and damaging), and the HR/legal route (because the decisions — and any confrontation — belong to them, not the analyst). An analyst who handles a leaver case with this discipline is demonstrating the judgement that lets an organisation trust the SOC with its most sensitive situations.

The technical lesson — direction and sanction — is a clean, transferable one. Exfiltration is an *upload* (`POST`, large body) to an *unsanctioned* destination; both halves matter, and confusing either produces a bad rule. A rule that ignores direction flags reading as theft; a rule that ignores the sanctioned-services list flags the whole company's normal use of its own cloud. Defining "sanctioned" from the context file and "upload" from the HTTP method is what makes the detection precise — the same context-and-direction discipline that runs through the whole path.

**Think it through:** your proxy shows the leaver made many `GET` requests to `personal-drive.example` but no `POST`s. Is that exfiltration? *(Not by itself — `GET` is retrieval/browsing, not upload, so the evidence does not show data leaving by that channel. But it is not nothing: it may show the person browsing their personal storage (benign) or could be reconnaissance, and it does not rule out exfiltration by another channel (USB, a different site, email). You record the `GET` activity factually, note that it is not upload evidence, and keep checking the other sources — USB writes, file-share reads, other destinations — rather than either calling it theft or clearing the case on this one source alone.)*

## Check yourself

1. Which three evidence sources build an insider data-theft picture?
2. Who may an insider/leaver case be discussed with, and who not?
3. Why must the SOC write-up avoid any statement of motive?
4. An upload to KFL's own SharePoint tenant — which verdict?
5. Why must the upload detection distinguish `POST` from `GET`?

**Answers.**
1. Proxy (unsanctioned uploads, by direction and bytes), removable media (USB file-writes), and file-share access (reads outside the person's normal pattern).
2. The shift lead and the HR route only — never open channels, colleagues, or the user.
3. Because the record is factual evidence that may feed a disciplinary or legal process; speculation about motive can be wrong, is not the SOC's to make, and can be legally damaging.
4. Benign — the KFL tenant is sanctioned storage; only unsanctioned destinations signal exfiltration.
5. Because `POST` is an upload (possible exfiltration) while `GET` is browsing/reading; matching on domain alone would flag someone merely reading a document as if it were data theft.

## Your variation

Write the unsanctioned-upload detection (POST, not GET, to the personal storage domain) and test it against `normal.jsonl`. In four sentences, state what it caught, what it correctly ignored, and why matching the domain regardless of method would produce false positives.

## Workplace note

Residency weeks are assessed like a real job, and the insider week tests something beyond technique: discretion, factual discipline and correct routing of a case that touches employment and law. An analyst who builds the evidence picture accurately, keeps strictly to facts, handles the matter through HR with the shift lead, and ships a precise unsanctioned-upload detection is showing the professional conduct a world-class SOC must be able to rely on.
