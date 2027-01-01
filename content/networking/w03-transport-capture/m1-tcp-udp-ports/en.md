---
id: m1-tcp-udp-ports
lang: en
title: "TCP, UDP and ports"
minutes: 150
outcomes:
  - "Explain ports, sockets and how one server handles thousands of connections."
  - "Describe the TCP handshake, reliability and closing, and what UDP leaves out."
  - "Measure what loss and delay do to each protocol."
  - "Choose a transport for an application and defend the choice."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Choose the transport for the scanners

The developers are writing new software for the warehouse scanners. Half of them want TCP "because it is reliable". The other half want UDP "because it is fast". Kenema's link loses packets every afternoon.

I do not want opinions. Send numbered messages over both on a bad link and count what arrives. Bring me a table, not an argument.

## Before you begin

You need Python 3 and the four-machine `path-lab.sh` from week 1 (m1b). You will run a server in one namespace and a client in another, then spoil the link between them and watch each protocol react. Root is needed for the namespaces.

```console
$ mkdir -p ~/lil/net/w03-transport && cd ~/lil/net/w03-transport
$ python3 --version
Python 3.12.3
$ command -v ss ip >/dev/null && echo "tools present"
tools present
```

The one idea to hold: **TCP and UDP are both built on the same unreliable IP underneath.** IP may lose, duplicate or reorder packets. TCP spends round trips hiding that from you; UDP hands it to you untouched and gets out of the way. Neither is "better" — they make opposite trades, and your job is to know which trade your application needs. By the end you will have *measured* the difference on a lossy link instead of guessing.

## Concept

### Ports and sockets

IP delivers to a machine. A **port** — a number from 0 to 65535 — delivers to a program on it. Servers wait on well-known ports; your side of a connection gets a temporary (ephemeral) one, usually high-numbered:

| Port | Service |
|---|---|
| 22 | SSH |
| 53 | DNS |
| 80 | HTTP |
| 443 | HTTPS |
| 5432 | PostgreSQL |
| 32768+ | your side's ephemeral ports (Linux) |

A connection is identified by **four values together**: source address, source port, destination address, destination port. That single fact explains how one web server on port 443 serves ten thousand people at once, and how one laptop opens ten tabs to it: all ten connections share the server's `(address, 443)` and differ only in the laptop's ephemeral port.

### TCP: a reliable stream on an unreliable network

IP may lose, repeat or reorder packets. TCP hides all of it:

| Mechanism | What it does |
|---|---|
| Handshake (SYN, SYN-ACK, ACK) | each side announces and confirms a starting sequence number — one round trip before any data |
| Sequence numbers + acknowledgements | every byte is numbered; the receiver acknowledges what it has; anything unacknowledged is resent |
| In-order delivery | data reaches the program only in order — a missing piece blocks everything behind it (head-of-line blocking) |
| Flow control (window) | the receiver states how much it can accept, so a fast sender cannot drown a slow reader |
| Congestion control | the sender probes for the path's speed and slows on loss |
| Closing (FIN / RST) | each direction closes with FIN; a RST ends it at once — what you get when nothing is listening |

TCP gives a **stream of bytes, not messages.** Two `send`s may arrive as one `recv`, or one as two. The program must mark where a message ends — by a length or a separator. Forgetting this is one of the most common bugs in network software, and you will reproduce it below so you never ship it.

### UDP: a postcard

UDP adds only ports, a length and a checksum to IP — eight bytes — and nothing else. No handshake, no resend, no ordering, no slowing down. A datagram arrives whole or not at all. It suits:

- **one question, one answer** (DNS): a handshake would cost more than the query;
- **data that is worthless when late** (live voice): a syllable repeated half a second later is worse than a gap;
- **many receivers at once** (multicast), which TCP cannot do;
- **building your own transport** — QUIC does this under HTTP/3.

"UDP is faster" is a half-truth. It starts sooner and never waits, because it does not care whether anything arrived. If your application then needs reliability, you must write it yourself — and TCP has had forty years of practice.

### Choosing

| Question | If yes |
|---|---|
| Must every message arrive? | TCP or QUIC |
| Is a late message worthless? | UDP |
| One small request and reply, safe to repeat? | UDP is possible |
| Can the user wait ~200 ms more after a loss? | TCP |
| Will you end up writing acknowledgements yourself? | Stop — use TCP |

## Watch it done

Aminata sends 200 numbered messages through the week-1 practice network over both protocols, first on a clean link, then with delay, jitter and 10 percent loss. She builds one program that does both and prints a line per protocol:

```console
$ bash path-lab.sh up
Ready. Work as the learner's machine with:  sudo ip netns exec kfl-you bash
$ sudo ip netns exec kfl-server python3 transport.py serve 10.20.2.20 &
$ sleep 1; sudo ip netns exec kfl-you python3 transport.py send 10.20.2.20
TCP  sent 200  arrived 200  in order True  0.03 s
UDP  sent 200  arrived 200  in order True  0.01 s
```

