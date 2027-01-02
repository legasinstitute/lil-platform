---
id: m5-live-defence
lang: en
title: "Live defence (20 minutes)"
minutes: 240
outcomes:
  - "Present an investigation clearly in a fixed time."
  - "Defend findings with evidence under questioning."
  - "Admit uncertainty and limits honestly."
  - "Prepare a run of show and anticipated questions with evidence pointers."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** The panel

Two tutors will play the CISO and an external incident-response lead. You have 20 minutes: 10 to present, 10 for questions. They will push on your evidence, your scope, your detections and your recommendations. This is the last 20% of the capstone, and it is the closest thing in the course to a real interview.

## Before you begin

This mission is preparation and rehearsal. You assemble your report, briefing, timeline, rules and queries into a presentation you can give in ten minutes and defend in ten, and you prepare the questions you expect.

```console
$ ls SOC/CAP/   # everything you will present from
m1/  m2/  rules/  m3/  report/  defence/
```

The one idea to hold: **a live defence is won by clarity, by having the evidence one query away, and by honesty about what you do not know — not by knowing everything.** Ten minutes is enough to tell the story, the impact and the recommendations, and no more; the detail lives in answers, not the presentation. When the panel says "show me the evidence for that step," the strong response is the log line found in under a minute, which is why your queries must be ready to run, not described. And the question designed to catch you out — "what if your clock assumption is wrong?", "why is this host out of scope?" — is answered best by the analyst who separates observed from assessed and says "I don't know, here is how I would find out" rather than bluffing. Preparation is the whole game.

## How the defence works

- **Format**: online video call, camera on, screen sharing. 10 minutes presentation, 10 minutes questions. Recorded for moderation (with your consent).
- **Bring**: your report, briefing, timeline, rules and queries, ready to show.
- **Panel questions** will include: show the evidence for a step; why is this host in or out of scope; what would have caught this earlier; what if your timeline's clock assumption is wrong; what would you do differently.

### Rubric (20% of the capstone)

| Criterion | Excellent | Weight |
|---|---|---|
| Clarity | the story is clear in 10 minutes, for a mixed audience | 20 |
| Evidence | every challenged claim is shown in the logs within a minute | 30 |
| Judgement | sound reasons for scope, severity and recommendations | 25 |
| Honesty | separates observed from assessed; admits unknowns | 15 |
| Professionalism | calm, concise, respects time | 10 |

Preparation is assessed by `lil-check soc-cap-m5`; the defence itself by the panel.

## Concept

### The 10-minute presentation

Tell the *story*, not every log line: how the attacker got in, what they did, the impact, and your top recommendations — in that order, for a mixed audience (a CISO and a technical IR lead). Leave detail for the questions. A workable shape:

| Minutes | Content |
|---|---|
| 0–1 | one-sentence summary: what happened, impact, whether it is over |
| 1–4 | the attack story, stage by stage, on your timeline |
| 4–6 | scope and impact (measured) |
| 6–8 | detections written and what the hunt found |
| 8–10 | top recommendations and their owners |

### Prepare the questions, with evidence pointers

For every claim you make, know the query that shows it. Prepare at least a dozen likely questions, each paired with the exact evidence you would pull up:

```text
Q: Show me the attacker became root on the portal.    -> query: sudo -exec line in sysmon.jsonl
Q: Why is nbo-jump01 out of scope?                    -> only authorised CHG-xxxx logons; show them
Q: What if the web log is actually UTC, not +0300?    -> cross-source event proving the offset
```

Your `defence-prep.md` pairs every likely question with the exact evidence you will pull up — so "show me" is answered in seconds, not minutes:

```text
Q: prove they became root on the portal?   -> sysmon: sudo ... -exec /bin/bash  (run live)
Q: why is <static-server> out of scope?    -> only authorised activity; show the logs
Q: what if the web log isn't UTC+3?        -> the one connection Zeek + web both logged
Q: what would have caught this earlier?     -> the cloud GetObject rule (no alert fired)
```

### Answer honestly

"Show me the evidence" → the log line, fast. An unknown → "I don't know; here is how I would find out." A challenge to an assumption → show *why* you made it (the cross-source event that proved the clock), or concede and say what would change. Honesty is a scored criterion, not a weakness.

## Watch it done

The method, not your slides. Wanjiru rehearses a defence of a past case with a timer. Her presentation is a story, not a log dump: she names the entry, the escalation, the movement, the exfiltration and the persistence in four minutes on her timeline, then spends the rest on measured impact and three recommendations with owners. She has a `queries.md` open in a second window; when a mock panellist says "prove the database server was reached," she runs one query and the line is on screen in thirty seconds. Asked "what if your clock offset is wrong?", she shows the single connection that two sources both logged, proving the +3 offset — and when asked something she genuinely did not investigate, she says so and describes exactly which log she would pull to answer it. Calm, concise, evidence a query away: that is what the rubric rewards.

