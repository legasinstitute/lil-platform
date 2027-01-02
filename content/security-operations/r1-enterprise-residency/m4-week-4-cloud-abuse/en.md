---
id: m4-week-4-cloud-abuse
lang: en
title: "Week 4: cloud abuse"
minutes: 1800
outcomes:
  - "Investigate cloud alerts with CloudTrail context."
  - "Separate approved public exposure from abuse."
  - "Ship a tested detection for activity in unused regions."
  - "Treat a leaked key as stolen and act on billing impact, not just access."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau (shift lead)
**Subject:** Week 4 rota

Final week. The cloud queue is busy: marketing's new website is going live and the developer programme is active — so expect legitimate change alongside anything real. Find the abuse, separate it from the approved launch, and ship a region-based detection.

## Before you begin

Your last full SOC week — five shifts, ~60 alerts, handovers, check-in, Friday review. The theme is **cloud abuse**: leaked keys, resource hijacking (crypto-mining), unused regions and over-open security groups — against a backdrop of an approved website launch and active developer work.

```console
$ grep -iE 'CHG-2160|region|dev-sandbox|public' SOC/RES/context.md
KFL AWS regions in use: af-south-1, eu-west-1
CHG-2160: marketing website assets bucket made public (approved)
dev-sandbox: developer programme account (non-production)
```

The one idea to hold: **cloud abuse is usually a stolen key turned into expensive API calls, so the signals are in CloudTrail — activity in a region you never use, resources you never launch — and a leaked key is treated as stolen the moment it is public.** The classic case this week is a developer key committed to a public repository, picked up within minutes, and used to spin up a fleet of GPU instances in a region KFL does not operate in, for crypto-mining — resource hijacking that runs up a huge bill while touching no data. Your job is to spot it in CloudTrail, separate it from the genuinely-approved public website bucket (CHG-2160) and normal developer activity, act on *both* the access and the billing impact, and ship a detection for activity in unused regions — a simple, powerful signal because legitimate activity stays where the business operates.

## This week's focus

Cloud: leaked access keys, resource hijacking (crypto-mining), unused regions, security groups opened to the internet; approved public assets (CHG-2160).

## Your shifts

Five shifts of about six hours (Monday to Friday). Each shift: start with the previous handover, work the queue in priority order, investigate what needs it, write your handover. Midweek, your shift lead (tutor) holds a 15-minute check-in; on Friday a 30-minute review of your week.

## Concept

### Cloud abuse signals

| Signal | What it looks like | ATT&CK |
|---|---|---|
| Leaked key used | a dormant/dev key suddenly active from a new IP | T1078.004 |
| Resource hijacking | many large (GPU) instances launched, often in an unused region | T1496 |
| Unused region | any activity in a region the business never uses | — |
| Over-open security group | an ingress rule opened to `0.0.0.0/0` | T1562 |
| Public storage | a bucket made public | T1530 (abuse) / approved (CHG-2160) |

The region signal is powerful because it is cheap and clean: if KFL only runs in `af-south-1` and `eu-west-1`, then `RunInstances` in `eu-north-1` is abnormal almost by definition.

```text
awsRegion   eventName      instanceType    who          ip
eu-north-1  RunInstances   g5.12xlarge     dev-sandbox   203.0.113.250   x12  <- mining
af-south-1  RunInstances   t3.micro        ci-deploy     10.0.0.4        x2   normal
```

Twelve GPU instances in a region KFL never uses, from a new IP, on a leaked sandbox key: resource hijacking, billing the company by the hour.

### Investigating with CloudTrail

```sql
-- instances launched outside KFL's two regions
SELECT eventTime, awsRegion, userIdentity.userName AS who, sourceIPAddress AS ip,
       requestParameters.instanceType AS type
FROM read_json_auto('SOC/RES/w4/cloudtrail.jsonl')
WHERE eventName = 'RunInstances' AND awsRegion NOT IN ('af-south-1','eu-west-1')
ORDER BY eventTime;
```

Trace it back: which identity (the dev-sandbox key), from which IP, and — critically — *how the key leaked* (a public repository). Then measure the impact: the instance count and type give the cost, and the billing console confirms it.

### The two decoys

`CHG-2160` approves the marketing website's assets bucket being **public** — that is intended, a benign true positive. Normal developer-programme activity in the sandbox account, in KFL's regions, is expected. Abuse is the key used from a new IP to launch resources in an unused region.

### Region-based detection

```yaml
title: EC2 RunInstances in an Unused Region
logsource: {product: aws, service: cloudtrail}
detection:
  selection: {eventName: 'RunInstances'}
  filter_regions: {awsRegion: ['af-south-1', 'eu-west-1']}
  condition: selection and not filter_regions
level: high
```

## Watch it done

The method, not your week's answer. Wanjiru queries CloudTrail for `RunInstances` outside KFL's two regions and finds a burst of large GPU instances in a region the company never uses, launched by a developer-sandbox key from an unfamiliar IP. She traces the key: it was committed to a public repository, found and used within minutes — so she treats it as stolen, full stop. Her recommendation (awaiting approval): revoke and rotate the key, terminate the instances, and check the billing console for the spend already incurred — because resource hijacking costs money by the hour, so *access* and *billing* are both part of the impact. She checks the decoys: the public bucket is the approved marketing launch (CHG-2160, benign), and the other key activity is normal sandbox developer work in KFL's regions. Then she ships the unused-region detection.

