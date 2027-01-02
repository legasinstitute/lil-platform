---
id: m5-cloud-audit-logs
lang: en
title: "Cloud audit logs"
minutes: 150
outcomes:
  - "Read AWS CloudTrail and Microsoft 365 / Entra ID sign-in and audit events."
  - "Detect risky cloud activity: logins without MFA, new access keys, policy changes, logging disabled, impossible travel."
  - "Reconstruct a credential-compromise sequence from control-plane events."
  - "Explain the shared responsibility model for logging."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** The S3 bucket and the new access key

KFL keeps delivery photos and the data warehouse in AWS, and staff email in Microsoft 365. Last night someone created an access key for an IAM user nobody remembers, and a storage bucket's policy changed. Check CloudTrail and the Entra sign-in logs and tell me whether this was an attack — and if so, what the attacker could reach and what they took.

## Before you begin

The lab gives you three days of CloudTrail and the matching Entra/M365 logs as JSON. You query them with DuckDB (Mission 6).

```console
$ duckdb -c "SELECT count(*) FROM read_json_auto('SOC/S1/m5/cloudtrail.jsonl')"
┌──────────┐
│ count(*) │
│  40213   │
└──────────┘
```

The one idea to hold: **in the cloud there is often no malware at all — only API calls, and the log of those calls is the whole crime scene.** A stolen key or password lets an attacker *ask the cloud to do things*: list buckets, make one public, create a new key for themselves, try to turn logging off. Each is one line in CloudTrail or the Entra sign-in log. Reading those lines in order — who, from where, with MFA or not, did it succeed — reconstructs the entire intrusion without a single file to analyse. And the first thing a careful attacker tries is to stop the logging, which is why "logging disabled" is always your highest-severity event.

## Concept

The cloud's **control plane** (creating users and keys, changing policies) is logged by the provider — *if you keep the logs*. That is the **shared responsibility model**: the provider records the events; you must turn logging on, retain it, and actually look.

### AWS CloudTrail

Each API call is a JSON record:

```json
{"eventTime":"2027-05-14T01:02:11Z","eventSource":"iam.amazonaws.com","eventName":"CreateAccessKey",
 "userIdentity":{"type":"IAMUser","userName":"build-legacy"},"sourceIPAddress":"203.0.113.201",
 "userAgent":"aws-cli/2.15.0","requestParameters":{"userName":"build-legacy"}}
```

Events to watch:

| Event | Why it matters |
|---|---|
| `ConsoleLogin` | check `additionalEventData.MFAUsed` — a login without MFA is a weak point |
| `CreateAccessKey`, `CreateUser` | persistence: a new credential the attacker controls |
| `AttachUserPolicy`, `PutUserPolicy` | privilege escalation |
| `PutBucketPolicy`, `PutBucketAcl` | making storage public — data exposure |
| `StopLogging`, `DeleteTrail` | defence evasion — always high severity |
| `GetSecretValue` | reading secrets |
| unusual `RunInstances` | spinning up servers (often crypto-mining) |

### Microsoft Entra ID and 365

**Entra sign-in logs** show user, app, IP, location, result, the **conditional access** outcome and MFA detail. The **M365 unified audit log** shows mailbox rules (`New-InboxRule` — a classic sign of email compromise), file sharing and admin changes.

### Signals across both

| Signal | What it looks like |
|---|---|
| Impossible travel | same user signs in from Freetown and another continent 20 minutes apart |
| Legacy authentication | IMAP/POP/SMTP AUTH that bypasses MFA |
| New inbox rule | forwarding mail externally, or moving finance mail to Archive/RSS Feeds |
| Dormant key used | a key created long ago, unused, suddenly active from a new IP |
| Logging turned off | `StopLogging`/`DeleteTrail` — highest severity, always |

**Interactive:** Five minutes in the cloud console. An access key was left in a public code repository. Every step the thief takes leaves one line in CloudTrail — watch them appear.

## Watch it done

Wanjiru queries the CloudTrail export. The `build-legacy` user had **no activity for 14 months**. Then:

1. **00:58** `GetCallerIdentity` from `203.0.113.201` (a VPS provider) using an old key — one that had been committed to a public Git repository last year.
2. `ListBuckets`, then `PutBucketPolicy` on `kfl-delivery-photos` making it **public**.
3. `CreateAccessKey` for `build-legacy` — a second key, for persistence.
4. An attempted `StopLogging` — **failed**, AccessDenied, thanks to a guardrail policy.

Her one query over the control-plane events lays the sequence out, with the success flag that makes `StopLogging` jump off the page:

```text
eventTime             eventName        who            ip               succeeded
2027-05-14 01:00:00Z  PutBucketPolicy  build-legacy   203.0.113.201    true
2027-05-14 01:01:00Z  CreateAccessKey  build-legacy   203.0.113.201    true
2027-05-14 01:02:00Z  StopLogging      build-legacy   203.0.113.201    false   <- AccessDenied
```

In Entra, nothing links to this. Her verdict: "Cloud credential compromise from a leaked key — no malware, all API calls. Actions: deactivate both keys, revert the bucket policy, pull S3 **data events** to see exactly which photos were downloaded, and rotate every secret `build-legacy` could read." The failed `StopLogging` is the tell that the attacker knew to hide — and the guardrail that stopped it is why she can see the rest.

