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
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Path report for the operations manager

KFL is choosing where to host the new customer portal: a data centre in Europe, one in South Africa, or one in the United States. The provider's brochure says "low latency from West Africa". I do not buy brochures.

Measure it. I want a report the operations manager can read in five minutes, with an appendix I can check line by line. You have three sittings to do it properly: build the tools, rehearse the analysis on sample data so nothing surprises you, then collect for real and write it up.

## Before you begin

This is the week-one project. It pulls together everything from the first two lessons: encapsulation and the four-layer model (m1), and the four tools `ping`, `traceroute`, `ip` and `ss` (m1b). If any of those is hazy, re-read them first — this lesson assumes them.

Make a clean folder for the project. Everything you produce lives here, so the appendix is one directory you can hand over.

```console
$ mkdir -p ~/lil/net/w01-project && cd ~/lil/net/w01-project
$ mkdir -p data report
$ pwd
/tmp/nw3/lil/net/w01-project
```

Check the tools the project needs. On a student machine all four are standard; if one is missing, the line tells you which:

```console
$ for t in ping traceroute curl awk python3 whois; do command -v "$t" >/dev/null && echo "ok   $t" || echo "MISSING $t"; done
ok   ping
ok   traceroute
ok   curl
ok   awk
ok   python3
MISSING whois
```

If `traceroute` or `whois` is missing, install it — on Debian or Ubuntu, `sudo apt install traceroute whois`. The rest come with the system.

One habit before anything else: **write the plan before you measure.** A measurement with no plan produces numbers you cannot defend. The plan is three lines in a file, and you will be glad of it when someone questions the result three weeks later.

## Concept

### Evidence has a time and a place

One ping from your desk at ten in the morning describes your desk at ten in the morning. Networks change with load, with weather on radio links, and with decisions taken by companies you will never meet. A finding becomes reliable when it repeats across **times** and **places**.

Plan the measurement before you start. The table below is the difference between a number you can defend and a number you cannot:

| Question | Weak plan | Strong plan | Why it matters |
|---|---|---|---|
| When? | once | every 15 minutes for 24 hours | one sample catches one moment; a day catches the busy hour |
| Where from? | your machine | your machine, a phone network, an online looking glass | your link may be the fault, not the target |
| What? | ping | ping (100 packets), traceroute, page-fetch timing | delay, loss and the path are three different findings |
| How many packets? | a handful | 100 per round | loss of 2% is invisible in 5 packets |
| Summary? | average | median, 95th percentile, worst, loss | the average is a number nobody experienced |
| Recommendation? | "fastest" | cost in seconds per page, plus the caveats | the manager decides on seconds, not milliseconds |

### Why the median and the 95th percentile, not the average

An average hides pain. Suppose 95 requests take 100 ms and five take 3,000 ms. The average is `(95*100 + 5*3000)/100 = 245` ms — a number **nobody** experienced. The people who waited experienced either 100 ms or 3,000 ms, never 245.

Report these three instead:

| Statistic | What it tells the reader | The example above |
|---|---|---|
| median (50th percentile) | what a typical request feels like | 100 ms |
| 95th percentile | how bad it gets for one request in twenty | 3,000 ms |
| worst (max) | the single ugliest sample — a ceiling, not a typical case | 3,000 ms |

The median says "usually fine". The 95th says "sometimes awful". Together they describe the experience; the average describes nobody.

### From milliseconds to seconds: the number your manager needs

Delay multiplies. Opening a secure page on a fresh connection usually costs four round trips before the first byte arrives:

| Round trip | What it does |
|---|---|
| 1 | DNS: turn the name into an address |
| 2 | TCP: the three-way handshake (SYN, SYN-ACK, ACK) |
| 3 | TLS 1.3: agree encryption keys |
| 4 | the HTTP request itself |

So the time to first byte is roughly **four times the round-trip delay**. At a 25 ms round trip that is 0.1 s: fine. At 250 ms it is a full second before anything appears, and **more bandwidth will not help at all** — the bytes are tiny; it is the round trips that cost. That single multiplication, not the raw ping, is what goes in the summary.

