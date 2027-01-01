---
id: m2-subnetting
lang: en
title: "Subnetting and VLSM: carve a network"
minutes: 180
outcomes:
  - "Choose a subnet size from a requirement that includes growth."
  - "Allocate subnets of different sizes from one block without overlap."
  - "Explain why allocation goes largest first and must be aligned."
  - "Summarise several subnets into one route and know when you cannot."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Carve up the Bo branch

Bo is moving to a new building. We have `10.20.4.0/22` for it. They need space for 200 staff devices, 100 warehouse scanners and sensors, 50 phones, 20 servers and printers, and a link to the provider's router. The last engineer gave every department a /24, ran out, and then borrowed a range that belonged to Kenema. We found out when both sites stopped working.

Do it properly, leave room for growth, and show me exactly what is left for the future.

## Before you begin

You need only Python 3 and the work from the previous lesson — blocks, masks and the ten-second method. No lab, no root. If `cidr.py` from m1 is still in your project folder, keep it nearby; this lesson leans on the same idea of a block that starts on a multiple of its own size.

```console
$ mkdir -p ~/lil/net/w02-addressing && cd ~/lil/net/w02-addressing
$ python3 -c "import ipaddress; print('ipaddress ready')"
ipaddress ready
```

The single idea to hold: **a subnet is a block, and a block must start on a multiple of its own size.** Every rule in this lesson — alignment, largest-first, summarisation — is that one fact seen from a different angle. The previous engineer's outage was not a maths error; it was the absence of a written plan saying who owned which block. You are going to produce that plan, and a tool that enforces it.

## Concept

### Why split at all?

One flat network for a whole site is easy on the first day and painful for years. Every broadcast reaches every machine. One infected laptop can reach everything. A fault anywhere is a fault everywhere. Splitting into subnets gives you a border between groups, and a border is where you can route, filter, measure and contain. The cost is a plan; the return is every year after the first.

### Sizing: need, then growth, then the next power of two

Subnets come only in powers of two, less the two reserved addresses (network and broadcast):

| Prefix | Addresses | Usable | Typical use |
|---|---|---|---|
| /30 | 4 | 2 | link between two routers (or /31) |
| /29 | 8 | 6 | a handful of servers |
| /28 | 16 | 14 | management network of a small site |
| /27 | 32 | 30 | servers and printers of a branch |
| /26 | 64 | 62 | phones of a branch |
| /25 | 128 | 126 | a busy floor |
| /24 | 256 | 254 | the common choice for a user network |
| /23 | 512 | 510 | a large Wi-Fi network |

Count **devices, not people**: a staff member brings a laptop, a phone and perhaps a tablet. Add growth for the life of the design — usually three to five years. Then add the gateway, which also consumes an address. If you land within about 20 percent of a size's limit, take the next size up. Renumbering a live network costs far more than a few private addresses ever will.

### VLSM: different sizes from one block

**Variable-length subnet masking** means simply that each subnet is the size it needs, not all the same. Two rules keep it safe:

1. **Alignment.** A subnet of size *S* must begin at a multiple of *S*. A /25 holds 128 addresses, so it can start at `.0` or `.128` and nowhere else. This is not a convention you could bend — if a /25 began at `.64`, no mask could describe it, because the mask is a run of ones and `.64` has a one in the middle of the host field.
2. **Largest first.** If you place the small subnets first, the next large one must skip ahead to its own multiple and leaves a hole behind. Going largest to smallest, each new subnet starts exactly where the last ended and is automatically aligned. You will measure the wasted addresses in the lab.

### Summaries: the reward for order

Every other router in the company should need just **one** line to reach all of Bo: `10.20.4.0/22`. That works only because all of Bo's subnets lie inside one aligned block and nobody else uses any part of it. This is **summarisation** (or aggregation). It keeps routing tables short, and it means a link flapping inside Bo does not ripple out to routers in Kenema. Order inside the block buys silence outside it.

