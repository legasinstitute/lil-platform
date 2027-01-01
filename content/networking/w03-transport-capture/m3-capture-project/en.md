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
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Three complaints, one afternoon

> **A.** "The new stock app says *connection refused*." (Kenema warehouse)
> **B.** "The finance portal just hangs. No error." (Freetown finance)
> **C.** "The main site is slow. Sometimes. Not always." (everyone)

The help desk closed all three as "network issue". I reopened them. They are three different problems for three different people. Find out which, prove it from packets, and write each one so the right team starts work today — not after another round of tennis with the help desk.

## Before you begin

This is the week-three capstone. It uses `tcpdump`/`tshark` and `gaps.sh` from m2, and network namespaces like the earlier labs. You need root. Everything you need is generated locally by one script — no real users' traffic is touched.

```console
$ mkdir -p ~/lil/net/w03-project && cd ~/lil/net/w03-project
$ command -v tshark tcpdump curl nft >/dev/null && echo "tools present"
tools present
```

The one idea to hold: **a diagnosis is a claim plus the packets that prove it plus an owner.** "Network issue" is none of those — it names no cause, no evidence and nobody to act. Your job this week is to replace three "network issue" tickets with three claims a named team cannot hand back. The discipline that makes that possible is to write down what each possible cause would *look like in packets* before you open the capture, so you are comparing against a prediction instead of staring at frames hoping for a feeling.

## Concept

### Three signatures

Most "it won't connect" complaints are one of three packet signatures, and two of them look identical to the user yet are opposites to an engineer:

| What the client sends | What comes back | Meaning | Who acts |
|---|---|---|---|
| `SYN` | `RST, ACK` at once | the machine is reachable; nothing is listening on that port | application owner |
| `SYN`, repeated | nothing | something drops it silently, or the host does not exist | firewall / network team |
| `SYN` | `SYN, ACK`, then gaps and repeats | the path works but loses packets | network team, or an overloaded device |

"Refused" is a **fast, honest no** — a reset arrives in microseconds. "Hangs" is **silence** — the client retries and waits. To the user both are "it doesn't work"; to you they point at completely different teams.

### Why loss feels like "sometimes"

The same 1 percent loss hurts different requests by wildly different amounts, which is exactly why users say "sometimes":

| Which packet is lost | How fast the loss is noticed | Felt delay |
|---|---|---|
| the initial `SYN` | client waits a fixed timeout (it has no RTT estimate yet) | ~1 second |
| a packet mid-transfer | receiver sees the gap and asks again within ~1 RTT | tens of ms |
| the **last** packet of a small reply | nothing follows to reveal the gap, so a timer must expire | ≥200 ms (Linux) |

So one user gets an extra 30 ms and another a full second, from the identical fault. "Sometimes slow" is the signature of random loss, not of a confused user.

### A method that does not wander

1. Write the complaint as a testable question.
2. List the possible causes and what each would look like *in packets*.
3. Capture with a filter that would show every one of them.
4. Compare. Rule causes out by name.
5. State the conclusion, the packets that prove it, and how sure you are.
6. Name the next test that could prove you wrong.

Step 2 before step 3 is the whole difference between diagnosis and staring.

## Watch it done

For complaint A, Aminata's capture is two packets:

```text
1  0.000000  10.20.9.10 → 10.20.9.20  TCP  74  37892 → 8080 [SYN]
2  0.000036  10.20.9.20 → 10.20.9.10  TCP  54  8080 → 37892 [RST, ACK]
```

She writes the ticket in the six-heading shape:

> **Conclusion:** the server 10.20.9.20 is reachable from Kenema, and nothing is listening on port 8080.
> **Evidence:** packet 2 — a reset from the server's own address, 0.036 ms after the request.
> **Ruled out:** cable, routing and address faults (an answer came back); a firewall that silently drops (same reason).
> **Still possible:** a firewall set to *reject* rather than *drop*, which also sends a reset.
> **Next test:** on the server, `ss -tlnp | grep 8080`. Nothing → start the service. `127.0.0.1:8080` → the app listens only to itself and must be told to listen on the network.
> **Owner:** stock application team.

"That took three minutes," she says, "and nobody can send it back to me."

## Lab

### Part A. Create the evidence

1. This script builds a client and a server in namespaces, plants the three faults, and records a capture of each complaint. **Do not read the firewall section until you have finished diagnosing** — the point is to reach the cause from the packets, not from the setup.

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

### Part B. Diagnose

