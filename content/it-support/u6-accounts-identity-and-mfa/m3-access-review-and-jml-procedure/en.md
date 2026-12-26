---
id: m3-access-review-and-jml-procedure
lang: en
title: "Access review and the JML procedure (module proof)"
minutes: 240
outcomes:
  - "Run a periodic access review."
  - "Find stale, shared and excessive accounts."
  - "Write a JML procedure."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Quarterly access review

It is time for the quarterly access review. Check every account in `accounts.csv` (today is 12 April 2027) and write our JML procedure: this is your module proof.

## Concept

An **access review** checks that each account still needs to exist and has only the access it needs. Findings:
- `stale`: enabled but not used for **more than 90 days** (leavers missed, temporary accounts). Confirm with the manager, then disable.
- `shared`: an account used by several people ("reception", "dispatch1"); no accountability. Replace with personal accounts.
- `excess_admin`: admin rights for someone whose job does not need them (IT-Admins outside IT).
- `ok`.

Managers confirm their staff's access; IT records the result and fixes.

**JML procedure sections**: Joiners, Movers, Leavers, Approvals (who approves what), MFA (enrolment and reset), Access review (frequency, who signs).

**Interactive:** An access review sheet. Today is 12 April 2027. Five accounts, and only one of them is as it should be.

## Watch it done

Ama reads yaw.darko: enabled, last logon 2 December 2026, 131 days ago: stale. She emails his manager to confirm and disables it the same day.

## Lab: module proof

1. Write `ITS/M6/access-review.csv` (`id,finding`) with each account as id: `ok`, `stale`, `shared` or `excess_admin`.
2. Write `ITS/M6/jml-procedure.md` (300+ words) with sections: Joiners, Movers, Leavers, Approvals, MFA, Access review.
3. Run `lil-check its-m6-m3`, then submit for tutor review.

## Your variation

Look at the apps signed in to your own Google or Microsoft account. Remove one you no longer use.

## Check

Answer the questions in this Mission's check.

## Workplace note

Access reviews are required by most standards (ISO 27001, SOC 2, banking rules). Running them well leads naturally into identity and GRC roles.
