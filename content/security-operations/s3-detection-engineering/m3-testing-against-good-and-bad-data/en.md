---
id: m3-testing-against-good-and-bad-data
lang: en
title: "Testing against good and bad data"
minutes: 180
outcomes:
  - "Build labelled test sets: true-positive (attack) and true-negative (benign) events for each rule."
  - "Measure detections: true and false positives, false negatives, precision and recall."
  - "Find and fix rule bugs revealed by tests."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** "It works on my machine" is not a test

Last year someone deployed a rule that never fired: a typo in a field name. Another fired 30,000 times on day one. From now on every rule ships with test data that proves it catches the attack and ignores normal activity.

## Concept

**A detection test** runs a rule against:

- **True-positive samples**: events from the attack the rule targets (from S1/S2 data, OTRF datasets, or recorded attack simulations such as Atomic Red Team in a lab). The rule must match.
- **True-negative samples**: realistic benign events, including **near misses** (legitimate activity that looks similar: IT's signed PowerShell, a user who mistypes their password twice). The rule must not match.

**Measures** on a labelled dataset:

| | Rule fires | Rule silent |
|---|---|---|
| Attack event | true positive (TP) | false negative (FN) |
| Benign event | false positive (FP) | true negative (TN) |

- **Precision** = TP ÷ (TP + FP): of the alerts, how many are real?
- **Recall** = TP ÷ (TP + FN): of the attacks, how many did we catch?
- Also the **alert volume** per day on normal data: an analyst can only triage so many.

**Common rule bugs tests reveal**: wrong field names for the log source (`CommandLine` vs `ProcessCommandLine`), case sensitivity, path separators (`\` vs `/`), missing modifiers (`|contains` needed), logic errors (`or` instead of `and`), and assumptions about fields that are empty in your data.

**Running tests with the kit**

```bash
lil-check sigma-test SOC/S3/rules/office_spawns_interpreter.yml \
  --positive SOC/S3/tests/office_spawns_interpreter/positive.jsonl \
  --negative SOC/S3/tests/office_spawns_interpreter/negative.jsonl
```

It prints matches, TP/FP/FN/TN, precision and recall, and the events that were wrongly matched or missed.

**Visual:** the interactive "Confusion matrix" lets you adjust a rule's selection and watch the four cells, precision and recall change on a labelled dataset.

## Watch it done

Wanjiru's "new local admin" rule is tested: positive set (the S1 4732 event) matches; negative set (two weeks of normal 4732s) matches 46 times: IT adds new laptop users to local Administrators during setup. Precision 2%. She adds a filter (`SubjectUserName` in the IT provisioning service account, and only when the member is a domain account created that day) and retests: 1 TP, 0 FP on the test set. She commits the rule and both test files together.

## Lab

1. For each of your five rules, create `positive.jsonl` (at least 3 events from the S1/S2 datasets or the kit's labelled attack set) and `negative.jsonl` (at least 50 benign events including at least 3 near misses).
2. Run `lil-check sigma-test` for each rule. Record TP, FP, FN, TN, precision and recall in `SOC/S3/m3/results.md`.
3. Run every rule against the full two-week benign dataset `SOC/S3/benign-2w.jsonl` and record alerts per day.
4. Fix at least one bug the tests reveal, and describe it.
5. Run `lil-check soc-s3-m3`.

## Your variation

A rule has precision 95% and recall 20% on your labelled data. Explain what that means in practice and when that might still be acceptable.

## Check

Answer the questions in this Mission's check.

## Workplace note

Detection-as-code teams treat rules like software: unit tests with sample events, regression tests when rules or log formats change, and measured alert volumes before deployment. Being able to state a rule's precision and expected volume is what makes a detection engineer credible.