On a clean link you cannot tell them apart — which is exactly why both halves of the team were sure they were right. Now she spoils the core link with delay, jitter and loss and runs the client again. The TCP line still reads `arrived 200 in order True`, a little slower; the UDP line reads something like `arrived 181 in order False` and finishes instantly — it cannot even tell you *which* nineteen it lost.

"Every scan is a delivery someone signed for," she says. "We cannot lose one, and nobody notices three hundredths of a second. TCP — and I have the table to prove it to the developers."

## Lab

### Part A. Build and run the test program

1. Type the program. It runs a combined TCP+UDP server, and a client that sends numbered messages over each and asks the server how many arrived and whether they were in order.

Save this as `transport.py`:

```python
# file: transport.py
"""Send numbered messages over TCP and UDP and count what arrives.
Usage: python3 transport.py serve IP   |   python3 transport.py send IP [count]"""
import socket, sys, threading, time
PORT = 7000

def serve(ip):
    u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); u.bind((ip, PORT))
    t = socket.create_server((ip, PORT))
    def udp():
        got = []
        while True:
            m, who = u.recvfrom(64)
            if m == b"report": u.sendto(f"{len(set(got))} {got == sorted(got)}".encode(), who); got = []
            else: got.append(int(m))
    threading.Thread(target=udp, daemon=True).start()
    while True:
        c, _ = t.accept()
        with c, c.makefile("rw") as f:
            got = [int(x) for x in iter(f.readline, "end\n")]
            f.write(f"{len(got)} {got == sorted(got)}\n"); f.flush()

def send(ip, n):
    b = time.time()
    with socket.create_connection((ip, PORT)) as c, c.makefile("rw") as f:
        for i in range(n): f.write(f"{i}\n"); f.flush()
        f.write("end\n"); f.flush(); got, order = f.readline().split()
    print(f"TCP  sent {n}  arrived {got}  in order {order}  {time.time()-b:.2f} s")
    u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); u.settimeout(1); b = time.time()
    for i in range(n): u.sendto(str(i).encode(), (ip, PORT))
    spent = time.time() - b; time.sleep(0.3)            # let late messages land before asking
    for _ in range(20):                      # the report can be lost too, so ask again
        u.sendto(b"report", (ip, PORT))
        try: got, order = u.recvfrom(64)[0].decode().split(); break
        except socket.timeout: got = order = "?"
    print(f"UDP  sent {n}  arrived {got}  in order {order}  {spent:.2f} s")

if __name__ == "__main__":
    serve(sys.argv[2]) if sys.argv[1] == "serve" else send(sys.argv[2], int((sys.argv + ["200"])[3]))
```

2. **Run it on a clean network.** Bring up the week-1 lab, start the server in `kfl-server`, and run the client from `kfl-you`:

```console
$ bash path-lab.sh up
$ sudo ip netns exec kfl-server python3 transport.py serve 10.20.2.20 &
$ sleep 1; sudo ip netns exec kfl-you python3 transport.py send 10.20.2.20
TCP  sent 200  arrived 200  in order True  0.03 s
UDP  sent 200  arrived 200  in order True  0.01 s
```

3. **Make the link bad** and run the client again at 1, 5, 10 and 20 percent loss. On a real machine `netem` does this in one line:

```bash
sudo ip netns exec kfl-core tc qdisc replace dev dc root netem delay 10ms 8ms loss 5%
```

If your kernel lacks `netem`, drop packets with the firewall instead — the lesson's point survives either way:

```bash
sudo ip netns exec kfl-core nft 'table inet lossy { chain f { type filter hook forward priority 0; numgen random mod 100 < 5 drop; }; }'
```

Repeat each setting five times; random loss needs repeats. Record messages arrived and time taken, and plot both against loss. **Try it yourself:** predict, before you run 20 percent loss, whether TCP's *time* or UDP's *arrived count* will move more. Then run it and see which you got right.

### Part B. See the sockets and prove there are no messages

4. **See the four values.** While a transfer runs, look at the sockets in both namespaces:

```bash
sudo ip netns exec kfl-you ss -tan
```

Find the row for your connection and read off the four values (local address:port, peer address:port). After it ends, find the socket in `TIME-WAIT` and note why it lingers (see Go deeper).

5. **Prove TCP has no message boundaries.** This tiny loopback program sends three separate writes, fast, and prints how many reads the other end needed to get them. Because TCP is a byte stream, the counts usually differ — the three messages arrive fused.

Save this as `streaming.py`:

