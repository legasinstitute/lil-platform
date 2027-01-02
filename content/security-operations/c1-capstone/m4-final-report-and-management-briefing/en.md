---
id: m4-final-report-and-management-briefing
lang: en
title: "Final report and management briefing"
minutes: 480
outcomes:
  - "Write a complete incident report for technical and executive readers."
  - "Measure impact, including personal data and notification duties."
  - "Brief management on one page with the decisions they must make."
  - "State facts and recommend legal review without giving legal conclusions."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** The report and the board briefing

Two documents. The final report goes to the CISO, legal, the insurer and the auditors. The briefing goes to the Managing Director and the Nairobi country manager tomorrow morning: one page, no jargon, and the decisions they need to take. The report carries 30% of the capstone — it is the document your future employer will most want to see.

## Before you begin

You apply Section S4's incident-report method, extended with the cloud stage, and add a short management briefing. You measure the data taken from the evidence and handle the personal-data implications carefully.

```console
$ ls SOC/CAP/evidence/ | grep -i cloud
cloudtrail.jsonl   # bytesTransferredOut is how you measure the backup download
```

The one idea to hold: **the report and the briefing serve different readers, and both rest on measured impact, a blameless root cause, and an honest line between what you know, assess, and must leave to legal.** The final report (S4 m5 structure, plus the cloud part) is long and defensible line by line; the briefing is one page that gives executives the *decisions* they must take, each as a real choice with options and a recommendation. Impact is measured, not guessed — the backup download from its `bytesTransferredOut`, the database dump assessed where the channel was encrypted. And on notification duties you do the one thing an analyst must: state the facts (what personal data, whose, how it left) and recommend legal review, without pronouncing the legal conclusion yourself.

## Concept

### The final report (1,500 words or more)

Use Section S4's structure, add the cloud stage: **Executive summary, Timeline, Scope, Root cause, Impact, Detections, Actions taken, Recommendations, Lessons learned.**

- **Root cause** is a *chain of control failures*, not a person. A typical chain: a file upload with no type checks → PHP execution permitted in the uploads directory → an over-permissive `sudo` rule for the web user → a private key readable and accepted from web servers → a cloud key sitting in a `.env` file → no alerting on bucket downloads. Each link is a fixable recommendation.
- **Impact is measured.** The backup download is measured from CloudTrail `bytesTransferredOut` on the attacker's `GetObject` events; the database dump that left by an encrypted or covert channel is *assessed* (you state the method and your confidence, not an invented figure).

```sql
-- measured volume of the backup theft
SELECT sum(bytesTransferredOut) AS bytes
FROM read_json_auto('SOC/CAP/evidence/cloudtrail.jsonl')
WHERE eventName = 'GetObject' AND sourceIPAddress = '<attacker ip>';
```

### Personal data and notification duties

Customer names, phone numbers, addresses and shipment history are **personal data**. Data-protection laws in Kenya and in other countries where customers live may require notifying a regulator and the affected people within set deadlines. Your job: **state what you know** (what data, whose, how it left, how much) and **recommend legal review**. Do **not** give the legal conclusion yourself.

### The management briefing (450 words or fewer)

The briefing follows a fixed skeleton — and the measured-impact number it carries comes from a query, never a guess:

```sql
-- measured backup theft, from the attacker's GetObject events
SELECT round(sum(bytesTransferredOut)/1e9, 1) AS gb_out
FROM read_json_auto('SOC/CAP/evidence/cloudtrail.jsonl')
WHERE eventName = 'GetObject' AND sourceIPAddress = '<attacker ip>';
```

```text
Situation:  <two sentences, plain language>
Impact:     <measured data out; personal data? systems down?>
What we've done: <containment, in plain words>
Decisions needed: <each a real choice with options + your recommendation>
Next steps / next update: <when>
```

Each decision is a real choice with options and a recommendation — for example: "notify customers now, or after legal review (recommended: begin legal review immediately given the deadlines)"; "keep the portal offline until rebuilt, or restore from backup now (recommended: keep offline; the backups themselves were accessed)."

## Watch it done

The method, not your figures. Wanjiru measures the backup theft from `bytesTransferredOut` and states it as fact; the database dump left by a covert channel she cannot fully quantify, so she states the method and assesses the exposure rather than inventing a number. Her root cause is a chain — upload → execution → sudo → key → cloud key → no cloud alerting — with each link becoming a recommendation that has an owner and a priority. On duties she writes: "Personal data (names, phone numbers, addresses, shipment history) of Nairobi customers was exposed; several jurisdictions impose notification deadlines; we recommend immediate legal review" — facts and a referral, no legal verdict. Her briefing is one page: four sentences of situation and impact, what is already done, and two decisions, each with options and her recommendation.

