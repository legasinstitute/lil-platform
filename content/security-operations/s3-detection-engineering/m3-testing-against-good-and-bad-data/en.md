---
id: m3-testing-against-good-and-bad-data
lang: en
title: "Testing against good and bad data"
minutes: 180
outcomes:
  - "Build labelled test sets: true-positive (attack) and true-negative (benign) events for each rule."
  - "Measure detections: true and false positives, false negatives, precision and recall."
  - "Find and fix rule bugs revealed by tests."
  - "Judge a rule by precision, recall and daily volume together, not by whether it fires."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** "It works on my machine" is not a test

Last year someone deployed a rule that never fired — a typo in a field name, undetected for months. Another fired 30,000 times on its first day and buried the queue. From now on, every rule ships with test data that proves two things: it catches the attack, and it ignores normal activity. No tests, no deployment.

## Before you begin

The lab reuses your five rules from Mission 2 and runs them with the kit's `lil-check sigma-test`, which evaluates a Sigma rule against labelled JSONL event files and reports the confusion matrix. You build the labelled sets from the S1/S2 data you already know.

```console
$ lil-check sigma-test SOC/S3/rules/office_spawns_interpreter.yml \
    --positive SOC/S3/tests/office_spawns_interpreter/positive.jsonl \
    --negative SOC/S3/tests/office_spawns_interpreter/negative.jsonl
TP=3 FP=0 FN=0 TN=52   precision=1.00 recall=1.00
```

The one idea to hold: **a detection you have not tested against both attack data and realistic normal data is not a detection — it is a hope.** Two failures dominate real SOCs: the rule that never fires (a field typo, a wrong log source) and the rule that fires constantly (too broad, no near-miss testing). Both are caught before deployment by the same discipline — a positive set the rule *must* match and a negative set, including near misses, it *must not* — measured as precision, recall and daily volume. Those three numbers, not the fact that a rule "works on the one event I tried", are what make a detection engineer credible.

## Concept

A **detection test** runs a rule against two labelled sets:

- **True-positive samples** — events from the attack the rule targets (from your S1/S2 data, public datasets like OTRF Security Datasets, or recorded attack simulations such as Atomic Red Team run in a lab). The rule **must** match these.
- **True-negative samples** — realistic benign events, and crucially **near misses**: legitimate activity that resembles the attack (IT's signed PowerShell; a user who fat-fingers their password twice). The rule **must not** match these.

### The confusion matrix

| | Rule fires | Rule silent |
|---|---|---|
| Attack event | true positive (TP) | false negative (FN) |
| Benign event | false positive (FP) | true negative (TN) |

- **Precision** = TP ÷ (TP + FP) — of the alerts, how many are real?
- **Recall** = TP ÷ (TP + FN) — of the attacks, how many did we catch?
- **Daily volume** — how many alerts the rule produces on normal data; an analyst can only triage so many, so a high-recall rule that fires 500 times a day is still unusable.

### Bugs tests reveal

| Bug | Symptom |
|---|---|
| Wrong field name for the source (`CommandLine` vs `ProcessCommandLine`) | never matches positives |
| Case sensitivity | matches some, misses others |
| Path separator (`\` vs `/`) | misses on the real data |
| Missing modifier (`|contains` needed) | exact-match misses |
| `or` where `and` was meant | matches far too much |
| Assuming a field that is empty in your data | silently never matches |

### Running tests with the kit

```bash
lil-check sigma-test SOC/S3/rules/<rule>.yml \
  --positive SOC/S3/tests/<rule>/positive.jsonl \
  --negative SOC/S3/tests/<rule>/negative.jsonl
```

It prints the four counts, precision and recall, and lists the events wrongly matched or missed so you can fix the rule.

**Interactive:** The confusion matrix, live. 1,000 events, 10 of them attacks. Edit the rule and watch the four cells move — tighten it and FP falls but FN may rise.

## Watch it done

Wanjiru tests her "new local admin" rule. The positive set (the S1 4732 event) matches — good. But the negative set (two weeks of normal 4732s) matches **46 times**: IT adds new laptop users to local Administrators during setup. Precision is 2% — the rule is almost all noise.

```text
TP=1 FP=46 FN=0 TN=210   precision=0.02 recall=1.00
```

She adds a narrow filter — the member must be a *domain* account created that same day, and the actor must not be the IT provisioning service account — and retests: `TP=1 FP=0 FN=0`. Precision 1.0, recall unchanged. She commits the rule and both test files together, so the next engineer inherits the proof, not just the rule.

A positive sample is just the attack event the rule must match — one JSON line per event:

```json
{"EventID":1,"Image":"C:\\Windows\\System32\\cmd.exe","ParentImage":"...\\EXCEL.EXE","CommandLine":"cmd /c powershell -enc ..."}
```

A near-miss negative is the legitimate look-alike the rule must *not* match — here IT's signed deployment agent launching PowerShell from its own path. Run the test and read the four cells and the two ratios before you trust the rule.

## Lab

1. For each of your five rules, create `positive.jsonl` (**at least 3** events from the S1/S2 datasets or the kit's labelled attack set) and `negative.jsonl` (**at least 50** benign events including **at least 3 near misses**).
2. Run `lil-check sigma-test` for each rule. Record TP, FP, FN, TN, precision and recall in `SOC/S3/m3/results.md`.
3. Run every rule against the full two-week benign dataset `SOC/S3/benign-2w.jsonl` and record **alerts per day**.
4. Fix **at least one bug** the tests reveal and describe it (before/after).
5. Run `lil-check soc-s3-m3`.

**Try it yourself:** take one of your rules and deliberately break it — change one field name to something that does not exist in the data (e.g. `CommandLine` → `Cmd_Line`). Run the test. Confirm it now reports `TP=0` on a positive set it passed a moment ago, and write the one-line lesson about why a rule that "looks right" can silently never fire.

## Common mistakes

- A negative set with no near misses. Fifty obviously-unrelated events prove nothing; the near miss (legitimate activity that resembles the attack) is what exposes an over-broad rule.
- Declaring success on recall alone. `recall=1.0` with `precision=0.02` is a rule that catches the attack *and* 46 false alarms — unusable until tuned.
- Testing on one event. One passing positive hides case, path and field bugs that a handful of varied positives would catch.
- Not measuring daily volume. A rule can be precise on the tiny test set and still fire hundreds of times on two weeks of real traffic; you must measure on `benign-2w.jsonl`.
- Committing the rule without its tests. The tests are the proof; separated from the rule, the next change can silently break it with nothing to catch the regression.

## Go deeper

This is the heart of **detection-as-code**: a rule is software, so it gets unit tests (sample events), regression tests (rerun when the rule or the log format changes), and a measured alert volume before anything reaches production. The precision/recall trade-off is the same one you will meet in any classification problem — tightening a rule to kill false positives usually costs you some recall, and the right balance depends on the rule's role. A high-precision, lower-recall rule is a fine *alerting* rule (few false alarms, you act on every hit); a high-recall, lower-precision rule may belong on a *hunting dashboard* rather than the alert queue.

The near-miss is the single most valuable idea here. Attackers deliberately make their activity resemble legitimate admin work — that is what "living off the land" means — so a negative set built only from unrelated noise will happily pass a rule that an attacker walks straight through. Building negatives that *look like the attack but are benign* is what forces your rule to draw the real line.

**Think it through:** a rule scores precision 0.95 and recall 0.20 on your labelled data. Is it a bad rule? *(Not necessarily. It means its alerts are almost always real (0.95 precision) but it catches only a fifth of the attacks (0.20 recall) — so it is a good high-confidence alerting rule that you pair with broader detections or hunting to cover the other 80%. The verdict depends on the rule's job: as the only detection for a technique it is dangerous; as one precise signal among several it is valuable.)*

## Check yourself

1. What does precision answer, and what does recall answer?
2. What is a near-miss negative sample, and why does it matter more than an unrelated one?
3. A rule never fires on its positive samples. What kind of bug is that most likely, and why do tests catch it?
4. Why must you measure alert volume on two weeks of benign data, not just precision on the test set?
5. A rule has precision 0.95 and recall 0.20. When is that acceptable?

**Answers.**
1. Precision: of the alerts, how many were real attacks (TP/(TP+FP)). Recall: of the attacks, how many we caught (TP/(TP+FN)).
2. Benign activity that closely resembles the attack; it matters more because it is what exposes an over-broad rule — unrelated events almost any rule will correctly ignore.
3. A field-name, case, path-separator or log-source bug — the rule is evaluated but matches nothing; tests catch it because the positive set should match and does not, flagging the rule before deployment.
4. Because a rule can be precise on a handful of test events yet fire hundreds of times on real traffic; only the two-week volume shows whether an analyst could actually triage it.
5. When it is a high-confidence alerting rule used alongside broader detections or hunting — its alerts are trustworthy, and the low recall is covered by other controls rather than left as the only detection.

## Your variation

A rule has precision 95% and recall 20% on your labelled data. In four sentences, explain what that means in practice for the analyst who receives its alerts, and describe one situation where shipping it anyway is the right call.

## Workplace note

Detection-as-code teams treat rules exactly like application code — unit tests with sample events, regression tests when rules or log schemas change, and a measured alert volume before deployment. Being able to state a rule's precision, recall and expected daily volume, and to show the tests that prove them, is what separates a detection engineer a world-class SOC trusts from someone who "thinks the rule works".
