---
id: m1-approach-choice
lang: en
title: "Choosing the approach: prompt, RAG, or fine-tune"
minutes: 150
outcomes:
  - "Compare prompting, RAG and fine-tuning."
  - "Match each to the problem it solves."
  - "Avoid fine-tuning when it's the wrong tool."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Pick the right approach, not the hyped one

Teams waste months fine-tuning when a better prompt or RAG would have done it. Learn what each approach actually solves, and build a decision guide you can apply to real KFL problems.

## Concept

Three ways to shape model behaviour: **prompting** (change instructions/examples — fast, free, first resort; fixes format, tone, simple behaviour); **RAG** (inject knowledge at answer time — the right tool when the model needs *facts* it doesn't have, like KFL's policies, and facts change); **fine-tuning** (train the model's weights on examples — the right tool for a *consistent style, format or narrow skill* that prompting can't reliably achieve, and when you have enough good examples and traffic to justify it). Fine-tuning does *not* reliably teach new facts (that's RAG) and is costly to do and maintain. The rule: try prompting, then RAG, and reach for fine-tuning only when you've proven the cheaper options can't meet a measured bar.

## Watch it done

Fatima lists KFL's AI needs: answer policy questions (→ RAG, facts change), reply in KFL's house tone every time (→ possibly fine-tune, a consistent style), categorise tickets into fixed classes (→ prompting or a small classifier). She shows a case where a team fine-tuned to add facts and it hallucinated anyway. 'Fine-tuning is not a knowledge transplant,' she says.

## Lab

1. For 4-5 real KFL AI needs, decide the right approach (prompt / RAG / fine-tune) and justify each.
2. Explain what fine-tuning can and cannot do (style/skill yes, new facts no).
3. Build a one-page decision guide (a flowchart or checklist).
4. Commit the guide with your worked examples.

## Your variation

Add a cost-and-maintenance column: for each approach, what does it cost to build and to keep working as things change?

## Workplace note

The engineer who matches approach to problem saves the company months and money. Reaching for fine-tuning by default — because it sounds advanced — is one of the most expensive mistakes in applied AI.