```python
# file: streaming.py
"""Show that three TCP sends are not three reads. Runs entirely on localhost."""
import socket, threading, time
reads = []

def server(ready):
    s = socket.create_server(("127.0.0.1", 0)); ready.append(s.getsockname()[1]); ready.append(s)
    c, _ = s.accept()
    time.sleep(0.2)                      # let all three writes pile up in the buffer
    while True:
        chunk = c.recv(4096)
        if not chunk: break
        reads.append(chunk.decode())
    c.close()

ready = []
th = threading.Thread(target=server, args=(ready,)); th.start()
while len(ready) < 2: time.sleep(0.01)
port = ready[0]
c = socket.create_connection(("127.0.0.1", port))
for msg in ("ONE", "TWO", "THREE"):
    c.send(msg.encode())                 # three separate sends
c.close(); th.join()
print(f"sent 3 messages as 3 writes")
print(f"receiver needed {len(reads)} read(s): {reads}")
print("the three messages arrived fused -> a byte stream has no message boundaries")
```

```console
$ python3 streaming.py
sent 3 messages as 3 writes
receiver needed 1 read(s): ['ONETWOTHREE']
the three messages arrived fused -> a byte stream has no message boundaries
```

One read, not three — `ONETWOTHREE`. Now fix it the way real protocols do: put a length or a separator in front of each message so the receiver knows where one ends. (`transport.py` already does this with a `\n` after every number.)

### Part C. Decide

6. **Write a one-page decision** for the scanner team: your measured table of loss against delivery and time, the choice, and the single fact that would change it (for example, if scans were worthless when late, you would reconsider).

## Common mistakes

- Testing only on your own fast network and declaring UDP reliable. It is reliable until the link is not.
- Trusting one run. Random loss needs repeats before you quote a number.
- Treating "connection refused" and "connection timed out" as the same. **Refused** is an answer — the machine is alive and nothing is listening (a RST). **Timed out** is silence — a firewall, a wrong address, or a dead machine.
- Opening a new TCP connection for every small message. The handshake costs more than the data; keep connections open.
- Forgetting message framing and shipping the `ONETWOTHREE` bug to production.

## Go deeper

**Throughput has a formula.** For a long transfer with loss rate *p*, segment size *MSS* and round-trip time *RTT*, classic TCP reaches roughly `1.22 × MSS / (RTT × √p)`. With 1,460-byte segments, 100 ms RTT and 1 percent loss that is about 1.4 Mbit/s — on *any* link, even a 10-gigabit one. Loss and distance, not raw bandwidth, are often the real limit. Newer algorithms (CUBIC, BBR) behave differently; BBR in particular is designed not to treat every single loss as congestion.

**A window can also be the limit.** To fill a link you must keep `bandwidth × RTT` bytes in flight. For 100 Mbit/s at 200 ms that is 2.5 MB; if the window is smaller, the link stays partly idle however fast it is.

**TIME-WAIT is a feature, not a leak.** The side that closes first holds the four values reserved for a while (60 s on Linux) so a delayed packet from the old connection cannot be mistaken for part of a new one on the same four-tuple.

**Think it through:** a transfer to London runs at 1.4 Mbit/s over a 50 Mbit/s line, RTT 100 ms. The provider offers to double the bandwidth. Do you accept? *(Measure loss first. If it is near 1 percent, the formula already explains the speed and doubling bandwidth changes nothing. Fix the loss, use several parallel connections, or put a copy of the data closer to London.)*

## Check yourself

1. Two browser tabs on one laptop connect to the same site. Which of the four connection-identifying values differ between them?
2. How many round trips must pass before the first byte of application data can be sent over a new TCP connection?
3. A UDP program works in the office and "randomly" fails in Kenema. What do you suspect, and how would you confirm it in one measurement?
4. `streaming.py` sent three messages and the receiver read one. Is that a bug in TCP, in the program, or neither? What is the fix?
5. You see a socket stuck in `TIME-WAIT` for a minute after a clean close. Is something broken?

**Answers.**
1. Only the laptop's ephemeral source port. Source address, destination address and destination port (443) are all identical.
2. One — the SYN/SYN-ACK/ACK handshake costs one round trip before data; the client can send data with its final ACK.
3. Loss the program never checks for. Confirm by running the same traffic over the lossy link with counts (as `transport.py` does) — the UDP arrived-count drops while TCP's holds.
4. Neither is broken. TCP is a byte stream with no message boundaries, and the program relied on there being some. The fix is framing: prefix each message with its length, or delimit with a separator the data cannot contain.
5. No. `TIME-WAIT` is deliberate — it reserves the four-tuple briefly so a late packet from the finished connection cannot be confused with a new one.

## Your variation

Make the UDP version reliable: number each datagram, acknowledge each one, and resend after a timeout. Measure your reliable-UDP against TCP at 10 percent loss. Most learners finish with a UDP that is slower than TCP — and a great deal more respect for the forty years of engineering inside the original.

## Workplace note

Developers and network teams blame each other because neither side brings numbers. A small table of loss against delivery, taken from the real link, ends the argument in one meeting and makes you the person both teams call next time. "I measured it" beats "I think" every time it is said.
