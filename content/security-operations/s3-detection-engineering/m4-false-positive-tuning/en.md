---
id: m4-false-positive-tuning
lang: en
title: "False-positive tuning"
minutes: 150
outcomes:
  - "Analyse alert noise and find its root causes."
  - "Tune rules with narrow, documented filters that do not open blind spots."
  - "Decide between tuning, accepting, or replacing a noisy rule."
  - "Refuse blanket exclusions and explain why they are an attacker's gift."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** 400 alerts a day, 2 real

Our "suspicious PowerShell" rule produced 400 alerts yesterday. The analysts now ignore it — which is worse than having no rule, because it trains them to ignore a real one. Tune it down to something triageable, but do not create the blind spot an attacker would love. I want to see the blind-spot assessment for every filter you add.

## Before you begin

The lab uses a deliberately noisy rule and the two-week benign dataset and attack set from Mission 3. You measure, tune and re-measure, and write a short tuning note.

```console
$ lil-check sigma-test SOC/S3/noisy/suspicious_powershell.yml \
    --negative SOC/S3/benign-2w.jsonl --positive SOC/S3/attack-set.jsonl
TP=2 FP=5600 FN=0 ...   (~400/day)   recall=1.00
```

The one idea to hold: **alert fatigue is a security failure, and the cure is the narrowest filter that removes the noise without giving the attacker a place to hide.** A rule firing 400 times a day for 2 real hits is not protecting anyone — the real alerts drown. But the wrong fix is as dangerous as the noise: "exclude all PowerShell by IT" silences the noise and hands an attacker a rule they can evade by using an IT account. Good tuning means grouping the false positives by root cause, filtering each with a *specific* path-plus-signer-plus-parent, checking whether an attacker could imitate the filtered pattern, documenting every filter, and re-testing recall so you know you still catch the attack.

## Concept

**Alert fatigue** is a real risk: when most alerts are false, analysts stop looking, and a true alert is missed in the noise.

### The tuning process

1. **Group** the false positives by what drives them — user, host, parent process, command-line pattern, time of day.
2. **Understand** each group: is it legitimate business activity, and who owns it?
3. **Choose the narrowest filter** that removes it — a specific signed script path *plus* signer *plus* parent process, never "any PowerShell by IT".
4. **Check the blind spot**: could an attacker easily imitate the filtered pattern? Is that folder writable by normal users? Is that account reusable? If yes, tune differently.
5. **Document** every filter (a comment or the `falsepositives` field), with an owner and a review date.
6. **Retest** with the positives and near misses from Mission 3.

### Good versus bad filters