## Lab

1. Write `SOC/CAP/defence/defence-prep.md`: a minute-by-minute run of show for the 10-minute presentation, and **at least 12 questions** you expect (one per line, ending with `?`), each with the evidence you will show.
2. Rehearse with a timer at least twice.
3. Run `lil-check soc-cap-m5`, then book your defence slot on the course page.

**Try it yourself:** hand your `defence-prep.md` question list to a classmate and have them ask you five of the questions at random, timing how long it takes you to get the evidence on screen. Anything over a minute is a query you need open and ready *before* the defence — because in the real thing, fumbling for a log line is what turns a confident finding into a doubtful one in the panel's eyes.

## Common mistakes

- Reading the report aloud. Ten minutes is for the *story*; reading the full report wastes the time and buries the narrative the panel needs to follow.
- Describing evidence instead of showing it. "Trust me, it's in the logs" loses the Evidence criterion (the heaviest one); have the query ready and run it.
- Bluffing an unknown. A confident wrong answer is worse than "I don't know; here is how I'd find out" — honesty is scored, and the panel can usually tell.
- Presenting assessed steps as observed. Under questioning this unravels fast; say which steps you saw and which you inferred, and defend the inference.
- No rehearsal. A first-time run almost always overruns ten minutes; without a timed rehearsal you will either be cut off mid-story or skip the recommendations.

## Go deeper

Explaining an incident under questioning is very close to what interviews for SOC and incident-response roles actually feel like — a panel probing your evidence, your judgement and your honesty in real time — which is why the defence is weighted and why it is the best rehearsal the course offers for the job market. The skills it rewards are not extra polish on top of the investigation; they are the investigation made *communicable and defensible*, which is the form in which technical work actually affects decisions.

The honesty criterion is the one candidates most often misunderstand, treating "I don't know" as a failure to be hidden. The opposite is true: a panel of experienced responders knows that no investigation is complete, and they are testing whether you can tell the edge of your knowledge from the middle of it. An analyst who confidently over-claims is dangerous (their reports cannot be trusted); one who says "observed up to here, assessed beyond, and this specific thing I did not investigate — here is how I would" is exactly who you want running an incident. Preparation lets you be honest *and* impressive: you cannot pre-know every answer, but you can pre-know where your evidence is and how you would close each gap.

**Think it through:** a panellist asks "what would you do differently?" — a question with no single right answer. How do you handle it well? *(Answer it as genuine reflection, not defensiveness or false modesty. Name one or two concrete, evidenced things: e.g. "I would have pulled CloudTrail earlier — I focused on the on-prem chain and the cloud download sat undetected longer than it needed to," or "my first scope missed the persistence on the second host until the hunt; next time I'd run the key-reuse hunt before declaring scope closed." Each should tie to something in your actual investigation and show you learned from it. The panel is testing self-awareness and growth — a thoughtful, specific answer scores on Judgement and Honesty, while "nothing, it went perfectly" fails both.)*

## Check yourself

1. What should a 10-minute presentation cover, and what should it leave for questions?
2. What is the best answer to "show me the evidence"?
3. When asked something you do not know, what do you do?
4. Why is honesty a scored criterion rather than a weakness?
5. Why rehearse with a timer at least twice?

**Answers.**
1. The story, impact and recommendations for a mixed audience; it leaves individual log lines and deep detail for the question period.
2. The actual log line, found and shown in under a minute — which means having the query ready to run, not describing the evidence.
3. Say so plainly and explain how you would find out (which log you would pull) — never bluff a confident answer.
4. Because experienced responders know no investigation is complete and are testing whether you can tell the edge of your knowledge from its middle; over-claiming makes your reports untrustworthy, so honesty is a core professional skill.
5. Because a first run almost always overruns ten minutes; timed rehearsal ensures you tell the whole story and still reach the recommendations without being cut off.

## Your variation

Write your run of show (minute by minute) and pick the three panel questions you think are hardest to answer about *your* investigation. For each, write the one-sentence answer and name the exact evidence you would show.

## Workplace note

Explaining an incident under questioning is what interviews for SOC and incident-response roles feel like, so the capstone defence is a direct rehearsal for them. The analyst who tells a clear story, has every challenged claim a query away, and marks the edge of their own knowledge honestly is showing a panel — and a future employer — exactly the composure and rigour a world-class team needs when a real incident is on the line.
