---
id: m3-governance-and-safe-use
lang: en
title: "Governance and safe use of AI in the SOC"
minutes: 150
outcomes:
  - "Apply the NIST AI RMF functions to an AI tool in a SOC."
  - "Write a practical AI use policy for analysts."
  - "Decide where humans must stay in the loop."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Rules before rollout

The pilot showed both value and risk. Before the assistant goes to all analysts, write the SOC's AI use policy: one page people will actually read, covering what tools, what data, who decides, and how we handle untrusted input.

## Concept

**NIST AI Risk Management Framework (AI RMF 1.0, January 2023)** has four functions: **Govern** (policies, roles, accountability), **Map** (context and intended use), **Measure** (test and track performance and risks), **Manage** (act on the risks). NIST's Generative AI Profile (AI 600-1, July 2024) applies it to generative AI.

**Applied to a SOC assistant**

- Govern: an owner, an approved-tools list, this policy, training.
- Map: what it is used for (draft notes, query help) and not for (final decisions on closing or containment).
- Measure: review a sample of notes every week; track error rates by type (Mission 2), especially dangerous errors.
- Manage: change prompts, add context sources, restrict uses, or stop using it if dangerous errors continue.

**Policy essentials**

- **Approved tools** only, with contracts covering data use and retention.
- **Data rules**: minimum data; tokens for personal data; never passwords, keys or secrets; never TLP:RED; TLP:AMBER only in tools approved for it.
- **Human review**: a human decides every close, every containment, every external message. AI output is a draft.
- **Untrusted input**: log content is data, not instructions; suspected prompt injection is reported as a security finding.
- **Excessive agency**: an assistant that can act (disable accounts, close tickets) needs strict limits and approval steps.
- **Logging and accountability**: prompts and outputs used in decisions are kept with the case; the analyst who accepts output owns it.
- **Exceptions**: who can approve them, and how they are recorded.

**Interactive:** The human in the loop. Where may the assistant draft, and where does a person have to decide? Draw the line before the first mistake.

## Watch it done

Wanjiru drafts the data rules in plain sentences: "Use tokens for names, emails and internal IPs. Never paste passwords, keys or session tokens. TLP:RED never; TLP:AMBER only in the tenant-hosted assistant." Then the human-review rule: "The assistant may draft. A named analyst approves every close and every containment, and the case records that the note was AI-drafted."

## Lab

1. Write `SOC/S6/m3/ai-use-policy.md` with sections Purpose, Approved tools, Data rules, Human review, Untrusted input, Logging and accountability, Exceptions (one to two pages).
2. Map each section to the AI RMF function it supports, in one line at its end.
3. Run `lil-check soc-s6-m3`.

## Your variation

The vendor offers a feature that lets the assistant close false positives automatically. Write the conditions under which you would allow it, if at all.

## Check

Answer the questions in this Mission's check.

## Workplace note

Organisations are writing AI policies now, and security teams are asked to help. A short, practical policy you wrote yourself is a strong talking point in interviews for SOC and GRC roles.
