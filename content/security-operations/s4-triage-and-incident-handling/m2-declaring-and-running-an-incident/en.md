---
id: m2-declaring-and-running-an-incident
lang: en
title: "Declaring and running an incident"
minutes: 180
outcomes:
  - "Explain the incident response life cycle and how NIST SP 800-61 Rev. 3 ties it to CSF 2.0."
  - "Declare an incident with a severity from a matrix, roles and first actions."
  - "Write a plain-language stakeholder update."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Freetown: declare it

The four Freetown alerts you linked are one intrusion. I am declaring an incident and you are the incident handler for the first hours. Write the declaration and the first update for the Freetown country manager and the CFO. They do not read event IDs.

## Concept

**Event, alert, incident.** An **event** is anything logged. An **alert** is an event a rule thinks matters. An **incident** is a confirmed or strongly suspected breach of security policy that needs a coordinated response. Declaring one starts a formal process: roles, a record, communication on a schedule.

**The life cycle.** The classic phases are preparation; detection and analysis; containment, eradication and recovery; and post-incident activity. NIST SP 800-61 Rev. 3 (April 2025) replaced the 2012 guide and places incident response inside the six NIST CSF 2.0 functions: **Govern, Identify, Protect** (preparation), **Detect** and **Respond** (handling the incident), **Recover**, with lessons fed back into all of them. The phases still happen; the point of Rev. 3 is that incident response is part of everyday risk management, not a separate activity.

**KFL severity matrix**

| Severity | Examples | Response |
|---|---|---|
| SEV-1 | data leaving the company, ransomware or destructive activity on critical systems, domain-wide compromise | 24/7, CISO and executives informed within 1 hour |
| SEV-2 | confirmed compromise of one host or account, contained to it | same day, SOC lead |
| SEV-3 | attempted attack blocked, policy breach with no compromise | next business day |
| SEV-4 | minor, informational | routine |

Severity can go **up or down** as facts change; record each change and why.

**Roles**: **incident commander** (decides, owns the clock), **incident handler** (investigates, leads technical work), **scribe** (keeps the record), **communications lead** (updates management, legal, and if needed regulators and customers), **subject experts** (IT, cloud, the system owner). In a small team one person holds several roles, but each role is named.

**The incident record** starts at declaration: what is known, severity, initial scope, roles, actions with owner and time, decisions and who made them.

**Stakeholder updates** follow a fixed shape: what happened (in plain language), what we are doing, what we need from you, when the next update is. No jargon, no guessing, no blame. Say what is confirmed and what is not yet known.

**Legal and regulatory duties**: personal data leaving the company may trigger notification duties under data protection law in the countries affected, and computer misuse can be reported to the police. The communications lead and legal decide; the handler gives them facts early.

**Visual:** the diagram "Incident response inside CSF 2.0" shows the six functions as a ring with the response phases inside Detect, Respond and Recover, and the lessons-learned arrow feeding Govern.

## Watch it done

Wanjiru writes: "Summary: an attacker used m.kamara's VPN account after repeated MFA prompts, dumped credentials on FNA-FIN-02, used svc-backup to copy finance files to an external server, and tried to delete backups on FNA-APP01 (blocked). Severity: SEV-1 (data left the company; ransomware staging on a critical server)." Roles: commander Wanjiru, handler (you), scribe, communications lead Freetown country manager. First actions with times: isolate the three hosts, disable both accounts, block the two external IPs, preserve memory of FNA-FIN-02. The update to the CFO says "finance files were copied out overnight; we have stopped the activity; please do not use the ERP until 10:00; next update 10:00".

## Lab

1. Read the Freetown sources in `SOC/S4/incident/` enough to confirm the story (README.txt lists them).
2. Write `SOC/S4/m2/incident-declaration.md` with sections Summary, Severity, Impact, Initial scope, Roles, Next actions (each action with owner and time).
3. Write `SOC/S4/m2/stakeholder-update.md` for the country manager and CFO with sections What happened, What we are doing, What we need from you, Next update.
4. Run `lil-check soc-s4-m2`.

## Your variation

At 06:00 you learn the copied folder held payroll files with staff names and bank details. What changes in the record, who must now be involved, and what goes into the next update?

## Check

Answer the questions in this Mission's check.

## Workplace note

Calm, clear incident records and updates are what managers remember about an analyst. Being the person who writes the first good declaration is how many analysts move into incident response roles.
