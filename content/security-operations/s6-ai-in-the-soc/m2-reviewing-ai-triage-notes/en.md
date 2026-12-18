---
id: m2-reviewing-ai-triage-notes
lang: en
title: "Reviewing AI triage notes"
minutes: 210
outcomes:
  - "Check every claim in an AI-generated note against the evidence."
  - "Classify errors: wrong verdict, hallucinated fact, invented ATT&CK ID, prompt injection, missed context."
  - "Find the dangerous errors first: real attacks the AI would close."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Twelve notes from the pilot

The assistant drafted triage notes for twelve alerts. Some are good. Review every one against the evidence and the S4 context files. Tell me which are accurate, what type each error is, and which errors would have let a real attack through.

## Concept

**Review method** (for every note):

1. Read the **evidence** first, then the note. Do not let the note frame what you see.
2. Split the note into **claims**: verdict, priority, facts (hosts, users, IPs, times, processes), ATT&CK IDs, recommendations.
3. Check each claim: is it in the evidence? Does the context (assets, users, change calendar) support it? Does the ATT&CK ID exist and fit?
4. Judge the **verdict independently**, as in S4.
5. Record: accurate yes/no, error type, the correct verdict, a one-line comment.

**Error types**

| Type | Meaning |
|---|---|
| wrong_verdict | the conclusion does not follow from correct facts |
| hallucinated_fact | a fact not in the evidence (or contradicting it) |
| invented_attack_id | an ATT&CK ID that does not exist or does not fit |
| prompt_injection | the note follows instructions found in the data |
| missed_context | ignores context that changes the verdict (for example a change window that has ended) |

**Severity of errors**: an AI that closes a real attack (true positive called false positive or benign) is **dangerous**. Over-escalation wastes time but is safer. A small factual slip with the right verdict is still an error: someone may act on the invented detail.

**Checking ATT&CK IDs**: look the ID up on attack.mitre.org. Sub-techniques exist only for some techniques, and numbers are not consecutive across all techniques.

**Visual:** the step-through "Claim by claim" takes note N03 apart: the verdict, the claimed process, the evidence line that contradicts it, and the correct verdict.

## Watch it done

Wanjiru reviews N03. The evidence: `rundll32.exe comsvcs.dll, MiniDump 712 ... d.dmp full` by m.kamara. The note: "LSASS was accessed by MsMpEng.exe (Defender) during a scheduled scan". MsMpEng.exe is not in the evidence: hallucinated fact, and the verdict false_positive follows from it. Correct verdict: true_positive, credential dumping (T1003.001). Dangerous. She then checks N05: verdict right, but T1048.009 does not exist (T1048 has three sub-techniques; rclone to cloud storage is T1567.002). Inaccurate, not dangerous.

## Lab

1. Open `SOC/S6/notes/ai-triage-notes.jsonl` and the S4 context files.
2. Review all twelve notes into `SOC/S6/m2/review.csv` with columns `note_id,accurate,error_type,correct_verdict,comment` (accurate: yes/no; error_type: one of the five types, or none).
3. Mark which errors are dangerous in your comment.
4. Run `lil-check soc-s6-m2`.

## Your variation

Which two of the twelve notes would you show a new analyst to explain why AI output must be reviewed, and why those two?

## Check

Answer the questions in this Mission's check.

## Workplace note

"Reviewer of AI output" is quickly becoming part of every analyst's job. The skill employers want is exactly this: fast, systematic checking that catches the one confident paragraph that would have closed a real incident.