## Watch it done

Aminata runs the allocator she is about to have you build. It sorts the requirements largest first, rounds each up to the next power of two, and places them end to end:

```console
$ python3 vlsm.py 10.20.4.0/22 staff=200 warehouse=100 voice=50 servers=20 link=2
```

She checks it the way a reviewer would. "Does each start on a multiple of its size? 0 of 256, 0 of 128, 128 of 64, 192 of 32, 224 of 4 — yes. Does each start where the last ended — yes. Room to grow? `10.20.6.0/23` is untouched, that is a whole spare /23."

Then she frowns at the staff line. "200 *people*. Ask Bo how many devices each carries." It is two. Staff becomes 400, which needs a /23, and the shape of the plan changes:

```console
$ python3 vlsm.py 10.20.4.0/22 staff=400 warehouse=100 voice=50 servers=20 link=2
```

"Better found now than in March," she says. Staff now owns a /23, everything shifts up, and the spare /23 at the end is gone — only about a /24 of growth room is left instead of a /23. A plan you can re-run in one second is a plan you can afford to correct.

## Lab

### Part A. By hand first

1. Allocate the original Bo requirements (staff 200) from `10.20.4.0/22` on paper: for each, the subnet, its first and last host, and the gateway. Then do it again with staff at **400 devices**. Which block does staff get, and does everything still fit? Write both down before you build the tool.

### Part B. Build the allocator

2. Type it yourself. It sizes each need to the next power of two, sorts largest first, and rounds the cursor up to each subnet's own multiple before placing it — the alignment rule, in one line.

Save this as `vlsm.py`:

```python
# file: vlsm.py
"""Allocate subnets of different sizes from one block.
Usage: python3 vlsm.py 10.20.4.0/22 staff=200 warehouse=100 link=2 [--smallest-first] [--growth N]"""
import ipaddress, sys

def size_for(hosts):
    """Smallest prefix with room for `hosts` devices plus network and broadcast."""
    bits = 2
    while 2 ** bits - 2 < hosts:
        bits += 1
    return 32 - bits

def allocate(block, needs, largest_first=True):
    block = ipaddress.ip_network(block)
    cursor = int(block.network_address)
    order = sorted(needs.items(), key=lambda kv: kv[1], reverse=largest_first)
    plan = []
    for name, hosts in order:
        prefix = size_for(hosts); step = 2 ** (32 - prefix)
        cursor = (cursor + step - 1) // step * step          # round UP to a multiple of the subnet size
        net = ipaddress.ip_network((cursor, prefix))
        if not net.subnet_of(block):
            raise SystemExit(f"No room for {name} ({hosts} hosts) in {block}")
        plan.append((name, hosts, net)); cursor += step
    free = int(block.broadcast_address) + 1 - cursor
    return plan, free

if __name__ == "__main__":
    args = sys.argv[1:]
    largest_first = "--smallest-first" not in args
    growth = 0
    if "--growth" in args:
        i = args.index("--growth"); growth = int(args[i + 1]); del args[i:i + 2]
    args = [a for a in args if a != "--smallest-first"]
    block = args[0]
    needs = {k: int(v) for k, v in (a.split("=") for a in args[1:])}
    if growth:
        needs = {k: (v * (100 + growth) + 99) // 100 for k, v in needs.items()}
    plan, free = allocate(block, needs, largest_first)
    print(f"{'name':10} {'need':>5} {'subnet':18} {'gateway':15} {'last host':15} {'usable':>6} {'spare':>5}")
    for name, hosts, net in plan:
        usable = net.num_addresses - 2
        print(f"{name:10} {hosts:5} {str(net):18} {str(net[1]):15} {str(net[-2]):15} {usable:6} {usable - hosts:5}")
    print(f"Unallocated at the end of the block: {free} addresses")
```

3. Reproduce the ticket and confirm it matches your hand answer:

