---
id: m1b-first-tools
lang: en
title: "First tools: ping, traceroute, and reading a path"
minutes: 120
outcomes:
  - "Use ping, traceroute, ip and ss and state exactly what each one proves."
  - "Explain how traceroute uses the time-to-live field."
  - "Read delay and loss without being misled by a slow or silent hop."
  - "Build a four-machine network to practise on safely."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Read a path for me

The Bo branch says "the internet is slow after the second hop" and has sent a traceroute with a red circle round one line. I think they have circled the wrong thing. Before you answer them, learn the tools on a small network that you fully control, so you know what each line means when nothing is wrong.

## Concept

### Four tools, four questions

| Tool | Question | How it works | What it proves |
|---|---|---|---|
| `ip addr`, `ip route` | What does *this* machine believe about itself? | reads the kernel | your address, mask and way out |
| `ping` | Does the far machine answer, how fast, how often? | ICMP echo request and reply | a working path **both** ways for ICMP |
| `traceroute` | Which routers are on the way there? | packets with a small time-to-live | the forward path only |
| `ss -tulpn` | Which programs are listening here? | reads the kernel | a service is running and on which address |

Always start with the first one. A surprising number of network faults are a wrong address, a wrong mask or a missing gateway on the machine in front of you.

### Time-to-live and the trick behind traceroute

Every IP packet carries a **time-to-live** (TTL), a number between 1 and 255. Each router subtracts one. If it reaches zero the router throws the packet away and sends an ICMP "time exceeded" message back to the sender. It exists so that a packet caught in a routing loop dies instead of circling for ever.

Traceroute turns this safety feature into a map. It sends a packet with TTL 1, and the first router complains, revealing its address. Then TTL 2 reveals the second router, and so on until the target itself answers.

### Reading the numbers

- **Round-trip time** is there and back. Light in fibre covers about 200 km per millisecond, so Freetown to London, roughly 5,000 km in a straight line, can never be faster than about 50 ms there and back, whatever you pay for.
- **Loss** matters more than delay for most work. A few percent of loss can make a file transfer crawl.
- **Jitter** is how much the delay varies. Voice and video suffer from it more than from a steady delay.

### The two lies of traceroute

**A slow middle hop is often not a problem.** Routers forward packets in fast hardware, but they answer traceroute with a small, busy processor that treats it as low priority. If hop 3 shows 180 ms and hops 4 to 9 show 20 ms, hop 3 is only slow at *answering*. Delay is real when it appears at one hop **and stays for every hop after it**.

**Stars do not mean broken.** `* * *` means nobody answered in time. Many routers are told not to. If later hops answer, the silent one is forwarding perfectly well.

There is a third trap: the way back may be different from the way there. Traceroute shows only the forward path, so a problem on the return path appears as delay at a hop that is innocent.

## Watch it done

Aminata builds a branch office, two routers and a server on her laptop and walks the path by hand:

```text
$ ping -c1 -t1 10.20.2.20
From 10.20.1.1 icmp_seq=1 Time to live exceeded

$ traceroute -n -q1 10.20.2.20
 1  10.20.1.1   0.353 ms
 2  10.20.0.2   0.127 ms
 3  10.20.2.20  0.095 ms
```

"I sent one packet with a TTL of 1 and the branch router told on itself. Traceroute does that again and again. And notice that hop 1 is *slower* than hop 3. If I had circled hop 1 in red I would have been wrong: the last hop is what the user feels, and it is the fastest line there."

Then she opens the Bo ticket. Hop 3 is 140 ms, hop 4 is 21 ms, the destination is 24 ms. "They have circled a router that is bad at answering and good at forwarding."

## Lab

**1. Build the practice network.** Save this as `path-lab.sh` and run `bash path-lab.sh up`. It uses Linux *network namespaces*: separate network stacks inside one computer. You will learn to build them yourself in week 4.

Save this as `path-lab.sh`:

```bash
# file: path-lab.sh
# Four machines in a line: you - branch router - core router - server. Usage: bash path-lab.sh up|down
set -euo pipefail
[ "$(id -u)" = 0 ] || exec sudo bash "$0" "$@"
down() { for n in you branch core server; do ip netns del kfl-$n 2>/dev/null || true; done; }
link() { ip link add "$2" netns kfl-$1 type veth peer name "$5" netns kfl-$4
         ip -n kfl-$1 addr add $3 dev $2; ip -n kfl-$4 addr add $6 dev $5
         ip -n kfl-$1 link set $2 up;     ip -n kfl-$4 link set $5 up; }
down; [ "${1:-up}" = down ] && exit 0
for n in you branch core server; do ip netns add kfl-$n; ip -n kfl-$n link set lo up; done
link you    eth0 10.20.1.10/24  branch lan 10.20.1.1/24
link branch wan  10.20.0.1/30   core   wan 10.20.0.2/30
link core   dc   10.20.2.1/24   server eth0 10.20.2.20/24
for r in branch core; do ip netns exec kfl-$r sysctl -qw net.ipv4.ip_forward=1 net.ipv4.icmp_ratelimit=0; done
ip -n kfl-you    route add default via 10.20.1.1
ip -n kfl-branch route add 10.20.2.0/24 via 10.20.0.2
ip -n kfl-core   route add 10.20.1.0/24 via 10.20.0.1
ip -n kfl-server route add default via 10.20.2.1
echo "Ready. Work as the learner's machine with:  sudo ip netns exec kfl-you bash"
```

**2. Become the branch computer** with `sudo ip netns exec kfl-you bash`. Run `ip -br addr` and `ip route`. Write down your address, your mask and your gateway.

**3. Walk the path by hand.** Run `ping -c1 -t1 10.20.2.20`, then `-t2`, then `-t3`. Record who answers each time. Then run `traceroute -n -q1 10.20.2.20` and compare.

**4. Make one hop slow to answer.** In a second terminal:

```bash
sudo ip netns exec kfl-branch nft 'table ip slow { chain o { type filter hook output priority 0; icmp type time-exceeded drop; }; }'
```

Run traceroute again. Hop 1 becomes `*`, but ping still works. You have just made the harmless star from the lesson. Remove it with `sudo ip netns exec kfl-branch nft delete table ip slow`.

**5. Add real delay and loss.** Make the server's link behave like a poor one:

```bash
sudo ip netns exec kfl-core tc qdisc add dev dc root netem delay 40ms 10ms loss 5%
```

Send `ping -c 100 -i 0.1 10.20.2.20`. Record loss, average and `mdev`, which is a measure of jitter. If your system answers "Specified qdisc kind is unknown", its kernel lacks this feature: note it and continue with step 6.

**6. Now use the real internet.** From your normal terminal trace three targets: one near you, one in Europe, one in America. For each, write where the delay appears *and stays*, and compare it with the best that distance allows.

**7. Answer Bo.** Write the reply: what the circled line means, what you would look at instead, and which two commands they should send next time.

Finish with `bash path-lab.sh down`.

## Common mistakes

- Reading a trace from the top and stopping at the first ugly number. Read from the **bottom** up.
- Treating "ping fails" as "machine is down". Many servers and firewalls drop ping.
- Sending five pings and reporting "0% loss". With five samples you cannot see 5 percent loss. Send at least a hundred.
- Forgetting `-n`. Without it the tool looks up names, and a DNS fault makes a healthy path look slow.

## Go deeper

Traceroute's probes are UDP by default on Linux, ICMP on Windows, and can be TCP with `-T -p 443`. A firewall may treat each differently, so the same path can look broken with one and fine with another. When testing a web service, trace with TCP to port 443, because that is the traffic the user sends.

Large networks also spread traffic over several equal paths, choosing by a hash of addresses and ports. Ordinary traceroute changes the UDP port on each probe, so consecutive lines may come from *different* paths and show links that do not exist. Tools such as Paris traceroute and `mtr` keep the fields constant to avoid this.

**Think it through:** a trace shows 20 ms at hop 5 and 95 ms at hop 6 and every hop after. Your colleague says the link from 5 to 6 is overloaded. Give another explanation. (It may simply be long: an undersea cable adds steady delay. Overload usually shows as delay that varies, with loss, and changes with the time of day.)

## Check yourself

1. Traceroute shows `* * *` from hop 7 to 30 and ping to the target works. Is anything broken?
2. Ping gives 0.04 ms to 127.0.0.1 and nothing to your gateway. Which layers are proven?
3. Why can ping succeed one way round and fail the other?

**Answers.** 1: no; something near the target does not answer probes. 2: only your own IP software; nothing about the cable or Wi-Fi. 3: a firewall may allow requests from one side only.

## Your variation

Write `watchpath.sh`, which runs a traceroute every five minutes, saves it with the time, and prints a line only when the list of hops *changes*. Leave it running for a day against a real target. Paths change more often than people think.

## Workplace note

Support teams lose days sending traceroutes to providers who reply "that router deprioritises ICMP". Send instead a hundred-packet ping to the final target, the trace, the time, and the same test from a second location. You will be taken seriously the first time.
