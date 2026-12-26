---
id: m2-monitoring
lang: en
title: "Network monitoring and baselines"
minutes: 180
outcomes:
  - "Measure loss, delay and jitter correctly and summarise them honestly."
  - "Learn a baseline and alert on real change."
  - "Choose signals that reflect what users feel."
  - "Reduce false alarms and calculate a service level."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** The users told us first. Again.

Our monitoring showed green while Kenema could hardly work for two hours. It checks one thing: "does the router answer ping?" It did. One time in three.

Build something that knows what *normal* is and tells us when it stops, before the phones do.

## Concept

### Four signals

For almost any service, four measurements describe its health. Google's engineers call them the golden signals:

- **Latency**: how long it takes. Keep failures separate, since a fast error is not a fast service.
- **Traffic**: how much is asked of it.
- **Errors**: how much fails.
- **Saturation**: how full the scarcest resource is.

For a network path these become delay, bandwidth used, loss, and queue length or link use.

### Averages lie, again

A path with 40 ms for 95 packets and 900 ms for five has a mean of 83 ms. Report the median and a high percentile. Jitter, the variation between neighbouring packets, matters most for voice. Loss needs many samples: with 20 probes you cannot tell 0 from 3 percent.

### Baselines

"Is 60 ms bad?" depends. For Freetown to Bo, yes. For Freetown to Frankfurt it is impossible to do better. A **baseline** is what this path usually does, learned from measurement, for the same hour and weekday where load follows a rhythm. You alert on *distance from normal*, not on one number for everything.

### What deserves an alarm

An alarm that wakes someone must be **urgent, real and something a person can act on**. Everything else is a report or a graph. Three rules remove most noise:

1. Alert on symptoms that users feel (loss, delay, failed logins), not on every cause (one busy processor).
2. Require persistence, for example three bad measurements out of five.
3. Respect dependencies. If the Bo link is down, send *one* alarm, not forty for every device behind it.

If more than half of your alarms need no action, people will stop reading them. That is called alarm fatigue, and it has let real disasters pass.

### Service levels in numbers

An **objective** such as "99.9 percent of minutes with loss below 1 percent" allows 43 minutes of failure in a 30-day month. This allowance is an **error budget**. While some is left, you can take the risk of changes. When it is spent, you stop and improve reliability. It turns an argument between speed and safety into arithmetic.

## Watch it done

```text
$ python3 probe.py learn 10.20.2.20
10.20.2.20 {'loss': 0.0, 'p50': 0.037, 'p95': 0.044, 'jitter': 0.006}
baseline saved

        ... Aminata adds 8 ms of delay, 3 ms of variation and 6% loss ...

$ python3 probe.py watch 10.20.2.20
10.20.2.20 {'loss': 10.0, 'p50': 7.71, 'p95': 10.9, 'jitter': 2.105}
ALERT loss 10.0% (normal 0.0%); median 7.71 ms (95% of normal samples are under 0.044 ms)
```

"I set 6 percent and it measured 10," she says. "Is the program wrong? No. With 100 packets, 6 percent loss gives anything from 2 to 11 quite naturally. So I can trust 'there is loss'. I cannot trust 'loss is 10.0'. Never report more precision than your sample can carry."

## Lab

**1. Build the prober** and use it on `path-lab.sh`.

Save this as `probe.py`:

