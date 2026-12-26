---
id: m3-ai-test-generation
lang: en
title: "AI-assisted test generation"
minutes: 180
outcomes:
  - "Use AI to draft tests and test ideas faster."
  - "Verify AI-generated tests before trusting them."
  - "Avoid the traps of AI in testing."
kit: "lil-software-testing@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Patrick Koroma
**Subject:** Use AI to go faster — safely

AI can draft tests and suggest cases quickly. It also writes tests that pass but check nothing, invent APIs, or miss the real risks. Use an AI assistant to speed up your testing — and verify everything it produces before it enters our suite. You learned the mindset in AI for Everyone; apply it as a tester.

## Concept

AI assistants are good at **drafting**: boilerplate test structure, parametrised case tables from rules, test-data generation, explaining unfamiliar code, and suggesting cases you might have missed. They are dangerous when trusted blindly:

- **Tests that assert nothing** or assert the wrong thing (a test that always passes is worse than no test — false confidence).
- **Invented APIs / wrong framework usage** that looks plausible.
- **Missing the real risks** — AI covers the happy path and misses the nasty edges that matter.
- **Hallucinated requirements** — it tests what it guesses the code should do, not what it should.

Rules: **read and understand every generated test**; **run it and make it fail on purpose** (mutate the code) to prove it actually tests something; **check it against the real requirement/contract**, not the AI's guess; apply your own design techniques to fill the edges it missed; and **never paste secrets or proprietary code** into an assistant. AI drafts; you verify and own.

## Watch it done

Patrick asks an assistant for API tests for an endpoint. It produces a neat suite — but two tests assert `response is not None` (meaningless), one calls a method that does not exist, and it misses the authorization case entirely. He fixes the weak asserts to check real values, removes the invented call, and adds the auth test himself. Faster than from scratch — but every test now earns its place.

## Lab

1. Use an AI assistant (that you are allowed to use) to draft tests for one area (e.g. the fee rules or an endpoint). Keep your prompts.
2. Verify every generated test: read it, run it, and prove it fails when you break the code (mutation); fix weak/meaningless assertions; remove invented APIs; add the edges/auth cases it missed.
3. Write `AI-TESTS-NOTES.md`: what you asked, what was wrong with the AI's output, and what you changed. Commit the verified tests.

## Your variation

Ask the AI to suggest test *ideas* (not code) for a risky feature, then judge each: which are genuinely valuable, which are noise, which you had already covered — using AI as a brainstorming partner you filter.

## Workplace note

Teams expect testers to use AI and to be fully accountable for the result. The tester who makes AI drafts faster — then verifies each test actually tests something, covers the real risks, and matches the contract — gets the speed without the false confidence. Owning every test is the whole skill.
