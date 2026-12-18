---
id: m3-scoping-and-containment
lang: en
title: "Scoping and containment"
minutes: 210
outcomes:
  - "Scope an incident: affected hosts, accounts and external infrastructure, each with evidence."
  - "Choose containment that stops the attacker without destroying evidence."
  - "Plan eradication and recovery, including credential resets after credential theft."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** How far did they get?

Before we pull cables, I need the scope: every machine, account and external address involved, and nothing that is not. Over-scoping wastes the night and disrupts the business; under-scoping leaves the attacker inside. Then give me a containment plan that keeps the evidence.

## Concept

**Scoping** follows the attacker's own path, pivoting on what you find:

- From the **account** (m.kamara): where did it log on, from which IP, when?
- From each **host**: what ran, which accounts logged on from it, which connections did it make?
- From each **credential** the attacker could have taken (LSASS dump): where else was it used after the theft?
- From each **external IP**: which internal hosts talked to it?

Stop when a pivot finds nothing new. Record each item with its **evidence**.

**Decoys**: normal activity looks similar. svc-backup logs on to file servers every night at 01:00 **from the backup server**. The question is not "did svc-backup log on?" but "from where, when, and was that normal?".

**Containment** options, from least to most disruptive: block IPs and domains; disable accounts and revoke sessions and tokens; isolate hosts with EDR (keeps them powered for evidence); shut down systems; disconnect a site. Pick the least disruptive set that **stops the attacker now**, and do it **together**, so the attacker cannot react to the first step.

**Evidence preservation first**: memory capture (credentials and running malware live only there), disk images or snapshots, log exports before retention deletes them. Isolation keeps memory; powering off loses it.

**Eradication and recovery**: remove the attacker's tools and persistence; **reset every credential that was exposed** (an LSASS dump exposes anything that logged on to that machine; if domain-admin-equivalent credentials were exposed, plan a double reset of the krbtgt account, done carefully); patch or fix the entry point (MFA push without number matching); restore from known-good backups; monitor closely for return.

**Visual:** the 3D model "Freetown incident path" shows the VPN, FNA-FIN-02, FNA-FS01, FNA-APP01 and the external server, with the attacker's path lit in order and the nightly backup path shown in grey for contrast.

## Watch it done

Wanjiru pivots from 10.20.8.55 (m.kamara's VPN address): one RDP logon, to FNA-FIN-02. From FNA-FIN-02: discovery commands, an LSASS dump, then a 4648 using svc-backup. From svc-backup after 02:41: logons to FNA-FS01 from FNA-FIN-02 and to FNA-APP01 from FNA-FS01, both unusual (normally from FNA-FS02 at 01:00). From FNA-FS01: rclone and a long upload to 203.0.113.140. Pivot on 203.0.113.140: no other internal host. FNA-FS02 and h.conteh appear in the logs but their activity is normal; they stay out of scope.

## Lab

1. Scope the Freetown incident into `SOC/S4/m3/scope.csv` with columns `type,value,evidence` (type: host, account, ip). Do not include anything that is not affected.
2. Write `SOC/S4/m3/containment.md` with sections Containment, Evidence preservation, Eradication, Recovery. Name the accounts, hosts and IPs, the order of actions, and the credential resets.
3. Run `lil-check soc-s4-m3`.

## Your variation

The CFO asks you to switch FNA-APP01 off immediately because "the ERP is infected". Write your two-sentence answer and what you will do instead.

## Check

Answer the questions in this Mission's check.

## Workplace note

Accurate scope and a calm containment plan are the core of an incident handler's job. They are also where most mistakes that let attackers return are made.