```python
# file: probe.py
"""Measure a path, learn what normal looks like, and alert when it stops being normal.
Usage: probe.py learn TARGET [n]  |  probe.py watch TARGET [n]     Baselines are kept in baseline.json"""
import json, pathlib, re, statistics as st, subprocess, sys
FILE = pathlib.Path("baseline.json")

def sample(target, n):
    out = subprocess.run(["ping", "-n", "-c", str(n), "-i", "0.05", "-W", "1", target], capture_output=True, text=True).stdout
    return [float(x) for x in re.findall(r"time=([\d.]+)", out)]

def summary(rtt, n):
    if not rtt: return dict(loss=100.0, p50=None, p95=None, jitter=None)
    q = sorted(rtt); pick = lambda p: q[min(len(q) - 1, int(p * len(q)))]
    return dict(loss=round(100 * (1 - len(rtt) / n), 1), p50=pick(.5), p95=pick(.95),
                jitter=round(st.mean(abs(a - b) for a, b in zip(rtt, rtt[1:])), 3) if len(rtt) > 1 else 0)

def judge(now, base):
    """Alert on what users feel: loss, and a typical delay far outside the learned range."""
    why = []
    if now["loss"] >= max(2, base["loss"] + 2): why.append(f"loss {now['loss']}% (normal {base['loss']}%)")
    if now["p50"] is not None and now["p50"] > base["p95"] * 2 + 1: why.append(f"median {now['p50']} ms (95% of normal samples are under {base['p95']} ms)")
    return why

if __name__ == "__main__":
    mode, target, n = sys.argv[1], sys.argv[2], int((sys.argv + ["100"])[3])
    now = summary(sample(target, n), n); books = json.loads(FILE.read_text()) if FILE.exists() else {}
    print(target, now)
    if mode == "learn": books[target] = now; FILE.write_text(json.dumps(books, indent=1)); print("baseline saved")
    else:
        why = judge(now, books[target]); print("ALERT " + "; ".join(why) if why else "OK within baseline"); sys.exit(bool(why))
```

**2. Learn, disturb, detect.** Learn a baseline. Then test four disturbances separately: more delay, more jitter, 2 percent loss, 10 percent loss. Repeat each 20 times and count how often it alerts. That is your **detection rate**. Then run 50 times with *no* disturbance: that is your **false alarm rate**.

**3. Tune with evidence.** Change the thresholds in `judge` and the number of packets. Make a table of detection against false alarms, and choose a setting. Say what you gave up.

**4. Add persistence:** alert only after three bad results out of five. Measure again. How much later does it alert?

**5. Watch a service, not only a path.** Extend it to measure the time to resolve a name and to fetch a page. Show a case where ping is perfect and the page fails.

**6. Collect from devices.** Switches and routers count packets, errors and drops on each interface. Read them on Linux with `ip -s -j link` and write `rates.py`, which reads twice and prints bits per second, errors and drops. On real equipment the same numbers come by SNMP version 3 or streaming telemetry.

**7. Design a dashboard page** for the Bo link: at most six graphs, each with its normal range. For each, write the question it answers. Remove any that answers none.

**8. Calculate the budget.** From one day of measurements every minute, calculate the percentage of good minutes and what is left of a 99.5 percent monthly budget.

## Common mistakes

- Monitoring from inside the data centre only. Users are elsewhere.
- Alarms without instructions. Each should link to a runbook.
- Learning the baseline during a bad week. Look at the data before you save it.
- Nobody monitors the monitoring. Have an outside system expect a regular sign of life and shout when it stops.

## Go deeper

**The statistics of loss.** For *n* probes and true loss *p*, the number lost follows a binomial distribution with standard deviation `sqrt(n x p x (1 - p))`. For 100 probes at 6 percent that is about 2.4, so two standard deviations span roughly 1 to 11. To measure 1 percent loss to within 0.3, you need more than 4,000 probes. This is why serious systems probe continuously and combine many intervals.

**Flow records** (NetFlow, IPFIX) say who talked to whom, how much and when, without content. They answer "what is filling this link?" in seconds and show attacks and unusual transfers. They are personal data too.

**Queues.** Delay rises steeply as a link fills. In a simple model, waiting time is proportional to `u / (1 - u)` for utilisation *u*: at 50 percent it is 1 unit, at 90 percent it is 9, at 99 percent it is 99. This is why a link that is "only 90 percent full" already feels slow, and why averages over five minutes hide short bursts that hurt.

**Think it through:** loss appears every weekday from 14:00 to 16:00, link use shows 60 percent in a five-minute average, and there are no errors. What is your theory and test? (Short bursts fill the queue within the average. Measure each second, look at the interface's drop counter, and use flow records to find who sends the bursts.)

## Check yourself

1. How many minutes of failure does 99.95 percent allow in 30 days?
2. Your test shows 1 lost packet in 50. What is the loss rate?

**Answers.** 1: 21.6 minutes. 2: somewhere between almost 0 and about 10 percent. Send more probes.

## Your variation

Replace the fixed baseline by one for each hour of the week, and show with a week of real data that it would have caught something the simple one missed.

## Workplace note

The best measure of a monitoring system is one number: the share of incidents you knew about before the first user called. Track it each month.
