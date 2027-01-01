---
id: m3-routing-project
lang: en
title: "Project: KFL's routed network with OSPF"
minutes: 270
outcomes:
  - "Configure and verify OSPF with FRRouting, the software used on real routers."
  - "Measure how long the network takes to repair itself and tune it with care."
  - "Secure and document a routing design."
  - "Compare static and dynamic routing with evidence."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** I do not want to be phoned at 3 a.m.

Same triangle as last week. This time the routers find the paths themselves, and when I cut a cable they find another without us touching anything. Show me how many seconds that takes — measured, not estimated. Then tell me what else could go wrong, because something always can.

## Before you begin

This is the week-five capstone. You need root, the `lab.sh` library and `routed-lab.sh` from earlier this week (the project builds on them), and **FRRouting** — the open-source routing suite used inside many commercial routers.

```console
$ mkdir -p ~/lil/net/w05-routing && cd ~/lil/net/w05-routing
$ ls lab.sh routed-lab.sh >/dev/null 2>&1 && echo "prereqs present" || echo "bring lab.sh + routed-lab.sh here"
$ command -v vtysh >/dev/null && echo "frr installed" || echo "run: sudo apt install frr"
```

The one idea to hold: **with a dynamic protocol, repair time is almost entirely detection time.** Flooding the change, recalculating shortest paths and installing routes take milliseconds on a small network; what you wait for is the protocol *noticing* a neighbour is gone. If your own interface drops, that is instant; if the far end dies silently, you wait a dead-interval. This week you will *measure* that — and the number you get (around four seconds with the lab's timers) is the single most convincing thing you can put in a design document. Dynamic routing removes the 870 hand-typed routes from last week, but it does not remove the need to engineer it: an unguarded OSPF will believe a visitor's laptop.

## Concept

### OSPF in one page

Each router says **hello** on its links. Neighbours that agree on timers, area and network type form an *adjacency* and exchange what they know until both reach the state **Full**. Each router then describes its own links in small records (link-state advertisements) which are flooded to every router, so all hold an identical **map**. Each runs Dijkstra's shortest-path algorithm on that map and installs the results.

| Term | Meaning |
|---|---|
| Router ID | a unique name shaped like an address; set it by hand |
| Cost | the price of a link; the lowest total path wins |
| Area | a group of routers sharing one detailed map; area 0 is the centre |
| Hello / dead interval | how often to greet, and how long silence means death (defaults 10 s / 40 s) |
| Passive interface | announce this network but never speak OSPF on it |
| Adjacency states | Down → Init → 2-Way → ExStart → Exchange → Full |

**Passive** deserves emphasis: user networks must be *announced*, but no router should form an adjacency on them — otherwise a laptop on the staff VLAN could join OSPF and announce itself as the best path to the data centre.

### How long does a repair take?

`repair = detection + flooding + calculation + installation`. On a small network the last three are milliseconds, so **detection dominates**:

| How the link fails | Detection time |
|---|---|
| interface goes down on *this* side | near-instant (the kernel knows) |
| far side dies silently, default timers | up to the dead interval — 40 s |
| far side dies silently, this lab's timers | ~4 s (dead interval 4) |
| far side dies silently, with BFD | well under 1 s |

### Dynamic does not mean careless

The protocol believes its neighbours, so real designs add guards:

| Guard | Protects against |
|---|---|
| passive-interface on user networks | a rogue router/laptop joining from a user VLAN |
| authentication between routers | a forged neighbour on a link |
| filters on redistributed routes | a static/BGP mistake flooding the area |
| fixed router IDs | routes flapping when an ID changes on reboot |
| a deliberate cost per link | slow links being chosen as "equal" to fast ones |
| an alarm on neighbour-count change | a silent adjacency loss or a new, unexpected one |

## Watch it done

Real output from this lab:

```text
== Freetown learned these routes
10.20.2.0/24 nhid 22 via 10.20.255.1 dev to-bo metric 20
10.20.3.0/24 nhid 23 via 10.20.255.4 dev to-ken metric 20
10.20.255.2/31 nhid 24 metric 20
        nexthop via 10.20.255.1 dev to-bo weight 1
        nexthop via 10.20.255.4 dev to-ken weight 1

== Cut the Freetown-Kenema link and time the repair
ok  Kenema reachable again after 4033 ms, now through Bo:
 1  10.20.1.1
 2  10.20.255.1
 3  10.20.255.3
 4  10.20.3.10
```

"Nobody typed a route," Aminata says. "The link to Bo and Kenema has *two* next hops — both paths cost the same, so it uses both. The repair took 4,033 ms; our dead interval is 4 seconds. There is your proof that detection is the whole cost."

## Lab

### Part A. Install and run

1. **Install FRRouting:** `sudo apt install frr`. Its commands resemble Cisco's, which is useful on a CV. If it starts its own service, stop it so it does not clash with the lab: `sudo systemctl disable --now frr`.
2. Run the lab in the same folder as `lab.sh` and `routed-lab.sh`. It builds the triangle, flushes every static route, and lets OSPF find the paths, then cuts a link and times the repair.

Save this as `ospf-lab.sh`:

```bash
# file: ospf-lab.sh
# The same triangle, but the routers work out the routes themselves with OSPF. Usage: bash ospf-lab.sh up|down
source ./lab.sh
stop() { for r in ftn bo ken; do rm -rf /etc/frr/kfl-$r /var/run/frr/kfl-$r; done; }
clean; stop; [ "${1:-up}" = down ] && exit 0
bash ./routed-lab.sh up >/dev/null
for r in ftn bo ken; do ip -n $P$r route flush proto boot; done         # forget every static route
i=0; for r in ftn bo ken; do i=$((i+1)); N=kfl-$r; mkdir -p /etc/frr/$N /var/run/frr/$N; chown -R frr:frr /etc/frr/$N /var/run/frr/$N
  { echo "hostname $r"
    for d in $(ip -n $P$r -br link | awk '/^to-/{sub(/@.*/,"",$1); print $1}'); do
      printf 'interface %s\n ip ospf network point-to-point\n ip ospf hello-interval 1\n ip ospf dead-interval 4\n' $d; done
    printf 'router ospf\n ospf router-id 10.20.254.%s\n passive-interface lan\n network 10.20.0.0/16 area 0\n' $i
  } > /etc/frr/$N/ospfd.conf
  touch /etc/frr/$N/zebra.conf; chown frr:frr /etc/frr/$N/*
  run $r /usr/lib/frr/zebra -d -N $N -f /etc/frr/$N/zebra.conf
  run $r /usr/lib/frr/ospfd -d -N $N -f /etc/frr/$N/ospfd.conf; done
n=0; until can pc-ftn 10.20.3.10 && can pc-bo 10.20.1.10 && can pc-ken 10.20.2.10; do n=$((n+1)); [ $n -gt 40 ] && { echo "FAIL: no routes after $n tries"; exit 1; }; sleep 1; done
say "Freetown learned these routes"; ip -n ${P}ftn route show proto ospf
say "Cut the Freetown-Kenema link and time the repair"
ip -n ${P}ken link set to-ftn down; t=$(date +%s%N)
until can pc-ftn 10.20.3.10; do :; done; echo "ok  Kenema reachable again after $(( ($(date +%s%N)-t)/1000000 )) ms, now through Bo:"
run pc-ftn traceroute -n -q1 -w1 10.20.3.10 | tail -n +2
```

### Part B. Inspect and measure

3. **Inspect** while it runs. The database must be identical on every router — that is what "everyone holds the same map" means:

```bash
sudo vtysh -N kfl-ftn -c 'show ip ospf neighbor'
sudo vtysh -N kfl-ftn -c 'show ip ospf database'
sudo vtysh -N kfl-ftn -c 'show ip route ospf'
```

4. **Measure properly.** Write a loop that cuts and restores the link ten times, recording each repair. Do it with hello/dead at 1 s/4 s and again at 10 s/40 s, and report median and worst. Then cut the *Freetown* side and compare. **Try it yourself:** predict, before measuring, whether cutting *your own* side versus the *far* side changes the repair time, and by roughly how much.

### Part C. Engineer, attack, defend, document

5. **Engineer the traffic.** Treat Freetown↔Kenema as a slow radio link: give it `ip ospf cost 100` on both ends. Show that traffic now prefers the path via Bo, yet still falls back to the radio link when Bo fails.
6. **Attack and defend — in your lab only.** Remove `passive-interface lan` in Freetown, start a "laptop" namespace on that network running OSPF and announcing `10.20.3.0/25`, and watch Kenema's traffic divert to it. (Why `/25`? — longest prefix beats the real `/24`.) Then defend: restore passive, add authentication on the router links, and show the attack fails.
7. **Add Makeni**, connected to Bo, and count the routers you had to change — compare with last week's static triangle.
8. **Write the design document:** diagram, addresses, router IDs, costs with reasons, timers with reasons, security measures, test matrix, measured repair times, and how to revert to static routes if OSPF must be removed.

## Common mistakes

- Timers that differ at the two ends — neighbours never form, with no obvious error. Check `show ip ospf interface`.
- Two routers sharing a router ID — routes appear and vanish without pattern.
- An MTU mismatch — adjacency sticks at `ExStart`/`Exchange`. A classic interview question.
- Very low timers on every link — a busy router that misses a few hellos tears the network down by itself.

## Go deeper

OSPF's Dijkstra calculation grows roughly as links × log(routers), but the real limit is flooding: in one large area, every flap reaches everyone. Areas and summaries contain it — which is where your week-2 address plan pays off, because a summarisable site hides its own instability from the rest of the network.

During a repair, routers do not update at the same instant; for a few milliseconds one may forward to another that forwards back — a **micro-loop**. Large networks use loop-free alternates or segment routing to pre-install a backup path and avoid it.

Very large data centres often run **BGP** internally rather than OSPF, because it bounds how far a change spreads and makes policy explicit (RFC 7938 is a readable account).

**Think it through:** your manager asks for "sub-second failover everywhere". What do you ask first? *(What does one second of outage cost, for which application? Then use BFD where it is justified — and check the two paths do not share one cable, one power feed or one provider, because no protocol can route around a shared failure.)*

## Check yourself

1. Two neighbours are stuck in `ExStart`. What do you check first?
2. Why is a cost set by hand better than the default on modern links?
3. The database is identical everywhere, yet one router has a wrong route. Where is the fault?
4. Your measured repair was ~4 s with dead-interval 4 s, but ~40 s on another link with defaults. Why, and what one change would bring both under a second?
5. You remove `passive-interface lan` and a laptop announces `10.20.3.0/25`. Why does traffic for Kenema follow the laptop rather than the real router?

**Answers.**
1. MTU on both ends — an MTU mismatch hangs the database exchange at `ExStart`/`Exchange`.
2. Default cost treats every link of 100 Mbit/s and above as equal, so a slow radio link looks as good as fibre; a hand-set cost lets the fast path win.
3. Not in OSPF's knowledge (the map agrees). Look for a *static* route or a more specific entry on that router winning the longest-prefix match over the OSPF route.
4. Repair ≈ detection, and detection ≈ the dead interval for a silent far-end failure (4 s vs 40 s). BFD drops detection below a second without lowering OSPF's own timers dangerously.
5. Longest-prefix match: `/25` is more specific than the real `/24`, so every router prefers the laptop's route — which is exactly why user interfaces must be passive and links authenticated.

## Your variation

Replace OSPF with BGP between the three sites, a private AS number each. Measure the repair time and compare the configuration length, the output, and the degree of policy control you gain — the trade dynamic protocols make between simplicity and control.

## Workplace note

This project is a portfolio centrepiece: running code, a measured recovery time, an attack, and a defence. Put the graph of repair times on the first page. Most candidates say "I know OSPF"; you will show four thousand and thirty-three milliseconds and explain every one of them.
