---
id: m1-routing-basics
lang: en
title: "How routing works: packets between networks"
minutes: 150
outcomes:
  - "Predict which route a packet takes using longest prefix match."
  - "Follow a packet hop by hop and state what changes at each router."
  - "Compare static routing, OSPF and BGP and say where each belongs."
  - "Explain asymmetric paths, loops and black holes."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Why did it go that way?

Traffic from Freetown to the new scanner network in Bo went to the internet and died there. "The route to Bo is there, I can see it," says the technician. He is right that a route is there. He is wrong about which one was *used*.

Learn the rule every router on earth follows. It fits in one sentence, and it explains this ticket completely.

## Before you begin

You need Python 3 for the routing model, and root with namespaces for the packet-following labs (the week-1 `path-lab.sh`).

```console
$ mkdir -p ~/lil/net/w05-routing && cd ~/lil/net/w05-routing
$ python3 -c "import ipaddress; print('ready')"
ready
```

The one idea to hold: **each router decides alone, by one rule — longest prefix match — and the reply is a separate journey that decides again.** No router holds the whole path; each looks only at the destination address and its own table, picks the most specific matching route, and forwards one hop. Two facts fall out of that and cause most routing faults: a path there does not guarantee a path back (asymmetry), and "the route exists" never answers "which route won?". By the end you will predict the winner every time and prove it with one command.

## Concept

### The one rule

A router reads the destination address, finds **every** table entry that contains it, and uses the **most specific** — the longest prefix. `/26` beats `/24` beats `/16` beats the default route `/0`. Cost, speed, age and "preference" do not enter into it **unless two entries have the same prefix length**; only then is the tie broken by trust.

### The life of one packet

1. The sending machine compares the destination with its own subnet. Not local → send to the default gateway, using the **gateway's MAC** but keeping the **final destination IP**.
2. The router receives the frame, strips it, and subtracts one from the time-to-live (TTL).
3. It looks up the destination by the rule above, yielding the next hop and outgoing interface.
4. It finds the next hop's MAC by ARP and builds a **new** frame.
5. Repeat until some router has the destination on a directly connected network.

Two things deserve attention. **Each router decides alone** with its own table — nobody holds the whole path. And **the reply is a separate journey** with its own lookups at every hop. Every working conversation needs *two* correct paths, and forgetting the second is the classic post-change outage.

### Where routes come from

| Source | How | Good for |
|---|---|---|
| Connected | an address on an interface | your own subnets, automatic |
| Static | typed by a person | small sites, default routes, explicit intent |
| OSPF / IS-IS | routers share a map; each computes shortest paths | inside one organisation |
| BGP | networks announce reachable prefixes, with policy | between organisations, and in very large data centres |

When two sources offer the **same** prefix, the router compares how much it trusts each. Cisco calls this administrative distance:

| Source | Administrative distance |
|---|---|
| Connected | 0 |
| Static | 1 |
| External BGP | 20 |
| OSPF | 110 |
| (floating static, placed deliberately) | e.g. 200 |

A static route given a worse value than OSPF sits idle as a **floating** backup and takes over only if the OSPF route disappears.

### Four ways routing goes wrong

| Fault | What happens | How it looks |
|---|---|---|
| No route | router drops it, sends "network unreachable" | a fast, clear error |
| Black hole | route exists, points somewhere dead | silence |
| Loop | A→B→A until TTL expires | traceroute shows two addresses repeating |
| Missing return route | request arrives, answer cannot get home | looks exactly like a dead server |

## Watch it done

Aminata asks a small model of the Freetown router which route wins for the scanner address:

```console
$ python3 lpm.py 10.20.2.77
USE   10.20.2.64/26    via scanner VLAN  preference 1
match 10.20.2.0/24     via warehouse     preference 110
match 10.20.2.0/24     via backup link   preference 200
match 10.20.0.0/16     via core          preference 110
match 0.0.0.0/0        via ISP           preference 0
```

"Five entries match, one wins. The default route has the *best* preference number and still loses, because preference only settles ties between equal prefixes — and nothing else here is a /0. Now the ticket: the new network was `10.20.40.0/24` and the technician typed `10.20.4.0/24`. Traffic for `10.20.40.x` matched nothing specific, fell to the default route, and went to the ISP. On a real router I would not read the whole table — I would ask it directly":

```console
$ sudo ip netns exec kfl-ftn ip route get 10.20.3.10
10.20.3.10 via 10.20.255.4 dev to-ken src 10.20.255.5
```

## Lab

### Part A. Model the decision

1. Type the model, then **predict before you run** the winner for each of `10.20.2.10`, `10.20.2.127`, `10.20.2.128`, `10.20.9.1`, `8.8.8.8`.

Save this as `lpm.py`:

```python
# file: lpm.py
"""How a router chooses. Usage: python3 lpm.py 10.20.2.77"""
import ipaddress as ipa, sys
TABLE = [("0.0.0.0/0", "ISP", 0), ("10.20.0.0/16", "core", 110), ("10.20.2.0/24", "warehouse", 110),
         ("10.20.2.64/26", "scanner VLAN", 1), ("10.20.2.0/24", "backup link", 200)]

def lookup(dst):
    dst = ipa.ip_address(dst); hits = [(ipa.ip_network(n), hop, pref) for n, hop, pref in TABLE if dst in ipa.ip_network(n)]
    return sorted(hits, key=lambda h: (-h[0].prefixlen, h[2]))      # longest prefix first, then most trusted source

if __name__ == "__main__":
    for i, (net, hop, pref) in enumerate(lookup(sys.argv[1])):
        print(f"{'USE  ' if i == 0 else 'match'} {str(net):16} via {hop:13} preference {pref}")
```

