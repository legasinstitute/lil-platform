---
id: m3-week-3-acquired-network
lang: en
title: "Week 3: the acquired network"
minutes: 1800
outcomes:
  - "Bring a newly acquired network under monitoring and respond to an intrusion in it."
  - "Recognise brute force, defence evasion and remote access tools."
  - "Ship a tested detection for Defender being disabled."
  - "Tell a ransomware-precursor chain apart from approved tuning and sanctioned remote support."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau (shift lead)
**Subject:** Week 3 rota

Harbour Couriers joined our monitoring on Monday. Expect noise while we learn the network — and expect it to be targeted: it has an exposed RDP server. Work your shifts, find what is real in the noise, and ship a detection for the evasion step.

## Before you begin

Full SOC week — five shifts, ~60 alerts, handovers, check-in, Friday review. The theme is an **acquisition**: a newly-onboarded network (Harbour Couriers) with weaker controls and an exposed service, plus the onboarding noise of unfamiliar-but-normal activity.

```console
$ grep -iE 'harbour|CHG-2101|quick assist|rdp' SOC/RES/context.md
Harbour Couriers (hc-*): newly acquired, onboarded to monitoring this week
CHG-2101: approved Defender tuning on KFL build servers (not Harbour)
Service desk uses Quick Assist for remote support (sanctioned)
```

The one idea to hold: **an acquired network arrives with unknown assets and weak controls, so it is both noisy to monitor and likely to be attacked — and the classic chain to watch for is brute force → success → defence evasion → remote-access tool, a common ransomware precursor.** Harbour's exposed RDP server is the kind of entry point acquisitions so often carry, and the attack that follows is recognisable: many failed logons then one success, Microsoft Defender's real-time protection switched off, and a tool like AnyDesk installed for persistent access. Your task is to see that chain through the onboarding noise, distinguish it from KFL's *approved* Defender tuning (which is on KFL build servers, not Harbour) and the service desk's *sanctioned* remote support (Quick Assist), and ship a tested detection for the evasion step — disabling Defender — which is both high-signal and rare.

## This week's focus

Acquisitions: unknown assets, weak controls, exposed services. Brute force to success, Defender disabled, AnyDesk installed — a common ransomware precursor chain. Compare with KFL's approved build-server tuning (CHG-2101).

## Your shifts

Five shifts of about six hours (Monday to Friday). Each shift: start with the previous handover, work the queue in priority order, investigate what needs it, write your handover. Midweek, your shift lead (tutor) holds a 15-minute check-in; on Friday a 30-minute review of your week.

## Concept

### The ransomware-precursor chain

| Stage | What you see | ATT&CK |
|---|---|---|
| Brute force | many failed RDP logons from one IP | T1110 |
| Success | one `Accepted`/successful logon (often Administrator) from that IP | T1078 |
| Defence evasion | Defender real-time protection disabled | T1562.001 |
| Remote access | a remote-access tool (AnyDesk) installed | T1219 |
| (then) | staging, spread, encryption | T1486 Impact |

Catching it at the evasion or remote-access stage is catching it *before* the ransomware — which is the whole point of watching an acquired network closely.

```sql
-- the chain on the exposed host: failed RDP flood, one success, then Defender off
SELECT TimeCreated, EventID, TargetUserName, IpAddress
FROM read_json_auto('win-sec.jsonl')
WHERE Computer = 'hc-srv01' AND EventID IN (4625, 4624)
ORDER BY TimeCreated;   -- many 4625 from 198.51.100.150, then one 4624 (Administrator)
-- then in process_creation: powershell Set-MpPreference -DisableRealtimeMonitoring $true
```

### Finding it in onboarding noise

A newly-monitored network generates a lot of unfamiliar-but-normal activity; the skill is separating it from the attack chain:

```text
1. Rank failed-logon sources on the exposed host; find the brute-force IP.
2. Find the first successful logon from that IP (the compromise).
3. Look for defence-evasion and remote-access actions after it, on that host.
```

### The two decoys

`CHG-2101` approves Defender *tuning* — but on **KFL build servers**, not on Harbour hosts; Defender being disabled on `hc-srv01` is not covered and is an attack. **Quick Assist** launched by the **service desk** is sanctioned remote support — a benign true positive; AnyDesk appearing after a brute-force success is not.

### Disabling Defender as a detection

```yaml
title: Microsoft Defender Real-Time Protection Disabled
logsource: {product: windows, category: process_creation}
detection:
  selection:
    Image|endswith: '\powershell.exe'
    CommandLine|contains|all: ['Set-MpPreference', 'DisableRealtimeMonitoring', '$true']
  filter_approved: {Computer|startswith: 'kfl-build'}   # CHG-2101
  condition: selection and not filter_approved
level: high
```

## Watch it done

The method, not your week's answer. Wanjiru treats the acquisition as "trust nothing yet, watch everything." She ranks failed RDP logons on the exposed Harbour host, finds the brute-force source, and then the one successful Administrator logon from it — the compromise. She follows that host forward and finds Defender's real-time protection switched off, then a remote-access tool installed: the precursor chain, caught before any encryption. She checks the decoys: the Defender-tuning alerts that are *approved* are on KFL build servers (CHG-2101), not Harbour; the remote-support alert that is *sanctioned* is the service desk's Quick Assist, not the attacker's AnyDesk. Her recommendation (awaiting shift-lead approval): isolate `hc-srv01`, block the brute-force IP, and close RDP to the internet — the control gap the acquisition brought with it. Then she ships the Defender-disabled detection, scoped to exclude the approved build-server tuning.

