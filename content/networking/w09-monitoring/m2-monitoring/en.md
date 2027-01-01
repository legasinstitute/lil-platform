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
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** The users told us first. Again.

Our monitoring showed green while Kenema could hardly work for two hours. It checks one thing: "does the router answer ping?" It did — one time in three.

Build something that knows what *normal* is and tells us when it stops, before the phones do.

## Before you begin

You need root, the week-1 `path-lab.sh`, and Python 3. The prober uses only `ping` and the standard library.

```console
$ mkdir -p ~/lil/net/w09-monitoring && cd ~/lil/net/w09-monitoring
$ ls path-lab.sh >/dev/null 2>&1 && echo "path-lab present" || echo "bring path-lab.sh from w01-m1b"
```

The one idea to hold: **alert on distance from normal, on symptoms users feel, and never report more precision than your sample can carry.** "Does it answer ping?" is green while one packet in three is lost; a single number for every path calls 60 ms fine for Frankfurt and a disaster for Bo. So you learn a *baseline* per path and alarm when a measurement leaves it — but only on things users feel (loss, delay), only after persistence, and only with honesty about the statistics: 100 probes cannot tell 6% loss from 10%. By the end your monitor will know what normal is, and you will have measured its detection rate *and* its false-alarm rate, because a monitor nobody trusts is worse than none.

## Concept

### Four signals

For almost any service, four measurements describe health — Google's engineers call them the golden signals:

| Signal | For a service | For a network path |
|---|---|---|
| Latency | how long it takes (keep errors separate) | delay |
| Traffic | how much is asked of it | bandwidth used |
| Errors | how much fails | loss |
| Saturation | how full the scarcest resource is | queue length / link use |

### Averages lie, again

A path with 40 ms for 95 packets and 900 ms for five has a mean of 83 ms — a value nobody saw. Report the median and a high percentile. **Jitter** (variation between neighbouring packets) matters most for voice. **Loss** needs many samples: with 20 probes you cannot distinguish 0 from 3 percent.

### Baselines

"Is 60 ms bad?" depends: for Freetown↔Bo, yes; for Freetown↔Frankfurt, impossible to beat. A **baseline** is what this path usually does, learned from measurement for the same hour and weekday where load has a rhythm. You alert on *distance from normal*, not one threshold for everything.

### What deserves an alarm

An alarm that wakes someone must be **urgent, real and actionable**; everything else is a report or a graph. Three rules remove most noise:

1. Alert on symptoms users feel (loss, delay, failed logins), not on every cause (one busy CPU).
2. Require persistence — e.g. three bad measurements out of five.
3. Respect dependencies — if the Bo link is down, send *one* alarm, not forty for the devices behind it.

If more than half your alarms need no action, people stop reading them — **alarm fatigue**, which has let real disasters pass.

### Service levels in numbers

An **objective** like "99.9% of minutes with loss below 1%" allows about 43 minutes of failure in a 30-day month — the **error budget**. While budget remains you can risk changes; when it is spent you stop and improve reliability. It turns the speed-versus-safety argument into arithmetic.

## Watch it done

```console
$ python3 probe.py learn 10.20.2.20
10.20.2.20 {'loss': 0.0, 'p50': 0.037, 'p95': 0.044, 'jitter': 0.006}
baseline saved
$ python3 probe.py watch 10.20.2.20
10.20.2.20 {'loss': 10.0, 'p50': 7.71, 'p95': 10.9, 'jitter': 2.105}
ALERT loss 10.0% (normal 0.0%); median 7.71 ms (95% of normal samples are under 0.044 ms)
```

"I set 6 percent loss and it measured 10," she says. "Is the program wrong? No — with 100 packets, 6 percent loss naturally gives anywhere from 2 to 11. So I trust 'there is loss'. I do not trust 'loss is 10.0'. Never report more precision than your sample can carry."

## Lab

### Part A. Build and calibrate the prober

1. Type it. It pings, summarises honestly (median, 95th, jitter, loss), learns a baseline to `baseline.json`, and alerts only on loss and a median far outside the learned range.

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