### Observation, inference, assumption

Every line in the report is exactly one of three kinds, and you label which:

- **Observation** — what the tool printed: "hop 6 has address 80.231.x.x and adds 88 ms, in 96 of 96 traces."
- **Inference** — what it probably means: "the 88 ms jump is consistent with an undersea cable to Europe."
- **Assumption** — what you are taking on trust: "I read the letters `lon` in the router's name as London."

Router names are hints, and sometimes they are years out of date. A report that mixes the three is an argument you will lose. A report that separates them survives the argument, because a reader can accept your observations and still check your inferences.

## Watch it done

Aminata builds two tools. The first collects; the second summarises. You will run the collector for real in sitting 3, but you will test the summariser **now**, on sample data, so that when the real data arrives you already trust the pipeline.

The collector runs a round every 15 minutes: 100 pings, one trace and one page-fetch per target, each line stamped with the time in UTC so rounds never collide.

Save this as `collect.sh`:

```bash
# file: collect.sh
# Every `pause` seconds for `rounds` rounds: 100 pings, a trace and a page fetch per target.
# Usage: bash collect.sh rounds seconds target...
# Example (24 hours, 15-minute rounds): bash collect.sh 96 900 host-eu host-za host-us
set -u
rounds=$1; pause=$2; shift 2
mkdir -p data
for r in $(seq "$rounds"); do
  for t in "$@"; do
    stamp=$(date -u +%Y-%m-%dT%H:%M:%SZ)
    # one line per reply: stamp,target,milliseconds
    ping -n -c 100 -i 0.2 -W 2 "$t" \
      | awk -v s="$stamp" -v t="$t" -F'time=' '/time=/{split($2,a," "); print s","t","a[1]}' \
      >> data/rtt.csv
    # how many of the 100 replies we just recorded
    echo "$stamp,$t,$(grep -c "^$stamp,$t," data/rtt.csv)" >> data/received.csv
    { echo "# $stamp $t"; traceroute -n -q1 -w2 "$t"; } >> "data/trace-$t.txt" 2>&1
    curl -s -o /dev/null -m 20 \
      -w "$stamp,$t,%{time_connect},%{time_appconnect},%{time_starttransfer}\n" \
      "https://$t/" >> data/page.csv 2>/dev/null || true
  done
  [ "$r" = "$rounds" ] || sleep "$pause"
done
echo "done: $rounds round(s)"
```

The summariser reads the two CSV files and prints one row per target — samples, median, 95th, worst, loss, and the four-round-trip first-byte estimate.

Save this as `summarise.py`:

```python
# file: summarise.py
"""Median, 95th percentile, worst and loss per target, from data/rtt.csv and data/received.csv."""
import csv, collections, os
rtt = collections.defaultdict(list)
got, sent = collections.Counter(), collections.Counter()
if os.path.exists("data/rtt.csv"):
    for row in csv.reader(open("data/rtt.csv")):
        if len(row) == 3:
            rtt[row[1]].append(float(row[2]))
if os.path.exists("data/received.csv"):
    for row in csv.reader(open("data/received.csv")):
        if len(row) == 3:
            got[row[1]] += int(row[2]); sent[row[1]] += 100
def pct(values, x):
    q = sorted(values)
    if not q: return float("nan")
    return q[min(len(q) - 1, int(x * len(q)))]
hdr = f"{'target':16}{'samples':>9}{'median':>9}{'95th':>9}{'worst':>9}{'loss':>8}{'1st byte*':>11}"
print(hdr); print("-" * len(hdr))
for t in sorted(sent) or sorted(rtt):
    v = rtt[t]
    med = pct(v, .5)
    loss = 100 * (1 - got[t] / sent[t]) if sent[t] else float("nan")
    worst = max(v) if v else float("nan")
    print(f"{t:16}{len(v):9}{med:9.1f}{pct(v,.95):9.1f}{worst:9.1f}{loss:7.1f}%{4*med:10.0f}ms")
print("* estimate: four round trips (DNS, TCP, TLS 1.3, request) before the first byte")
```

