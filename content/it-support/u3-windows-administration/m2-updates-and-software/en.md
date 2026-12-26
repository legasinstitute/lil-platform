---
id: m2-updates-and-software
lang: en
title: "Updates and software"
minutes: 150
outcomes:
  - "Explain why updates matter and how they are managed."
  - "Find PCs with overdue updates."
  - "Control software with an allowlist."
kit: "lil-its@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Ama Owusu
**Subject:** Patch and software report

Head office wants to know which Accra PCs are behind on updates and which have software we never approved. The status export is in `pcs-status.csv`, the allowlist in `software-allowlist.txt`. Today is 12 April 2027.

## Concept

**Why updates**: most attacks use vulnerabilities that already have a fix. Updates also fix bugs and drivers. Windows publishes security updates monthly ("Patch Tuesday", the second Tuesday), with urgent fixes in between.

**Managing updates**: in an organisation, updates are approved and deployed centrally (Windows Update for Business, Intune, WSUS, or an RMM tool), tested first on a few PCs, then rolled out, with restarts scheduled outside working hours. KFL's rule: every PC updated within **30 days**. More than 30 days is overdue.

**Checking a PC**: Settings > Windows Update > Update history; PowerShell `Get-HotFix | Sort InstalledOn -Desc | Select -First 5`; `winget upgrade` lists apps with newer versions.

**Software control**: only approved software (an **allowlist**) is installed, normally by IT. Unapproved software brings licence risk (pirated or personal-use licences), security risk (remote-access tools, "boosters" and torrent clients are common malware carriers) and support cost. Remove it, explain the rule to the user, and offer an approved alternative.

**Installing approved software**: `winget install --id 7zip.7zip -e`, or the company software portal. Record it in the ticket.

**Interactive:** Overdue or not?. Today is 12 April. Four PCs report their last update. Which ones need you today?

## Watch it done

Ama checks ACC-02: last update 20 February, 51 days before 12 April: overdue. Installed: LibreOffice and Firefox (approved) and uTorrent (not approved). She schedules the update tonight and removes uTorrent with the user's knowledge.

## Lab

1. Read `ITS/M3/pcs-status.csv` and `software-allowlist.txt`.
2. Write `ITS/M3/pc-actions.csv` (`pc,update_overdue,unapproved`): `yes` or `no` (more than 30 days), and the unapproved programs separated by `;` or `none`.
3. Run `lil-check its-m3-m2`.

## Your variation

On your own computer, find the date of the last update and list three installed programs. Would they pass KFL's allowlist?

## Check

Answer the questions in this Mission's check.

## Workplace note

Patch compliance reports go to management and auditors every month. Being the person who keeps them green is a visible, valued responsibility.
