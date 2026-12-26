---
id: m3-path-project
lang: en
title: "Project: map and document a real network path"
minutes: 180
outcomes:
  - "Collect path evidence from more than one place and at more than one time."
  - "Turn raw output into a diagram and a table another engineer can use."
  - "Separate what you measured from what you assume."
  - "Recommend a change that the evidence supports."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Path report for the operations manager

KFL is choosing where to host the new customer portal: a data centre in Europe, one in South Africa, or one in the United States. The provider's brochure says "low latency from West Africa". I do not buy brochures.

Measure it. I want a report the operations manager can read in five minutes, with an appendix I can check line by line.

## Concept

### Evidence has a time and a place

One ping from your desk at ten in the morning describes your desk at ten in the morning. Networks change with load, with weather on radio links, and with decisions taken by companies you will never meet. A finding becomes reliable when it repeats across **times** and **places**.

Plan the measurement before you start:

| Question | Weak plan | Strong plan |
|---|---|---|
| When? | once | every 15 minutes for 24 hours |
| Where from? | your machine | your machine, a phone network, and an online looking glass |
| What? | ping | ping (100 packets), traceroute, and time to fetch a page |
| Summary? | average | median, 95th percentile, worst, loss |

### Why the median and the 95th percentile

An average hides pain. If 95 requests take 100 ms and five take 3,000 ms, the average is 245 ms, a number nobody experienced. The **median** (100 ms) says what is typical. The **95th percentile** says how bad it gets for one request in twenty. Those are the ones customers remember, so report both.

### From milliseconds to seconds

Delay multiplies. Opening a secure page on a new connection usually costs one round trip for DNS, one for TCP, one for TLS 1.3 and one for the request itself: about four before the first byte arrives. At 25 ms that is a tenth of a second. At 250 ms it is a full second before anything appears, and more bandwidth will not help at all. That calculation is what your manager needs, not the ping.

### Observation, inference, assumption

Write each statement in the report as one of three kinds. *Observation*: "hop 6 has address X and adds 88 ms, in 96 of 96 traces." *Inference*: "the jump is consistent with an undersea link to Europe." *Assumption*: "I take the name `lon` in the router's hostname to mean London." Router names are hints, and sometimes they are years out of date.

## Watch it done

Aminata collects with a small loop and leaves it overnight:

```bash
# file: collect.sh
# Every 15 minutes: 100 pings, a trace and a page fetch for each target. Usage: bash collect.sh rounds seconds target...
rounds=$1; pause=$2; shift 2; mkdir -p data
for r in $(seq "$rounds"); do
  for t in "$@"; do
    stamp=$(date -u +%Y-%m-%dT%H:%M:%SZ)
    ping -n -c 100 -i 0.2 "$t" | awk -v s="$stamp" -v t="$t" -F'time=' '/time=/{split($2,a," "); print s","t","a[1]}' >> data/rtt.csv
    echo "$stamp,$t,$(tail -1000 data/rtt.csv | grep -c "$stamp,$t,")" >> data/received.csv
    { echo "# $stamp $t"; traceroute -n -q1 -w2 "$t"; } >> "data/trace-$t.txt" 2>&1
    curl -s -o /dev/null -m 20 -w "$stamp,$t,%{time_connect},%{time_appconnect},%{time_starttransfer}\n" "https://$t/" >> data/page.csv
  done
  [ "$r" = "$rounds" ] || sleep "$pause"
done
```

and summarises with:

```python
# file: summarise.py
"""Median, 95th percentile and loss per target from data/rtt.csv and data/received.csv"""
import csv, collections
rtt, got, sent = collections.defaultdict(list), collections.Counter(), collections.Counter()
for _, t, ms in csv.reader(open("data/rtt.csv")): rtt[t].append(float(ms))
for _, t, n in csv.reader(open("data/received.csv")): got[t] += int(n); sent[t] += 100
print(f"{'target':28} {'samples':>7} {'median':>8} {'95th':>8} {'worst':>8} {'loss':>6} {'first byte*':>11}")
for t in sent:
    q = sorted(rtt[t]) or [float("nan")]; p = lambda x: q[min(len(q) - 1, int(x * len(q)))]
    print(f"{t:28} {len(rtt[t]):7} {p(.5):8.1f} {p(.95):8.1f} {q[-1]:8.1f} {100 * (1 - got[t] / sent[t]):5.1f}% {4 * p(.5):9.0f}ms")
print("* estimate: four round trips for DNS, TCP, TLS 1.3 and the request")
```

"The estimate and the measured page time should roughly agree," she says. "If they do not, the network is not your problem, the server is."

## Lab

1. **Choose three targets**, one per region. Use public test hosts that providers publish for this purpose, or universities in each region. Never load-test someone else's server: 100 small pings every 15 minutes is polite, a flood is not.
2. **Write the plan first**: targets, places, times, and what result would make you prefer each region.
3. **Collect** for at least 24 hours from your main location. Repeat a shorter run from a second network, such as a phone.
4. **Get an outside view.** Use a public looking glass or a RIPE Atlas result to see the path from another country towards you, or between the regions.
5. **Analyse.** Produce the summary table, and a chart of median delay for each hour of the day. Mark where delay appears and stays on each path.
6. **Draw the path** for the best and the worst target: your site, each network crossed (look up the owner of an address with `whois`), and the added delay at each border.
7. **Write the report**: one page with the recommendation, the table, the diagram and the cost in seconds per page. Put the method, raw data and limits in an appendix.

## Common mistakes

- Recommending on delay alone. Price, law on where data may be kept, and support hours belong in the decision. Say so, even though this report covers only delay.
- Comparing targets measured at different hours.
- Hiding failed measurements. A gap in the data is a finding.
- Writing "the ISP is bad". Write what was measured, when, and how often.

## Go deeper

The internet is about a hundred thousand separate networks, called **autonomous systems**, that exchange routes with a protocol named BGP. Traffic follows business agreements as much as geography, which is why a packet from Freetown to Accra may travel through Europe. When networks in a region meet at a local **internet exchange point**, that detour disappears and delay can fall from well over 100 ms to a few. Look for such a detour in your own traces: finding one is a genuine engineering insight.

**Think it through:** you find that South Africa is nearer on the map but slower in your data than Europe. How can that be, and what would you check? (Follow the path: it may go to Europe and back. Check the networks crossed and whether both networks meet at any local exchange.)

## Check yourself

1. Median 80 ms, 95th percentile 900 ms. What would users say, and what would you investigate?
2. Doubling the bandwidth of a link with 200 ms delay: what happens to the time for a tiny request?

**Answers.** 1: "usually fine, sometimes awful"; look for loss, congestion by hour, or two alternating paths. 2: almost nothing.

## Your variation

Add a fourth option: a content delivery network. Measure the delay from your location to one and explain which parts of the portal it would speed up and which it would not.

## Workplace note

This is a normal consulting deliverable. The engineers who are asked back are the ones whose recommendation fits on one page and whose appendix survives an argument.