```console
$ python3 vlsm.py 10.20.4.0/22 staff=200 warehouse=100 voice=50 servers=20 link=2
name        need subnet             gateway         last host       usable spare
staff        200 10.20.4.0/24       10.20.4.1       10.20.4.254        254    54
warehouse    100 10.20.5.0/25       10.20.5.1       10.20.5.126        126    26
voice         50 10.20.5.128/26     10.20.5.129     10.20.5.190         62    12
servers       20 10.20.5.192/27     10.20.5.193     10.20.5.222         30    10
link           2 10.20.5.224/30     10.20.5.225     10.20.5.226          2     0
Unallocated at the end of the block: 540 addresses
```

### Part C. Break the rule and measure the waste

4. The tool can place smallest-first too. Run it and compare the free count:

```console
$ python3 vlsm.py 10.20.4.0/22 staff=200 warehouse=100 voice=50 servers=20 link=2 --smallest-first
name        need subnet             gateway         last host       usable spare
link           2 10.20.4.0/30       10.20.4.1       10.20.4.2            2     0
servers       20 10.20.4.32/27      10.20.4.33      10.20.4.62          30    10
voice         50 10.20.4.64/26      10.20.4.65      10.20.4.126         62    12
warehouse    100 10.20.4.128/25     10.20.4.129     10.20.4.254        126    26
staff        200 10.20.5.0/24       10.20.5.1       10.20.5.254        254    54
Unallocated at the end of the block: 512 addresses
```

Watch the `/30` link at `.0`: the `/27` for servers cannot start at `.4` (not a multiple of 32), so it jumps to `.32` and strands `.4`–`.31` — 28 addresses — in a hole behind it. Nothing bigger than a /28 can ever use that hole. The "Unallocated at the end" number drops from 540 (largest-first) to 512, and that missing 28 is exactly the stranded hole: same total space, but now fragmented instead of contiguous. **Try it yourself:** run both orders, subtract the two "Unallocated" numbers, and confirm the difference equals the hole you can see at `.4`–`.31`. Largest-first leaves all 540 free addresses in one clean block; smallest-first buries 28 of them where no real subnet fits. Write one sentence on why.

### Part D. Grow the plan

5. Size everything for the next few years in one flag. `--growth 30` adds 30 percent to every requirement before sizing:

```console
$ python3 vlsm.py 10.20.4.0/22 staff=200 warehouse=100 voice=50 servers=20 link=2 --growth 30
name        need subnet             gateway         last host       usable spare
staff        260 10.20.4.0/23       10.20.4.1       10.20.5.254        510   250
warehouse    130 10.20.6.0/24       10.20.6.1       10.20.6.254        254   124
voice         65 10.20.7.0/25       10.20.7.1       10.20.7.126        126    61
servers       26 10.20.7.128/27     10.20.7.129     10.20.7.158         30     4
link           3 10.20.7.160/29     10.20.7.161     10.20.7.166          6     3
Unallocated at the end of the block: 88 addresses
```

Watch `link`: growth turned the 2-host requirement into 3, which no longer fits a /30 (2 usable) and jumps to a /29. That is a signal in itself — point-to-point router links never grow, so grow them with the user counts and you waste a /29 where a /30 belonged. Real address tools surface exactly this: keep links in their own small, fixed block. The whole plan is also far fuller now — the spare /23 is gone.

### Part E. Summarise

6. For each set, give the single smallest summary or explain why there is none that covers *only* those networks, then check with Python:

```console
$ python3 -c "import ipaddress as i; print(list(i.collapse_addresses([i.ip_network(n) for n in ['10.20.8.0/24','10.20.9.0/24','10.20.10.0/24','10.20.11.0/24']])))"
[IPv4Network('10.20.8.0/22')]
$ python3 -c "import ipaddress as i; print(list(i.collapse_addresses([i.ip_network(n) for n in ['10.20.9.0/24','10.20.10.0/24']])))"
[IPv4Network('10.20.9.0/24'), IPv4Network('10.20.10.0/24')]
```

