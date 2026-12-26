---
id: m2-capstone-defend
lang: en
title: "Capstone part 2: present and defend your network"
minutes: 240
outcomes:
  - "Present a technical design to managers and to engineers."
  - "Answer hard questions with evidence, including \"I do not know\"."
  - "Diagnose a surprise fault live."
  - "Plan your next professional steps."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Defend it

Half an hour. The operations manager wants to know what she gets for her money. Two engineers want to find the weak point. And at minute twenty I will break something.

## Concept

### Two audiences, one network

| Manager | Engineer |
|---|---|
| What risk is gone? What remains? | Why this and not that? |
| What does it cost to run? | What happens when X fails? |
| What do you need from me? | Show me |

Begin with the result, not with the history: "KFL's sites now survive any single link failure in about four seconds, guests cannot reach anything of ours, and a stolen laptop is locked out within a minute. Three risks remain." After that, everyone listens to the details.

### A structure that works

1. The problem in one sentence, with its cost. (1 min)
2. The network on one diagram. (2 min)
3. Three decisions, each with the option you rejected and why. (6 min)
4. Proof: the acceptance test running live, and one failure. (6 min)
5. What remains: risks, limits, next steps with cost. (3 min)
6. Questions. (12 min)

### Being asked what you do not know

"I do not know. I would find out by testing Y, and I expect Z because of W." This is a strong answer. Inventing one is the only way to fail a good interview.

### Diagnosing in public

Say your method aloud. Define, split, test. Keep your health check ready. You are not marked on speed alone. You are marked on whether each step made sense.

## Watch it done

Aminata plays an engineer's question and a weak and a strong answer:

> **Q:** Why OSPF and not static routes? You have three sites.
>
> **Weak:** OSPF is best practice.
>
> **Strong:** With three sites, static routes would be simpler, and I began with them. When the far end of a link failed, traffic was lost until someone acted. I measured it. With OSPF the repair took four seconds, with nobody involved. The price is more to understand, and a new attack surface, which I closed with passive interfaces and authentication. Below three sites, or with a single link, I would stay static.

"The strong answer contains a measurement, a cost and a limit," she says. "Learn that shape."

## Lab

**1. Prepare the evidence pack**, at most ten pages: summary page, diagram, three decision records, acceptance results, failure table, remaining risks with cost to close each.

**2. Prepare ten hard questions** with answers in the strong shape. Include: What did you not test? What breaks first if traffic grows ten times? Which part would you do differently? What is your single largest security weakness? How would you move the live network to this design without stopping the business?

**3. Rehearse twice**: once for a person who is not technical, and once for a technical one. Record it. Remove every sentence that serves neither.

**4. Defend it** in front of your tutor and at least one other learner. During the defence, someone else plants a fault from the cards of week 9. Diagnose it aloud, and finish with the health check.

**5. Write the reflection**, one page: the hardest hour, the belief you had in week 1 that turned out to be wrong, and one thing you now see differently.

**6. Plan the next twelve months.** Choose a direction (network engineering, cloud, security, site reliability). Name one certification with its reason, such as CCNA, or none, with your reason. Name one open-source project to contribute to, and three organisations in your region where this portfolio is relevant. Write the first message to one of them.

## Common mistakes

- Twenty minutes on addressing and one on results.
- Slides full of configuration. Show the network running.
- Hiding the weakness that everyone in the room has already seen.
- Defending a decision out of pride. "You are right, that would be better, and here is what it would take to change" wins respect.

## Go deeper

Read one classic design argument in full before your defence: Saltzer, Reed and Clark, "End-to-End Arguments in System Design" (1984). It is short, and it explains a choice that you made many times in this course: what belongs in the network, and what belongs at its ends. Then look at your own design and find one function that sits in the wrong place. Mentioning that in the defence, unasked, is the mark of an engineer.

**Think it through:** the manager asks: "If I give you half the money, what do you remove?" Prepare this. Your order of removal shows what you truly believe is important.

## Check yourself

1. Give your three-sentence summary without looking at your notes.
2. What is the shape of a strong answer?

**Answers.** 1: result, proof, remaining risk. 2: a measurement, a cost and a limit.

## Your variation

Write the project as a public article for other engineers in West Africa. Teaching it is the best test of whether you understand it, and a good way to be found.

## Workplace note

You arrived able to plug in a cable. You can now design, build, protect, test, repair and explain a network, and you have the evidence. Welcome to the profession.