"The estimate and the measured page time should roughly agree," Aminata says. "If the measured page time is much worse than four round trips, the network is not your problem — the server is."

To rehearse the whole pipeline before you collect anything real, she keeps a tiny generator that writes **plausible** sample data: three targets, a day of 15-minute rounds, each target with its own typical delay, a daily busy-hour bulge, a little random jitter and a realistic trickle of loss.

Save this as `makedata.sh`:

```bash
# file: makedata.sh
# Write plausible sample data for one day so the analysis can be rehearsed offline.
# Usage: bash makedata.sh   (writes data/rtt.csv and data/received.csv)
set -u
mkdir -p data; : > data/rtt.csv; : > data/received.csv
python3 - <<'PY'
import random, math
random.seed(7)
# target: (typical ms, daily bulge ms, jitter ms, loss fraction)
targets = {"host-eu": (88, 25, 6, 0.004),
           "host-za": (165, 30, 14, 0.02),
           "host-us": (150, 20, 9, 0.01)}
rtt = open("data/rtt.csv", "w"); rcv = open("data/received.csv", "w")
for rnd in range(96):                      # 96 rounds = 24h at 15 min
    hour = (rnd * 15 // 60) % 24
    stamp = f"2027-01-01T{hour:02d}:{(rnd*15)%60:02d}:00Z"
    busy = math.sin(max(0, (hour - 8)) / 14 * math.pi)   # bulge over the working day
    for t, (base, bulge, jit, loss) in targets.items():
        got = 0
        for _ in range(100):
            if random.random() < loss:     # packet lost: no line
                continue
            got += 1
            ms = base + bulge * busy + random.gauss(0, jit)
            if random.random() < 0.01:      # rare bad sample -> fat 95th/worst
                ms += random.uniform(400, 1200)
            rtt.write(f"{stamp},{t},{max(1,ms):.2f}\n")
        rcv.write(f"{stamp},{t},{got}\n")
rtt.close(); rcv.close()
print("wrote data/rtt.csv and data/received.csv (96 rounds, 3 targets)")
PY
```

Run the generator, then the summariser, and read the table:

```console
$ bash makedata.sh
wrote data/rtt.csv and data/received.csv (96 rounds, 3 targets)
$ wc -l data/rtt.csv data/received.csv
  28459 data/rtt.csv
    288 data/received.csv
  28747 total
$ python3 summarise.py
target            samples   median     95th    worst    loss  1st byte*
-----------------------------------------------------------------------
host-eu              9555     95.7    117.5   1306.4    0.5%       383ms
host-us              9501    157.0    178.5   1365.7    1.0%       628ms
host-za              9403    175.2    209.1   1378.2    2.1%       701ms
* estimate: four round trips (DNS, TCP, TLS 1.3, request) before the first byte
```

You should see three rows. `host-eu` is the clear winner on median and on the first-byte estimate; `host-za` is nearer on the map but carries the most loss and the fattest 95th percentile — exactly the trap the project is meant to catch. Read the `1st byte*` column across: that is the number your manager actually feels.

Now a picture of the day. The median is one number; the operations manager will also ask "is it worse at any particular time?". This reads `data/rtt.csv` and prints the median for each hour, so a busy-hour bulge shows up as a shape, not a sentence.

Save this as `hourly.py`:

```python
# file: hourly.py
"""Median delay per hour of day for one target. Usage: python3 hourly.py TARGET"""
import csv, collections, sys, os
target = sys.argv[1] if len(sys.argv) > 1 else "host-eu"
by_hour = collections.defaultdict(list)
if os.path.exists("data/rtt.csv"):
    for row in csv.reader(open("data/rtt.csv")):
        if len(row) == 3 and row[1] == target:
            hour = int(row[0][11:13])          # HH from the UTC stamp
            by_hour[hour].append(float(row[2]))
print(f"median delay per hour for {target} (ms)")
for h in range(24):
    v = sorted(by_hour.get(h, []))
    if not v:
        continue
    med = v[len(v)//2]
    bar = "#" * int(med / 5)                    # one # per 5 ms
    print(f"{h:02d}:00 {med:6.1f} {bar}")
```

