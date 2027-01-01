---
id: m2-capstone-defend
lang: en
title: "Capstone, part 2: present and defend the server you built"
minutes: 300
outcomes:
  - "Present a server build and its operations to a mixed technical and leadership audience."
  - "Defend the decisions behind access, storage, backups, recovery and hardening."
  - "State the server's honest limits and residual risk without hiding them."
  - "Answer hard questions about failure and recovery the way the owner of a production server must."
  - "Write a one-page summary a manager can read and a runbook an engineer can act on."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** Own the server in front of the room

You built it (part 1). Now stand in front of KFL's engineering lead and a manager who does not know Linux, walk them through it, and defend your choices when they push. I want the walkthrough, the decisions and why, how it is monitored and recovered, the honest limits, and a roadmap — then you field the hard questions. The technical work only becomes trusted when you can explain it and stand behind it.

## Before you begin

You need your capstone build from part 1: the build folder, `accept.sh` green, and the runbook. This is one sitting to prepare the summary and rehearse, and one to present and be questioned (find a colleague, a friend, or record yourself and watch it back). The skill here is not new commands; it is judgement and plain speech about technical work, which is what turns a good build into a trusted one.

```console
$ mkdir -p ~/lil/linux/w11/capstone && cd ~/lil/linux/w11/capstone; echo "in the capstone folder"
in the capstone folder
```

## Concept

### Administration includes standing behind your work

A server nobody can explain is a server nobody trusts, and a server you cannot defend is one you probably do not fully understand. The last skill of the course is the one that makes all the others count: explaining what you built, in plain words, to people who will rely on it — and answering honestly when they find the soft spots. You are not selling. You are giving people what they need to trust the thing with the company's money on it.

A good defence has four parts, and leaves out nothing uncomfortable:

1. **The walkthrough.** What the server is and does, how it is built (reproducible, from code), and how it runs day to day. Short, concrete, no jargon you do not explain.
2. **The decisions, and why.** The handful of choices that matter — the access model, the storage layout, the backup and recovery design, the hardening — each with the reason and the alternative you rejected. A decision without a reason is a decision you will not be able to defend.
3. **The reliability and security story.** How you know it works: the tested recovery time, the hardening score, what the monitoring would catch. Evidence, not adjectives.
4. **The honest limits.** What it does not yet do, where the single points of failure are, what you would add with more time or budget (redundancy, high availability, a second site), and a roadmap. The engineer who names their own server's weaknesses is the one you believe about its strengths.

### Two audiences in one room

The manager wants to know: can we rely on it, what happens when it breaks, what does it cost, what is the risk. The engineer wants to know: why this and not that, show me the recovery, where is the weak point. You serve both by leading with the plain-language answer and having the technical detail ready underneath for when the engineer pulls on it. Never talk down to either; never drown either in the other's language.

### Defending is not winning

When someone finds a weakness, the goal is not to argue it away. It is to show you already knew, had weighed it, and made a defensible call — or to say "that is a real gap; here is where it sits on my roadmap." A defence you win by hiding a risk is one you lose the day the risk arrives.

## Watch it done

"I will show you the whole thing in ninety seconds," says Sorie to the room, "then we go as deep as you like." He puts one page on the screen: what the server does, the tested 78-minute recovery, the one diagram. "Access is by key only, each person their own, because a shared root login means no one can tell who did what, and one leaked password ends everything. Data is on its own volume so a full disk cannot take the service down and so I can grow it without a rebuild. Backups go to an append-only store off the server, so even an attacker who becomes root here cannot destroy them — I tested the restore on Tuesday, seventy-eight minutes. The biggest risk? It is one machine. If the hardware dies, seventy-eight minutes is my recovery, and for a shop that is acceptable today; a second machine is the first line of the roadmap when the budget allows." The engineer asks how he would recover from a half-deleted database at noon. Sorie does not reach for a keyboard; he talks through it calmly: declare it, stop writes, restore the last good dump to a copy, verify, swap. "Rehearsed. It is in the runbook." Clear, confident, and honest about the one machine. That is the owner.

## Lab

### Prepare (sitting 1)

## Project 1: the one-page summary

Write the one page a manager can read in two minutes and an engineer can trust. It is the thing you put on the screen first and leave up; the detail lives in the runbook and the build folder. Use this as your template and fill it with your own server's truth.

Save this as `SUMMARY.md`:

```text
# KFL shop server — at a glance

**What it is:** the shop's production server — website, application and database —
built from code and operated to a written standard (`accept.sh`, all green).

**Can we rely on it?** Yes, within stated limits. Tested recovery: 78 minutes from
total loss. Security baseline met and monitored daily.

## The decisions that matter
| Decision | Why | Alternative rejected |
|---|---|---|
| SSH by key only, each person their own, no root | one leaked password cannot end us; we can tell who did what | shared password login (no accountability) |
| data on its own LVM volume | a full disk cannot kill the service; grow without rebuild | everything on the root disk |
| backups append-only, off the server | an attacker with root here still cannot destroy them | backups on the same box |
| app as its own user, sandboxed service | a flaw in the app cannot become root on the box | run it as root (fast, dangerous) |

## How we know it works
- Recovery rehearsed end to end: **78 minutes**, written in the runbook.
- Hardening baseline applied; the watchman reports any change to accounts, ports or key files daily.

## Honest limits and roadmap
- **It is one machine.** Single point of failure; recovery is 78 min, acceptable for the shop today.
- Roadmap: (1) a standby machine and practised failover; (2) off-site backup copy; (3) staging rebuild before every change.
```

```console
$ test -f SUMMARY.md && wc -l SUMMARY.md && echo "one-page summary ready"
23 SUMMARY.md
one-page summary ready
```

### The questions they will ask (sitting 1)

## Project 2: the defence bank

Prepare for the hard questions. For each, write not a script but **what your answer must show** — the evidence or reasoning you will reach for. Then rehearse them out loud; a defence you have only thought is not one you can give under pressure.

Save this as `DEFENCE.md`:

```text
# Defence bank — the questions, and what my answer must SHOW

1. "The database is half-deleted at noon. Walk me through it."
   -> calm: declare, stop writes, restore last good dump to a copy, verify, swap. Point to the runbook. Give the number.
2. "Where is the single biggest risk?"
   -> name it first, do not be led to it: one machine. Then the recovery time and the roadmap. Owning it is the answer.
3. "Why key-only SSH? Passwords are simpler for the team."
   -> one leaked/guessed password vs a key that is never transmitted; plus accountability; plus faillock for what must stay password.
4. "Prove the backups actually work."
   -> not "they run" — the TESTED restore, the 78 minutes, the checksum match. A backup you have not restored is a hope.
5. "A new engineer joins Monday. Can they run this without you?"
   -> the runbook: operate, recover, extend. The build folder. accept.sh. Nothing in my head only.
6. "Something changed on the server last night. How would you know?"
   -> the watchman report; auditd on the key files; and that changes are made in code then applied, so drift shows up.
7. "This is over-built for a shop / under-built for real scale."
   -> meet it honestly: matched to today's risk and budget; the roadmap is where scale and redundancy live.
```

```console
$ test -f DEFENCE.md && echo "defence bank ready; now rehearse each question aloud"
defence bank ready; now rehearse each question aloud
```

### Present and defend (sitting 2)

Deliver it to a real person, or record it and watch it back. Ninety seconds on the summary, then go as deep as they push, using the build folder, the runbook and `accept.sh` as your evidence. Hand in, with your capstone: `SUMMARY.md`, `DEFENCE.md`, and a short `REFLECTION.md` — what a question exposed that you had not fully thought through, and what you changed or added to the roadmap because of it. The reflection is the point: the defence is not a performance, it is the last pass of review on your own work, done out loud.

## Solution

There is no single right presentation, but a strong one is recognisable, and a weak one fails in the same few ways every time. A strong defence:

- **Leads with the plain answer**, then has the depth ready. "Can we rely on it? Yes, within these limits" — before any command or config.
- **Gives reasons, not adjectives.** Not "it is very secure" but "root login is off and each person has their own key, so a single leaked password cannot get in and we can always tell who did what." Every claim has a because.
- **Names its own weaknesses first.** The single machine, the 78-minute (not 78-second) recovery, the one thing still on the roadmap. The room trusts the person who volunteers the gap.
- **Reaches for evidence under pressure**, not for volume. The tested recovery number, the `accept.sh` score, the runbook section — not "trust me, it is fine."
- **Separates a weighed trade-off from a real gap.** "I chose X over Y because…" is a defence; "that is a genuine gap, it is item two on the roadmap" is also a defence. Pretending a gap is not there is the only failure.

**Compare with yours.** Record your defence and watch it back with one question: would a careful manager, and a sharp engineer, both walk out trusting this server *and* trusting you? Where they would not, it is almost always because a claim lacked a reason, or a weakness was hidden rather than owned. Fix those two things and you can defend anything you actually built.

## Hand in