## Lab

1. Write `SOC/CAP/report/final-report.md` (1,500 words or more, all nine sections).
2. Write `SOC/CAP/report/briefing.md` (450 words or fewer).
3. Run `lil-check soc-cap-m4`, then `lil-check soc-cap-proof` for the whole capstone package.

**Try it yourself:** write the briefing's "Decisions needed" section first, as two or three real choices, each with options and a recommendation. Then check each decision against the report: does the report contain the evidence that justifies your recommendation? If a decision has no evidence behind it, you are guessing; if the report has findings that imply a decision you did not surface, add it. The briefing and the report must agree.

## Common mistakes

- Guessing the data volume. Measure the backup theft from `bytesTransferredOut`; for a channel you cannot quantify, assess with a stated method, never invent a figure.
- A root cause that names a person. "The developer left a key in `.env`" stops the learning; "cloud credentials were stored in an application `.env` readable by the web user, with no secrets manager" is the same fact as a fixable control.
- Giving the legal conclusion. "We must notify within 72 hours" is a legal judgement; state the facts and the deadlines you are aware of, and recommend legal review.
- A briefing that reports instead of deciding. Executives need choices with recommendations, not a timeline; "Decisions needed" is the section they read.
- A briefing and report that disagree. The one-page briefing must be a faithful compression of the report; a recommendation in one with no basis in the other destroys trust in both.

## Go deeper

These two documents are the ones a future employer will most want to see, because together they prove the rarest SOC skill: translating a technical investigation into decisions a business can act on, without either drowning the executive in detail or hollowing out the technical truth. The report earns credibility with a forensic reviewer (every claim evidenced); the briefing earns action from a Managing Director (every decision a clear choice). An analyst who can produce both from one incident is doing the job of a lead, which is why this mission carries the most weight in the capstone.

The discipline around legal duties is worth getting exactly right, because it is where eager analysts most often overstep. Notification law varies by jurisdiction and by the data involved, and getting it wrong in either direction is costly — claim no duty exists and you may cause a missed deadline; declare a specific duty and you may commit the company to the wrong action or an admission. The professional stance is narrow and firm: you are the best source of *facts* (what data, whose, how it left, when), and you surface those facts and the deadlines you are aware of *to* legal, who own the conclusion. "State the facts, recommend legal review" is not a dodge; it is the correct division of responsibility.

**Think it through:** your briefing recommends keeping the portal offline until rebuilt, but the country manager will push back because the portal is how customers track shipments and downtime costs money. How do you frame the decision? *(As a genuine choice with the risk on each side, and your recommendation with its reason — not as a flat "it must stay off." Options: (a) keep the portal offline until rebuilt — safest, because the attacker had a web shell and root and the backups themselves were accessed, so a restore may reintroduce the compromise; (b) restore from a known-good pre-incident backup now — less downtime, but you must first confirm the backup pre-dates the compromise and the entry vector is closed. Recommend (a) unless (b)'s preconditions are met, state the business cost honestly, and let the country manager — who owns the business trade-off — decide with the real risk in front of them. That is how a briefing serves a decision-maker rather than dictating to them.)*

## Check yourself

1. How is the volume of the stolen backups measured?
2. What form should the root cause take?
3. On notification duties, what is the analyst's role and what is not?
4. What must a briefing's "Decisions needed" section contain?
5. Why must the briefing and the report agree?

**Answers.**
1. From `bytesTransferredOut` on the attacker's `GetObject` events in CloudTrail — measured, not estimated from file counts or bucket size.
2. A chain of control failures (upload checks, execution policy, sudo rule, key handling, cloud secret storage, missing alerting), each a fixable recommendation — not blame on an individual.
3. The analyst states the facts (what personal data, whose, how it left, deadlines they are aware of) and recommends legal review; they do not pronounce the legal conclusion.
4. Real choices, each with options and a recommendation — the decisions executives must make, not a report of events.
5. Because the briefing is a compression of the report for decision-makers; a recommendation with no basis in the report (or a report finding that implies an unsurfaced decision) breaks trust in both documents.

## Your variation

Write the briefing's "Decisions needed" section — two or three real choices, each with options and your recommendation — then state in one line, for each, which finding in the report justifies your recommendation.

## Workplace note

The report and the briefing are the two documents your future employer will most want to see, so write them as if a regulator will read them — because one day yours will. The skill they prove, turning a technical investigation into evidenced decisions for two very different audiences while leaving the legal conclusion to legal, is exactly what a world-class organisation trusts a lead analyst to do.
