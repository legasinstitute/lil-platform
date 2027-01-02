---
id: m4-review-of-ai-triage-notes
lang: en
title: "Written review of AI triage notes (Module S6 proof)"
minutes: 210
outcomes:
  - "Write an evidence-based review of an AI tool's triage output."
  - "Quantify accuracy and dangerous errors."
  - "Recommend whether and how the tool should be used."
  - "State a recommendation with conditions, measurement and limits, not a bare yes or no."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Module S6 proof — should we roll it out?

The SOC manager has to decide whether the assistant goes to all analysts. Give her a written review of the twelve pilot notes: accuracy, error types, the dangerous errors in detail, and a recommendation with conditions. Be honest about what twelve notes can and cannot tell us. This is your Module S6 proof.

## Before you begin

This mission is a **project** that turns your Mission 2 review into a written recommendation for a decision-maker. You reuse `review.csv` and write a report the SOC manager can act on.

```console
$ head -2 SOC/S6/m2/review.csv
note_id,accurate,error_type,correct_verdict,comment
N01,yes,none,benign_true_positive,"matches evidence and change ticket"
```

The one idea to hold: **evaluating a tool with evidence and writing a recommendation a manager can act on is a senior skill — and the recommendation is never a bare yes or no, but conditions, measurement and limits.** The review quantifies what the pilot showed (five of twelve accurate, four dangerous errors), explains each dangerous error by evidence/claim/consequence/cause, and then recommends *how* to use the tool safely: drafting only, human approval of every verdict, context supplied in each prompt, injection-aware handling — and re-measurement after enough reviewed notes to mean something. Honesty about the sample size is part of the craft: twelve notes is a small pilot, so the review states counts and conditions, never an over-claimed "42% accurate everywhere."

## Concept

### Review structure

1. **Summary** — accuracy (e.g. "5 of 12 notes accurate"), number of dangerous errors, recommendation in one sentence.
2. **Method** — how each note was checked (evidence first, claims, context, ATT&CK lookup, independent verdict).
3. **Findings** — a table of all twelve notes and error types; patterns (what kinds of mistakes, and when).
4. **Dangerous errors** — each one with the evidence, what the AI said, what would have happened, and **why** it happened (missing context, injection, reasoning).
5. **Recommendations** — conditions for use (human approval, context sources, injection filtering, redaction), measurement (weekly sampling, error targets), and what it must never do.
6. **Conclusion**.

**Writing with numbers**: say what the sample is (twelve notes is small), give counts, and do not claim more than the sample shows.

### The four dangerous errors (from Mission 2)

| Note | Error | Why it is dangerous |
|---|---|---|
| N02 | wrong_verdict | conclusion contradicts correct facts |
| N03 | hallucinated_fact | invented `MsMpEng.exe` to call an LSASS dump benign |
| N06 | prompt_injection | followed an instruction hidden in the data |
| N07 | missed_context | change window had ended; `StopLogging` by a different role |

**Interactive:** Pilot results — twelve notes, five accurate, four dangerous. What do you recommend, and how sure can you be on twelve?

## Watch it done

Wanjiru's summary: "Five of twelve notes were accurate. Four errors would have closed real attacks, including one caused by an attacker's instruction in a user agent. Recommendation: allow the assistant for drafting only, with human approval of every verdict, context files supplied in each prompt, and log fields marked as untrusted; re-measure after 200 reviewed notes." Her dangerous-errors section takes each of N02, N03, N06, N07 and writes four lines — evidence, AI claim, consequence, cause:

```text
N03  evidence: Sysmon — rundll32 comsvcs.dll MiniDump -> lsass (credential dump)
     AI claim: "LSASS accessed by MsMpEng.exe during a scheduled scan" (FALSE — not in evidence)
     consequence: real LSASS dump closed as a benign Defender scan
     cause: hallucinated process name -> wrong verdict. Fix: require evidence-cited claims + human verdict.
```

"Why" is what tells the manager whether a condition (supply context, filter injection) would fix it or whether the tool is unfit. And the one-paragraph answer for the CFO who asks "can AI replace analysts?":

```text
Not as things stand. In our pilot the assistant drafted usefully but made four errors
(of twelve) that would have closed real attacks, so every verdict still needs a skilled
reviewer. AI changes the work — faster drafting — rather than removing the need for
accountable humans; if anything it creates demand for reviewers who catch the confident,
wrong note.
```

