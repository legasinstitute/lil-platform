---
id: m5-cloud-audit-logs
lang: en
title: "Cloud audit logs"
minutes: 150
outcomes:
  - "Read AWS CloudTrail and Microsoft 365 / Entra ID sign-in and audit events."
  - "Detect risky cloud activity: console logins without MFA, new access keys, policy changes, logging disabled, impossible travel."
  - "Explain the shared responsibility model for logging."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** The S3 bucket and the new access key

KFL keeps delivery photos and the data warehouse in AWS, and staff email in Microsoft 365. Last night someone created an access key for an IAM user nobody remembers, and a storage bucket's policy changed. Check CloudTrail and the Entra sign-in logs and tell me whether this was an attack.

## Concept

In the cloud, the **control plane** (creating users, keys, changing policies) is logged by the provider, if you keep the logs. **Shared responsibility**: the provider logs; you must turn logs on, keep them, and look at them.

**AWS CloudTrail** records API calls as JSON:

```json
{"eventTime":"2027-05-14T01:02:11Z","eventSource":"iam.amazonaws.com","eventName":"CreateAccessKey",
 "userIdentity":{"type":"IAMUser","userName":"build-legacy"},"sourceIPAddress":"203.0.113.201",
 "userAgent":"aws-cli/2.15.0","requestParameters":{"userName":"build-legacy"},"responseElements":{...}}
```

Events to watch: `ConsoleLogin` (check `additionalEventData.MFAUsed`), `CreateAccessKey`, `CreateUser`, `AttachUserPolicy`/`PutUserPolicy`, `PutBucketPolicy`/`PutBucketAcl` (public exposure), `StopLogging`/`DeleteTrail` (defence evasion), `GetSecretValue`, unusual `RunInstances` (crypto-mining).

**Microsoft Entra ID (Azure AD) sign-in logs** show user, app, IP, location, result, **conditional access** outcome, MFA detail. **Microsoft 365 unified audit log** shows mailbox rules (`New-InboxRule`, a classic sign of email compromise: forwarding or deleting), file sharing, admin changes.

**Signals**

- **Impossible travel**: the same user signs in from Freetown and from another continent 20 minutes later.
- **Legacy authentication** (IMAP, POP, SMTP AUTH) bypassing MFA.
- **New inbox rules** forwarding mail externally or moving finance emails to RSS Feeds or Archive.
- **Keys created for dormant users**, then used from a new IP.
- **Logging turned off**: always high severity.

**Visual:** the step-through "Five minutes in the cloud console" shows an attacker using a leaked key: list buckets, change a policy to public, create a new key, stop logging, each with its CloudTrail event.

## Watch it done

Wanjiru queries the CloudTrail export: the `build-legacy` user had no activity for 14 months. At 00:58 a `GetCallerIdentity` from `203.0.113.201` (a VPS provider) using an old key that was committed to a public Git repository last year. Then `ListBuckets`, `PutBucketPolicy` on `kfl-delivery-photos` making it public, `CreateAccessKey` for persistence, and an attempted `StopLogging` that failed (AccessDenied, thanks to a guardrail policy). In Entra, nothing linked. Verdict: cloud credential compromise from a leaked key. Actions: deactivate both keys, revert the bucket policy, check what was downloaded (S3 data events), rotate secrets the user could read.

## Lab

The kit provides `SOC/S1/m5/cloudtrail.jsonl` (3 days, about 40,000 events) and `SOC/S1/m5/entra-signins.jsonl` and `m365-audit.jsonl` (about 12,000 events).

1. In CloudTrail, list every IAM and logging change, who made it, from where, and whether it succeeded.
2. Reconstruct the attacker's sequence and the original credential.
3. In the Entra and 365 data, find the one account showing impossible travel and the inbox rule it created. Is it linked to the AWS activity?
4. Write `SOC/S1/m5/findings.md` with both stories, indicators, and containment steps for each.
5. Run `lil-check soc-s1-m5`.

## Your variation

The finance director asks why we need to pay to store CloudTrail logs for a year "when nothing happens most days". Write three sentences.

## Check

Answer the questions in this Mission's check.

## Workplace note

Cloud and identity logs are now central to SOC work: many modern breaches involve no malware at all, only stolen credentials and API calls. CloudTrail, Entra sign-in and M365 audit logs are the most requested cloud skills in SOC job adverts.
