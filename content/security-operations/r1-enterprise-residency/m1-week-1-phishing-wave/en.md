---
id: m1-week-1-phishing-wave
lang: en
title: "Week 1: phishing wave"
minutes: 1800
outcomes:
  - "Run five SOC shifts with triage, handovers and check-ins."
  - "Investigate a business email compromise from phishing click to mailbox rule."
  - "Ship a tested detection for malicious inbox rules."
  - "Tell a real compromise apart from an authorised simulation and approved forwarding."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau (shift lead)
**Subject:** Week 1 rota

A wave of fake invoices hit Finance and Operations on Monday. Most of your week is the normal queue; one thread in it is a real compromise. Work your five shifts, hand over cleanly, find the real one, and ship a detection so it fires by itself next time.

## Before you begin

This is a full SOC week: five shifts, ~60 alerts, handovers, a midweek check-in and a Friday review. The week's theme is **business email compromise (BEC)**, and the context file holds the two things that will try to fool you — an authorised forwarding rule and a running phishing simulation.

```console
$ grep -iE 'SIM|CHG|forward' SOC/RES/context.md
SIM-12: phishing simulation running this week (Finance + Operations)
CHG-2001: approved mail forwarding kfl.example -> ext-counsel.example (legal)
```

The one idea to hold: **business email compromise follows a recognisable chain — lure, credential capture, suspicious sign-in, then a mailbox rule that hides or forwards mail — and your job this week is to find the one real chain inside a noisy phishing wave while a simulation and an approved rule sit in the way.** The durable signal of a *successful* BEC is not the phishing email (there are dozens) but what happens after a credential is stolen: a sign-in from an unexpected place, followed within minutes by a `New-InboxRule` that forwards to an external mailbox or files incoming mail out of sight. Separating that from the authorised phishing simulation (a benign true positive) and the approved legal-counsel forwarding (also benign) is the week's test — and then you turn the finding into a tested detection so it never relies on a human spotting it again.

## This week's focus

Business email compromise: lookalike domains, credential phishing, suspicious sign-ins, inbox rules that hide or forward mail. Separate the real attack from the phishing simulation (SIM-12) and approved forwarding (CHG-2001).

## Your shifts

Five shifts of about six hours (Monday to Friday). Each shift: start with the previous handover, work the queue in priority order, investigate what needs it, write your handover. Midweek, your shift lead (tutor) holds a 15-minute check-in; on Friday a 30-minute review of your week.

## Concept

### The BEC chain

| Stage | What you see | ATT&CK |
|---|---|---|
| Lure | invoice emails from a lookalike domain (`kfl-logistcs.example`) | T1566 Phishing |
| Credential capture | a click, then a credential prompt on the lookalike site | T1566.002 |
| Suspicious sign-in | a successful sign-in from an unexpected IP/location | T1078 Valid Accounts |
| Persistence/collection | a new inbox rule forwarding or hiding mail | T1114 / T1564.008 |
| Fraud | a payment-redirect email to Finance | T1657 Financial Theft |

The lookalike (typosquat) domain is the tell at the start: `kfl-logistcs.example` is one missing letter from KFL's real domain. The decisive evidence of *success* is later — the sign-in and the inbox rule.

### Finding the one real compromise

Dozens of people receive a phishing wave; a handful click; usually *one* is actually compromised. You find that one by following the chain to its end:

```text
1. List clickers of the lookalike domain (proxy/mail logs).
2. For each clicker, check for a successful sign-in from an unusual IP afterwards.
3. For each such sign-in, check for a New-InboxRule in the minutes after.
```

An inbox rule that forwards externally or files mail to an obscure folder (RSS Feeds, a single "." folder) right after a foreign sign-in is account takeover, not user behaviour. One query joins the two halves — a new rule within minutes of a foreign sign-in:

```sql
SELECT r.userId, s.ipAddress, s.location, r.Operation, r.ForwardTo, r.timestamp
FROM read_json_auto('m365-audit.jsonl') r
JOIN read_json_auto('entra-signins.jsonl') s ON r.userId = s.userId
WHERE r.Operation = 'New-InboxRule'
  AND r.ForwardTo NOT ILIKE '%@kfl.example'
  AND s.location <> 'SL'
  AND r.timestamp BETWEEN s.timestamp AND s.timestamp + INTERVAL 15 MINUTE;
-- f.mensah: rule "." forwarding to fm.archive@mailbox-free.example, 4 min after a foreign sign-in
```

### The two decoys

`SIM-12` is an authorised phishing *simulation* — a click on it is a benign true positive (the security-awareness team ran it), not a compromise. `CHG-2001` is approved forwarding for legal counsel — a forwarding rule to that one domain is authorised. Everything else that forwards externally is suspect.

## Watch it done

The method, not your week's answer. Wanjiru shows how she works a BEC week. She does not chase every phishing email; she lists the clickers, then asks the only question that matters — "did any clicker then sign in from somewhere odd, and create a rule?" She finds one user whose account signed in from a foreign IP and, four minutes later, gained an inbox rule named "." forwarding all mail to a free external mailbox. That is the compromise. She checks the two decoys off explicitly: the other "clicks" were on the authorised simulation (SIM-12, benign), and the one external forward to the counsel domain is CHG-2001 (approved). Her incident write-up names the compromised account, the sign-in IP and the rule; her handover flags it as the week's incident with the containment recommendation (disable the rule, reset the credential, revoke sessions) awaiting shift-lead approval. Then she writes the detection.

## Deliverables

