---
id: m3-troubleshooting-project
lang: en
title: "Project: diagnose a set of network faults"
minutes: 270
outcomes:
  - "Diagnose layered faults on a larger network against the clock."
  - "Communicate during an incident."
  - "Write a blameless review that leads to change."
  - "Turn each fault into a test or an alarm."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Your first night on call

Tonight you hold the phone. The network is the full one: three sites, OSPF, two service servers, the segmented firewall and the VPN. Things will break. Some will break together. Between tickets the operations manager will ask when it will be fixed.

I am not only watching whether you find the faults. I am watching what you write and what you say.

## Concept

### Roles in an incident

Even with two people, separate the work: one **leads** (decides, tracks, speaks to others) and one **investigates**. When one person does both, either the investigation or the communication stops.

### Update before they ask

Send short, regular messages with four parts: **impact, what we know, what we are doing, next update time**.

> 02:40. Kenema cannot reach the order system. Other sites are not affected. The link to Freetown is up; we suspect routing and are checking it now. Next update at 03:00.

It contains no guess dressed as fact and no blame. If you know nothing new at 03:00, say so at 03:00.

### Restore first, understand second

If a safe action brings service back, such as undoing the last change or using the backup path, do it, *after* saving evidence. The full cause can wait until morning. The warehouse cannot.

### The review

Within a few days, write what happened: timeline, impact in numbers, contributing causes (there is rarely one), what went well, what went badly, where you were lucky, and actions with owners and dates.

**Blameless** does not mean without responsibility. It means that you ask why the action made sense to the person at that moment. "Musa typed the wrong mask" ends the inquiry. "The tool accepted a mask that overlaps another site, and no check exists" begins an improvement.

## Watch it done

Aminata shows one of her own old reviews, half a page:

> **Impact:** Bo had no names or addresses from 05:50 to 06:35. 41 people waited. First known from a phone call.
> **Causes:** A lease file filled the disk. The second server had never been tested since the address change in June, and it had a wrong route.
> **Went well:** The runbook's first step showed the full disk in two minutes.
> **Went badly:** Our monitor checked that the process runs. It did run.
> **Lucky:** It was Saturday.
> **Actions:** (1) Alarm on a real lookup from each site: Aminata, done. (2) Monthly test that stops the first server: Foday, 1 July. (3) Alarm at 80 percent disk use: Foday, done.

"Read the word *lucky* again," she says. "That line is where the next incident is hiding."

## Lab

**1. Build the arena.** Combine your own work: `ospf-lab.sh`, the services, the generated firewall and the VPN. Write `health.sh` that tests everything a user needs, from every site, in under 30 seconds.

**2. Prepare twelve fault cards** with another learner, each writing six for the other. Mix layers, and include at least: a return-route fault, an MTU fault, a DNS fault at one site only, a firewall rule in the wrong order, a duplicate address, a VPN peer with wrong AllowedIPs, a routing neighbour with a different timer, and one fault that is *not* in the network (a stopped or slow service). Plant them by script, so that they can be repeated.

**3. Night shift one: single faults.** Six faults, 15 minutes each. For each: diagnosis record, repair, proof with `health.sh`.

**4. Night shift two: two faults at once**, with updates every 10 minutes to someone playing the operations manager, who interrupts and asks for promises.

**5. Measure yourself**: time to detect, to diagnose, to restore; number of tests; number of wrong changes. Compare the first three with the last three.

**6. Write one full review** of your worst case, and exchange it with your partner. They mark every sentence that blames a person or claims more than the evidence shows.

**7. Make it impossible, or visible.** For each of the twelve faults decide: can a check prevent it (as `plan_check.py` does), can a test find it (as `prove.sh` does), or can an alarm show it quickly? Implement at least four.

## Common mistakes

- Working in silence for an hour.
- Promising a time. Promise the time of the next *update*.
- Fixing the symptom, such as a static route over a broken protocol, and forgetting it. Six months later it is the cause of another incident.
- Reviews with actions such as "be more careful". Being careful is not a control.

## Go deeper

Complex systems usually contain several faults at any time and still work, because people and spare capacity cover for them. An outage is several small things lining up. This is the argument of Richard Cook's short essay "How Complex Systems Fail", which is worth reading twice. It explains why looking for *the* root cause is often misleading, and why the most useful review question is "what usually prevents this, and why did it not?"

**Chaos engineering** takes the next step: cause failures on purpose, in a controlled way, to learn before nature teaches you. Your fault cards are exactly that. Rules: state what you expect, limit the area, have a stop button, and begin outside production.

**Think it through:** your review finds that the fault was caused by an emergency fix during the previous incident. What action do you propose? (Every emergency change gets a ticket to replace or confirm it within two working days, and the review of the first incident is not closed until then.)

## Check yourself

1. Write a 02:15 update when you have no idea of the cause yet.
2. Why is "human error" not an acceptable cause?

**Answers.** 1: state impact, what is ruled out, what you test next and when you will write again. 2: people will always make errors; the useful cause is the condition that let one error become an outage.

## Your variation

Run a chaos day on your capstone network next week: choose one failure of a whole site, write the expectation, cause it, and compare.

## Workplace note

Organisations remember how you behaved at 3 a.m. Calm, regular, honest messages build a reputation faster than technical brilliance.
