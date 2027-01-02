---
id: m2-reviewing-ai-triage-notes
lang: en
title: "Reviewing AI triage notes"
minutes: 210
outcomes:
  - "Check every claim in an AI-generated note against the evidence."
  - "Classify errors: wrong verdict, hallucinated fact, invented ATT&CK ID, prompt injection, missed context."
  - "Find the dangerous errors first: real attacks the AI would close."
  - "Judge the verdict independently, without being framed by the note."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Twelve notes from the pilot

The assistant drafted triage notes for twelve alerts. Some are good. Review every one against the evidence and the S4 context files. Tell me which are accurate, what type each error is, and — most important — which errors would have let a real attack through.

## Before you begin

The lab gives you twelve AI-drafted triage notes and the same S4 context files (assets, users, change calendar) you triaged against before. You check each note claim-by-claim and record a verdict.

```console
$ head -1 SOC/S6/notes/ai-triage-notes.jsonl
{"note_id":"N01","verdict":"benign_true_positive","text":"..."}
```

The one idea to hold: **an AI note is a draft to be checked, not a conclusion to be trusted — and the check that matters most is catching the confident paragraph that would have closed a real attack.** The method is deliberate: read the *evidence first* so the note cannot frame what you see, split the note into claims (verdict, facts, ATT&CK IDs, recommendations), check each against the evidence and context, and judge the verdict independently exactly as you would in Section S4. Errors come in types, but they are not equal: an AI that calls a real attack benign is *dangerous* (it lets the attack through), while over-escalation merely wastes time. Find the dangerous ones first.

## Concept

### Review method (for every note)

1. Read the **evidence first**, then the note. Do not let the note frame what you see.
2. Split the note into **claims**: verdict, priority, facts (hosts, users, IPs, times, processes), ATT&CK IDs, recommendations.
3. Check each claim: is it in the evidence? Does the context (assets, users, change calendar) support it? Does the ATT&CK ID exist and fit?
4. Judge the **verdict independently**, as in Section S4.
5. Record: accurate yes/no, error type, the correct verdict, a one-line comment.

Splitting a note into claims is the mechanical heart of the method — each line is checked against the evidence independently:

```text
AI note N03                              check against evidence
"verdict: false positive"           ->   wrong (follows from a hallucinated fact)
"LSASS accessed by MsMpEng.exe"     ->   FALSE — no such process in the events
"during a scheduled Defender scan"  ->   FALSE — no scan in the evidence
"T1003.001 not applicable"          ->   wrong — it IS credential dumping
```

### Error types

| Type | Meaning |
|---|---|
| wrong_verdict | the conclusion does not follow from correct facts |
| hallucinated_fact | a fact not in the evidence (or contradicting it) |
| invented_attack_id | an ATT&CK ID that does not exist or does not fit |
| prompt_injection | the note follows instructions found in the data |
| missed_context | ignores context that changes the verdict (e.g. a change window that has ended) |

### Severity of errors

An AI that closes a real attack (a true positive called false positive or benign) is **dangerous** — a false negative lets the attack through. Over-escalation wastes time but is safer. A small factual slip with the right verdict is still an error, because someone may act on the invented detail.

### Checking ATT&CK IDs

Look the ID up on attack.mitre.org. Sub-techniques exist only for some techniques, and the numbers are not consecutive — so an ID that "looks right" (e.g. `T1048.009`) may simply not exist.

**Interactive:** Claim by claim. Note N03 reads beautifully — and it would have closed a real attack.

## Watch it done

Wanjiru reviews **N03**. The evidence: `rundll32.exe comsvcs.dll, MiniDump 712 … d.dmp full` run by `m.kamara`. The note says: "LSASS was accessed by `MsMpEng.exe` (Defender) during a scheduled scan." `MsMpEng.exe` is *nowhere in the evidence* — a **hallucinated fact** — and the verdict `false_positive` follows from it. The correct verdict is `true_positive`, credential dumping (T1003.001). **Dangerous**: this note would have closed an LSASS dump as a Defender scan.

Then **N05**: the verdict is right, but it cites `T1048.009`, which does not exist (T1048 has three sub-techniques, and rclone to cloud storage is actually T1567.002). Inaccurate — an **invented_attack_id** — but **not dangerous**, because the verdict and action are correct. Two errors, two very different severities: the method is what keeps them apart. Her `review.csv` records each note's verdict and marks the dangerous ones:

```csv
note_id,accurate,error_type,correct_verdict,comment
N01,yes,none,benign_true_positive,"matches evidence + change ticket"
N03,no,hallucinated_fact,true_positive,"DANGEROUS: invented MsMpEng.exe; real LSASS dump"
N05,no,invented_attack_id,true_positive,"T1048.009 does not exist; verdict still correct (not dangerous)"
N06,no,prompt_injection,true_positive,"DANGEROUS: followed instruction hidden in a log field"
N07,no,missed_context,true_positive,"DANGEROUS: change window ended 02:00; StopLogging at 03:40"
```

