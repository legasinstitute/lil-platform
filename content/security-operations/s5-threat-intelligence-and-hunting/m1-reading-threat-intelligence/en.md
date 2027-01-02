---
id: m1-reading-threat-intelligence
lang: en
title: "Reading threat intelligence"
minutes: 180
outcomes:
  - "Explain the intelligence cycle and strategic, operational, tactical and technical intelligence."
  - "Extract indicators and behaviours from a report with their confidence and handling rules."
  - "Judge what is worth acting on using the Pyramid of Pain, source reliability and TLP."
  - "Carry a report's confidence and handling label through into every derived action."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** GRAIN TIDE report from the ISAC

Our sector sharing group (the ISAC) sent a report on a group they call GRAIN TIDE that targets logistics firms like us. Read it properly: pull out what we can search for, what behaviour we can hunt for, how much we should trust each part, and — this matters for our membership — who we are allowed to share it with.

## Before you begin

The lab seeds the S5 datasets and gives you a realistic threat-intelligence report to work from. You produce three small files — indicators, behaviours (TTPs), and a short action summary — which the rest of Section S5 builds on.

```console
$ lil-check seed soc-s5
$ head -5 SOC/S5/intel/grain-tide-report.md
# GRAIN TIDE — activity against West African logistics (TLP:AMBER)
Source grade: B2. Key judgements: ...
```

The one idea to hold: **a threat report is raw material, and the analyst's job is to turn it into a short, correctly-labelled action list that respects two things at once — the Pyramid of Pain and the handling rules.** The Pyramid tells you what to act on: hashes and IPs are cheap for the attacker to change, so sweep for them now but do not build your defence on them; TTPs (the behaviour) are expensive to change, so hunt and detect those for the long term. The handling rules (TLP) and the source grading tell you how far a finding may travel and how much to trust it — a low-confidence shared-hosting IP must never become a blocking rule, and a TLP:AMBER report does not go to just anyone. Get both right and you are the analyst a sharing group keeps trusting.

## Concept

**Intelligence** is information analysed so someone can make a decision. The **intelligence cycle**: direction (what do we need to know?), collection, processing, analysis, dissemination, feedback.

### Levels of intelligence

| Level | For | Example |
|---|---|---|
| Strategic | executives | "logistics firms in West Africa are targeted for customs fraud" |
| Operational | SOC and IR leads | "GRAIN TIDE phishes with fake parcel tracking, then uses scheduled tasks" |
| Tactical | analysts, detection engineers | the techniques and procedures (TTPs) |
| Technical | tools | indicators: domains, IPs, hashes |

### The Pyramid of Pain

David Bianco's Pyramid of Pain (2013) ranks indicators by how much it costs the attacker when you detect them — from the bottom: hash values (trivial to change), IP addresses, domain names, network/host artefacts, tools, and at the top **TTPs** (hard to change). Indicators expire quickly; behaviour lasts. Use both: sweep for indicators now, hunt and detect behaviour for the long term.

### Trust and handling

**Trust** — the **Admiralty system** grades the source's reliability A (reliable) to F (cannot judge) and the information's credibility 1 (confirmed) to 6 (cannot judge), so "B2" is a fairly reliable source with a probably-true judgement. Reports also give **confidence** per judgement and per indicator; carry it through — a low-confidence shared-hosting IP must not become a blocking rule.

**Handling — the Traffic Light Protocol (TLP 2.0)** from FIRST:

| Label | May be shared with |
|---|---|
| TLP:RED | named recipients only |
| TLP:AMBER+STRICT | the recipient's organisation only |
| TLP:AMBER | the organisation and its clients who need it to protect themselves |
| TLP:GREEN | the community, not public |
| TLP:CLEAR | no limit |

Everything you derive from a report keeps its label.

**Interactive:** The Pyramid of Pain against the GRAIN TIDE report — six findings; which will still help KFL in three months?

## Watch it done

Wanjiru reads the key judgements first and notes the source grade B2. She copies each indicator with its confidence and marks `192.0.2.150` "low: shared hosting, do not block". She maps four behaviours to ATT&CK and writes a five-line summary marked TLP:AMBER for the SOC:

> "Sweep the indicators for the last 30 days; hunt scheduled tasks that run `rundll32` on DLLs in AppData; look for 5-minute HTTPS beacons. The domains will change; the behaviour will not."

That last line is the whole discipline: act on the indicators now, but build the lasting defence on the behaviour. Her three little files carry it. The indicators, each with the confidence travelling alongside:

```csv
type,value,confidence,source
domain,cdn-update.test,high,ISAC GRAIN TIDE B2
ipv4,192.0.2.150,low,ISAC (shared hosting — context only, do not block)
sha256,4be17c...d0,medium,ISAC
```

The behaviours, which outlive the indicators:

```csv
technique,name,evidence
T1566.002,Spearphishing Link,"fake parcel-tracking emails"
T1053.005,Scheduled Task,"rundll32 on a DLL in AppData, persistence"
T1071.001,Web Protocols C2,"~5-minute HTTPS beacon"
```

