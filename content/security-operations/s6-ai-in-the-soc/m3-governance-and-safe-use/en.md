---
id: m3-governance-and-safe-use
lang: en
title: "Governance and safe use of AI in the SOC"
minutes: 150
outcomes:
  - "Apply the NIST AI RMF functions to an AI tool in a SOC."
  - "Write a practical AI use policy for analysts."
  - "Decide where humans must stay in the loop."
  - "Recognise excessive agency and constrain what an AI tool may do by itself."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Rules before rollout

The pilot showed both value and risk. Before the assistant goes to all analysts, write the SOC's AI use policy — one page people will actually read, covering what tools, what data, who decides, and how we handle untrusted input. A policy nobody reads protects nobody.

## Before you begin

This mission has you write a short, practical policy grounded in a recognised framework. No dataset — the deliverable is a document, mapped to the NIST AI Risk Management Framework.

```console
$ head -3 SOC/S6/m3/README.md
# Write ai-use-policy.md: Purpose, Approved tools, Data rules,
# Human review, Untrusted input, Logging & accountability, Exceptions.
# Map each section to an AI RMF function.
```

The one idea to hold: **AI governance in a SOC comes down to a short policy that answers four questions — what tools, what data, who decides, and how we handle untrusted input — with a human accountable at every irreversible step.** The NIST AI RMF gives the frame (Govern, Map, Measure, Manage), but the policy must be one page analysts actually follow: approved tools only, minimum tokenised data and never secrets or TLP:RED, a named human approving every close and every containment, log content treated as untrusted, and tight limits on any tool that can *act* (excessive agency). The test of the policy is not completeness for its own sake — it is whether, on a busy night, an analyst knows exactly where the AI may draft and where a person must decide.

## Concept

### NIST AI Risk Management Framework (AI RMF 1.0, January 2023)

Four functions: **Govern** (policies, roles, accountability), **Map** (context and intended use), **Measure** (test and track performance and risks), **Manage** (act on the risks). NIST's Generative AI Profile (AI 600-1, July 2024) applies it to generative AI.

### Applied to a SOC assistant

- **Govern** — an owner, an approved-tools list, this policy, training.
- **Map** — what it is used for (draft notes, query help) and *not* for (final decisions on closing or containment).
- **Measure** — review a sample of notes every week; track error rates by type (Mission 2), especially dangerous errors.
- **Manage** — change prompts, add context sources, restrict uses, or stop using it if dangerous errors continue.

### Policy essentials

- **Approved tools** only, with contracts covering data use and retention.
- **Data rules** — minimum data; tokens for personal data; never passwords, keys or secrets; never TLP:RED; TLP:AMBER only in tools approved for it.
- **Human review** — a human decides every close, every containment, every external message. AI output is a draft.
- **Untrusted input** — log content is data, not instructions; suspected prompt injection is reported as a security finding.
- **Excessive agency** — an assistant that can *act* (disable accounts, close tickets) needs strict limits and approval steps.
- **Logging and accountability** — prompts and outputs used in decisions are kept with the case; the analyst who accepts output owns it.
- **Exceptions** — who can approve them, and how they are recorded.

**Interactive:** The human in the loop. Where may the assistant draft, and where must a person decide? Draw the line before the first mistake, not after it.

## Watch it done

Wanjiru drafts the data rules in plain sentences anyone can follow: "Use tokens for names, emails and internal IPs. Never paste passwords, keys or session tokens. TLP:RED never; TLP:AMBER only in the tenant-hosted assistant." Then the human-review rule: "The assistant may draft. A named analyst approves every close and every containment, and the case records that the note was AI-drafted." Each rule is one sentence, in the imperative, so that a tired analyst at 3 a.m. can apply it without interpretation — which is the only kind of policy that actually governs behaviour. The human-in-the-loop line is a two-column table anyone can apply:

```text
AI may DRAFT                         a HUMAN must DECIDE
- summarise an alert or log          - close a ticket
- suggest a query                    - isolate/contain a host
- explain a command                  - send an external message (customer/regulator)
- draft a triage note or report      - anything irreversible or consequential
```

And each policy section maps to an AI RMF function, so the policy connects to the wider risk programme:

```text
Approved tools      -> Govern    Human review      -> Manage
Data rules          -> Map       Untrusted input   -> Manage
Weekly note review  -> Measure   Logging/accountab. -> Govern
```

