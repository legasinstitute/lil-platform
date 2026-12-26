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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Carve up the Bo branch

Bo is moving to a new building. We have 10.20.4.0/22 for it. They need space for 200 staff devices, 100 warehouse scanners and sensors, 50 phones, 20 servers and printers, and a link to the provider's router. The last engineer gave every department a /24, ran out, and then used a range that belongs to Kenema. We found out when both sites stopped working.

Do it properly, and show me what is left for the future.

## Concept

### Why split at all?

One flat network for a whole site is easy on the first day and painful for years. Every broadcast reaches every machine. One infected laptop can reach everything. A fault anywhere is a fault everywhere. Splitting into subnets gives you a border between groups, and a border is where you can route, filter, measure and contain.

### Sizing: need, growth, then the next power of two

Subnets come only in powers of two, less the two reserved addresses:

| Prefix | Usable | Typical use |
|---|---|---|
| /30 | 2 | link between two routers (or /31) |
| /28 | 14 | management network of a small site |
| /27 | 30 | servers and printers of a branch |
| /26 | 62 | phones of a branch |
| /25 | 126 | a busy floor |
| /24 | 254 | the common choice for a user network |
| /23 | 510 | large Wi-Fi network |

Count devices, not people: a staff member brings a laptop, a phone and perhaps a tablet. Add growth for the life of the design, usually three to five years. Then add the gateway. If you land within about 20 percent of the limit, take the next size up. Renumbering a live network costs far more than a few private addresses.

### VLSM: different sizes from one block

**Variable-length subnet masking** simply means that each subnet has the size it needs. Two rules keep it safe:

1. **Alignment.** A subnet of size *S* must begin at a multiple of *S*. A /25 has 128 addresses, so it can start at .0 or .128 and nowhere else. This is not a convention. If it started at .64, no mask could describe it.
2. **Largest first.** If you place the small ones first, the next large one has to skip ahead to its multiple and leaves a hole. Going from large to small, each new subnet starts where the last ended and is always aligned.

### Summaries: the reward for order

Every other router should need just one line to reach Bo: `10.20.4.0/22`. That works only because all of Bo's subnets lie inside one aligned block, and nobody else uses any part of it. This is called **summarisation** or aggregation. It keeps routing tables short, and it means a link flapping in Bo does not disturb routers in Kenema.

Give each site a block large enough for its future and allocate inside it. The previous engineer's real mistake was not running out. It was having no written plan that said who owned which block.

## Watch it done

```text
$ python3 vlsm.py 10.20.4.0/22 staff=200 warehouse=100 voice=50 servers=20 link=2
name        need subnet             gateway         last host       usable spare
staff        200 10.20.4.0/24       10.20.4.1       10.20.4.254        254    54
warehouse    100 10.20.5.0/25       10.20.5.1       10.20.5.126        126    26
voice         50 10.20.5.128/26     10.20.5.129     10.20.5.190         62    12
servers       20 10.20.5.192/27     10.20.5.193     10.20.5.222         30    10
link           2 10.20.5.224/30     10.20.5.225     10.20.5.226          2     0
Unallocated at the end of the block: 540 addresses
```

Aminata checks it the way a reviewer would. "Does each start on a multiple of its size? 0 of 256, 0 of 128, 128 of 64, 192 of 32, 224 of 4. Yes. Does each start where the last ended? Yes. Is there room to grow? 10.20.6.0/23 is untouched."

Then she frowns at the staff line. "200 needed, 254 available. That is 200 *people*. Ask Bo how many devices each one carries." It turns out to be two. Staff becomes 400, which needs a /23, and the whole plan changes. "Better now than in March."

## Lab

**1. By hand.** Allocate the Bo requirements from 10.20.4.0/22 on paper. Then do it again with staff at 400 devices. Which block does staff get, and does everything still fit?

**2. Build the allocator** and compare.

Save this as `vlsm.py`:

```python
# file: vlsm.py
"""Allocate subnets of different sizes from one block, largest first.
Usage: python3 vlsm.py 10.20.4.0/22 staff=200 warehouse=100 voice=50 servers=20 link=2"""
import ipaddress, sys

def size_for(hosts):
    """Smallest prefix with room for `hosts` devices plus the network and broadcast addresses."""
    bits = 2
    while 2 ** bits - 2 < hosts: bits += 1
    return 32 - bits

def allocate(block, needs):
    block = ipaddress.ip_network(block); cursor = int(block.network_address); plan = []
    for name, hosts in sorted(needs.items(), key=lambda kv: -kv[1]):
        prefix = size_for(hosts); step = 2 ** (32 - prefix)
        cursor = (cursor + step - 1) // step * step            # a subnet must start on a multiple of its size
        net = ipaddress.ip_network((cursor, prefix))
        if not net.subnet_of(block): raise SystemExit(f"No room for {name} ({hosts} hosts) in {block}")
        plan.append((name, hosts, net)); cursor += step
    return plan, int(block.broadcast_address) + 1 - cursor

if __name__ == "__main__":
    needs = {k: int(v) for k, v in (a.split("=") for a in sys.argv[2:])}
    plan, free = allocate(sys.argv[1], needs)
    print(f"{'name':10} {'need':>5} {'subnet':18} {'gateway':15} {'last host':15} {'usable':>6} {'spare':>5}")
    for name, hosts, net in plan:
        usable = net.num_addresses - 2
        print(f"{name:10} {hosts:5} {str(net):18} {str(net[1]):15} {str(net[-2]):15} {usable:6} {usable - hosts:5}")
    print(f"Unallocated at the end of the block: {free} addresses")
```

**3. Break the rule.** Change the sort so that the smallest is placed first and run it again. Count the addresses lost to holes. Put the sort back and write one sentence on what you saw.

**4. Add a growth option**: `--growth 30` should size every subnet for 30 percent more than today. Run Bo again and see which subnets change size.

**5. Summarise.** For each set, give the single smallest summary, or explain why there is none that covers only those networks:

- 10.20.8.0/24, 10.20.9.0/24, 10.20.10.0/24, 10.20.11.0/24
- 10.20.9.0/24, 10.20.10.0/24
- 10.20.4.0/23, 10.20.6.0/24, 10.20.7.0/24

Check with Python: `ipaddress.collapse_addresses`.

**6. Investigate the outage.** Kenema owns 10.20.8.0/22. The last engineer used 10.20.9.0/24 in Bo. Explain what each site's machines and the router between them did, and why both sites suffered.

## Common mistakes

- Subtracting two addresses but forgetting the gateway, which also needs one.
- Summarising too widely. Advertising 10.20.0.0/16 from Bo would attract traffic for sites that Bo does not own.
- Treating private addresses as free, so that no record is kept. They cost nothing to use and a great deal to untangle.
- Choosing 192.168.0.0/24 or 192.168.1.0/24 for an office. Half the home routers in the world use them, and remote workers' VPNs will clash.

## Go deeper

Summarisation is the reason the internet's core routers can hold the whole world in about a million routes. Each network advertises blocks, not machines. When organisations split their blocks into small pieces for traffic control, every core router pays for it. The trade-off between control and table size is a real policy argument among operators.

In mergers you will meet the harder problem: two companies that both used 10.0.0.0/8. Options are renumbering one side (right and slow), translating addresses between them (quick and permanent pain), or moving new systems to IPv6, where it cannot happen.

**Think it through:** you must fit 60, 60, 60 and 60 hosts into a /24, plus two router links. Is it possible? (Four /26 subnets fill the /24 exactly, 62 usable each. There is nothing left for the links. Use another block for links, which is good practice anyway, or question the 60s.)

## Check yourself

1. Can 10.20.5.96/26 exist?
2. A site needs 14 addresses including the gateway. /28 or /27?
3. Which prefix summarises 10.20.32.0/24 to 10.20.47.0/24?

**Answers.** 1: no, 96 is not a multiple of 64. 2: /28 has exactly 14 and no growth, so /27. 3: 16 networks starting at a multiple of 16: 10.20.32.0/20.

## Your variation

Teach the allocator to keep an existing plan: given subnets already in use, place new ones only in the free gaps, choosing the smallest gap that fits. That is how real address management systems work.

## Workplace note

A network with a good address plan explains itself: a glance at 10.20.5.131 should tell any engineer the site and the kind of device. You are writing documentation that every packet carries.
