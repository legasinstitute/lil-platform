---
id: m1-users-groups-and-share-permissions
lang: en
title: "Users, groups and share permissions"
minutes: 180
outcomes:
  - "Explain local and domain accounts, groups and NTFS permissions."
  - "Read icacls output and spot unsafe entries."
  - "Fix access by granting to groups, not people."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Who can open the Finance share?

Audit found that anyone in the office can change files on the Finance share. Check the permissions on all five shares in `share-acls.txt`, tell me what is wrong, and write the commands to fix them.

## Concept

**Accounts**: a **local account** exists on one PC; a **domain account** (Active Directory or Microsoft Entra ID) is managed centrally and works on every company PC. Support staff mostly manage domain accounts and group membership.

**Groups, not people**: give permissions to **groups** ("Finance-RW", "HR-RW"), then put people in groups. When someone joins, moves or leaves, you change one group membership instead of hunting through every folder. This is called role-based access.

**NTFS permissions** (shown by `icacls` or the Security tab): **F** full control, **M** modify, **RX** read and execute, **R** read, **W** write. `(OI)(CI)` means the entry is inherited by files and subfolders. Share permissions add a second layer; most organisations set the share to "Authenticated Users: Change" and control access with NTFS.

**Unsafe patterns**
- `everyone_full_control`: Everyone (or Domain Users) with F or M on a sensitive folder.
- `individual_user_entry`: a named person instead of a group; it will be forgotten when they move.
- `disabled_account_entry`: an entry for a leaver's account.
- `ok`: groups only, least privilege.

**Commands** (PowerShell as administrator): `icacls D:\Shares\Finance` shows entries; `icacls D:\Shares\Finance /remove Everyone` removes one; `icacls D:\Shares\HR /grant "KFL\HR-RW:(OI)(CI)M"` grants modify to a group; `Add-ADGroupMember -Identity HR-RW -Members kofi.boateng` adds a person to a group. Always test with the user, and record changes in the ticket.

**Interactive:** Reading icacls. One command shows who may do what in D:\Shares\Finance. One of the four lines is an open door.

## Watch it done

Ama reads the Finance ACL: `KFL\Finance-RW:(OI)(CI)(M)` is right, but `Everyone:(OI)(CI)(F)` gives every account full control: everyone_full_control. Her fix: `icacls D:\Shares\Finance /remove Everyone`, then she checks that finance staff can still open and save a file.

## Lab

1. Run `lil-check seed its-m3` and read `ITS/M3/share-acls.txt`.
2. Write `ITS/M3/acl-findings.csv` (`id,issue`) with the folder name as id and one issue each: `everyone_full_control`, `individual_user_entry`, `disabled_account_entry` or `ok`.
3. Write `ITS/M3/acl-fixes.ps1` with the commands to fix every unsafe entry (remove the bad entries; grant through groups or add the person to the right group).
4. Run `lil-check its-m3-m1`.

## Your variation

On a Windows PC you can use, run `icacls` on your Documents folder (PowerShell). Who has access? Explain each entry in one line.

## Check

Answer the questions in this Mission's check.

## Workplace note

Least privilege through groups is the backbone of every access audit. Support staff who manage it carefully protect payroll, HR records and the company's reputation.
