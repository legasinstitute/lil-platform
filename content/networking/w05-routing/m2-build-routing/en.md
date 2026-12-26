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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Join Freetown, Bo and Kenema

Three sites, three links, a triangle. Each site must reach the others. Then I am going to pull a cable, and I want you to tell me *beforehand* what will stop working.

## Concept

### Design the links

Each link between two routers is its own tiny network. We use /31, two addresses and no waste, from the block 10.20.255.0/24 that your plan reserved for links:

| Link | One end | Other end |
|---|---|---|
| Freetown to Bo | 10.20.255.0 | 10.20.255.1 |
| Bo to Kenema | 10.20.255.2 | 10.20.255.3 |
| Kenema to Freetown | 10.20.255.4 | 10.20.255.5 |

Site networks are 10.20.1.0/24 (Freetown), 10.20.2.0/24 (Bo) and 10.20.3.0/24 (Kenema).

### Count the routes

Each router knows its own networks because they are connected. It must be *told* about each remote site. With *n* sites that is *n* - 1 static routes on each router, *n(n - 1)* in total. Three sites need 6. Ten need 90. Thirty need 870, and every new site means a change on every router. This arithmetic is the whole argument for dynamic routing.

### Test the matrix

With three sites there are nine directed pairs, including each site to itself. Test all of them. Testing "Freetown to Bo" and concluding that the triangle works is how one-way faults reach production.

### What happens when a link dies

A static route is a statement, not an observation. When the Freetown to Kenema link fails:

- If the router's **own** interface goes down, the kernel removes routes through it. The destination may then follow a less specific route or none.
- If the failure is **further away**, at the other end or in a switch between them, the router's own interface stays up. The route stays. Packets go into a black hole, though a perfectly good path through Bo exists.

The second case is common and unpleasant: "the link light is green".

## Watch it done

```text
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

Aminata cuts the Kenema end and pings again: two packets sent, none received. "And Freetown still can reach Bo, and Bo still can reach Kenema. The path is there. Nobody told the routers. Now you know why we do not run thirty branches this way."

## Lab

**1. Build it.**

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

**2. Prediction first.** Before cutting anything, write which of the nine tests will fail if the Kenema end of the Freetown to Kenema link goes down. Then:

```bash
sudo ip -n kfl-ken link set to-ftn down
```

Run the nine tests again (repeat the last loop of the script in a file of your own, `matrix.sh`). Explain every difference from your prediction. Look at the routes on *both* routers.

**3. Add backups.** On each router add a second route for each remote site through the third router, with a worse metric:

```bash
sudo ip -n kfl-ftn route add 10.20.3.0/24 via 10.20.255.1 metric 100
```

Cut the link at the Kenema end again, then at the Freetown end. In which case does the backup help? Why not in the other? Check `ip route` each time.

**4. Fix the hidden case.** Write `watchdog.sh`: every second it pings the next hop of the main route, and after three failures it removes that route, putting it back after three successes. Measure how long the repair takes. You have just written a tiny piece of what routing protocols and BFD do.

**5. Find the loop.** With your backups in place, take down Kenema's *site* network: `sudo ip -n kfl-ken link set lan down`. Trace to 10.20.3.10 from pc-ftn. If two routers now point at each other, explain how your backup routes created the loop and how you would prevent it.

**6. Add a fourth site**, Makeni, connected only to Bo. Count how many routers you had to change.

## Common mistakes

- Adding routes in one direction only.
- Pointing a route at an address that is not directly connected. The kernel answers "Nexthop has invalid gateway".
- Using the same metric for main and backup. The kernel refuses the second route.
- Testing from routers and not from the PCs behind them.

## Go deeper

Failure detection sets the floor for recovery. Loss of light on a fibre is seen in milliseconds. A dead neighbour behind a switch is seen only when expected messages stop arriving: 40 seconds with OSPF's default timers, or well under a second with **BFD**, a small protocol that does nothing except say "I am here" many times each second and tell the routing protocol when it stops.

Faster is not always better. A link that fails and returns every few seconds, called *flapping*, can make fast routing change the whole network's paths continuously. Protocols therefore wait longer after each change. The engineering question is always: how much instability will I accept to save how much downtime?

**Think it through:** your watchdog pings the next hop and all is well, but users in Kenema cannot be reached. What did you fail to test? (The next hop answering says nothing about what is behind it. Test something at the far end of the path as well.)

## Check yourself

1. How many static routes do eight fully routed sites need in total?
2. The local interface is up, the remote router is off. What does a static route do?

**Answers.** 1: 8 x 7 = 56. 2: it stays and sends traffic into a black hole.

## Your variation

Generate the static routes from a file that lists sites and links, using a shortest-path search in Python. Compare its output with the routes you typed. You will have written the calculating half of OSPF.

## Workplace note

Before any planned work, write the list of what will stop, send it, then do the work. When your list is right, people begin to trust your changes. When it is wrong, you have found a gap in your understanding while it was still cheap.
