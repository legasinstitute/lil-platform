---
id: m2-build-routing
lang: en
title: "Build and test a routed multi-subnet network"
minutes: 210
outcomes:
  - "Build three routed sites with static routes in both directions."
  - "Test every pair of sites rather than a sample."
  - "Show what a link failure does to static routing."
  - "Design backup routes and state their limits."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Join Freetown, Bo and Kenema

Three sites, three links, a triangle. Each site must reach the others. Then I am going to pull a cable, and I want you to tell me — *beforehand* — exactly what will stop working and what will not. If your prediction is right, I will trust your next change.

## Before you begin

You need root, namespaces, and the `lab.sh` library from week 4 (the project sources it). Everything runs on one machine.

```console
$ mkdir -p ~/lil/net/w05-routing && cd ~/lil/net/w05-routing
$ ls lab.sh >/dev/null 2>&1 && echo "lab.sh present" || echo "copy lab.sh from w04 m2"
lab.sh present
```

The one idea to hold: **a static route is a statement, not an observation.** You tell the router "to reach Kenema, send to this neighbour", and it believes you for ever — even after the neighbour dies, as long as the router's own cable stays plugged in. That single fact produces the black hole you will create on purpose this week, and it is the whole argument for the dynamic routing of the next lesson. You will also learn to test the *matrix* — every site to every other — because a triangle that works one way and not the other is the fault that reaches production when people test a sample instead of the whole.

## Concept

### Design the links

Each link between two routers is its own tiny network. Use `/31`s (two addresses, no waste) from the `10.20.255.0/24` block your week-2 plan reserved for links:

| Link | One end | Other end |
|---|---|---|
| Freetown ↔ Bo | 10.20.255.0 | 10.20.255.1 |
| Bo ↔ Kenema | 10.20.255.2 | 10.20.255.3 |
| Kenema ↔ Freetown | 10.20.255.4 | 10.20.255.5 |

Site networks are `10.20.1.0/24` (Freetown), `10.20.2.0/24` (Bo) and `10.20.3.0/24` (Kenema).

### Count the routes

Each router knows its own networks (connected) but must be *told* about every remote site. With *n* sites that is *n − 1* static routes per router, *n(n − 1)* in all — and every new site means a change on every existing router:

| Sites | Static routes total | Routers touched to add one site |
|---|---|---|
| 3 | 6 | 2 |
| 10 | 90 | 9 |
| 30 | 870 | 29 |

That arithmetic is the entire case for dynamic routing. Hold the numbers; they justify the next lesson.

### Test the matrix

With three sites there are nine directed pairs (including each site to itself). Test all of them. Testing "Freetown → Bo" and declaring the triangle sound is precisely how one-way faults reach production.

### What happens when a link dies

A static route does not notice the world changing. When the Freetown ↔ Kenema link fails:

| Where it fails | The router's own interface | What the route does |
|---|---|---|
| the router's **own** cable/interface goes down | down → kernel removes routes through it | destination falls to a less specific route or none |
| **further away** (far end, or a switch between) | stays up | route stays → packets fall into a **black hole**, though a good path via Bo exists |

The second case is common and nasty: "but the link light is green."

## Watch it done

```console
$ bash routed-lab.sh up
ok    pc-ftn -> 10.20.1.10
ok    pc-ftn -> 10.20.2.10
ok    pc-ftn -> 10.20.3.10
ok    pc-bo -> 10.20.1.10
   ... nine lines, all ok
$ sudo ip netns exec kfl-ftn ip route
10.20.1.0/24 dev lan proto kernel scope link src 10.20.1.1
10.20.2.0/24 via 10.20.255.1 dev to-bo
10.20.3.0/24 via 10.20.255.4 dev to-ken
10.20.255.0/31 dev to-bo proto kernel scope link src 10.20.255.0
10.20.255.4/31 dev to-ken proto kernel scope link src 10.20.255.5
```

Aminata cuts the Kenema end and pings again: two sent, none received. "And Freetown can still reach Bo, and Bo can still reach Kenema. The path is physically there — nobody *told* the routers to use it. Now you know why we do not run thirty branches this way."

## Lab

### Part A. Build the triangle

1. Type the lab. Three routers in a triangle with `/31` links and static routes both ways, ending in the nine-pair matrix test.

Save this as `routed-lab.sh`:

```bash
# file: routed-lab.sh
# Freetown, Bo and Kenema: three routers in a triangle, static routes. Usage: bash routed-lab.sh up|down
source ./lab.sh
clean; [ "${1:-up}" = down ] && exit 0
for r in ftn bo ken; do router $r; run $r sysctl -qw net.ipv4.icmp_ratelimit=0; done
wire ftn to-bo  bo  to-ftn; addr ftn to-bo  10.20.255.0/31; addr bo  to-ftn 10.20.255.1/31
wire bo  to-ken ken to-bo;  addr bo  to-ken 10.20.255.2/31; addr ken to-bo  10.20.255.3/31
wire ken to-ftn ftn to-ken; addr ken to-ftn 10.20.255.4/31; addr ftn to-ken 10.20.255.5/31
i=0; for r in ftn bo ken; do i=$((i+1)); node pc-$r; wire pc-$r eth0 $r lan
  addr $r lan 10.20.$i.1/24; addr pc-$r eth0 10.20.$i.10/24; gw pc-$r 10.20.$i.1; done
route ftn 10.20.2.0/24 10.20.255.1;  route ftn 10.20.3.0/24 10.20.255.4
route bo  10.20.1.0/24 10.20.255.0;  route bo  10.20.3.0/24 10.20.255.3
route ken 10.20.1.0/24 10.20.255.5;  route ken 10.20.2.0/24 10.20.255.2
for a in ftn bo ken; do for n in 1 2 3; do can pc-$a 10.20.$n.10 && echo "ok    pc-$a -> 10.20.$n.10" || echo "FAIL  pc-$a -> 10.20.$n.10"; done; done
```

### Part B. Break it, predict first

2. **Prediction first.** Before cutting anything, write which of the nine tests will fail if the *Kenema end* of the Freetown ↔ Kenema link goes down. Then cut it and re-run the matrix:

```console
$ sudo ip -n kfl-ken link set to-ftn down
```

Explain every difference from your prediction, and look at the routes on *both* routers. **Try it yourself:** before you run it, write the exact count of failing pairs you expect (hint: think about both directions of Freetown↔Kenema, and whether Bo is affected).

3. **Add backups.** On each router add a second route for each remote site through the third router, with a worse metric:

```console
$ sudo ip -n kfl-ftn route add 10.20.3.0/24 via 10.20.255.1 metric 100
```

Cut the link at the Kenema end, then at the Freetown end. In which case does the backup help, and why not in the other? Check `ip route` each time — the answer is in whether the router's *own* interface went down.

### Part C. Watchdog, loop, growth

4. **Fix the hidden case.** Write `watchdog.sh`: every second it pings the next hop of the main route; after three failures it removes that route (and restores it after three successes). Measure the repair time — you have written a tiny piece of what routing protocols and BFD do.
5. **Find the loop.** With backups in place, take down Kenema's *site* network (`sudo ip -n kfl-ken link set lan down`) and trace to `10.20.3.10` from pc-ftn. If two routers now point at each other, explain how the backups created the loop and how you would prevent it.
6. **Add a fourth site**, Makeni, connected only to Bo. Count how many routers you had to change — and feel the *n(n−1)* arithmetic in your hands.

## Common mistakes

- Adding routes in one direction only — the single most common routing fault.
- Pointing a route at an address that is not directly connected (`Nexthop has invalid gateway`).
- Using the same metric for main and backup — the kernel refuses the duplicate.
- Testing from the routers, not from the PCs behind them.

## Go deeper

Failure detection sets the floor on recovery speed. Loss of light on a fibre is seen in milliseconds; a dead neighbour *behind a switch* is seen only when expected messages stop — 40 seconds with OSPF's default timers, or well under a second with **BFD**, a tiny protocol that does nothing but say "I am here" many times a second and tell the routing protocol the instant it stops.

Faster is not always better. A link that fails and returns every few seconds (*flapping*) can make a fast protocol recompute the whole network's paths continuously, so protocols deliberately wait a little after each change. The engineering question is always: how much instability will I tolerate to save how much downtime?

**Think it through:** your watchdog pings the next hop, all is well, yet Kenema users are unreachable. What did you fail to test? *(The next hop answering says nothing about what is behind it — test something at the far end of the path too, not just the neighbour.)*

## Check yourself

1. How many static routes do eight fully routed sites need in total?
2. The local interface is up but the remote router is powered off. What does the static route through it do?
3. You cut the *Kenema end* of the Freetown↔Kenema link. Freetown's route to Kenema still points out that interface. What happens to Freetown→Kenema traffic, and why did the backup (if any) not engage?
4. Adding Makeni (connected only to Bo) required changes on how many routers, and why?
5. Why is testing all nine directed pairs, not just a sample, the point of this lesson?

**Answers.**
1. 8 × 7 = 56 (each of the eight needs seven routes to the others).
2. It stays in the table and forwards traffic into a black hole — the route is a statement, and the statement is now false.
3. Freetown's own interface stayed up, so the route remains and traffic is black-holed. A backup via Bo engages only if it was configured with a worse metric *and* the kernel still considers the primary valid — here the primary's interface is up, so Freetown keeps using it unless a watchdog/metric change removes it.
4. Two: Makeni itself and Bo (its only neighbour), plus routes on Freetown and Kenema to reach Makeni — in a full mesh of static routes, every existing router needs the new site added. The triangle hid how fast this grows.
5. Because a static network can work one direction and fail the other (routes added only one way); a sampled test passes while a one-way fault ships.

## Your variation

Generate the static routes from a file that lists sites and links, using a shortest-path search (Dijkstra) in Python, and compare its output with the routes you typed by hand. You will have written the *calculating* half of OSPF — the next lesson adds the half that floods the map.

## Workplace note

Before any planned work, write the list of what will stop, send it, then do the work. When your list is right, people start trusting your changes; when it is wrong, you have found a gap in your understanding while it was still cheap to find.