```console
$ python3 hourly.py host-za
median delay per hour for host-za (ms)
00:00  165.3 #################################
01:00  166.7 #################################
02:00  164.9 ################################
03:00  165.2 #################################
04:00  165.8 #################################
05:00  165.6 #################################
06:00  164.3 ################################
07:00  165.9 #################################
08:00  164.6 ################################
09:00  170.0 #################################
10:00  178.6 ###################################
11:00  184.6 ####################################
12:00  188.9 #####################################
13:00  192.6 ######################################
14:00  192.5 ######################################
15:00  194.8 ######################################
16:00  193.7 ######################################
17:00  193.0 ######################################
18:00  188.0 #####################################
19:00  184.0 ####################################
20:00  178.3 ###################################
21:00  171.6 ##################################
22:00  164.7 ################################
23:00  158.4 ###############################
```

The bars rise through the working day and fall at night — the shape of a link that is fine when quiet and slower when everyone is online. That shape is a finding; "it felt slow" is not.

## Lab

Three sittings. Sitting 1 builds and tests the tools on sample data. Sitting 2 collects for real. Sitting 3 writes the report. Do them in order — the report is only as good as the collection, and the collection is only safe once the tools are tested.

### Sitting 1 — build and rehearse (offline, ~40 min)

1. In `~/lil/net/w01-project`, save all four files from *Watch it done*: `collect.sh`, `summarise.py`, `makedata.sh`, `hourly.py`.
2. Run `bash makedata.sh`, then `python3 summarise.py`. Confirm you get one row per target with a plausible median and a first-byte estimate near four times it.
3. Run `python3 hourly.py host-za` and read the bulge. **Try it yourself:** change one target's `loss` in `makedata.sh` from `0.02` to `0.10`, regenerate, and re-run `summarise.py`. Which column moves, and by how much? Write the answer in one sentence before you read on.
4. Open `summarise.py` and find the line that computes `loss`. In your own words, write a comment above it saying where the numerator and denominator come from. You should be able to explain every number you will later print.

### Sitting 2 — collect for real (hands-on, runs overnight)

5. **Choose three targets**, one per region. Use public test hosts that providers publish for exactly this purpose, or a university in each region. **Never load-test someone else's server:** 100 small pings every 15 minutes is polite; a flood is abuse and may be a crime. Write the three hostnames into your plan file.
6. **Write the plan first** — three lines in `report/plan.txt`: the targets and why each; the places and times you will measure from; and what result would make you prefer each region. A plan written after the data is not a plan.
7. **Collect** from your main location for at least 24 hours: `bash collect.sh 96 900 HOST-EU HOST-ZA HOST-US`. Leave it running. If the machine sleeps, use a shorter, denser run and say so in the appendix — a limitation named is a finding, a limitation hidden is a lie.
8. **Collect a second view.** Repeat a shorter run (say `bash collect.sh 8 60 ...`) from a different network — a phone hotspot is ideal — so you can tell "the target is slow" from "my own link is slow".
9. **Get an outside view.** Use a public looking glass or a RIPE Atlas result to see the path from another country toward your targets, or between the regions. Save what you find into `data/`.

### Sitting 3 — analyse and write (hands-on, ~60 min)

10. **Summarise:** run `python3 summarise.py` on the real data and `python3 hourly.py` for the best and worst target.
11. **Draw the path** for the best and the worst target: your site, each network crossed, and the delay added at each border. Look up who owns an address with `whois`:

    ```console
    $ whois -h whois.cymru.com " -v 1.1.1.1" 2>/dev/null | tail -1 || whois 1.1.1.1 | grep -iE 'orgname|netname|country' | head -3
    ```

12. **Write the report** in `report/`: one page with the recommendation, the summary table, the diagram and the cost in seconds per page. Put the method, the raw `data/` folder and the limits in an appendix. Label every sentence as observation, inference or assumption where it matters.