1. `SOC/RES/w1/triage.csv`: all 60 alerts of the week (`alert_id,verdict,priority,action,reason`), using `SOC/RES/context.md`.
2. `SOC/RES/w1/shift-log.md`: one `## Day N` section per shift with what you did, decisions, and a **Handover** (open items, owner, next step).
3. `SOC/RES/w1/incident.md`: the week's incident — what happened, scope, impact, actions, recommendations.
4. `SOC/RES/w1/rules/`: one new or tuned Sigma rule for the week's attack, tested against `detection-data/attack.jsonl` and `normal.jsonl` (`lil-check sigma-test`). For example:

```yaml
title: External Mail-Forwarding Inbox Rule Created
logsource: {product: m365, service: exchange}
detection:
  selection: {Operation: 'New-InboxRule', ForwardTo|contains: '@'}
  filter_internal: {ForwardTo|endswith: '@kfl.example'}
  filter_counsel: {ForwardTo|endswith: '@ext-counsel.example'}   # CHG-2001
  condition: selection and not (filter_internal or filter_counsel)
level: high
```

5. Run `lil-check soc-res-w1` before the Friday review.

**Try it yourself:** test the inbox-rule detection above against `normal.jsonl` and confirm it stays silent on the CHG-2001 counsel forwarding. If it fires on the approved rule, it is too broad — you have recreated the false-positive problem from S3 m4, and an analyst would soon ignore it. Narrow the exclusion, retest, and note in your shift log why the exclusion is safe.

## Common mistakes

- Chasing the phishing emails instead of the compromise. Dozens of lures and clicks are noise; the real finding is the sign-in + inbox-rule chain — follow clicks to their *consequences*.
- Escalating a simulation click. A click on SIM-12 is authorised (benign true positive); escalating it wastes the shift lead's time and shows you did not check `context.md`.
- Flagging the counsel forwarding. CHG-2001 approves forwarding to the counsel domain; your rule and your triage must exclude it or you cry wolf on legal's mail.
- A detection that fires on all external forwarding. Some external forwarding is approved; the rule must exclude the sanctioned targets and be tested against `normal.jsonl`.
- Dropping the incident across the handover. A half-investigated account takeover must be handed over explicitly with its next step, never left for the next analyst to rediscover.

## Go deeper

Business email compromise is, in financial terms, one of the most damaging attack types in the world — not because it is technically sophisticated (it rarely involves malware) but because it turns a stolen inbox into authorised-looking instructions to pay money to the wrong account. That is why the inbox rule matters so much: a rule that quietly forwards or hides mail lets the attacker intercept and inject correspondence (a changed bank account on an invoice) while the real user sees nothing, and it is both the persistence mechanism and the collection mechanism in one. Detecting malicious inbox rules is therefore one of the highest-value detections a SOC can own, which is why it is this week's shipped rule.

The "find the one real one" skill generalises to every noisy category. A phishing wave, like a vulnerability-scan storm or a brute-force flood, produces a lot of true-but-unsuccessful activity, and the analyst's value is isolating the successful instance by following each candidate to its consequence. The question is never "did someone click?" (many did) but "did a click lead to a sign-in, and a sign-in to a rule?" — the chain to success, exactly as S2's beacon work asked not "did a host connect?" but "is the connection a beacon?"

**Think it through:** three users clicked the lookalike link, but only one shows an inbox rule afterwards. Are the other two safe, and what do you do about them? *(They are not necessarily compromised, but they are not simply "safe" either — they entered credentials on a phishing site, so those credentials may be stolen even without a rule yet. For the one with the rule: that is the confirmed compromise — escalate, recommend disabling the rule, resetting the credential and revoking sessions. For the other two: recommend a precautionary credential reset and watch their accounts for suspicious sign-ins, and record them in the incident as potentially-exposed rather than confirmed. "No rule yet" means the attacker has not acted on those credentials yet, not that they cannot.)*

## Check yourself

1. What is the decisive evidence that a BEC actually *succeeded*, versus just a phishing wave?
2. A link to `kfl-logistcs.example` is what?
3. A click on SIM-12 — which verdict?
4. Why is a detection for malicious inbox rules so valuable?
5. Three users clicked; one has an inbox rule. How do you treat the other two?

**Answers.**
1. A successful sign-in from an unexpected location followed by a new inbox rule (forwarding externally or hiding mail) — the post-credential chain, not the phishing emails or clicks themselves.
2. A typosquat (lookalike) of KFL's real domain — one letter different — used to host the credential-phishing page.
3. Benign true positive — it is the authorised phishing simulation (check `context.md`).
4. Because a malicious inbox rule is both persistence and collection — it lets the attacker intercept and inject mail (e.g. redirect invoice payments) while the real user sees nothing — making it central to financially devastating BEC.
5. As potentially exposed, not confirmed compromised: recommend precautionary credential resets and watch their accounts, and record them as such — entering credentials on a phishing page means the credentials may be stolen even with no rule created yet.

## Your variation

Write the external-forwarding inbox-rule detection and test it against `normal.jsonl`. In four sentences, state whether it stayed silent on the CHG-2001 counsel forwarding, what you changed if it did not, and why your exclusion does not open a blind spot an attacker could use.

## Workplace note

Residency weeks are assessed like a real job: reliability, judgement, clear handovers and how you respond to feedback, not only correct answers. BEC is bread-and-butter SOC work and one of the costliest threats to real businesses, so an analyst who can find the one successful takeover in a phishing wave — and ship a tested inbox-rule detection that excludes the approved forwarding — is demonstrating exactly what a world-class SOC needs on its rota.
