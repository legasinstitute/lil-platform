---
id: m3-scoping-and-containment
lang: en
title: "Scoping and containment"
minutes: 210
outcomes:
  - "Scope an incident: affected hosts, accounts and external infrastructure, each with evidence."
  - "Choose containment that stops the attacker without destroying evidence."
  - "Plan eradication and recovery, including credential resets after credential theft."
  - "Reject an over- or under-scoped response and explain the cost of each."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** How far did they get?

Before we pull any cables, I need the scope: every machine, account and external address involved — and nothing that is not. Over-scoping wastes the night and disrupts the business; under-scoping leaves the attacker inside to come back tomorrow. Then give me a containment plan that stops them now and keeps the evidence.

## Before you begin

The lab uses the Freetown incident sources from Mission 2. You pivot through them to build a scope, then write a containment/eradication/recovery plan. The discipline is evidence: every item in scope cites the log that puts it there.

```console
$ ls SOC/S4/incident/
win-sec.jsonl  sysmon.jsonl  vpn.csv  zeek-conn.jsonl  fw-lagos.csv  edr.jsonl  README.txt
```

The one idea to hold: **scoping is following the attacker's path, pivoting on what you find, and stopping only when a pivot reveals nothing new — and getting the edges right matters as much as the centre.** From the compromised account you find the hosts; from each host the other accounts and connections; from each stolen credential everywhere it was used *after* the theft; from each external IP the internal hosts that talked to it. The hard part is the decoys: legitimate activity (the nightly backup account) looks like the attack, so the question is never "did this account log on?" but "from where, when, and was that its normal pattern?" Then containment: the least-disruptive set of actions that stops the attacker *now*, done *together* so they cannot react — and always preserving evidence (memory, images, logs) before anything that would destroy it.

## Concept

### Scoping — follow the path, pivot on findings

- From the **account** (`m.kamara`): where did it log on, from which IP, when?
- From each **host**: what ran, which accounts logged on from it, what did it connect to?
- From each **credential** the attacker could have taken (an LSASS dump): where else was it used *after* the theft?
- From each **external IP**: which internal hosts talked to it?

Stop a pivot when it finds nothing new. Record each item with its **evidence**.

**Decoys.** Normal activity resembles the attack. `svc-backup` logs on to the file servers every night at 01:00 — *from the backup server*. So the question is not "did `svc-backup` log on?" but "from where, when, and was that normal?" The 02:58 logon from a finance laptop is the attacker; the 01:00 logon from the backup server is the backup.

### Containment — least disruptive that stops them now

| Option | Disruption | Keeps evidence? |
|---|---|---|
| Block IPs and domains | low | yes |
| Disable accounts, revoke sessions/tokens | low–medium | yes |
| Isolate hosts with EDR (stay powered) | medium | **yes — memory preserved** |
| Shut systems down | high | **no — memory lost** |
| Disconnect a site | very high | partial |

Pick the least-disruptive set that **stops the attacker now**, and do the steps **together**, so the attacker cannot react to the first one (disable the account *and* block the IP *and* isolate the host in one coordinated move, not one at a time).

### Evidence preservation comes first

Memory capture (stolen credentials and running malware live only there), disk images or snapshots, and log exports before retention deletes them. **Isolation keeps memory; powering off loses it** — which is why EDR isolation beats "switch it off" almost every time.

### Eradication and recovery

Remove persistence, reimage where needed, and — critically after credential theft — **reset every credential exposed on the compromised host**, not just the obvious one. Turn on number-matching for MFA, restrict over-privileged service accounts, and verify restores before declaring recovery.

**Interactive:** The scope grows, then stops. Pivot from one account to hosts to credentials to IPs — and watch where the trail goes cold and where a decoy tries to widen it wrongly.

## Watch it done