## Common mistakes

- **Recommending on delay alone.** Price, the law on where customer data may be kept, and support hours belong in the decision too. Say so plainly, even though this report measures only delay — the manager needs to know what you did *not* weigh.
- **Comparing targets measured at different hours.** If you ping Europe at 3 a.m. and South Africa at 9 a.m., you compared two times of day, not two regions.
- **Hiding failed measurements.** A gap in the data is a finding. Report it as loss or as a limitation; never quietly drop it.
- **Writing "the ISP is bad".** Write what was measured, when, and how often. "88 ms at hop 6 in 96 of 96 traces" survives an argument; "the ISP is bad" does not.
- **Trusting router names.** `lon` in a hostname is an assumption about London, not an observation of it. Label it as such.

## Go deeper

The internet is about a hundred thousand separate networks, called **autonomous systems** (each with an AS number), that exchange routes with a protocol named **BGP**. Traffic follows business agreements as much as geography, which is why a packet from Freetown to Accra may travel all the way through Europe and back. When networks in a region agree to meet at a local **internet exchange point (IXP)**, that detour disappears and delay can fall from well over 100 ms to a handful. West Africa has built several IXPs for exactly this reason.

Look for such a detour in your own traces: a hop where the delay jumps by 80–120 ms and stays high is very often an undersea cable to Europe. Finding one in your own data — and naming the cable or the exchange that would remove it — is a genuine engineering insight, the kind that gets an analyst invited back.

**Think it through:** you find that South Africa is nearer on the map but slower in your data than Europe. How can that be, and what would you check? *(Follow the path in the trace — it may run to Europe and back. Check which networks are crossed and whether your network and the target's meet at any shared exchange. Geography is not topology.)*

## Check yourself

1. Median 80 ms, 95th percentile 900 ms. What would users say, and what would you investigate?
2. You double the bandwidth of a link whose round-trip delay is 200 ms. What happens to the time to fetch a tiny request, and why?
3. Your average is 245 ms but no single request ever took 245 ms. How is that possible, and which two numbers should you report instead?
4. A trace shows hop 5 at 12 ms and hop 6 at 95 ms, every time. Is "hop 6 is a slow router" an observation, an inference, or an assumption?
5. `summarise.py` shows `host-za` with 2.0% loss and the fattest 95th percentile, while `host-eu` has the lowest median. Which do you recommend, and what one caveat must you state?

**Answers.**
1. "Usually fine, sometimes awful." Investigate loss, congestion by hour (`hourly.py`), or two alternating paths — a fat 95th with a good median is the classic sign of an occasional bad path.
2. Almost nothing changes. A tiny request is dominated by round trips, not bandwidth; four round trips at 200 ms is 0.8 s whether the link is 10 Mbit/s or 10 Gbit/s.
3. The average is a weighted midpoint of a split distribution — many fast requests and a few very slow ones — so it lands on a value nobody hit. Report the **median** (typical) and the **95th percentile** (how bad it gets).
4. An **inference**. The observation is "hop 6 adds 83 ms versus hop 5." That it is *the router* being slow, rather than a slow link into it or a rate-limited reply (the two lies of traceroute from m1b), is an inference you must check.
5. Recommend `host-eu`: lowest median, lowest first-byte estimate, least loss. The caveat: this weighs delay only — price, data-residency law and support hours are not in this report and must be decided separately.

## Your variation

Add a fourth option: a **content delivery network (CDN)**. Measure the delay from your location to one CDN edge, add it to your table, and explain in two sentences which parts of the portal it would speed up (static pages, images) and which it would not (anything that must reach the single origin database). A CDN is not a faster data centre; it is a nearer copy of the parts that can be copied.

## Workplace note

This is a normal consulting deliverable, and it is how you will be judged. The engineers who get asked back are the ones whose recommendation fits on one page and whose appendix survives an argument. Keep the raw `data/` folder: six months from now, when someone asks "are you sure Europe was faster?", the answer is not your memory — it is a directory you can re-summarise in ten seconds.
