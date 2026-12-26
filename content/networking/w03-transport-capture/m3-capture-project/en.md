---
id: m3-capture-project
lang: en
title: "Project: capture and diagnose a network problem"
minutes: 210
outcomes:
  - "Turn a complaint into a question that a capture can answer."
  - "Tell refused, filtered and lossy connections apart from evidence."
  - "Calculate loss and its effect from a capture."
  - "Write a diagnosis that another team accepts."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Three complaints, one afternoon

> **A.** "The new stock app says *connection refused*." (Kenema warehouse)
> **B.** "The finance portal just hangs. No error." (Freetown finance)
> **C.** "The main site is slow. Sometimes. Not always." (everyone)

The help desk closed all three as "network issue". I reopened them. They are three different problems for three different people. Find out which, prove it, and write each one so that the right team starts work today.

## Concept

### Three signatures

| What the client sends | What comes back | Meaning | Who acts |
|---|---|---|---|
| `SYN` | `RST, ACK` at once | the machine is reachable and nothing listens on that port | application owner |
| `SYN`, repeated | nothing | something drops it silently, or the host does not exist | firewall or network team |
| `SYN` | `SYN, ACK`, then gaps and repeats | the path works but loses packets | network team, or the overloaded device |

The first two look the same to an angry user and are opposites to an engineer. "Refused" is a *fast, honest no*. "Hangs" is *silence*.

### Why loss feels like "sometimes"

If the lost packet is the `SYN`, the client waits a full second before trying again, because it does not yet know how long the path takes. If it is in the middle of a large transfer, the receiver notices the gap and asks again within about one round trip. If it is the **last** packet of a small answer, nothing follows to reveal the gap, so a timer must run out, at least 200 ms on Linux. So the same 1 percent loss gives one user an extra 30 ms and another a second or more. "Sometimes slow" is exactly what random loss looks like.

### A method that does not wander

1. Write the complaint as a testable question.
2. List the possible causes and what each would look like *in packets*.
3. Capture with a filter that would show every one of them.
4. Compare. Rule causes out by name.
5. State the conclusion, the packets that prove it, and how sure you are.
6. Name the next test that could prove you wrong.

Step 2 before step 3 is what separates diagnosis from staring.

## Watch it done

For complaint A, Aminata's capture has two packets:

```text
1  0.000000  10.20.9.10 → 10.20.9.20  TCP  74  37892 → 8080 [SYN]
2  0.000036  10.20.9.20 → 10.20.9.10  TCP  54  8080 → 37892 [RST, ACK]
```

She writes:

> **Conclusion:** the server 10.20.9.20 is reachable from Kenema, and nothing is listening on port 8080.
> **Evidence:** packet 2, a reset from the server's own address 0.036 ms after the request.
> **Ruled out:** cable, routing and address faults, since an answer came back. A firewall that silently drops, for the same reason.
> **Still possible:** a firewall configured to *reject* rather than drop, which also sends a reset.
> **Next test:** on the server run `ss -tlnp | grep 8080`. If it shows nothing, start the service. If it shows `127.0.0.1:8080`, the app is listening only to itself and must be told to listen on the network.
> **Owner:** stock application team.

"That took three minutes," she says, "and nobody can send it back to me."

## Lab

**1. Create the evidence.** This script builds a client and a server, plants the three faults and records a capture of each. Do not read the firewall part until you have finished your diagnosis.

Save this as `faults.sh`:

