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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Choose the transport for the scanners

The developers are writing new software for the warehouse scanners. Half of them want TCP "because it is reliable". The other half want UDP "because it is fast". Kenema's link loses packets every afternoon.

I do not want opinions. Send numbered messages over both on a bad link and count what arrives.

## Concept

### Ports and sockets

IP delivers to a machine. A **port**, a number from 0 to 65535, delivers to a program on it. Servers wait on known ports: 22 for SSH, 53 for DNS, 80 for HTTP, 443 for HTTPS, 5432 for PostgreSQL. Your side of a connection gets a temporary port, usually above 32768 on Linux.

A connection is identified by **four values together**: source address, source port, destination address, destination port. That is how one web server on port 443 serves ten thousand people at once, and how one laptop can open ten tabs to it. All ten connections share the server's port and differ in the laptop's.

### TCP: a reliable stream on an unreliable network

IP may lose, repeat or reorder packets. TCP hides this:

- **Handshake.** `SYN`, `SYN-ACK`, `ACK`. Each side announces a starting sequence number and confirms the other's. This costs one round trip before any data moves.
- **Sequence numbers and acknowledgements.** Every *byte* is numbered. The receiver acknowledges what it has. Anything not acknowledged is sent again.
- **Order.** Data is handed to the program only in order. If one piece is missing, everything behind it waits. This is called head-of-line blocking.
- **Flow control.** The receiver states how much it can accept, the *window*.
- **Congestion control.** The sender probes for the speed the path can carry and slows down when it sees loss.
- **Closing.** Each direction closes separately with `FIN`. A `RST` ends it at once, and it is what you get when nothing is listening.

TCP gives a **stream of bytes, not messages**. Two sends may arrive as one read, or one as two. Programs must mark where a message ends, by a length or a separator. Forgetting this is one of the most common bugs in network software.

### UDP: a postcard

UDP adds ports, a length and a checksum to IP, eight bytes in all, and nothing else. No handshake, no repeat, no order, no slowing down. A message arrives whole or not at all. It suits:

- **one question, one answer**, such as DNS: a handshake would cost more than the question;
- **data that is useless when late**, such as live voice: a repeated syllable half a second later is worse than silence;
- **many receivers**, which TCP cannot do;
- **building your own transport**, as QUIC does under HTTP/3.

"UDP is faster" is a half-truth. It starts sooner and never waits, because it does not care. If your application then needs reliability, you must write it yourself, and TCP has had forty years of practice.

### Choosing

| Question | If yes |
|---|---|
| Must every message arrive? | TCP or QUIC |
| Is a late message worthless? | UDP |
| One small request and reply, safe to repeat? | UDP is possible |
| Can the user wait 200 ms more after a loss? | TCP |
| Will you write acknowledgements yourself? | Stop, and use TCP |

## Watch it done

Aminata sends 200 numbered messages through the practice network from week 1, first clean, then with delay, jitter and 10 percent loss:

```text
clean link
TCP  sent 200  arrived 200  in order True  0.00 s
UDP  sent 200  arrived 200  in order True  0.00 s

10 ms delay, 8 ms jitter, 10% loss
TCP  sent 200  arrived 200  in order True  0.03 s
UDP  sent 200  arrived 181  in order False  0.00 s
```

"On a good link you cannot tell them apart, which is why the developers were both sure they were right. On a bad link TCP delivered everything, in order, a little later. UDP finished instantly and lost some, and it cannot even tell you which." She thinks about the scanners. "Every scan is a delivery someone signed for. We cannot lose one, and nobody notices a few hundredths of a second. TCP."

## Lab

**1. Build the test program.**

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

**2. Run it on a clean network.** Start `bash path-lab.sh up` from week 1. In one terminal: `sudo ip netns exec kfl-server python3 transport.py serve 10.20.2.20`. In another: `sudo ip netns exec kfl-you python3 transport.py send 10.20.2.20`.

**3. Make the link bad** and run it again at 1, 5, 10 and 20 percent loss:

```bash
sudo ip netns exec kfl-core tc qdisc replace dev dc root netem delay 10ms 8ms loss 5%
```

If your kernel has no `netem`, drop packets with the firewall instead:

```bash
sudo ip netns exec kfl-core nft 'table inet lossy { chain f { type filter hook forward priority 0; numgen random mod 100 < 5 drop; }; }'
```

Repeat each setting five times. Record messages arrived and time taken, and plot both against loss.

**4. See the sockets.** While a transfer runs, use `ss -tan` in both namespaces. Find the four values that identify the connection. After it ends, find the socket in `TIME-WAIT` and explain why it is still there.

**5. Prove that TCP has no messages.** Write a tiny sender that calls `send` three times quickly and a receiver that prints each `recv`. Show a case where the number of reads differs from the number of sends. Then fix it with a length in front of each message.

**6. Decide.** Write a one-page decision for the scanner team with your measurements, the choice, and what would change it.

## Common mistakes

- Testing only on your own fast network and declaring UDP reliable.
- Trusting one run. Random loss needs repeats.
- Treating "connection refused" and "connection timed out" as the same. Refused is an answer: the machine is alive and nothing is listening. Timed out is silence: a firewall, a wrong address, or a dead machine.
- Opening a new TCP connection for every small message. The handshake costs more than the data. Keep connections open.

## Go deeper

**Throughput has a formula.** For a long transfer with loss rate *p*, segment size *MSS* and round-trip time *RTT*, classic TCP reaches roughly `1.22 x MSS / (RTT x sqrt(p))`. With 1,460-byte segments, 100 ms and 1 percent loss, that is about 1.4 Mbit/s, on *any* link, even a 10-gigabit one. Loss and distance, not bandwidth, are often the limit. Newer algorithms such as CUBIC and BBR behave differently, and BBR is designed to not treat every loss as congestion.

**A window can also be the limit.** To fill a link you must have `bandwidth x RTT` bytes in flight. For 100 Mbit/s at 200 ms that is 2.5 megabytes. If the window is smaller, the link stays partly empty however good it is.

**TIME-WAIT is a feature.** The side that closes first keeps the four values reserved for a while (60 seconds on Linux), so that a delayed packet from the old connection cannot be mistaken for part of a new one.

**Think it through:** a transfer to London runs at 1.4 Mbit/s over a 50 Mbit/s line, RTT 100 ms. The provider offers to double the bandwidth. Do you accept? (Measure loss first. If it is near 1 percent, the formula explains the speed, and bandwidth will change nothing. Fix the loss, use several connections, or put a copy closer.)

## Check yourself

1. Two browser tabs on one laptop connect to the same site. Which of the four values differ?
2. How many round trips before the first byte of data can be sent with TCP?
3. A UDP program works in the office and "randomly" fails in Kenema. What do you suspect?

**Answers.** 1: only the laptop's port. 2: one. 3: loss that the program never checks for.

## Your variation

Make the UDP version reliable: number each message, acknowledge it, and send again after a time-out. Measure it against TCP at 10 percent loss. Most learners end with a slower TCP and much more respect for the original.

## Workplace note

Developers and network teams blame each other because neither shows numbers. A small table of loss against delivery, from the real link, ends the argument and makes you the person both teams call.