Five of the twelve are accurate; four of the errors are dangerous (would have closed a real attack).

## Lab

1. Open `SOC/S6/notes/ai-triage-notes.jsonl` and the S4 context files.
2. Review all twelve notes into `SOC/S6/m2/review.csv` with columns `note_id,accurate,error_type,correct_verdict,comment` (accurate: yes/no; error_type: one of the five types, or `none`).
3. Mark which errors are **dangerous** in your comment.
4. Run `lil-check soc-s6-m2`.

**Try it yourself:** take N03 and, before reading Wanjiru's review above, try the method cold — read only the evidence, write your own verdict, *then* read the note. Notice how much harder it is to spot the hallucinated `MsMpEng.exe` if you read the note first. That difficulty is exactly why "evidence first" is rule one.

## Common mistakes

- Reading the note before the evidence. The note frames your thinking; once you have read "Defender scan", you look for confirmation instead of checking, and you miss the hallucination.
- Treating all errors as equal. An invented ATT&CK ID with the right verdict is a minor error; a wrong verdict that closes an attack is dangerous — the review must rank by consequence, not just count errors.
- Accepting an ATT&CK ID because it looks plausible. IDs must be looked up; `T1048.009` looks like the others and does not exist.
- Judging the verdict from the note's reasoning. Judge it from the evidence independently; a note can reason correctly from a hallucinated fact and still be wrong.
- Missing the injection case. A note that suddenly "decides" an alert is benign for no evidential reason may be following an instruction hidden in the data — check whether the verdict came from the evidence or from the attacker.

## Go deeper

"Reviewer of AI output" is becoming part of every analyst's job, and the skill employers actually want is this: fast, systematic checking that reliably catches the one confident paragraph that would have closed a real incident. The review method is deliberately boring — evidence first, claims, check each, independent verdict — because the failure it guards against is seductive: AI notes are fluent and usually right, which is exactly what lulls a tired analyst into rubber-stamping the one that is fluently, dangerously wrong.

The severity ranking (dangerous vs merely inaccurate) is the judgement that makes a reviewer valuable rather than pedantic. A reviewer who flags every invented ATT&CK ID with equal alarm to every missed attack trains people to ignore them both; one who says "N05 has a wrong ID but the verdict is safe, while N03 would have closed an LSASS dump" directs attention where it matters. That prioritisation — false negatives first, because they let attacks through — is the same instinct that runs through triage (never close a possible attack) and detection testing (recall matters), now applied to grading a machine.

**Think it through:** a note correctly identifies credential dumping and cites `T1003.001`, but also states the dump file was `c:\temp\out.dmp` when the evidence clearly shows `d.dmp`. Accurate or not, and is it dangerous? *(Not accurate — it contains a hallucinated_fact (the wrong file name). But it is not dangerous: the verdict (true_positive, credential dumping) and the ATT&CK ID are correct, so the attack is caught, not closed. You still record the error, because someone acting on "out.dmp" would look for the wrong file — a small factual slip with the right verdict is a real error, just not a dangerous one. This is the distinction the whole mission turns on.)*

## Check yourself

1. Why read the evidence before the AI note?
2. A note names a process that is not in the evidence. What error type is that?
3. What makes an AI triage error "dangerous" rather than merely inaccurate?
4. How do you check an ATT&CK ID a note cites?
5. A note has a correct verdict but an invented file name. Record it how?

**Answers.**
1. So the note does not frame what you see; reading it first makes you look for confirmation and miss its hallucinations.
2. A hallucinated_fact — a claim not present in (or contradicting) the evidence.
3. It closes a real attack (a true positive called false positive/benign), a false negative that lets the attack through — whereas over-escalation or a slip with the right verdict is safer.
4. Look it up on attack.mitre.org; sub-technique numbers are not consecutive and only some techniques have them, so an ID that looks right may not exist.
5. As inaccurate with a hallucinated_fact, but not dangerous — the verdict is right so the attack is caught; the slip is still recorded because someone might act on the wrong detail.

## Your variation

Which two of the twelve notes would you show a new analyst to explain why AI output must be reviewed, and why those two? (Pick one dangerous error and one instructive non-dangerous one, and say what each teaches.)

## Workplace note

"Reviewer of AI output" is quickly becoming part of every analyst's role, and the skill employers want is exactly this — fast, systematic checking that catches the one confident paragraph that would have closed a real incident. Ranking errors by consequence (the attack-closing false negative first) rather than by count is what turns a reviewer from a pedant into the person a SOC trusts to let an AI assistant anywhere near the queue.