```console
$ printf '%s\n' '# Capstone defence' '' '- SUMMARY.md — one page for a mixed audience' '- DEFENCE.md — the hard questions and what each answer must show' '- REFLECTION.md — what the questioning exposed, and what I changed' '' 'Presented and defended on: ____' > DEFENCE-README.md
$ for f in SUMMARY.md DEFENCE.md DEFENCE-README.md; do test -f "$f" && echo "have $f"; done
have SUMMARY.md
have DEFENCE.md
have DEFENCE-README.md
```

Add `REFLECTION.md` after you present. With part 1, this completes the capstone — and the course. You have built a production-grade server and stood behind it. That is the job.

## Common mistakes

| You see | Why | Do |
|---|---|---|
| the room glazes over | you led with config, not the plain answer | one page first: what it is, can we rely on it, the limits |
| "it's very secure / very reliable" | adjectives with no evidence | replace every adjective with a because and a number |
| you argue a weakness away | you think defending means winning | name the weakness first; show it is weighed or on the roadmap |
| you reach for the keyboard under a hard question | you are proving you can type | talk through the plan calmly; the runbook is the proof you rehearsed |
| the manager cannot follow / the engineer is bored | you pitched to one audience | plain answer on top, technical depth underneath, ready when pulled |
| no honest limits | you think gaps lose the room | unnamed gaps lose it later; named gaps win it now |

## Go deeper

**The architecture review.** What you did in miniature is what serious teams do before a system goes live: a review where engineers try to find the failure modes and the owner defends the design. Reading about "design docs" and "architecture decision records" (ADRs), you will recognise your decisions-and-why table as an ADR.

**The blameless postmortem.** The sibling of the defence is the write-up after something breaks: what happened, why, and what changes — without blame, so people tell the truth. The same honesty you practised about limits is what makes a postmortem useful instead of a search for someone to punish.

**Communicating risk to non-engineers.** Whole careers turn on being the engineer who can tell a manager what a risk actually means for the business, in their language, without lying by simplification. It is rare and valuable. You just practised it.

## Check yourself

1. What are the four parts of a good defence?
2. Why lead with the plain-language answer before the technical detail?
3. What turns a claim like "it is secure" into a defensible one?
4. Why name your server's weaknesses yourself, first?
5. What is the difference between defending a trade-off and hiding a gap?
6. Under a hard question about recovery, what should you reach for?
7. What is the point of the reflection you hand in?

**Answers.** 1: the walkthrough; the decisions and why; the reliability and security story (evidence); the honest limits and roadmap (concept). 2: the room has two audiences; the plain answer serves both, with depth ready underneath (concept). 3: a reason (a "because") and evidence — a number, a test — not an adjective (solution). 4: the person who volunteers the gap is the one the room trusts about the strengths (concept, solution). 5: a weighed trade-off with a reason is a defence; pretending a gap is not there is the one real failure (solution). 6: the rehearsed plan and the evidence — the tested recovery number, the runbook — not the keyboard or volume (watch it done, common mistakes). 7: it is the last pass of review on your own work, done out loud; the questioning exposes what to fix or add (lab).

Six or more right: you are done. Fewer: re-read the part in brackets.

## Your variation

- **Easy.** Add an eighth question to your `DEFENCE.md` that you are afraid of, and answer it. The one you least want to be asked is the one to rehearse most.
- **Medium.** Cut your `SUMMARY.md` to half a page without losing anything that matters. Concision is respect for the reader's time, and a test of whether you know what matters.
- **Hard.** Present the same server twice: three minutes for the manager (money, risk, recovery), three for the engineer (design, failure modes, evidence). Making the same truth land for two audiences is the whole skill.

## Quick reference

| I want | Way |
|---|---|
| the thing on screen first | `SUMMARY.md` — one page, plain answer on top |
| to not be caught out | `DEFENCE.md` — rehearse each answer aloud |
| evidence under pressure | the tested recovery number, `accept.sh` score, the runbook section |
| to handle a found gap | name it, place it on the roadmap; do not argue it away |
| to improve next time | `REFLECTION.md` — what a question exposed |

## Workplace note

Early in a career it feels as if the work is the building, and the talking about it is a tax. It is the other way around more often than you would think. The server that gets funded, trusted and kept is usually not the cleverest one; it is the one whose owner could explain it plainly, show it recovering, and name its risks without flinching. People do not trust systems. They trust people who clearly understand their systems. The ten weeks taught you to build. This last hour taught you to be believed — and an administrator who can be believed is one a company cannot do without.