## Lab

1. Write `SOC/S6/m3/ai-use-policy.md` with sections **Purpose, Approved tools, Data rules, Human review, Untrusted input, Logging and accountability, Exceptions** (one to two pages).
2. Map each section to the AI RMF function it supports, in one line at its end.
3. Run `lil-check soc-s6-m3`.

**Try it yourself:** write the Human-review section as a single table with two columns — "AI may draft" and "a human must decide" — and place five SOC actions into it (summarise an alert, suggest a query, close a ticket, isolate a host, send a customer a breach notice). The line you draw between the columns *is* your policy's core; if you cannot place an action confidently, that is the ambiguity to resolve before rollout.

## Common mistakes

- A policy too long to read. A ten-page document nobody opens governs nothing; one page of imperative sentences does — brevity is a safety feature here.
- Leaving "who decides" vague. "AI output should be reviewed" is a wish; "a named analyst approves every close and containment" is a rule someone can be held to.
- No rule for untrusted input. Without a line making log content data-not-instructions and injection a reportable finding, the Mission 1 attack has no home in the policy.
- Ignoring excessive agency. A tool that can disable accounts or close tickets by itself is a different risk class from one that only drafts text; the policy must constrain action, not just output.
- Forgetting accountability. If no one "owns" an accepted AI output, a bad decision has no author; the analyst who accepts the draft owns it, and the case records that it was AI-drafted.

## Go deeper

The AI RMF's four functions map cleanly onto what a SOC already does for any tool, which is why it is a good frame rather than bureaucratic overhead: Govern is the policy and owner, Map is deciding what the tool is and is not for, Measure is the weekly sampling of notes (the Mission 2 review, run continuously), and Manage is acting on what you measure — including stopping use if dangerous errors persist. A policy that names these functions connects the analysts' day-to-day rules to the organisation's risk management, which is exactly what an auditor or a board wants to see.

Excessive agency is the risk that grows fastest as tools gain the ability to *act*. A drafting assistant that is wrong produces a bad paragraph a human catches; an agentic assistant that is wrong and is allowed to disable accounts or close tickets produces a bad *action* that may be live before anyone reviews it. That is why the human-in-the-loop line is drawn at irreversible or consequential actions — close, contain, communicate externally — and why any automation of those needs strict, narrow, measured limits rather than a general grant of autonomy, a theme the next mission's proof puts to the test.

**Think it through:** the vendor offers a feature that lets the assistant close false positives automatically. Do you allow it, and under what conditions? *(Only very cautiously, if at all, and never as a blanket grant. Conditions: restrict it to narrow, well-understood alert classes with a measured, very low dangerous-error rate; keep a sampling review of its auto-closes; maintain a full audit trail and a fast rollback; and never allow it for high-severity rules or anything where a missed true positive is costly. The default answer is no for anything consequential — auto-closing is exactly where a confident AI error becomes a silently-closed real attack, so the bar for allowing it is high and the scope tiny.)*

## Check yourself

1. What are the four NIST AI RMF functions?
2. Under KFL's policy, who decides to close an alert?
3. Why must a policy address untrusted input explicitly?
4. What risk does an AI tool that can disable accounts by itself raise?
5. Why is a short policy safer than a long one here?

**Answers.**
1. Govern, Map, Measure, Manage (AI RMF 1.0).
2. A named human analyst — AI output is a draft, and a person approves every close and every containment.
3. Because attackers control log fields, so without a rule that log content is data-not-instructions and that suspected injection is a reportable finding, the tool can be steered by the very data it analyses.
4. Excessive agency — a wrong *action* (not just a wrong paragraph) that may be live before anyone reviews it, so it needs strict limits and approval steps.
5. Because a policy only governs behaviour if analysts actually read and apply it; a one-page set of imperative rules is usable on a busy night, while a long document is ignored and protects no one.

## Your variation

The vendor offers a feature that lets the assistant close false positives automatically. Write the conditions under which you would allow it, if at all — and state plainly where you would never allow it.

## Workplace note

Organisations are writing AI policies now, and security teams are being asked to help; a short, practical policy you wrote yourself — grounded in the AI RMF, with a clear human-in-the-loop line and an excessive-agency rule — is a strong talking point in interviews for SOC and GRC roles. The mark of a good one is simple: on a busy night, an analyst knows exactly where the AI may draft and where a person must decide.