Wanjiru pivots from `10.20.8.55` (`m.kamara`'s VPN address): one RDP logon, to FNA-FIN-02. From FNA-FIN-02: discovery commands, an LSASS dump, then a 4648 using `svc-backup`. From `svc-backup` after 02:41: logons to FNA-FS01 (from FNA-FIN-02) and to FNA-APP01 (from FNA-FS01) — both unusual, since `svc-backup` normally runs from FNA-FS02 at 01:00. From FNA-FS01: `rclone` and a long upload to `203.0.113.140`. She pivots on `203.0.113.140`: no other internal host. FNA-FS02 and `h.conteh` appear in the logs, but their activity is normal — they stay **out** of scope. The final `scope.csv` carries the evidence for every item — and, just as important, records what was checked and ruled *out*:

```csv
type,value,evidence,in_scope
host,FNA-FIN-02,"LSASS access + svc-backup 4648, 02:41",yes
host,FNA-FS01,"svc-backup logon from FNA-FIN-02 + rclone",yes
account,svc-backup,"used from FNA-FIN-02 at 02:41 (normally FNA-FS02 01:00)",yes
host,FNA-FS02,"appears in logs; only the normal 01:00 backup — NOT the attack",no
account,h.conteh,"appears in logs; normal activity only",no
```

Her containment recommendation is then one coordinated set, memory first:

```text
1. capture memory of FNA-FIN-02      (evidence: credentials live only here)
2. THEN, together: EDR-isolate the 3 hosts; disable+revoke m.kamara and svc-backup;
   block 185.220.101.44 and 203.0.113.140
3. reset every credential exposed on FNA-FIN-02 (not just m.kamara); enable MFA number-matching
```

The final scope: hosts FNA-FIN-02, FNA-FS01, FNA-APP01; accounts `m.kamara`, `svc-backup`; IPs `185.220.101.44`, `203.0.113.140`.

## Lab

1. Scope the Freetown incident into `SOC/S4/m3/scope.csv` with columns `type,value,evidence` (type: host, account, ip). Include **nothing** that is not affected.
2. Write `SOC/S4/m3/containment.md` with sections **Containment, Evidence preservation, Eradication, Recovery** — naming the accounts, hosts and IPs, the **order** of actions, and the credential resets.
3. Run `lil-check soc-s4-m3`.

**Try it yourself:** FNA-FS02 and the user `h.conteh` both appear in the incident logs. Before writing your scope, decide for each whether it is in or out, and write the one line of evidence that justifies your decision. (This is the real test of scoping: being able to say, with evidence, why something that *appears* in the logs is *not* part of the incident.)

## Common mistakes

- Powering a host off "to be safe". That destroys the memory where stolen credentials and running malware live; EDR isolation cuts the attacker off *and* keeps the evidence.
- Resetting only the obvious password. After an LSASS dump, *every* credential used on that host is exposed — reset all of them, or the attacker logs back in with the one you missed.
- Containing one step at a time. Disable the account, then (minutes later) block the IP, then isolate the host, and the attacker — still watching — adapts between your steps; do them together.
- Scoping in everything the account ever touched. `svc-backup` legitimately touches every file server nightly; scope only the logons that are abnormal in origin and time, or you will "contain" the entire business.
- Declaring recovery without tested restores. If backups were targeted, an untested restore may itself be compromised or incomplete; verify before you stand systems back up.

## Go deeper

Accurate scope is the single highest-leverage artifact in incident handling, because everything downstream depends on it: contain too little and the attacker persists through the host or credential you missed; contain too much and you take the business offline, burn the team's night, and often still miss the real edge because you were busy with the wrong machines. The decoy problem is why scoping is a skill and not a checklist — "living off the land" means the attacker deliberately uses legitimate tools and accounts (a backup service account, RDP, built-in utilities), so the signal is almost never "a weird tool ran" and almost always "a normal thing happened from an abnormal place, at an abnormal time".

Containment order and simultaneity are learned the hard way in real incidents. An attacker with an interactive session who sees their C2 IP suddenly blocked may, in the seconds before you disable their account, drop additional persistence or trigger destruction — which is why coordinated, simultaneous containment (and capturing memory *first* where you can) is doctrine. It is also why the handler, not the CFO, makes the power-off decision: the business instinct ("turn off the infected ERP now!") is often exactly the move that destroys the evidence you need to prove what happened and to be sure you got everything.

**Think it through:** the CFO orders you to switch FNA-APP01 off immediately because "the ERP is infected". What do you say, and do? *(Two sentences: "Switching it off would destroy the memory evidence we need to confirm scope and prove what was and wasn't taken, and it would not make us safer than isolating it. I'm isolating FNA-APP01 with EDR right now — it is cut off from the network and the attacker this second, stays powered so we keep the evidence, and we'll schedule any ERP downtime with the system owner." You give the CFO the outcome they want — the attacker can't use it — without the irreversible evidence loss, and you keep the power-off decision where it belongs: with the handler.)*

## Check yourself

1. Why isolate a host with EDR rather than switch it off?
2. After an LSASS dump on a laptop, which credentials must you reset?
3. `svc-backup` logs on to FNA-FS01 every night. What makes the 02:58 logon suspicious?
4. Why must containment steps be done together rather than one at a time?
5. Why can over-scoping be as harmful as under-scoping?

**Answers.**
1. Isolation cuts the attacker off immediately while keeping the host powered, so the memory evidence (stolen credentials, running malware) is preserved; powering off loses it.
2. Every credential that was used on that laptop — any account that logged on there may have been captured, not just the owner's.
3. It came from FNA-FIN-02 rather than the backup server, and at an unusual time — abnormal origin and timing, compared with its normal 01:00-from-the-backup-server pattern.
4. So the attacker, who may have a live session, cannot react between steps (drop new persistence, trigger destruction, switch infrastructure) — simultaneous containment removes the window to adapt.
5. Over-scoping disrupts the business, wastes the response team's time, and distracts from the real edge of the incident — so a response can fail by being too broad as well as too narrow.

## Your variation

The CFO asks you to switch FNA-APP01 off immediately because "the ERP is infected". Write your two-sentence reply and state what you will do instead — giving the CFO the safety they want without the evidence loss.

## Workplace note

Accurate scope and a calm, evidence-preserving containment plan are the core of an incident handler's job — and they are where most of the mistakes that let attackers return are made (the reset password that missed a second stolen credential, the host powered off before memory capture). An analyst who can scope tightly with evidence, reject both over- and under-scoping, and contain without destroying the evidence is doing work a world-class response team depends on.