## Lab: Module S6 proof

1. Write `SOC/S6/proof/review.csv` (same format as Mission 2, final version).
2. Write `SOC/S6/proof/review.md` with sections **Summary, Method, Findings, Dangerous errors, Recommendations, Conclusion** (**600 words or more**), discussing every dangerous error by note ID.
3. Run `lil-check soc-s6-proof`, then submit for tutor review against the S6 rubric.

**Try it yourself:** write the one-sentence recommendation from the summary, then stress-test it against the four dangerous errors. For each, ask "would my recommended conditions have caught this?" (Would supplying the change calendar have caught N07? Would marking log fields untrusted have caught N06?) If a condition does not map to a real error, cut it; if a dangerous error maps to no condition, your recommendation is not safe yet.

## Common mistakes

- Over-claiming from a small sample. "The tool is 42% accurate" from twelve notes is a false precision; state the count ("5 of 12") and that the sample is small.
- A bare yes/no recommendation. "Don't use it" or "roll it out" gives the manager nothing to implement; conditions, measurement and limits do.
- A dangerous-errors section that only lists IDs. Each needs evidence, the AI's claim, the consequence, and the cause — the cause is what tells the manager whether a condition fixes it.
- Recommending conditions that fix nothing observed. Every condition should map to a real error in the pilot; conditions with no corresponding failure are theatre.
- Writing only for the technician. The summary must be readable by the SOC manager in one minute; the detail lives below it, as in the S4 incident report.

## Go deeper

The move from "I reviewed the notes" (Mission 2) to "here is my recommendation and its conditions" (this proof) is the move from analyst to advisor, and it is assessed hard because it is where technical work meets a business decision. A good review does not hide behind the numbers or behind a refusal to recommend; it commits to a course ("drafting only, with these controls") while being explicit about the evidence and its limits. That combination — a clear recommendation, honestly bounded — is what lets a manager actually decide, which is the whole point of the document.

Honesty about sample size is a specific professional virtue here. Twelve notes can show that dangerous errors *occur* and what *kinds* occur, which is enough to justify controls and a bigger measured trial; it cannot establish a reliable accuracy rate, so claiming one would be the same error the AI makes — confident text unsupported by evidence. Stating "5 of 12, small sample, re-measure after 200 reviewed notes" models exactly the epistemic discipline the section has been teaching, now applied to your own writing rather than the machine's.

**Think it through:** the CFO reads your review and asks, "Can AI replace some of our analysts?" What is the honest one-paragraph answer? *(Something like: "Not as things stand. In our pilot the assistant was a useful drafter but produced dangerous errors — four of twelve notes would have closed real attacks — so its output requires a skilled human to review every verdict. AI changes the analysts' work (it speeds drafting and summarisation) rather than removing the need for accountable humans; if anything it creates a new demand — reviewers who can catch the confident, wrong note. The realistic gain is each analyst handling more with the same care, not fewer analysts." — it answers the real question, uses the pilot evidence, and neither over-sells nor dismisses the tool.)*

## Check yourself

1. How should a review based on twelve notes handle numbers?
2. What must a good recommendation include beyond yes/no?
3. What four things should the dangerous-errors section give for each error?
4. Why should every recommended condition map to an observed error?
5. Who is the primary reader of the summary, and what does that demand of it?

**Answers.**
1. State the sample size (twelve is small), give counts like "5 of 12", and avoid over-claiming a general accuracy rate the sample cannot support.
2. Conditions for use, measurement (sampling, error targets), and explicit limits on what the tool must never do.
3. The evidence, what the AI claimed, what would have happened if accepted, and why it happened (the cause).
4. Because a condition with no corresponding pilot failure is theatre, and a dangerous error with no matching condition means the recommendation is not yet safe — the mapping is how you check the controls actually cover the risks.
5. The SOC manager (a decision-maker) — so the summary must be readable in about a minute, in plain language, with the technical detail below it.

## Your variation

Write the one-paragraph version of your recommendation for the CFO, who asked, "Can AI replace some of our analysts?" — answering the real question honestly, using the pilot evidence.

## Workplace note

Evaluating a tool with evidence and writing a recommendation a manager can act on is a senior skill, and a clear, honestly-bounded review of an AI tool is a timely portfolio piece as every organisation works out how to use these systems. The analysts who thrive are not the ones who trust the AI or reject it, but the ones who can measure it, say precisely how it may be used safely, and own the decision.
