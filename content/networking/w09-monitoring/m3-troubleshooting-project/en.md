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
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Your first night on call

Tonight you hold the phone. The network is the full one: three sites, OSPF, two service servers, the segmented firewall and the VPN. Things will break; some will break together. Between tickets the operations manager will ask when it will be fixed.

I am not only watching whether you find the faults. I am watching what you *write* and what you *say*.

## Before you begin

This is the week-nine capstone. It combines the labs you already built: `ospf-lab.sh` (w5), the services (w6), the generated firewall (w7) and the VPN (w8), all on the `lab.sh` library. You need root and the tools those labs used.

```console
$ mkdir -p ~/lil/net/w09-project && cd ~/lil/net/w09-project
$ ls lab.sh >/dev/null 2>&1 && echo "lab.sh present" || echo "bring lab.sh and your earlier lab scripts here"
```

The one idea to hold: **on call, what you write and restore matters as much as what you find.** A real incident is several small faults lining up, under a manager asking for a time you do not yet have. The disciplines that carry it are: one person leads and one investigates; updates go out *before* they are asked, in four fixed parts; you restore service with a safe action *after* saving evidence, and understand the cause later; and every fault becomes a check, a test or an alarm so it cannot recur silently. The method from m1 finds the fault; this project is about doing that calmly, visibly and in writing while the warehouse waits.

## Concept

### Roles in an incident

Even with two people, split the work:

| Role | Does |
|---|---|
| Lead | decides, tracks the timeline, talks to others |
| Investigator | forms theories, runs tests, changes one thing |

When one person does both, either the investigation or the communication stops — usually the communication.

### Update before they ask

Send short, regular messages with four parts — **impact, what we know, what we are doing, next update time**:

```text
02:40. Kenema cannot reach the order system. Other sites unaffected.
The link to Freetown is up; we suspect routing and are checking now.
Next update 03:00.
```

No guess dressed as fact, no blame. If you know nothing new at 03:00, say so *at* 03:00.

### Restore first, understand second

If a safe action restores service — undo the last change, use the backup path — do it, *after* saving evidence. The full cause can wait for morning; the warehouse cannot.

### The review

Within days, write: timeline, impact in numbers, contributing causes (rarely one), what went well, what went badly, where you were lucky, and actions with owners and dates. **Blameless** does not mean without responsibility — it means asking why the action made sense to the person at the time:

| Ends the inquiry | Begins an improvement |
|---|---|
| "Musa typed the wrong mask" | "the tool accepted a mask that overlaps another site, with no check" |
| "be more careful" | "add a pre-commit check that rejects overlaps" |

## Watch it done

Aminata shows one of her own half-page reviews:

```text
Impact: Bo had no names or addresses 05:50-06:35. 41 people waited. First known from a phone call.
Causes: A lease file filled the disk. The second server, never tested since June's address change, had a wrong route.
Went well: The runbook's first step found the full disk in two minutes.
Went badly: Our monitor checked the process was running. It was.
Lucky: It was Saturday.
Actions: (1) Alarm on a real lookup from each site - Aminata, done. (2) Monthly test that stops the primary - Foday, 1 Jul. (3) Alarm at 80% disk - Foday, done.
```

"Read the word *lucky* again," she says. "That line is where the next incident is hiding."

## Lab

### Part A. Build the arena and a health check

1. Combine your own work — `ospf-lab.sh`, the services, the generated firewall and the VPN — into one network, and write `health.sh` that tests everything a user needs, from every site, in under 30 seconds.

Save this as `health.sh`:

```bash
# file: health.sh
# One command that says whether users are OK, from every site. Usage: bash health.sh
source ./lab.sh
fail=0
check() { local what=$1; shift; if "$@" >/dev/null 2>&1; then echo "ok    $what"; else echo "FAIL  $what"; fail=1; fi; }
# reachability of the order system from each site's user machine
for s in ftn bo ken; do check "$s -> order system" run pc-$s curl -sf -m 3 http://10.20.1.10/; done
# name resolution works from each site
for s in ftn bo ken; do check "$s -> dns" run pc-$s getent hosts portal.kfl.example; done
# the remote worker's one allowed flow, and one that must stay shut
check "ama -> order 443" run ama nc -z -w1 10.20.1.10 443
check "guest blocked from staff" sh -c '! ip netns exec kfl-guest1 nc -z -w1 10.20.10.11 22'
[ $fail = 0 ] && echo "ALL GREEN" || echo "see FAIL lines above"
```