```console
$ python3 lpm.py 10.20.2.77
USE   10.20.2.64/26    via scanner VLAN  preference 1
match 10.20.2.0/24     via warehouse     preference 110
match 10.20.2.0/24     via backup link   preference 200
match 10.20.0.0/16     via core          preference 110
match 0.0.0.0/0        via ISP           preference 0
```

2. **Watch a floating backup.** `10.20.2.10` matches both the `/24` via warehouse (110) and the `/24` via backup (200). Same prefix → the trust number decides → warehouse wins. **Try it yourself:** predict which `via` wins for `10.20.2.10`, then confirm; then mentally remove the warehouse line and say which takes over and why that is exactly a floating static route.
3. **Read your own table.** `ip route` (or `route print` on Windows) — explain every line, then use `ip route get` for three destinations and check each against the rule.

### Part B. Follow a packet, then break the path

4. **Follow one packet.** Using `path-lab.sh` from week 1, capture on both sides of the branch router while you ping the server. For the *same* packet, compare source MAC, destination MAC, source IP, destination IP and TTL across the router, and make a table of what changed and what did not. (The IPs stay; the MACs and TTL change — that is routing in one table.)
5. **Create the return-path fault.** Delete the core router's route back: `sudo ip netns exec kfl-core ip route del 10.20.1.0/24`. Ping from `kfl-you` to the server; capture on the server — the requests arrive, the replies die. Write how you would recognise this from a genuinely dead server *without* access to the server.
6. **Create a loop.** Restore the route, then for a non-existent `10.20.7.0/24` point branch → core and core → branch. Trace to `10.20.7.1` and explain the repeating output and why it eventually stops (TTL).

## Common mistakes

- Reading the table top-to-bottom as if order mattered. It does not — longest prefix wins regardless of position.
- Checking the route there and forgetting the route back. Two paths, always.
- Pinging *from the router* to test. The router sources from its nearest interface, which may have a return path the users' subnet lacks. Test from a user machine, or set the source address.
- Typing a route with the wrong mask. `10.20.4.0/22` and `10.20.4.0/24` are both valid and very different — exactly the ticket's bug in reverse.

## Go deeper

**How OSPF finds shortest paths.** Every router floods a description of its own links, so all routers hold an identical map; each then runs Dijkstra's algorithm on that map with itself as the start. A failed link is flooded and everyone recalculates, usually within about a second. Areas keep the map small. You will run it in this week's project.

**BGP is about policy, not distance.** A network prefers a path first by its own policy (usually money — customer routes before peer before paid-provider), then by the number of networks crossed. BGP trusts what neighbours announce, which is why one company's mistake has more than once pulled other networks' traffic off course. **RPKI** adds signed statements of who may announce a prefix so routers can reject false ones; for a company the practical steps are to publish those records for your own addresses and to ask your provider whether they filter.

**Longest prefix is also an attack.** Announce a `/24` carved out of someone else's `/16` and traffic follows *you*, because more specific wins — the mechanism behind many route hijacks.

**Think it through:** two equal links join two sites and you want to use both. What breaks if you simply alternate packets? *(Packets of one connection arrive out of order; TCP reads that as loss and slows down. Routers instead hash the addresses and ports so each connection sticks to one link — same total capacity, no reordering.)*

## Check yourself

1. Table: `0.0.0.0/0` via A, `10.0.0.0/8` via B, `10.20.0.0/14` via C. Where does `10.25.1.1` go?
2. What are the source and destination MAC in the frame that arrives at the server from another subnet?
3. A trace shows `10.0.0.1, 10.0.0.2, 10.0.0.1, 10.0.0.2, …`. What is it?
4. Two routes to `10.20.2.0/24` exist — one via OSPF (110), one a static (200). Which is used, and what is the static one called?
5. A ping from the branch *router* to a server works, but users on the branch *subnet* cannot reach it. What single cause should you check first?

**Answers.**
1. B. `10.20.0.0/14` covers `10.20`–`10.23` only, so it does not contain `10.25.1.1`; the next most specific that matches is `10.0.0.0/8` via B.
2. The last router's MAC (source) and the server's MAC (destination). The IPs are still the original sender and the server; only the frame is local to that last hop.
3. A routing loop — two routers handing the packet back and forth until its TTL reaches zero.
4. The OSPF route (lower administrative distance, 110, wins the tie at equal prefix). The 200 static is a *floating* static route, a standby that appears only if the OSPF route goes away.
5. A missing return route for the users' subnet. The router's own interface has a return path the user subnet does not — which is exactly why you must test from a user machine, not the router.

## Your variation

Extend `lpm.py` to read a real table from `ip -j route` (JSON) and, for a given address, print which entry wins and a line on why the runner-up lost (shorter prefix, or equal prefix but less trusted). You now have a "why did it go that way?" tool for real routers.

## Workplace note

Before you change a route, run `ip route get` for three addresses that must keep working, and run it again afterwards. Ten seconds of that habit prevents the classic Friday-evening outage where a new route quietly swallowed traffic that used to work.
