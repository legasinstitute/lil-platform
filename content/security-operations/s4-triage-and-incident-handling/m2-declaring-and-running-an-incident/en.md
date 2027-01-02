---
id: m2-declaring-and-running-an-incident
lang: en
title: "Declaring and running an incident"
minutes: 180
outcomes:
  - "Explain the incident response life cycle and how NIST SP 800-61 Rev. 3 ties it to CSF 2.0."
  - "Declare an incident with a severity from a matrix, roles and first actions."
  - "Write a plain-language stakeholder update."
  - "Separate what is confirmed from what is not yet known, under pressure."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Freetown — declare it

The four Freetown alerts you linked are one intrusion. I am declaring an incident and you are the incident handler for the first hours. Write the declaration and the first update for the Freetown country manager and the CFO. They do not read event IDs — tell them what happened, what we are doing, and what we need from them.

## Before you begin

The lab gives you the Freetown incident sources (the evidence behind the four linked alerts) and asks for two written artifacts: a declaration and a stakeholder update. No new tooling — this mission is about process and communication, the skills that turn a technical finding into a coordinated response.

```console
$ cat SOC/S4/incident/README.txt
Sources: win-sec.jsonl, sysmon.jsonl, vpn.csv, zeek-conn.jsonl, fw-lagos.csv, edr.jsonl
Story: m.kamara VPN (MFA fatigue) -> FNA-FIN-02 -> svc-backup -> FNA-FS01 rclone -> upload
```

The one idea to hold: **declaring an incident is a decision that starts a formal machine — roles, a written record, scheduled communication — and the handler's first job is to run it calmly, not to finish the investigation.** An event is anything logged; an alert is an event a rule flags; an incident is a confirmed or strongly suspected breach that needs a coordinated response. The modern framing (NIST SP 800-61 Rev. 3, inside the NIST CSF 2.0 functions) makes incident response part of everyday risk management rather than a fire drill. For the handler, that means three concrete outputs in the first hour: a severity from the matrix, named roles, and a plain-language update that says what is confirmed, what is being done, and what is not yet known — never guessing, never blaming.

## Concept

**Event, alert, incident.** An **event** is anything logged. An **alert** is an event a rule thinks matters. An **incident** is a confirmed or strongly suspected breach of security policy needing a coordinated response. Declaring one starts a formal process: roles, a record, communication on a schedule.

**The life cycle.** The classic phases are preparation; detection and analysis; containment, eradication and recovery; and post-incident activity. **NIST SP 800-61 Rev. 3** (April 2025) replaced the 2012 guide and places incident response inside the six **NIST CSF 2.0** functions — **Govern, Identify, Protect** (preparation), **Detect** and **Respond** (handling), **Recover** — with lessons fed back into all of them. The phases still happen; the point of Rev. 3 is that incident response is part of everyday risk management, not a separate activity.

### KFL severity matrix

| Severity | Examples | Response |
|---|---|---|
| SEV-1 | data leaving the company; ransomware or destruction on critical systems; domain-wide compromise | 24/7; CISO and executives informed within 1 hour |
| SEV-2 | confirmed compromise of one host or account, contained to it | same day; SOC lead |
| SEV-3 | attempted attack blocked; policy breach with no compromise | next business day |
| SEV-4 | minor, informational | routine |

Severity can move **up or down** as facts change — record each change and why.

### Roles

**Incident commander** (decides, owns the clock); **incident handler** (investigates, leads technical work); **scribe** (keeps the record); **communications lead** (updates management, legal, and if needed regulators and customers); **subject experts** (IT, cloud, system owner). In a small team one person holds several roles, but each role is named.

The **incident record** starts at declaration: what is known, severity, initial scope, roles, actions with owner and time, decisions and who made them.

**Stakeholder updates** follow a fixed shape: what happened (plain language), what we are doing, what we need from you, when the next update is. No jargon, no guessing, no blame. Say what is confirmed and what is not yet known.

**Legal and regulatory duties.** Personal data leaving the company may trigger notification duties under data-protection law in the countries affected, and computer misuse can be reported to the police. The communications lead and legal decide; the handler gives them facts early.

**Interactive:** Incident response inside CSF 2.0. 03:40 in Freetown — when does an alarm become an incident, and who says so?

## Watch it done

Wanjiru writes the declaration:

> **Summary:** an attacker used `m.kamara`'s VPN account after repeated MFA prompts, dumped credentials on FNA-FIN-02, used `svc-backup` to copy finance files to an external server, and tried to delete backups on FNA-APP01 (blocked).
> **Severity:** SEV-1 — data left the company, and there was ransomware-style staging on a critical server.

Roles: commander Wanjiru; handler (you); scribe; communications lead the Freetown country manager. First actions, each with a time. The declaration is short and structured:

```markdown
# INC-2027-0614 — Freetown finance compromise
Severity: SEV-1 (customer/finance data left the company; ransomware staging on a critical server)
Summary: attacker used m.kamara VPN (MFA fatigue) -> FNA-FIN-02 (LSASS) -> svc-backup
         -> FNA-FS01 (rclone) -> 4.4 GB uploaded to 203.0.113.140.
Roles: IC Wanjiru | Handler <you> | Scribe <n> | Comms Freetown country manager
Next actions:
  02:05 isolate FNA-FIN-02, FNA-FS01, FNA-APP01 (EDR)           owner: handler
  02:06 disable m.kamara and svc-backup; revoke sessions        owner: IT
  02:07 block 185.220.101.44 and 203.0.113.140                  owner: network
  02:10 capture memory of FNA-FIN-02 before any further change  owner: handler
```

Her update to the CFO reads, in plain language:

```text
What happened: finance files were copied out of the company overnight by an attacker
               using a staff VPN account.
What we're doing: we've cut off the attacker and isolated the affected computers.
What we need from you: please do not use the ERP until 10:00.
Next update: 10:00.
```

No event IDs, no blame, a fixed next-update time.

## Lab

1. Read the Freetown sources in `SOC/S4/incident/` enough to confirm the story (`README.txt` lists them).
2. Write `SOC/S4/m2/incident-declaration.md` with sections **Summary, Severity, Impact, Initial scope, Roles, Next actions** (each action with owner and time).
3. Write `SOC/S4/m2/stakeholder-update.md` for the country manager and CFO with sections **What happened, What we are doing, What we need from you, Next update**.
4. Run `lil-check soc-s4-m2`.

**Try it yourself:** write the stakeholder update first, then read it aloud as if you were the CFO. Cross out every word they would not understand (event IDs, "LSASS", "rclone", "lateral movement") and every sentence that guesses at something you have not confirmed. If the update survives that cut and still says what happened and what you need, it is ready; if it collapses, it was written for the SOC, not the CFO.

## Common mistakes

- Setting severity by gut rather than the matrix. "It feels bad" is not a severity; "data left the company → SEV-1 by the matrix" is, and the matrix is what keeps severity consistent and defensible.
- Jargon in the stakeholder update. Executives act on plain language; "23 4625s followed by a 4624" tells them nothing and erodes their trust in the SOC.
- Guessing to fill silence. "We think they probably also got X" in an early update becomes a fact in people's minds; say what is confirmed and mark the rest explicitly unknown.
- No next-update time. An update without "next update at 10:00" generates a stream of anxious interruptions; the fixed time is what lets everyone else get on with their job.
- Leaving roles unnamed. "Someone is handling comms" means no one is; name each role even if one person holds several.

## Go deeper

The shift from the 2012 guide to SP 800-61 Rev. 3 is worth understanding beyond the exam fact: it reflects a real change in how mature organisations think about incidents — not as rare emergencies handled by a separate team, but as a continuous capability woven through the same Govern/Identify/Protect/Detect/Respond/Recover functions that run the rest of the security programme. For a handler, the practical consequence is that "preparation" (Govern/Identify/Protect) is not something you do during the incident; the playbooks, the severity matrix, the contact list and the evidence tooling must already exist, so the first hour is spent running the process, not inventing it.

Severity that moves is a feature, not an embarrassment. Incidents are declared on incomplete information, so it is normal to open at SEV-2 ("one compromised host") and raise to SEV-1 when you discover data left the company — or to lower a SEV-1 when the "exfiltration" turns out to be an authorised backup. What matters is that every change is recorded with its reason and its time, so the record shows honest, evolving understanding rather than a single guess defended to the end.

**Think it through:** at 06:00 you learn the copied folder held payroll files with staff names and bank details. What changes? *(The facts of the technical incident do not change, but the impact and the obligations do: personal financial data leaving the company likely triggers data-protection notification duties, so legal and the data-protection lead must now be involved, and HR must be informed because staff are the data subjects. The record gains this new fact with its time; severity stays SEV-1 (it already was) but the impact section and the stakeholder list grow. The next update states the payroll exposure plainly — without speculating about misuse you cannot yet confirm — and notes that legal is assessing notification duties.)*

## Check yourself

1. How does an incident differ from an alert?
2. What framework does NIST SP 800-61 Rev. 3 organise incident response around?
3. Name three incident roles and what each does.
4. What four things does a good stakeholder update contain?
5. Why must severity be allowed to change during an incident?

**Answers.**
1. An incident is a confirmed or strongly suspected breach needing a coordinated response; declaring it starts a formal process of roles, record and scheduled communication — an alert is just an event a rule flagged.
2. The six NIST CSF 2.0 functions: Govern, Identify, Protect, Detect, Respond, Recover.
3. Incident commander (decides, owns the clock); incident handler (leads the technical investigation); scribe (keeps the record); communications lead (updates stakeholders/legal) — any three.
4. What happened (plain language), what we are doing, what we need from you, and when the next update is.
5. Because incidents are declared on incomplete information; as facts emerge the true impact may be worse or lesser, and recording each change with its reason keeps the response proportionate and the record honest.

## Your variation

At 06:00 you learn the copied folder held payroll files with staff names and bank details. In four sentences, say what changes in the record, who must now be involved, and what goes into the next update — without speculating about harm you cannot yet confirm.

## Workplace note

Calm, clear incident records and updates are what managers remember about an analyst long after the incident. Being the person who writes the first good declaration — accurate severity, named roles, a stakeholder update an executive can act on — is how many analysts move from the alert queue into incident-response roles.