## Lab

The kit provides `SOC/S1/m5/cloudtrail.jsonl` (3 days, about 40,000 events), `SOC/S1/m5/entra-signins.jsonl` and `m365-audit.jsonl` (about 12,000 events).

1. **List every IAM and logging change** in CloudTrail — who, from where, and whether it succeeded:

```sql
SELECT eventTime, eventName, userIdentity.userName AS who, sourceIPAddress AS ip,
       errorCode IS NULL AS succeeded
FROM read_json_auto('SOC/S1/m5/cloudtrail.jsonl')
WHERE eventSource IN ('iam.amazonaws.com','cloudtrail.amazonaws.com')
   OR eventName IN ('PutBucketPolicy','PutBucketAcl','StopLogging','DeleteTrail')
ORDER BY eventTime;
```

   Then check the console logins for the weak point — a success with MFA *not* used:

```sql
SELECT eventTime, userIdentity.userName AS who, sourceIPAddress AS ip,
       additionalEventData.MFAUsed AS mfa
FROM read_json_auto('SOC/S1/m5/cloudtrail.jsonl')
WHERE eventName = 'ConsoleLogin' AND responseElements.ConsoleLogin = 'Success'
  AND additionalEventData.MFAUsed = 'No'
ORDER BY eventTime;
```

2. **Reconstruct the attacker's sequence** and identify the original credential (which key, how it leaked).
3. **In Entra/M365**, find the one account showing **impossible travel** and the **inbox rule** it created. Decide whether it is linked to the AWS activity or a separate incident.
4. **Write `SOC/S1/m5/findings.md`** with both stories, their indicators, and containment steps for each.
5. Run `lil-check soc-s1-m5`.

**Try it yourself:** before step 1, predict which single event in the list, if it had *succeeded*, would have made the rest of your investigation impossible — then confirm from the data that it was attempted and failed.

## Common mistakes

- Looking only for malware. Most cloud intrusions are stolen credentials and ordinary API calls — the log is the evidence, not a binary.
- Treating a `ConsoleLogin` as safe without checking `MFAUsed`.
- Missing `StopLogging`/`DeleteTrail` — it is the highest-severity event and often the first thing an attacker tries.
- Reporting that data "may have been exposed" when S3 **data events** (if enabled) can tell you exactly which objects were read — check before you guess.
- Assuming the AWS and M365 incidents are the same because they happened the same night; prove the link (shared IP, user, timing) or keep them separate.

## Go deeper

CloudTrail by default logs **management events** (the control plane) but not **data events** (every `GetObject` on a bucket, every Lambda invoke) — those are higher volume and cost extra, so they are often off. That is exactly why "what did they download?" is sometimes unanswerable after a bucket is made public: the read itself was never logged. Knowing this *before* an incident is what lets you argue for data events on your most sensitive buckets — the same log-source-map thinking as Mission 7.

In identity attacks, **legacy authentication** is the quiet killer: protocols like IMAP and SMTP AUTH predate MFA and cannot enforce it, so an attacker with a stolen password uses them to walk straight past conditional access. The fix (blocking legacy auth) is a policy decision, but the SOC's job is to *see* it in the sign-in logs and flag accounts still using it.

**Think it through:** a bucket was public for six hours. Management asks "what was taken?" You find no `GetObject` events in CloudTrail. Does that mean nothing was taken? *(No — it means data events were not enabled, so reads were never logged. You cannot prove nothing was taken; you can only say the log does not record object reads, recommend enabling data events, and check other layers — CDN, access logs, billing for egress spikes.)*

## Check yourself

1. Under shared responsibility, whose job is it to keep and read cloud logs?
2. Which CloudTrail event is always highest severity, and why?
3. A `ConsoleLogin` succeeded. What one field decides whether it was a weak point?
4. What is "impossible travel", and why is it a signal rather than proof?
5. A bucket was public for hours but CloudTrail shows no object reads. Can you say nothing was taken?

**Answers.**
1. The provider logs the events; the customer must enable logging, retain it, and monitor it — the provider does not watch your account for you.
2. `StopLogging`/`DeleteTrail` — disabling the audit trail blinds every other detection, so it is both a severe act and usually an early one in a competent attack.
3. `additionalEventData.MFAUsed` — a successful login without MFA is a single stolen password away from compromise.
4. Two sign-ins for one user from places too far apart to travel between in the elapsed time; it is a signal not proof because a VPN, a mobile network egressing elsewhere, or genuine travel can produce it — so it needs a second piece of evidence.
5. No — absence of `GetObject` events most likely means data events were not enabled, so reads were never recorded; you cannot conclude nothing was taken, only that the log cannot show it.

## Your variation

The finance director asks why KFL should pay to store CloudTrail logs for a year "when nothing happens most days". Write three sentences that answer as a SOC analyst — tie it to this very incident, to the time it takes to *discover* a breach, and to what you could not have proven without the logs.

## Workplace note

Cloud and identity logs are now central to SOC work: many modern breaches involve no malware at all, only stolen credentials and API calls. CloudTrail, Entra sign-in and M365 audit analysis are among the most-requested skills in SOC job adverts — and the discipline of separating "we can prove it" from "we cannot see it" (data events off, legacy auth) is exactly what makes an analyst trusted in a world-class security team.