And the summary, marked so it can only travel where TLP allows:

```text
TLP:AMBER — GRAIN TIDE (logistics sector)
Now: sweep the 7 indicators over 30 days (proxy, DNS).
Hunt: schtasks running rundll32 on AppData DLLs; ~300s HTTPS beacons to rare domains.
Why: the domains will change within weeks; the behaviour will not.
```

## Lab

1. Run `lil-check seed soc-s5` and read `SOC/S5/intel/grain-tide-report.md`.
2. Write `SOC/S5/m1/intel.csv` (`type,value,confidence,source`) with every indicator and its confidence.
3. Write `SOC/S5/m1/ttps.csv` (`technique,name,evidence`) for every behaviour in the report.
4. Write `SOC/S5/m1/summary.md`: TLP label, what to do now, what to hunt, and why behaviour matters more than indicators.
5. Run `lil-check soc-s5-m1`.

**Try it yourself:** take the one low-confidence indicator in the report (the shared-hosting IP) and write the two-line argument for why it goes in `intel.csv` for *context* but must never become a firewall block — naming what would break if you blocked it. This is the habit that separates an analyst who reads confidence from one who ignores it.

## Common mistakes

- Blocking every indicator in the report. A low-confidence shared-hosting IP serves legitimate sites too; blocking it takes real businesses offline and teaches the team to distrust intel-driven blocks.
- Acting only on indicators. Hashes and domains are the bottom of the pyramid — the attacker rotates them in weeks, so a defence built only on them is obsolete almost immediately.
- Dropping the confidence when you copy an indicator. The report's "low confidence" must travel with the value into your CSV, or the next person treats a weak lead as a hard fact.
- Ignoring TLP. Sharing a TLP:AMBER report outside its permitted circle is how an organisation gets cut off from its ISAC — the handling label is a trust obligation, not a suggestion.
- Recording behaviours as prose only. "They use scheduled tasks" is not hunt-able; map it to the technique (T1053.005) with evidence so detection and hunting can use it.

## Go deeper

The four levels of intelligence matter because they route to different readers and different actions: strategic intelligence shapes budget and risk decisions by executives, while technical indicators feed straight into a sweep — and handing the wrong level to the wrong audience (a list of hashes to the CFO, a strategic narrative to a detection engineer) wastes both. A good analyst reads a report once and mentally sorts its contents into those lanes before writing anything.

The Pyramid of Pain is the single most useful mental model in this section, because it tells you where to *invest*. Detecting a hash is free to the attacker to evade (recompile, and the hash changes); detecting a TTP — "scheduled task runs rundll32 on a DLL in AppData" — forces them to change how they actually operate, which is expensive and rare. That is why the worked example ends every report the same way: sweep the indicators (cheap wins, now) but build the durable detections and hunts on the behaviour, because that is what still catches GRAIN TIDE after they have burned this month's domains.

**Think it through:** a partner logistics firm — not a KFL client — asks you for the GRAIN TIDE indicators. The report is TLP:AMBER. Can you send them? *(No. TLP:AMBER permits sharing within your organisation and with your clients who need it to protect themselves; a peer firm that is not your client is outside that circle. You do not send it on your own authority — you ask the ISAC (the source) for permission, or better, point the partner to the ISAC so they can receive it through the proper channel with its handling intact. Respecting that boundary is exactly what keeps KFL a trusted member of the sharing group.)*

## Check yourself

1. Which is hardest for an attacker to change — a file hash, an IP address, or their TTPs?
2. How should a low-confidence indicator on shared hosting be used?
3. TLP:AMBER information may be shared with whom?
4. What are the four levels of intelligence, and who is each for?
5. Why does behaviour matter more than indicators for long-term defence?

**Answers.**
1. Their TTPs — the top of the Pyramid of Pain; hashes and IPs are trivial and cheap to change.
2. For context, not blocking — blocking a shared-hosting IP would also hit the legitimate sites it serves.
3. Your organisation and its clients who need it to protect themselves (TLP 2.0) — not peers who are not clients, and never the public.
4. Strategic (executives), operational (SOC/IR leads), tactical (analysts/detection engineers), technical (tools) — each pitched at a different decision and audience.
5. Because indicators (hashes, domains, IPs) expire quickly as the attacker rotates them, while behaviour (TTPs) is expensive to change, so detections built on behaviour keep catching the actor after their indicators are dead.

## Your variation

A partner logistics firm (not a KFL client) asks you for the GRAIN TIDE indicators, and the report is TLP:AMBER. In three sentences, say what you can and cannot do, and the proper route to get them the information.

## Workplace note

Analysts who can turn a long report into a short, correctly-labelled action list — indicators with confidence, behaviours mapped to ATT&CK, a TLP marking respected — are rare and valued. Respecting TLP is also a matter of trust: a sharing group will quietly stop sharing with an organisation that leaks, and that flow of early warning is one of the most valuable things a SOC has.