The first four collapse to a single `/22` because they are four aligned, contiguous /24s starting at `.8` (a multiple of 4). The middle pair does **not** collapse: `.9` and `.10` are contiguous but a /23 covering them would have to start at `.8` and would also swallow `.8` and `.11`, which you do not own. Contiguous is not the same as summarisable — alignment decides.

### Part F. Investigate the outage

7. Kenema owns `10.20.8.0/22`. The last engineer used `10.20.9.0/24` inside Bo. In two or three sentences, say what Bo's machines, Kenema's machines, and the router between the sites each did with traffic for `10.20.9.x`, and why **both** sites suffered rather than just one.

## Common mistakes

- Subtracting two addresses but forgetting the gateway, which also needs one of them.
- Summarising too widely. Advertising `10.20.0.0/16` from Bo would attract traffic for sites Bo does not own — a self-inflicted outage.
- Treating private addresses as free and keeping no record. They cost nothing to use and a great deal to untangle later.
- Choosing `192.168.0.0/24` or `192.168.1.0/24` for an office. Half the home routers in the world use them, so remote workers' home networks and VPNs will clash.
- Growing router links with user counts, as Part D showed — links belong in their own small, stable block.

## Go deeper

Summarisation is why the internet's core routers can hold the whole world in roughly a million routes instead of billions: each network advertises blocks, not machines. When organisations chop their blocks into many small pieces for traffic control, every core router pays for it in table size. That trade-off between fine control and table bloat is a genuine, ongoing policy argument among network operators.

In mergers you will meet the harder problem: two companies that both built on `10.0.0.0/8`. The options are renumbering one side (correct and slow), translating addresses between them (quick and a permanent source of pain), or putting new systems on IPv6, where the clash cannot happen because every site has globally unique space.

**Think it through:** you must fit 60, 60, 60 and 60 hosts into a single `/24`, plus two router links. Possible? *(Four /26s fill the /24 exactly — 62 usable each — and there is nothing left for the links. Put the links in a different block, which is good practice anyway, or push back on the four identical 60s.)*

## Check yourself

1. Can `10.20.5.96/26` exist as a subnet?
2. A site needs 14 addresses **including** the gateway. /28 or /27?
3. Which single prefix summarises `10.20.32.0/24` through `10.20.47.0/24`?
4. You allocate largest-first and the last subnet reports `spare -1`. What does that mean and what do you do?
5. Why can `10.20.9.0/24` and `10.20.10.0/24` not be summarised into one route, even though the numbers are adjacent?

**Answers.**
1. No. 96 is not a multiple of 64, and a /26's block size is 64, so it may start only at .0, .64, .128 or .192.
2. A /28 has exactly 14 usable and therefore zero growth and no room for the gateway beyond the 14; take the /27.
3. 16 contiguous /24s aligned at a multiple of 16 → `10.20.32.0/20`.
4. The requirement did not fit the size that was chosen — the subnet is over-subscribed. Bump that need to the next size up (and, for a router link, move it to its own block rather than growing it).
5. A /23 covering them must start at an even third-octet value — `.8` — so it would span `.8`–`.9` or `.10`–`.11`, never `.9`–`.10`. Alignment, not adjacency, decides what summarises.

## Your variation

Teach the allocator to **respect an existing plan**: given subnets already in use, place each new one in the smallest free gap that fits instead of always appending at the cursor. That "best-fit into gaps" behaviour is exactly how real IP address management (IPAM) systems pack a block without disturbing what is already deployed.

## Workplace note

A network with a good address plan explains itself: a glance at `10.20.5.131` should tell any engineer the site and the kind of device. When you carve a block largest-first, aligned, and summarisable, you are writing documentation that every packet carries and that no one has to keep updating. The engineer who did this in year one is the reason the merger in year four is merely hard, not impossible.
