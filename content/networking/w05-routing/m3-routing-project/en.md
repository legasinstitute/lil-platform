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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** I do not want to be phoned at 3 a.m.

Same triangle. This time the routers will find the paths, and when I cut a cable they will find another without us. Show me how many seconds it takes. Then tell me what else could go wrong, because something always can.

## Concept

### OSPF in one page

Each router says **hello** on its links. Neighbours that agree on timers, area and network form an *adjacency* and exchange what they know until both reach the state **Full**. Each router describes its own links in small records, link-state advertisements, which are flooded to all. Now everyone holds the same map. Each router calculates the shortest path to every network and puts the result in its routing table.

| Term | Meaning |
|---|---|
| Router ID | a unique name in the form of an address; set it by hand |
| Cost | the price of a link; the lowest total wins |
| Area | a group of routers sharing one detailed map; area 0 is the centre |
| Hello and dead interval | how often to say hello, and how long silence means death (10 and 40 seconds by default) |
| Passive interface | announce this network but never speak OSPF on it |

**Passive** deserves emphasis. User networks must be announced, but no router should form an adjacency there. Otherwise a visitor's laptop could join and announce itself as the best path to your data centre.

### How long does a repair take?

Repair time = detection + flooding + calculation + installing the routes. On a small network the last three take milliseconds. **Detection dominates.** If the interface goes down on this side, it is instant. If the far side dies silently, you wait for the dead interval: 40 seconds by default, 4 seconds with the settings in this lab, or well below one second with BFD.

### Dynamic does not mean careless

The protocol believes its neighbours. Real designs add: passive interfaces on user networks, authentication between routers, filters on what may enter from other sources, fixed router IDs, a deliberate cost on every link, and alarms when the number of neighbours changes.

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

Aminata reads it aloud. "Nobody typed a route. The link between Bo and Kenema has *two* next hops: both ways cost the same, so it uses both. The repair took 4,033 milliseconds. Our dead interval is 4 seconds. There is your proof that detection is the whole cost."

## Lab

**1. Install FRRouting:** `sudo apt install frr`. It is the open-source routing suite used in many commercial products. Its commands look like Cisco's, which is useful on your CV. If it starts its own service, stop it: `sudo systemctl disable --now frr`.

**2. Run the lab** in the same folder as `lab.sh` and `routed-lab.sh`.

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

**3. Inspect.** While it runs:

```bash
sudo vtysh -N kfl-ftn -c 'show ip ospf neighbor'
sudo vtysh -N kfl-ftn -c 'show ip ospf database'
sudo vtysh -N kfl-ftn -c 'show ip route ospf'
```

Compare the database on two routers. They should be identical. Explain why that matters.

**4. Measure properly.** Write a loop that cuts and restores the link ten times and records each repair time. Do it with hello and dead at 1 and 4 seconds, and at 10 and 40. Report the median and the worst. Then cut the *Freetown* side and compare.

**5. Engineer the traffic.** The Freetown to Kenema link is a slow radio link. Give it a cost of 100 on both ends (`ip ospf cost 100` under the interface). Show that traffic now goes through Bo, and still uses the radio link when Bo fails.

**6. Attack and defend, in your lab.** Remove `passive-interface lan` in Freetown and start a "laptop" namespace on that network, running OSPF and announcing 10.20.3.0/25. Watch traffic for Kenema go to it. (Why /25?) Now defend: put passive back, add authentication on the router links, and show that the attack fails.

**7. Add Makeni**, connected to Bo. Count the routers you had to change and compare with last lesson.

**8. Write the design document**: diagram, addresses, router IDs, costs with reasons, timers with reasons, security measures, test matrix, measured repair times, and how to go back to static routes if OSPF must be removed.

## Common mistakes

- Timers that differ at the two ends. The neighbours never appear, with no obvious error. Check with `show ip ospf interface`.
- Two routers with the same router ID. Routes appear and vanish without pattern.
- An MTU mismatch, where neighbours stop at the state `ExStart` or `Exchange`. It is a classic interview question.
- Setting timers very low on every link. A busy router that misses a few hellos will tear the network down by itself.

## Go deeper

OSPF calculates paths by Dijkstra's algorithm, with work that grows roughly as links times the logarithm of routers. The real limit is not the calculation but the flooding: in a very large area every flap reaches everyone. Areas and summaries contain it. This is where your week 2 address plan pays off, because a site that can be summarised hides its instability.

During the repair, routers do not update at the same instant. For a few milliseconds one may send to another that still sends back: a **micro-loop**. Large networks use loop-free alternates or segment routing to install a pre-calculated backup path.

Very large data centres often choose **BGP** inside, not OSPF. It limits how far a change spreads, and its policies are explicit. RFC 7938 explains the reasoning and is very readable.

**Think it through:** your manager asks for "sub-second failover everywhere". What do you ask first? (What does a second of outage cost, for which application? Then use BFD where it matters, and check that both paths do not share one cable, one power supply or one provider. Protocols cannot repair a shared failure.)

## Check yourself

1. Neighbours are stuck in `ExStart`. What do you check first?
2. Why is a cost set by hand better than the default?
3. The database is the same everywhere, but one router has a wrong route. What is wrong?

**Answers.** 1: MTU on both ends. 2: old defaults give every link of 100 Mbit/s and above the same cost, so fast and slow look alike. 3: not the protocol's knowledge; look for a static route or a more specific entry that wins.

## Your variation

Replace OSPF with BGP between the three sites, one private AS number for each. Measure the repair time and compare the configuration, the output and the control you gain.

## Workplace note

This project is a portfolio centrepiece: running code, a measured recovery time, an attack and a defence. Put the graph of repair times on the first page. Most candidates say "I know OSPF". You will show four thousand and thirty-three milliseconds, and explain every one.
