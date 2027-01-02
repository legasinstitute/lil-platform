---
id: m5-hunt-report
lang: en
title: "The hunt report (Module S5 proof)"
minutes: 240
outcomes:
  - "Write a hunt report that others can repeat and act on."
  - "Turn hunt findings into a tested detection rule."
  - "Record intelligence and data gaps and feed them back."
  - "Close the loop: intelligence → hunt → detection → incident → intelligence."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Module S5 proof — GRAIN TIDE hunt report

Write up the hunt so three things happen: another analyst could repeat it next quarter, the incident team can act on it today, and GRAIN TIDE's behaviour is detected automatically from now on so nobody has to hunt it by hand again. This is your Module S5 proof.

## Before you begin

This mission is a **project** that assembles Missions 1–4 — the intelligence, the STIX, the sweep, the hunt — into one report and a tested Sigma rule. You reuse the detection-as-code discipline from Section S3.

```console
$ ls SOC/S5/m4/
hunt-notes.md  hunt-findings.csv  new-indicators.csv
```

The one idea to hold: **a hunt report's job is to outlive the hunt — to be repeatable by someone else, actionable today, and converted into a detection so the behaviour is never hunted by hand again.** That last part is what "closing the loop" means: the hunt's findings feed back into the intelligence cycle (a new indicator, a sighting to the ISAC), into detection engineering (a tested Sigma rule, filed through the S3 repository), and into incident response (incidents for the compromised hosts). A report that only records what you found is a dead end; one that turns the finding into a rule, a shared indicator and an incident makes the whole SOC permanently better at catching GRAIN TIDE — and documents honestly what you still do not know.

## Concept

### Hunt report structure

1. **Hypothesis** — as written before the hunt, with the intelligence behind it.
2. **Data sources** — what was searched, the time range, and known blind spots.
3. **Method** — the queries and analysis steps, so someone else can rerun them.
4. **Findings** — hosts, accounts, indicators, with evidence; and what was **not** found.
5. **Detections** — rules created from the hunt (Sigma, tested as in Section S3) so the hunt never has to be repeated by hand.
6. **Intelligence gaps** — what you still do not know (initial access for NBO-OPS-02? data stolen?).
7. **Recommendations** — incident response for affected hosts, controls, data collection.

### Closing the loop

The hunt's results go back into the **intelligence cycle** (new indicators; a sighting to the ISAC, with approval and TLP), into **detection engineering** (rules), and into **incident response** (new incidents). That is what makes a SOC improve over time rather than rediscovering the same attacker every quarter.

**Interactive:** The hunt loop — a report, a suspicion, a hunt, a rule — then it begins again, and KFL knows more than before.

## Watch it done

