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
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Defend it

Half an hour. The operations manager wants to know what she gets for her money. Two engineers want to find the weak point. And at minute twenty, I will break something.

## Before you begin

This is the final lesson. You need your week-11 build, its `accept.sh`, and the `health.sh` from week 9 — live evidence beats slides. Have the lab up so you can run a test in front of the room.

```console
$ cd ~/lil/net/capstone
$ bash accept.sh | tail -1
42 tests, 0 failed
```

The one idea to hold: **lead with the result, and make every answer a measurement, a cost and a limit.** A defence is not a tour of what you built in the order you built it; it is the outcome first ("single link failures now heal in about four seconds, guests reach nothing of ours, a stolen laptop is locked out within a minute — three risks remain"), then proof, then the risks you already know. For the engineers' hard questions, the strong shape is always the same: a number you measured, the cost you paid, and the limit where your choice stops being right. "I don't know — I'd test Y and expect Z because W" is a strong answer; inventing one is the only way to fail a good interview.

## Concept

### Two audiences, one network

| Manager asks | Engineer asks |
|---|---|
| What risk is gone? What remains? | Why this and not that? |
| What does it cost to run? | What happens when X fails? |
| What do you need from me? | Show me |

Begin with the result, not the history:

```text
KFL's sites now survive any single link failure in about four seconds.
Guests cannot reach anything of ours. A stolen laptop is locked out within a minute.
Three risks remain, and here is what each would cost to close.
```

After that opening, everyone in the room listens to the details.

### A structure that works

```text
1. The problem in one sentence, with its cost.            (1 min)
2. The network on one diagram.                            (2 min)
3. Three decisions, each with the option you rejected.    (6 min)
4. Proof: the acceptance test live, and one failure.      (6 min)
5. What remains: risks, limits, next steps with cost.     (3 min)
6. Questions.                                             (12 min)
```

### The shape of a strong answer

```text
MEASUREMENT  "I measured the static-route failover at up to a full second of loss."
COST         "OSPF costs more to understand and adds an attack surface."
LIMIT        "Below three sites, or on a single link, I would stay with static routes."
```

### Being asked what you do not know

"I do not know. I would find out by testing Y, and I expect Z because of W." That is a strong answer; inventing one is the only way to fail a good interview.

### Diagnosing in public

Say your method aloud — define, split, test — and keep the health check ready. You are marked not on speed but on whether each step made sense.

## Watch it done

Aminata plays an engineer's question with a weak and a strong answer:

```text
Q: Why OSPF and not static routes? You have three sites.
Weak:   OSPF is best practice.
Strong: With three sites static routes are simpler, and I began there. When the far end
        of a link failed, traffic was lost until someone acted - I measured it. With OSPF
        the repair took four seconds, with nobody involved. The price is more to learn and
        a new attack surface, which I closed with passive interfaces and authentication.
        Below three sites, or on a single link, I would stay static.
```

"The strong answer has a measurement, a cost and a limit," she says. "Learn that shape."

## Lab

### Part A. Prepare the evidence

1. **Build an evidence pack**, at most ten pages, laid out so a reviewer finds anything in seconds:

```text
evidence/
  00-summary.md          result, proof, remaining risk (the 3 sentences)
  01-diagram.png         the whole network on one page
  02-decisions.md        three decision records
  03-acceptance.txt      accept.sh output, dated
  04-failures.md         failure table: event, expected, measured, recovery time
  05-risks.md            remaining risks, each with cost to close
```

2. **Write the three decision records** in one shape, so a reader can compare them:

```text
Context:   three sites, links fail a few times a year
Options:   (a) static routes  (b) OSPF  (c) BGP
Decision:  OSPF, area 0, passive user interfaces, authenticated links
Because:   measured 4 s unattended repair vs up to 1 s loss per event, static
Costs:     more to learn; an attack surface, closed with passive + auth
Revisit:   if we drop below 3 sites or to a single link
```

### Part B. Prepare the hard questions

3. **Write ten hard questions** with answers in the strong shape. Include at least these five:

```text
- What did you NOT test?
- What breaks first if traffic grows ten times?
- Which part would you do differently?
- What is your single largest security weakness?
- How would you migrate the live network to this design without stopping the business?
```

4. **Prepare the budget-cut answer.** The manager will ask "if I halve the money, what do you remove?" — your order of removal reveals what you truly value:

```text
remove first:  the second NAT gateway (accept: one zone loses egress on failure)
then:          anycast DNS (accept: failover within a client timeout, not instant)
never:         default-deny segmentation, backups, monitoring
```

### Part C. Rehearse, defend, reflect, plan

5. **Rehearse twice** — once for a non-technical listener, once for a technical one — and record it, then cut every sentence that serves neither:

```console
$ # rehearse with a timer; keep it under the 30-minute budget
$ date; # ... present ...; date
```

6. **Defend it** before your tutor and another learner. At minute twenty someone plants a fault from week 9's cards; diagnose it aloud and finish by running `health.sh`. **Try it yourself:** before the defence, predict which of your own components a reviewer will attack first, and prepare that answer in the measurement/cost/limit shape.
7. **Write a one-page reflection:** the hardest hour, a week-1 belief that turned out wrong, and one thing you now see differently.
8. **Plan the next twelve months:** a direction (network, cloud, security, SRE); one certification with its reason, such as CCNA, or none with your reason; one open-source project to contribute to; and three regional organisations where this portfolio fits — then write the first message to one of them.

## Common mistakes

- Twenty minutes on addressing and one on results.
- Slides full of configuration — show the network *running*.
- Hiding the weakness everyone in the room has already seen.
- Defending a decision out of pride. "You are right, that would be better, and here is what changing it would take" wins respect.

## Go deeper

Read one classic before your defence: Saltzer, Reed and Clark, "End-to-End Arguments in System Design" (1984) — short, and it explains a choice you made many times in this course: what belongs *in* the network and what belongs at its *ends*. Then find one function in your own design that sits in the wrong place; mentioning it unasked in the defence is the mark of an engineer.

**Think it through:** the manager asks "if I give you half the money, what do you remove?" Prepare this. Your order of removal is a truer statement of your priorities than any slide.

## Check yourself

1. Give your three-sentence summary without looking at your notes.
2. What is the shape of a strong answer?
3. An engineer finds a weakness you already knew about. What is the winning response?
4. You are asked a question you genuinely cannot answer. What do you say?
5. At minute twenty a fault is planted. Before you touch anything, what do you do first?

**Answers.**
1. Result, proof, remaining risk — e.g. "single link failures heal in ~4 s; guests reach nothing internal; a stolen laptop is out within a minute; three risks remain."
2. A measurement, a cost, and a limit (where the choice stops being the right one).
3. Name it first and own it: "yes — that is my largest weakness; closing it would cost X; here is why I accepted it for now." Hiding a weakness the room has seen loses more than the weakness itself.
4. "I don't know. I would find out by testing Y, and I expect Z because of W." A method and an honest boundary beat an invented answer every time.
5. State your method aloud and define the problem (who/what/since when/what still works) before any change — the same split-the-path discipline, now performed in public.

## Your variation

Write the project as a public article for engineers in West Africa. Teaching it is the best test of whether you understand it — and a good way to be found by the organisations in your twelve-month plan.

## Workplace note

You arrived able to plug in a cable. You can now design, build, protect, test, repair and explain a network — and you have the evidence to prove it. Put the diagram, the acceptance result and the recovery times where a reviewer sees them in thirty seconds. Welcome to the profession.