```bash
# file: faults.sh
# Three complaints, three captures. Usage: bash faults.sh   (writes case-a.pcap, case-b.pcap, case-c.pcap)
set -euo pipefail
[ "$(id -u)" = 0 ] || exec sudo bash "$0" "$@"
clean() { ip netns pids kfl-srv 2>/dev/null | xargs -r kill 2>/dev/null || true; for n in cli srv; do ip netns del kfl-$n 2>/dev/null || true; done; }
clean; trap clean EXIT
for n in cli srv; do ip netns add kfl-$n; ip -n kfl-$n link set lo up; done
ip link add eth0 netns kfl-cli type veth peer name eth0 netns kfl-srv
ip -n kfl-cli addr add 10.20.9.10/24 dev eth0; ip -n kfl-srv addr add 10.20.9.20/24 dev eth0
ip -n kfl-cli link set eth0 up; ip -n kfl-srv link set eth0 up
c() { ip netns exec kfl-cli "$@"; }; s() { ip netns exec kfl-srv "$@"; }
s python3 -c 'import http.server as h;h.ThreadingHTTPServer(("",80),h.SimpleHTTPRequestHandler).serve_forever()' >/dev/null 2>&1 &
s nft -f - <<'N'
table inet f { chain input { type filter hook input priority 0;
  tcp dport 8443 drop
  tcp dport 80 numgen random mod 100 < 25 drop
  }
}
N
sleep 1
record() { local f=$1; shift; ip netns exec kfl-cli tcpdump -Z root -i eth0 -U -w "$f" tcp 2>/dev/null & local p=$!; sleep 1; "$@" >/dev/null 2>&1 || true; sleep 1; kill $p; wait $p 2>/dev/null || true; chmod 644 "$f"; }
record case-a.pcap c curl -m 4 http://10.20.9.20:8080/      # "The new app says connection refused"
record case-b.pcap c curl -m 6 http://10.20.9.20:8443/      # "The portal just hangs"
record case-c.pcap c bash -c 'for i in $(seq 12); do curl -s -m 8 http://10.20.9.20/ >/dev/null || true; done'   # "The site is slow, sometimes"
ls -l case-?.pcap
```

**2. Diagnose A, B and C** with Wireshark or tshark. For each, follow the six-step method and fill in the same six headings as the example.

**3. Quantify C.** Work out:

- the share of data-carrying packets that were sent again;
- for each page request, the time from `SYN` to the last packet. Use `gaps.sh` from the previous lesson, or your own;
- the median and the worst.

Then explain why some requests were fast and others took more than a second, pointing at the exact packets.

**4. Test your theory.** Write the prediction first: "if loss is the cause, then with loss removed the slowest request will take less than X". Change the drop rule in the script to 0 percent, record again, and compare.

**5. Write the three tickets**, each to the right team, each no longer than the example.

**6. Write the improvement.** The help desk closed these as one problem. Give them a five-line decision guide, for people who do not read packets, that would have sorted the three complaints correctly from the user's words and one command.

## Common mistakes

- Writing "network issue". It names no cause and no owner.
- Concluding from what you did *not* see without checking the capture filter. A capture of `tcp` cannot show the DNS failure.
- Reporting loss without a direction. A capture on the client that shows the client repeating itself means that either its data or the acknowledgement was lost. You need the server's side to know which.
- Stopping at the first odd packet. There is always an odd packet.

## Go deeper

Linux detects loss in several ways. Three duplicate acknowledgements trigger a **fast retransmit** without waiting for a timer. Selective acknowledgements (SACK) tell the sender exactly which pieces are missing. RACK and tail loss probes shorten the worst case, the lost last packet, by sending a probe after about two round trips. In your capture for C, look for the difference between a repeat after a few milliseconds and one after 200 ms or a full second, and name the mechanism.

**Think it through:** a firewall administrator proposes to change all "drop" rules to "reject" so that users see errors faster. Give one argument for and one against. (For: inside the company, fast clear failures save hours. Against: at the internet edge, answering confirms that the address exists and spends resources on every scan.)

## Check yourself

1. A capture on the server shows `SYN` arriving and `SYN-ACK` leaving, repeatedly. What does the client see, and where is the fault?
2. Why does the wait double between `SYN` attempts?

**Answers.** 1: a hang; the answers are lost on the way back. 2: exponential back-off, so that a struggling network is not flooded by retries. Some systems first send several at equal one-second intervals.

## Your variation

Add a fourth fault, D, of your own design, and give the capture to another learner without telling them the cause. Good choices: a server that accepts and then takes five seconds to answer, or one that closes the connection halfway through the file.

## Workplace note

A strong incident ticket has a conclusion, evidence, what was ruled out, the next test and an owner. Teams that write this way stop playing tennis with tickets. Copy the format into your own template today.