2. **Learn, disturb, detect.** On `path-lab.sh`, learn a baseline, then test four disturbances separately (more delay, more jitter, 2% loss, 10% loss), each 20 times, and count alerts — your **detection rate**. Then run 50 times with no disturbance — your **false-alarm rate**. **Try it yourself:** predict which of the four disturbances the current `judge` will miss most often, then confirm (hint: look at what `judge` tests and what it ignores).

### Part B. Tune and add persistence

3. **Tune with evidence.** Vary the thresholds in `judge` and the packet count; tabulate detection against false alarms and choose a setting, stating what you gave up.
4. **Add persistence:** alert only after three bad results out of five, and measure how much later it now alerts — the cost of fewer false alarms.

### Part C. Beyond a path

5. **Watch a service, not just a path.** Extend it to time a name resolution and a page fetch; show a case where ping is perfect and the page fails.
6. **Collect from devices.** Interfaces count packets, errors and drops; read them with `ip -s -j link` and write `rates.py` that reads twice and prints bits per second, errors and drops (on real kit the same numbers come by SNMPv3 or telemetry).
7. **Design a dashboard page** for the Bo link: at most six graphs, each with its normal range and the question it answers; remove any that answers none.
8. **Calculate the budget.** From a day of per-minute measurements, compute the percentage of good minutes and what remains of a 99.5% monthly budget.

## Common mistakes

- Monitoring from inside the data centre only — users are elsewhere.
- Alarms with no instructions — each should link to a runbook.
- Learning the baseline during a bad week — look at the data before you save it.
- Nobody monitors the monitor — have an outside system expect a heartbeat and shout when it stops.

## Go deeper

**The statistics of loss.** For *n* probes and true loss *p*, the count lost is binomial with standard deviation `√(n·p·(1−p))`. For 100 probes at 6% that is ≈2.4, so two standard deviations span roughly 1–11 — which is why you trust "there is loss" but not "10.0%". To measure 1% loss to within 0.3 you need over 4,000 probes, so serious systems probe continuously and combine intervals.

**Flow records** (NetFlow, IPFIX) say who talked to whom, how much and when, without content — answering "what is filling this link?" in seconds, and revealing attacks and odd transfers. They are personal data too.

**Queues.** Delay rises steeply as a link fills: in a simple model waiting time is proportional to `u/(1−u)` — 1 unit at 50%, 9 at 90%, 99 at 99%. That is why a link "only 90% full" already feels slow, and why five-minute averages hide the short bursts that hurt.

**Think it through:** loss appears every weekday 14:00–16:00, a five-minute average shows 60% link use, and there are no interface errors. Theory and test? *(Short bursts fill the queue within the averaging window. Measure each second, read the interface drop counter, and use flow records to find who sends the bursts.)*

## Check yourself

1. How many minutes of failure does 99.95% allow in 30 days?
2. Your test shows 1 lost packet in 50. What is the loss rate?
3. Monitoring is green but Kenema "can hardly work". What is the single most likely flaw in the monitor?
4. `probe.py` alerts on loss but not on a jitter increase. Is that a bug?
5. You learn the baseline during a week when the Bo link was already sick. What goes wrong later, and how do you prevent it?

**Answers.**
1. ≈21.6 minutes (0.0005 × 30 × 24 × 60).
2. Somewhere between almost 0 and about 10% — 1 in 50 is far too few probes to pin down; send more.
3. It checks a *cause* (does the router answer ping) from the wrong place and with too few samples, not a *symptom users feel* (loss/delay from a user's vantage). "Answers one ping in three" still looks up.
4. A design choice, not a bug — `judge` deliberately alerts on what users feel most (loss, median delay). For a voice path you would add jitter; match the signal to the service.
5. The baseline bakes the sickness in as "normal", so the alarm never fires for it. Inspect the data before saving, and re-learn once the path is healthy.

## Your variation

Replace the single baseline with one per hour of the week, and show with a week of real data that it catches something the flat baseline missed (a daily busy-hour rise that the flat threshold either ignores or false-alarms on).

## Workplace note

The best measure of a monitoring system is one number: the share of incidents you knew about *before* the first user called. Track it each month — it is the only score that says whether the monitoring is working.
