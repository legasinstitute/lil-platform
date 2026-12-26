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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Why did it go that way?

Traffic from Freetown to the new scanner network in Bo went to the internet and died there. The route to Bo "is there, I can see it", says the technician. He is right that a route is there. He is wrong about which one was used.

Learn the rule every router on earth follows. It fits in one sentence.

## Concept

### The one rule

A router looks at the destination address, finds every entry in its table that contains it, and uses the **most specific** one: the longest prefix. `/26` beats `/24`, which beats `/16`, which beats the default route `/0`. Cost, speed and age do not matter unless two entries have the *same* prefix.

### The life of one packet

1. The machine compares the destination with its own subnet. If it is not local, it sends to the default gateway, using the **gateway's MAC** but the **final IP**.
2. The router checks the packet, removes the frame, and subtracts one from the time-to-live.
3. It looks up the destination with the rule above, which gives the next hop and the outgoing interface.
4. It finds the MAC of the next hop by ARP and builds a new frame.
5. Repeat until a router has the destination on a directly connected network.

Two things about this deserve attention. **Each router decides alone**, with its own table; nobody holds the whole path. And **the reply is a separate journey** with its own decisions. Every working conversation needs two correct paths.

### Where routes come from

| Source | How | Good for |
|---|---|---|
| Connected | an address on an interface | your own subnets, automatic |
| Static | typed by a person | small sites, default routes, clear intent |
| OSPF, IS-IS | routers share a map and each calculates shortest paths | inside one organisation |
| BGP | networks announce the prefixes they can reach, with policy | between organisations, and in very large data centres |

If two sources offer the *same* prefix, the router compares how much it trusts them. Cisco calls this administrative distance: connected 0, static 1, external BGP 20, OSPF 110. A static route placed deliberately with a worse value than OSPF waits as a **floating** backup.

### Four ways routing goes wrong

- **No route:** the router drops the packet and tells the sender "network unreachable".
- **Black hole:** the route exists and points to somewhere dead. Nothing comes back.
- **Loop:** A sends to B and B sends to A until the time-to-live runs out. Traceroute shows the same two addresses repeating.
- **Missing return route:** the request arrives and the answer cannot get home. It looks exactly like a dead server, and it is the most common fault after changing a network.

## Watch it done

Aminata asks a small model of the Freetown router:

```text
$ python3 lpm.py 10.20.2.77
USE   10.20.2.64/26    via scanner VLAN  preference 1
match 10.20.2.0/24     via warehouse     preference 110
match 10.20.2.0/24     via backup link   preference 200
match 10.20.0.0/16     via core          preference 110
match 0.0.0.0/0        via ISP           preference 0
```

"Five entries match and one wins. The default route has the *best* preference and still loses, because preference only settles ties between equal prefixes. Now the ticket. The new network was 10.20.40.0/24, and the technician had typed 10.20.4.0/24. The default route caught everything else. On a real router I would not read the table at all. I would ask it":

```text
$ sudo ip netns exec kfl-ftn ip route get 10.20.3.10
10.20.3.10 via 10.20.255.4 dev to-ken src 10.20.255.5
```

## Lab

**1. Build the model** and predict before you run it: 10.20.2.10, 10.20.2.127, 10.20.2.128, 10.20.9.1, 8.8.8.8.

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

**2. Improve it.** Remove "warehouse" from the table and look up 10.20.2.10. The backup takes over without anyone touching it. That is a floating static route. Then add a **discard** route for 10.20.0.0/16 and explain what it prevents when a branch is down. (Without it, traffic for the missing branch follows the default route to the provider, who may send it straight back: a loop.)

**3. Read your own table** with `ip route`, or `route print` on Windows. Explain every line. Then use `ip route get` for three destinations.

**4. Follow one packet.** Using `path-lab.sh` from week 1, capture on both sides of the branch router at the same time while you ping the server. For the same packet, compare source and destination MAC, source and destination IP, and time-to-live. Make a table of what changed.

**5. Create the return-path fault.** Delete the core router's route back: `sudo ip netns exec kfl-core ip route del 10.20.1.0/24`. Ping from you to the server. Capture on the server: the requests arrive. Where do the replies die? Write how you would tell this from a dead server without access to it.

**6. Create a loop.** Restore the route, then point it the wrong way on each side for a network that does not exist, 10.20.7.0/24: branch sends to core, core sends to branch. Trace to 10.20.7.1 and explain the output.

## Common mistakes

- Reading the table from the top as if order mattered. It does not.
- Checking the route on the way there and forgetting the way back.
- Pinging from the router itself to test. The router uses the address of its nearest interface, which may have a return path when the users' subnet does not. Test *from* a user machine, or set the source address.
- Typing a route with the wrong mask. `10.20.4.0/22` and `10.20.4.0/24` are both accepted and very different.

## Go deeper

**How OSPF finds shortest paths.** Every router floods a description of its own links, so all of them hold an identical map. Each then runs Dijkstra's algorithm on it with itself as the start. When a link fails, the change is flooded and everyone recalculates, typically within a second or so. Areas keep the map small. You will run it yourself in the project.

**BGP is about policy, not distance.** A network chooses a path first by its own preference, usually money (customers before peers before paid providers), then by the number of networks crossed. BGP trusts what neighbours say, which is why a mistake in one company has more than once pulled traffic for others off course. **RPKI** adds signed statements of who may announce a prefix, and routers can reject the false ones. For a company, the practical steps are to publish these records for your own addresses and to ask your provider whether they filter.

**Longest prefix is also an attack.** Announce a /24 out of someone else's /16, and traffic follows you, because more specific wins.

**Think it through:** two equal links join two sites. You want to use both. What could go wrong if you send packets alternately? (Packets of one connection arrive out of order, TCP takes it for loss and slows down. Routers therefore choose by a hash of addresses and ports, so that each connection stays on one link.)

## Check yourself

1. Table: 0.0.0.0/0 via A, 10.0.0.0/8 via B, 10.20.0.0/14 via C. Where does 10.25.1.1 go?
2. What are the source and destination MAC in the frame that arrives at the server from another subnet?
3. A trace shows 10.0.0.1, 10.0.0.2, 10.0.0.1, 10.0.0.2. What is it?

**Answers.** 1: B, because 10.20.0.0/14 covers 10.20 to 10.23 only. 2: the last router's and the server's. 3: a routing loop.

## Your variation

Extend `lpm.py` to read a real table from `ip -j route` (JSON output) and explain, for a given address, which entry wins and why the runner-up lost.

## Workplace note

Before you change a route, run `ip route get` for three addresses that must keep working, and again afterwards. Ten seconds of habit prevents the classic Friday outage.