2. **Diagnose A, B and C** with Wireshark or tshark. For each, follow the six-step method and fill in the same six headings as the example. A is refused; B and C you must tell apart by their signatures, not by peeking at the script.
3. **Quantify C.** Compute the share of data-carrying packets sent again; for each page request, the time from `SYN` to the last packet (use `gaps.sh` from m2, or your own); and the median and worst. Then explain, pointing at exact packets, why some requests were fast and others took over a second.
4. **Test your theory.** Write the prediction first — "if loss is the cause, then with loss removed the slowest request drops below X". Change the `< 25` drop rule to `< 0`, re-record, and compare. **Try it yourself:** before re-recording, write down the number X you expect the slowest request to fall under, then check whether you were right.

### Part C. Report and improve

5. **Write the three tickets**, each to the right team, each no longer than the example — conclusion, evidence, ruled out, still possible, next test, owner.
6. **Write the improvement.** The help desk closed all three as one problem. Give them a five-line decision guide, for people who do not read packets, that would have sorted the three from the user's words plus one command (for example: *"refused" → ask the app team to check the service is running; "hangs with no error" → network team checks the firewall; "sometimes slow" → network team checks for loss on the path*).

## Common mistakes

- Writing "network issue". It names no cause and no owner, and it is why these three were closed wrongly in the first place.
- Concluding from what you did *not* see without checking the capture filter. A capture of `tcp` cannot show a DNS failure — absence of evidence is not evidence here.
- Reporting loss without a direction. A client capture that shows the client repeating itself means either its data or the acknowledgement was lost; you need the server side to know which.
- Stopping at the first odd packet. There is always an odd packet; keep going until the signature is clear.

## Go deeper

Linux detects loss several ways, and you can name each from a capture. Three duplicate acknowledgements trigger a **fast retransmit** without waiting for a timer. Selective acknowledgements (SACK) tell the sender exactly which pieces are missing. RACK and tail-loss probes shorten the worst case — the lost last packet — by sending a probe after about two round trips instead of a full timeout. In your capture for C, compare a retransmit that happened a few milliseconds after the gap (fast retransmit) with one that waited 200 ms or a full second (a timeout), and name the mechanism each time.

**Think it through:** a firewall administrator proposes changing all "drop" rules to "reject" so users see errors faster. Give one argument for and one against. *(For: inside the company, a fast clear failure saves hours of "it hangs" tickets. Against: at the internet edge, a reject confirms the address exists and spends a reply on every scan — silence is the safer default facing the internet.)*

## Check yourself

1. A capture on the server shows `SYN` arriving and `SYN-ACK` leaving, repeatedly. What does the client experience, and where is the fault?
2. Why does the wait double between successive `SYN` attempts?
3. Complaint A returned a RST in 0.036 ms. Why does that single packet rule out a cabling or routing fault?
4. In capture C you see a retransmission 3 ms after a gap, and another 1 second after a different gap. What distinguishes the two situations?
5. The help desk wants one command users can run that separates "refused" from "hangs". What would you give them?

**Answers.**
1. The client experiences a hang — its SYNs are answered but the `SYN-ACK`s are lost on the way back, so it keeps retrying. The fault is on the return path (often an asymmetric firewall), not at either host.
2. Exponential back-off: an unanswered SYN might mean a struggling network, so doubling the wait avoids adding to the flood. (Some stacks first send a few at equal 1-second spacing.)
3. An answer came back at all — and fast — so packets reach the server and return. A cabling or routing fault would give silence, not a prompt reset.
4. The 3 ms one is a fast retransmit (three duplicate ACKs revealed the gap immediately, mid-stream). The 1 s one is a timeout — likely the lost packet was the last of a reply, with nothing behind it to trigger a fast retransmit.
5. `curl -m 4 -sS http://host:port/` — a near-instant "Connection refused" means the port is reachable and nothing listens (app team); a 4-second timeout with no error means silence (network/firewall team).

## Your variation

Add a fourth fault, D, of your own design, capture it, and give the pcap to another learner without telling them the cause. Good choices: a server that accepts the connection and then takes five seconds to answer (server-thinking, not network), or one that closes the connection halfway through the file (a RST mid-transfer). Writing the fault teaches the signature as well as reading it does.

## Workplace note

A strong incident ticket has a conclusion, evidence, what was ruled out, the next test and an owner. Teams that write this way stop playing tennis with tickets, because there is nothing to bat back — the claim is proven and the owner is named. Copy the six-heading format into your own template today; it is the single most useful thing in this week.