## Deliverables

1. `SOC/RES/w4/triage.csv`: all 60 alerts of the week (`alert_id,verdict,priority,action,reason`), using `SOC/RES/context.md`.
2. `SOC/RES/w4/shift-log.md`: one `## Day N` section per shift with what you did, decisions, and a **Handover**.
3. `SOC/RES/w4/incident.md`: the week's incident — what happened, scope, impact (access **and** billing), actions, recommendations.
4. `SOC/RES/w4/rules/`: the unused-region rule (or another week-4 behaviour), tested against `detection-data/attack.jsonl` and `normal.jsonl`.
5. Run `lil-check soc-res-w4` before the Friday review.

**Try it yourself:** test the unused-region `RunInstances` rule against `normal.jsonl` and confirm it stays silent on the approved developer and launch activity (which is in KFL's two regions) while firing on the mining instances. Then write the one extra line your incident impact section needs that an on-prem incident would not — the estimate of the cloud *spend* the hijacking caused.

## Common mistakes

- Treating the public bucket as a breach. CHG-2160 approves the marketing assets bucket being public; it is intended exposure, a benign true positive.
- Not treating a leaked key as stolen. A key committed to a public repo must be assumed compromised the instant it is public — revoke and rotate immediately, do not wait to "confirm" misuse.
- Reporting only the access impact. Resource hijacking costs money by the hour; the incident's impact includes the *billing* already incurred, which you measure and report.
- A detection tied to a specific mining pattern. Instance types and regions change; "activity in a region we never use" is a robust, general signal — anchor the rule to that, not to this month's GPU type.
- Leaving the instances running while you investigate. Recommend terminating them (and revoking the key) promptly; every hour of delay is more spend and more attacker compute.

## Go deeper

Cloud abuse is often invisible to the instincts trained on on-premises attacks, because there is frequently no malware and no data touched at all — just a stolen key making expensive, legitimate-looking API calls. Resource hijacking (crypto-mining) is the clearest example: the attacker does not want your data, they want your *compute budget*, and the damage is a five- or six-figure bill rather than a breach of records. That is why the cloud analyst's impact assessment has a dimension the on-prem one does not — money — and why "check the billing console" is part of the response, not an afterthought.

The unused-region signal is a small idea with outsized value, and worth carrying into any cloud SOC. Legitimate activity clusters where the business operates; an attacker who steals a key rarely knows or cares which regions you use, and crypto-mining in particular often lands in whatever region has cheap or available GPU capacity. So "any activity in a region we never use" is a cheap, low-false-positive, hard-to-evade detection — the kind of environment-specific rule (you know your regions; the attacker does not) that outperforms generic signatures, much as the single-host rarity did in the hunting week.

**Think it through:** you find GPU instances mining in an unused region, launched by a dev-sandbox key — but it is a *non-production* sandbox account, and a colleague says "it's only the sandbox, low priority." Are they right? *(No. The account being non-production limits the data at risk, but resource hijacking's damage is the bill, and a fleet of GPU instances runs up cost just as fast in a sandbox as in production — so the financial impact is real and growing by the hour. It also proves a key leaked and is being actively abused from an external IP, which is a live compromise regardless of the account's tier. You treat it as a real incident: revoke the key, terminate the instances, and measure the spend — "it's only the sandbox" addresses data sensitivity but ignores the two things that actually matter here, the money and the active misuse of a stolen credential.)*

## Check yourself

1. Why are CloudTrail and the idea of "unused regions" central to spotting cloud abuse?
2. The moment a key is found in a public repository, what do you assume and do?
3. What impact dimension does a cloud incident have that an on-prem one may not?
4. A public bucket under CHG-2160 for website images — which verdict?
5. Why is "activity in a region we never use" a robust detection?

**Answers.**
1. Because cloud abuse is usually a stolen key making API calls (no malware), so the evidence is in CloudTrail; and legitimate activity stays in the regions the business uses, so activity in an unused region is abnormal almost by definition.
2. Assume it is stolen and act immediately — revoke and rotate the key — without waiting to confirm misuse.
3. Billing/cost — resource hijacking runs up a large bill by the hour, so financial impact is measured and reported alongside access impact.
4. Benign true positive — the approved, intended public exposure of the marketing assets bucket.
5. Because legitimate activity clusters in the business's regions while an attacker rarely knows or cares which they are, so the signal is cheap, low-false-positive and hard to evade.

## Your variation

Test the unused-region `RunInstances` detection against `normal.jsonl` and the attack data. In four sentences, confirm it excludes the approved in-region developer and launch activity, and write the cloud-specific impact line (the estimated spend from the hijacking) that your incident report must include.

## Workplace note

Residency weeks are assessed like a real job, and the cloud week reflects where a great deal of modern attack activity now lives: stolen keys and abused compute rather than malware on a laptop. An analyst who investigates with CloudTrail, separates approved public exposure from abuse, treats a leaked key as stolen, reports the billing impact, and ships a robust unused-region detection is fluent in exactly the cloud-security skills a world-class SOC is hiring for.