2. **Baseline it.** Run `health.sh` on the healthy network and keep the output — "all green from every site" is the state you will compare against all night.

### Part B. Two night shifts

3. **Prepare twelve fault cards** with a partner (each writes six for the other). Mix layers, and include at least: a return-route fault, an MTU fault, a DNS fault at one site only, a firewall rule in the wrong order, a duplicate address, a VPN peer with wrong AllowedIPs, a routing neighbour with a mismatched timer, and one fault that is *not* in the network (a stopped or slow service). Plant each by a small script so it repeats:

```bash
# example fault card: return-route fault on the Kenema side
sudo ip -n kfl-ken route del 10.20.1.0/24
```

4. **Night shift one — single faults.** Six faults, 15 minutes each: diagnosis record, repair, proof with `health.sh`. **Try it yourself:** for the first fault, write your 4-part update *before* you start investigating, then see whether your investigation changed what you would have promised.
5. **Night shift two — two faults at once**, with an update every 10 minutes to a partner playing the operations manager who interrupts and asks for promises.

### Part C. Measure, review, prevent

6. **Measure yourself:** time to detect, to diagnose, to restore; number of tests; number of wrong changes. Compare your first three faults with your last three.
7. **Write one full review** of your worst case and exchange it; your partner marks every sentence that blames a person or claims more than the evidence shows.
8. **Make it impossible, or visible.** For each of the twelve faults decide: can a check prevent it (like `plan_check.py`), a test find it (like `prove.sh`), or an alarm show it fast (like `probe.py`)? Implement at least four.

## Common mistakes

- Working in silence for an hour.
- Promising a fix time. Promise the time of the next *update*.
- Fixing the symptom (a static route over a broken protocol) and forgetting it — six months later it is the cause of another incident.
- Reviews whose actions are "be more careful". Being careful is not a control.

## Go deeper

Complex systems usually carry several latent faults and still work, because people and spare capacity cover for them; an outage is several small things lining up. That is the argument of Richard Cook's short essay "How Complex Systems Fail", worth reading twice — it explains why hunting for *the* root cause misleads, and why the most useful review question is "what usually prevents this, and why did it not this time?"

**Chaos engineering** takes the next step: cause failures on purpose, controlled, to learn before nature teaches you. Your fault cards are exactly that. Rules: state what you expect, limit the blast radius, keep a stop button, and start outside production.

**Think it through:** your review finds the fault was caused by an emergency fix during the *previous* incident. What action do you propose? *(Every emergency change gets a ticket to replace or confirm it within two working days, and the first incident's review stays open until that is done — so last night's patch cannot quietly become next month's outage.)*

## Check yourself

1. Write a 02:15 update when you have no idea of the cause yet.
2. Why is "human error" not an acceptable cause in a review?
3. The manager demands "when will it be fixed?" and you do not know. What exactly do you commit to?
4. A safe rollback would restore service now, but you have not found the cause. Do you roll back?
5. You fix a fault with a static route that bypasses broken OSPF. What must you not forget?

**Answers.**
1. State impact, what you have ruled out, the test you will run next, and when you will write again — e.g. "02:15. Portal down for Kenema only; link and DNS ruled out; checking routing next; update 02:30." No cause guessed as fact.
2. People will always err; the useful cause is the *condition* that let one error become an outage — a missing check, an untested backup — because that is what you can actually fix.
3. Not a fix time — the time of the next *update*. You commit to communicating on a schedule, which you can keep, not to a cure you cannot yet predict.
4. Yes — after saving evidence (configs, routes, logs). Restore first, understand second; the warehouse cannot wait for the full cause, and the saved evidence lets you find it later.
5. To remove it, or convert it to a permanent fix, once OSPF is repaired — and to record it. A forgotten emergency workaround is a classic cause of the *next* incident.

## Your variation

Run a chaos day on your capstone network: choose one whole-site failure, write the expectation first, cause it, and compare what happened with what you predicted — then fix the gap between the two.

## Workplace note

Organisations remember how you behaved at 3 a.m. Calm, regular, honest updates build a reputation faster than technical brilliance — and a blameless review that produces real controls is what turns one bad night into a network that does not have that night again.