## Deliverables

1. `SOC/RES/w3/triage.csv`: all 60 alerts of the week (`alert_id,verdict,priority,action,reason`), using `SOC/RES/context.md`.
2. `SOC/RES/w3/shift-log.md`: one `## Day N` section per shift with what you did, decisions, and a **Handover**.
3. `SOC/RES/w3/incident.md`: the week's incident — what happened, scope, impact, actions, recommendations (including closing the RDP exposure).
4. `SOC/RES/w3/rules/`: the Defender-disabled rule (or another week-3 behaviour), tested against `detection-data/attack.jsonl` and `normal.jsonl`.
5. Run `lil-check soc-res-w3` before the Friday review.

**Try it yourself:** test the Defender-disabled rule against `normal.jsonl` and confirm it stays silent on the CHG-2101 build-server tuning but fires on the Harbour host. Then write the one-line recommendation that addresses the *root* exposure, not just this incident — the reason an acquired network was attacked at all (hint: it is the exposed service, not the disabled Defender).

## Common mistakes

- Drowning in onboarding noise. An acquired network is unfamiliar, so much normal activity looks odd; rank and follow the attack chain rather than triaging every unfamiliar event as suspicious.
- Treating Harbour's disabled Defender as the approved tuning. CHG-2101 covers KFL build servers only; the scope of an approval matters as much as its existence.
- Flagging Quick Assist as the attack. Service-desk Quick Assist is sanctioned remote support; the attacker's tool (AnyDesk after a brute-force success) is the finding.
- Recommending only host isolation. Isolating `hc-srv01` stops this incident; leaving RDP exposed invites the next — recommend closing the exposure (the root cause) too.
- A Defender rule with no approval exclusion. Without the build-server filter it fires on legitimate tuning and becomes noise the team ignores.

## Go deeper

Acquisitions are a genuinely elevated risk moment for any organisation, because you inherit another company's entire security posture overnight — their unknown assets, their weak controls, their exposed services and whatever is already living in their network — usually before you have visibility into any of it. This is why a mature SOC watches a newly-onboarded network especially closely in its first weeks: it is both the period of greatest blindness (everything is unfamiliar) and, to an attacker who notices the exposed RDP, the period of greatest opportunity. The professional instinct — "trust nothing here yet, and assume it is a target" — is exactly right.

Catching the chain *before* the ransomware is the high-value skill. Brute force, disabled Defender and a remote-access tool are each individually a strong signal, and together they are the well-trodden path to a ransomware deployment — so a detection at the evasion step (disabling Defender is rare and high-signal) can be the alert that saves the company from encryption. The root-cause recommendation matters just as much: isolating the one host ends this intrusion, but closing the exposed RDP — the control gap the acquisition carried in — is what stops the *next* attacker, and a lead-quality write-up always names both.

**Think it through:** you catch the chain at "Defender disabled" and recommend isolating the host — but the shift lead asks, "how did they get in, and will closing this host fix it?" What is the complete answer? *(Isolating hc-srv01 stops this intrusion, but it does not fix the cause: the attacker got in by brute-forcing an internet-exposed RDP server, a control gap Harbour brought into the acquisition. So the complete recommendation is both: contain now (isolate the host, block the brute-force IP, reset the compromised Administrator credential) and fix the exposure (close RDP to the internet, or put it behind a VPN/MFA) so the same entry point cannot be used again. Containing the host without closing the exposure just waits for the next brute-force — the incident recurs until the root cause is fixed.)*

## Check yourself

1. What is the ransomware-precursor chain you are watching for this week?
2. Why watch a newly-acquired network especially closely?
3. Defender disabled on a Harbour host — attack or approved, and how do you tell?
4. Quick Assist launched by the service desk — which verdict?
5. Why must the recommendation address the exposed RDP, not just the compromised host?

**Answers.**
1. Brute force → a successful (often Administrator) logon → defence evasion (Defender disabled) → a remote-access tool installed — the path toward ransomware.
2. Because you inherit its unknown assets, weak controls and exposed services overnight with little visibility, making it both your biggest blind spot and an attractive target.
3. An attack — CHG-2101 approves Defender tuning on KFL *build servers* only, not Harbour hosts; you tell by checking the approval's scope in the context file.
4. Benign true positive — sanctioned remote support by the service desk (unlike the attacker's AnyDesk).
5. Because isolating the host ends this intrusion but the exposed RDP is the entry point; leaving it open invites the next attacker, so the root cause must be fixed too.

## Your variation

Test the Defender-disabled detection against `normal.jsonl` and the Harbour attack data. In four sentences, confirm it excludes the CHG-2101 build-server tuning, and write the root-cause recommendation that stops the *next* intrusion into the acquired network, not just this one.

## Workplace note

Residency weeks are assessed like a real job, and the acquisition week tests a scenario every growing organisation faces: inheriting another company's risk. An analyst who can find the ransomware-precursor chain through onboarding noise, distinguish it from approved tuning and sanctioned support, and recommend closing the root exposure (not just isolating a host) is doing exactly the work that stops an acquisition from becoming a breach — which is precisely what a world-class SOC is valued for.