Wanjiru turns the hunt into a Sigma rule: `schtasks.exe` with `/create` and an action that runs `rundll32` on a DLL under `\AppData\Roaming\`.

```yaml
title: Scheduled Task Running rundll32 on a DLL in AppData\Roaming
id: 9d2c7a14-5e83-4b6f-a0c1-7f2e9b4d6a83
status: experimental
logsource: {product: windows, category: process_creation}
detection:
  selection:
    Image|endswith: '\schtasks.exe'
    CommandLine|contains|all: ['/create', 'rundll32', '\AppData\Roaming\']
  condition: selection
tags: [attack.persistence, attack.t1053.005, attack.defense_evasion, attack.t1218.011]
falsepositives: [None observed in 30 days of fleet data; review quarterly]
level: high
```

She tests it over 30 days of fleet data: both malicious task creations match (`ParcelLabelPrinter`, `OneDriveSyncCheck`), and the genuine OneDrive tasks (an `.exe` under `AppData\Local`) do **not**. She files the rule through the Section S3 detections repository — tests, runbook, reviewed PR — and opens incidents for both hosts. The loop is closed: intelligence became a hunt, the hunt became a permanent detection and two incidents. Her sighting back to the ISAC shares the behaviour and the new domain but strips KFL's internal detail:

```text
TLP:AMBER sighting to ISAC:
GRAIN TIDE observed in our sector. New C2 domain: status-relay.test (~300s beacon).
Persistence: scheduled task running rundll32 on a DLL in %AppData%\Roaming\Microsoft.
(Internal hostnames/users withheld.)
```

## Lab: Module S5 proof

1. Write `SOC/S5/proof/hunt-report.md` with sections **Hypothesis, Data sources, Method, Findings, Detections, Intelligence gaps, Recommendations** (**700 words or more**), naming both affected hosts and the new domain.
2. Put at least one Sigma rule in `SOC/S5/proof/rules/` that catches **both** malicious task creations with **five or fewer false positives** over the 30 days of fleet data.
3. Run `lil-check soc-s5-proof`, then submit for tutor review against the S5 rubric.

**Try it yourself:** write the **Method** section first, then hand it (without the Findings) to a classmate and have them run your queries on the fleet data. If they reach the same two hosts, your method section is reproducible; if they cannot, it is missing a step — fix it before writing Findings, because reproducibility is the single property a reviewer tests hardest.

## Common mistakes

- A method nobody can rerun. "I looked at the scheduled tasks" is not a method; the exact queries, sources and time range are what make the hunt repeatable and the report trustworthy.
- A one-off finding with no rule. If the hunt ends in an email and no detection, the same behaviour must be hunted by hand again next quarter — convert it to a tested rule and close the loop.
- A rule that catches the attack but also the benign tasks. The genuine OneDrive task (an exe in AppData\Local) must not match; test against the benign fleet data and tune until false positives are within budget.
- Omitting intelligence gaps. "We don't know how NBO-OPS-02 was first accessed" is important — hiding gaps makes the report look complete and leaves real risk unexamined.
- Sharing the sighting carelessly. A sighting back to the ISAC reveals KFL was hit; choose the TLP, get approval, and share the indicator and behaviour, not internal hostnames or user names.

## Go deeper

A hunt report with reproducible queries and a tested rule is one of the strongest pieces of evidence of senior-analyst thinking, and many hiring managers ask candidates to walk through exactly this kind of work — the hypothesis, the method, the finding, and the detection it became. The reason it carries so much weight is that it demonstrates the full loop rather than a single skill: reading intelligence, hunting behaviour, engineering a tested detection, and handling the results responsibly are four different competencies, and a hunt report shows all of them in one artifact.

Closing the loop is what separates a SOC that improves from one that treads water. Every hunt that ends in a filed detection means that behaviour is now caught automatically forever; every new indicator shared back (properly marked) strengthens the whole sector; every documented gap becomes next quarter's data-collection project. Over a year, a team that closes the loop has a detection library and a coverage map that compound, while a team that writes one-off reports keeps rediscovering the same attacker — which is why the "Detections" and "feed it back" steps are not optional polish but the point of the exercise.

**Think it through:** you want to share what KFL found back to the ISAC. What TLP do you choose, and what do you leave out? *(Choose TLP:AMBER (or TLP:GREEN with management approval) so peers can protect themselves while the sensitivity of "KFL was hit" is respected — not TLP:CLEAR, which would make it public. Share the valuable, non-identifying parts: the new domain `status-relay.test`, the behaviour (scheduled task running rundll32 on a Roaming DLL, ~300 s beacon), and the ATT&CK techniques. Leave out the internal hostnames (LOS-OPS-07, NBO-OPS-02), user names, and anything that identifies KFL's internal layout — the community needs the attacker's TTPs and infrastructure, not KFL's org chart.)*

## Check yourself

1. What must a hunt report's method section allow?
2. What is the best long-term outcome of a successful hunt?
3. How should "not found" appear in a hunt report?
4. What does "closing the loop" mean for a hunt's results?
5. When sharing a sighting back to a sharing group, what do you include and what do you omit?

**Answers.**
1. Another analyst to rerun the hunt — the exact queries, sources and time range, not hidden steps or tool names alone.
2. A tested detection rule so the behaviour is caught automatically from then on, rather than hunted by hand each quarter.
3. As a valid result, recorded with the data searched and the visibility confirmed — not omitted and not treated as failure.
4. Feeding results back into the intelligence cycle (new indicators, a marked sighting), detection engineering (tested rules), and incident response (incidents for affected hosts), so the SOC permanently improves.
5. Include the attacker's indicators and behaviour (new domain, TTPs, ATT&CK IDs) under an agreed TLP with approval; omit internal hostnames, user names and anything identifying KFL's internal environment.

## Your variation

Write the three-sentence message to the ISAC sharing what KFL found. State which TLP you choose and what you deliberately leave out, and why.

## Workplace note

A hunt report with reproducible queries and a tested rule is strong evidence of senior-analyst thinking — many hiring managers ask candidates to walk through precisely this. Closing the loop (a filed detection, a shared indicator, an opened incident) is what turns a single good hunt into a SOC that gets permanently better at catching the adversary, which is the capability a world-class organisation is really buying.
