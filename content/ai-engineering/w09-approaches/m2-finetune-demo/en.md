---
id: m2-finetune-demo
lang: en
title: "Fine-tune a small model for a narrow task"
minutes: 180
outcomes:
  - "Prepare a fine-tuning dataset."
  - "Fine-tune a small model (LoRA) for style/format."
  - "Evaluate it against a prompted baseline."
kit: "lil-ai-engineering@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatima Sesay
**Subject:** Do a real, small fine-tune

Do a genuine (small) fine-tune so the concept is concrete: take a narrow task where consistency matters — e.g. always formatting a support reply in KFL's exact template — build a dataset, fine-tune a small model with LoRA, and prove with your eval whether it beat a good prompt.

## Concept

Fine-tuning in practice for a small team means **parameter-efficient** methods (LoRA/PEFT): you train a small set of extra weights, not the whole model — cheap enough to do on modest hardware. The real work is the **dataset**: dozens to hundreds of clean input→ideal-output examples for the narrow task. You fine-tune, then — and this is the point — **evaluate against a well-prompted baseline on your golden set**. Often a good prompt wins; sometimes fine-tuning gives more consistent format/style. Either way you now *know*, instead of assuming.

## Watch it done

Fatima builds 120 examples of support replies in KFL's exact format, fine-tunes a small model with LoRA, and runs both it and a strong prompt through the format-consistency eval. The fine-tune is more consistent on format; the prompt is cheaper and nearly as good. She documents the trade-off. 'Now I can advise with evidence, not fashion,' she says.

## Lab

1. Pick a narrow task where consistency matters (format/style) and build a small clean dataset for it.
2. Fine-tune a small open model with LoRA/PEFT (modest hardware is fine).
3. Evaluate the fine-tuned model against a well-prompted baseline on your golden/format eval.
4. Report which won and the trade-offs; commit dataset, training code and results.

## Your variation

Note what would make fine-tuning clearly worth it here (volume, strictness of format, cost of errors) — the conditions that justify the extra complexity.

## Workplace note

Having actually fine-tuned a model — and measured it against a prompt — means you can advise on fine-tuning from experience, not hype. That evidence-based judgement is rare and valuable.