| Bad (wide — an attacker's hiding place) | Better (narrow) |
|---|---|
| `User\|startswith: 'svc-'` | `User: 'svc-deploy'` AND `ParentImage: 'C:\Program Files\KFL\deploy\agent.exe'` |
| `CommandLine\|contains: 'Program Files'` | exact `Image` path AND signer = KFL code-signing certificate |
| exclude a whole host | exclude a specific scheduled task on that host |

### Options beyond a filter

Lower the `level` and route the group to a **dashboard** instead of the alert queue; **aggregate** (alert once per host per day); add **context enrichment** (asset criticality, user role); or **replace** the rule with a more specific behaviour. Always **measure before and after**: alerts per day, precision, and recall on the attack set.

**Interactive:** From 400 to 3. One rule, 400 daily alarms. Three narrow filters — and after each, the question that matters: do we still catch the attack?

## Watch it done

Wanjiru groups the 400 alerts by root cause:

| Group | Count | Cause | Action |
|---|---|---|---|
| IT deployment agent | 310 | signed, fixed path, runs as `svc-deploy` | narrow filter: path + signer + parent |
| Server monitoring script | 60 | fixed path, read-only folder | narrow filter: path + signer |
| Analysts on the SOC jump host | 25 | legitimate interactive PowerShell | route to low-severity dashboard (do **not** exclude) |
| Other | 5 | mixed | keep — triage individually |

The measurement before and after is the whole argument — volume collapses while recall holds:

```text
                 alerts/day   recall (attack set)
before tuning       400            2/2
after tuning          7            2/2      <- noise gone, nothing missed
```

The narrow filter for the deployment agent excludes *only* the signed binary at its exact path, not all of IT's PowerShell:

```yaml
detection:
  selection:
    Image|endswith: '\powershell.exe'
    # ... the suspicious behaviour ...
  filter_deploy:
    ParentImage: 'C:\Program Files\KFL\deploy\agent.exe'
    User: 'svc-deploy'
    Signed: 'true'
  condition: selection and not filter_deploy
```

An attacker who is not `svc-deploy`, not running from that exact signed binary, does not benefit from the exclusion — that is what makes it narrow. She filters the first two groups this way, routes the jump-host group rather than excluding it (an attacker could land on the jump host too), and keeps the five. After: **7 alerts per day**, and both real incidents in the attack set still caught. The tuning note records each filter with its blind-spot assessment.

## Lab

1. Run the kit's noisy rule `SOC/S3/noisy/suspicious_powershell.yml` over `benign-2w.jsonl` and the attack set. Record **alerts per day** and **recall**:

```bash
lil-check sigma-test SOC/S3/noisy/suspicious_powershell.yml \
  --negative SOC/S3/benign-2w.jsonl --positive SOC/S3/attack-set.jsonl
# FP=5600 over 14 days (~400/day), recall 2/2 -- catches the attack, buries the analyst
```
2. **Group** the false positives; write a table of groups with counts, cause and owner.
3. **Tune** the rule with narrow, documented filters, and **route at least one group** (to a dashboard or aggregated alert) rather than excluding it.
4. **Re-measure**: alerts per day under 10, recall unchanged on the attack set.
5. Write `SOC/S3/m4/tuning-note.md`: before/after numbers, and each filter with its blind-spot assessment.
6. Run `lil-check soc-s3-m4`.

**Try it yourself:** take the worst filter in the table above — `CommandLine|contains: 'Program Files'` — and describe, in two lines, exactly how an attacker would evade a rule carrying that exclusion. (Hint: where could they drop a payload so that its command line contains that string?) Then state the narrow filter that removes the same noise without the hole.

## Common mistakes

- Excluding by a wide attribute — a username prefix, a whole team, a whole host. Attackers know exclusions exist and deliberately operate inside them; the exclusion becomes the attack path.
- Tuning without re-checking recall. Every filter you add can quietly drop a true positive; you must retest the attack set after tuning, not before.
- Excluding the noisy-but-legitimate interactive group instead of routing it. Analysts on a jump host are noise *and* a plausible attacker location — route and lower severity, do not go blind.
- Undocumented filters. A filter with no owner and no reason becomes permanent mystery logic nobody dares touch; document each with a blind-spot note and a review date.
- Judging success by alert count alone. Zero alerts with zero recall is not a win — the target is low volume *and* unchanged recall.

## Go deeper

Tuning is most of a detection engineer's actual day, and mature SOCs treat it as a measured, reviewed activity: noise-per-rule is tracked over time, filters are reviewed on a schedule, and every exclusion requires a written justification. The reason the discipline is so strict is adversarial — an attacker who learns your exclusions (and they can often infer them) will deliberately use the excluded path, account or host. A wide exclusion is therefore not just lazy; it is a documented hole in your coverage that the rule's own author drilled.

The routing option is underused and worth internalising. Not every noisy signal should be either an alert or nothing — a third path is to send it to a dashboard or an aggregated daily summary, where it is *visible* without interrupting triage. That lets you keep visibility of a plausible-but-usually-benign behaviour (interactive PowerShell on a jump host) without either crying wolf or going blind, which is exactly the balance the CEO-exclusion refusal below is protecting.

**Think it through:** a manager asks you to exclude the CEO's laptop from all detection rules "because he complains about the alerts". What do you do? *(Decline the blanket exclusion, politely and with a reason: the CEO's laptop is a high-value target — exactly the machine an attacker most wants — so it needs more monitoring, not none, and a blanket exclusion there is the single most valuable blind spot you could hand an attacker. Offer the real fix: identify which specific behaviours are generating his alerts, tune those narrowly, and route low-value noise to a dashboard so he is not interrupted while the laptop stays covered.)*

## Check yourself

1. Why is alert fatigue a security risk, not just an annoyance?
2. What makes a filter "narrow", and why is a wide one dangerous?
3. Why route a noisy-but-legitimate group instead of excluding it?
4. What must you always re-measure after tuning, and why?
5. A manager wants a whole host excluded from all rules. Why is that usually the wrong move?

**Answers.**
1. Because when most alerts are false, analysts stop paying attention and miss the real one hiding among them — noise hides signal.
2. A narrow filter pins a specific path plus signer and/or parent and/or a specific account; a wide one (a username prefix, a whole host) is dangerous because an attacker can operate inside it and never fire the rule.
3. Because routing keeps the behaviour visible (on a dashboard or daily summary) without interrupting triage, whereas excluding it creates a blind spot on a behaviour an attacker could also perform.
4. Recall on the attack set — because each filter can silently drop a true positive, so you must confirm you still catch the attack after tuning.
5. Because a whole-host exclusion is a complete blind spot on that machine, and a high-value host is exactly where an attacker wants to be; the fix is to tune the specific noisy behaviours, not to stop watching.

## Your variation

A manager asks you to exclude the CEO's laptop from all rules because he complains about alerts. Write the reply you would send — declining the blanket exclusion, saying why in terms of risk, and offering the specific alternative you would implement instead.

## Workplace note

Tuning is where a detection engineer spends most of their time, and how they tune is a direct measure of their judgement: narrow, documented filters with a blind-spot assessment, routing instead of silencing where a behaviour is plausibly malicious, and a flat refusal of blanket exclusions on high-value assets. An analyst who can take a rule from 400 noisy alerts to 7 real ones *without* losing recall — and explain every filter — is doing the core work of a world-class detection team.
