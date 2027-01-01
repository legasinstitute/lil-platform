---
id: m2-wireshark
lang: en
title: "Packet analysis with Wireshark"
minutes: 180
outcomes:
  - "Capture the right traffic in the right place, lawfully."
  - "Use capture and display filters fluently."
  - "Read a TCP conversation from handshake to close and measure where time goes."
  - "Say what encryption hides and what it leaves visible."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Learn to read what really happened

Users tell you what they felt. Logs tell you what a program thought. Packets tell you what happened. When the application team and the network team disagree, the capture decides.

Learn to take one properly and to read it without drowning. Start with a single web request that you understand completely — one you can account for packet by packet — before you ever open a capture with ten thousand frames.

## Before you begin

You need Wireshark and its command-line tools `tcpdump` and `tshark`. On a student machine: `sudo apt install wireshark tshark tcpdump`. You also need the week-1 lab for a controlled capture, and `curl` for a real one.

```console
$ mkdir -p ~/lil/net/w03-capture && cd ~/lil/net/w03-capture
$ tshark --version | head -1
TShark (Wireshark) 4.2.2
$ command -v tcpdump curl >/dev/null && echo "capture tools present"
capture tools present
```

The one idea to hold: **a capture is ground truth, but only about the point where you took it.** A packet seen at the client is not a packet the server received — it is a packet that left the client. Half of reading captures well is standing in the right place (and sometimes two places at once); the other half is filtering ruthlessly so the one conversation you care about is not buried under thousands you do not.

One rule before any of that: **permission.** A capture can contain passwords, messages and personal data. Capture only on networks you own or are authorised to test, capture only the traffic you need, and store the file like any other sensitive document — at KFL, with a ticket number, a filter, an end time and a deletion date. In many countries capturing other people's traffic without authority is a crime.

## Concept

### Where to stand

A capture shows what passed *that point*, nothing more. Capture at the client and you see what the client sent and received; whether the server got it is still a guess. For hard problems, capture at **both ends** and compare — a packet present on the left and missing on the right was lost between them. On a switch, your machine normally sees only its own traffic, so you need a mirror (SPAN) port or a capture taken on the device itself.

### Two kinds of filter

There are two filter languages and beginners mix them up constantly:

| Kind | When it acts | Language | Example |
|---|---|---|---|
| Capture filter | decides what is *recorded* (excluded traffic is gone for ever) | BPF | `host 10.20.2.20 and tcp port 443` |
| Display filter | decides what is *shown* (change it freely) | Wireshark's own | `ip.addr == 10.20.2.20 && tcp.port == 443` |

Be generous with capture filters and precise with display filters. These display filters earn their keep daily:

| You want | Display filter |
|---|---|
| one conversation | `tcp.stream == 3` (or right-click → Follow) |
| connection attempts | `tcp.flags.syn == 1 && tcp.flags.ack == 0` |
| refused or cut connections | `tcp.flags.reset == 1` |
| packets sent again | `tcp.analysis.retransmission` |
| receiver cannot keep up | `tcp.analysis.zero_window` |
| slow web replies | `http.time > 1` |
| DNS failures | `dns.flags.rcode != 0` |
| the site name in a TLS connection | `tls.handshake.extensions_server_name` |

A warning about the `tcp.analysis.*` fields: they are **not in the packets**. Wireshark computes them by comparing frames, so if the capture missed something, they can mislead. Treat them as Wireshark's opinion, not the wire's fact.

### Reading a conversation as a timeline

Four gaps tell you where the time went in any request/response:

| Gap | From → to | What it measures |
|---|---|---|
| 1 | SYN → SYN-ACK | one round trip — the **network** |
| 2 | request → its ACK | another round trip — still the **network** |
| 3 | that ACK → first byte of the answer | the **server thinking** |
| 4 | first byte → last byte | **transfer** — bandwidth, window, loss |

If gap 1 is 20 ms and gap 3 is 4 seconds, the network is innocent and you can prove it with two numbers. That proof is the whole reason to learn this.

### What encryption hides

With HTTPS you cannot read the request or the answer. You still see the addresses, the ports, the amount and timing of data, and usually the server's name in the first TLS message (the Client Hello's SNI). That is enough to diagnose most performance problems — and it is also why "encrypted" does not mean "invisible".

## Watch it done

Aminata opens a small capture of one page request and reads it line by line:

```text
1  0.000000  10.20.9.10 → 10.20.9.20  TCP   74  44156 → 80 [SYN] Seq=0 Win=64240 MSS=1460
2  0.000034  10.20.9.20 → 10.20.9.10  TCP   74  80 → 44156 [SYN, ACK] Seq=0 Ack=1 Win=65160
3  0.000045  10.20.9.10 → 10.20.9.20  TCP   66  44156 → 80 [ACK] Seq=1 Ack=1
4  0.000119  10.20.9.10 → 10.20.9.20  HTTP 139  GET / HTTP/1.1
5  0.000123  10.20.9.20 → 10.20.9.10  TCP   66  80 → 44156 [ACK] Seq=1 Ack=74
6  0.001542  10.20.9.20 → 10.20.9.10  HTTP 223  HTTP/1.0 200 OK
```

"Lines 1–3 are the handshake: 34 microseconds, so this is a very near machine. Line 4 is the request — 73 bytes of data, because line 5 acknowledges 74, the next byte expected. Line 5 shows the server's *kernel* has it. Line 6 is the server's *program* answering 1.4 milliseconds later. So the network took about 0.03 ms and the program 1.4 ms. When someone tells me the network is slow, I show them lines 5 and 6 and the conversation is over."

## Lab

### Part A. Capture one request you fully understand

1. **Capture your own.** Start Wireshark on your active interface with the **capture** filter `tcp port 80`, then run `curl http://example.com/`, then stop. Right-click a packet → Follow → TCP Stream.
2. **Annotate it.** Copy the packet list into your notes and write beside each line what it is and why it is there. Compute the four gaps by hand.
3. **Compare HTTP with HTTPS.** Capture `curl https://example.com/`, find the server name in the Client Hello (`tls.handshake.extensions_server_name`), and list everything an observer on the same Wi-Fi could learn from each capture. **Try it yourself:** before you look, predict which of these survive encryption — the URL path, the server's domain name, the size of the reply, the cookies. Then check each against the capture.
4. **Read DNS.** Capture `udp port 53` while you look up a name that exists and one that does not; find the response code (`dns.flags.rcode`) of each.

### Part B. Do it from the command line (servers have no screen)

5. Capture to a file and read it without a GUI:

```bash
sudo tcpdump -i any -w web.pcap 'tcp port 80'
```

```bash
tshark -r web.pcap -Y 'tcp.flags.syn==1' -T fields -e frame.time_relative -e ip.src -e tcp.srcport -e ip.dst -e tcp.dstport
```

```bash
tshark -r web.pcap -q -z conv,tcp
```

The first replays the connection attempts; the second summarises every TCP conversation in the file. On a server you live in these, not the GUI.

### Part C. Turn the four gaps into a tool

6. Reading gaps by hand does not scale. This script reads a capture and prints network time, server time and transfer time for every TCP stream in it.

Save this as `gaps.sh`:

```bash
# file: gaps.sh
# Where did the time go? Usage: bash gaps.sh file.pcap
tshark -r "$1" -Y tcp -T fields -E separator=, -e tcp.stream -e frame.time_epoch -e tcp.flags.syn -e tcp.flags.ack -e tcp.len -e tcp.dstport |
awk -F, 'function b(v){return v=="1"||v=="True"}
  b($3)&&!b($4){syn[$1]=$2; port[$1]=$6; n[++k]=$1}
  b($3)&&b($4)&&!($1 in sa){sa[$1]=$2}
  $5>0&&$6==port[$1]&&!($1 in first){req[$1]=$2}
  $5>0&&$6!=port[$1]{if(!($1 in first))first[$1]=$2; last[$1]=$2}
  END{printf "%-7s %-6s %11s %11s %11s\n","stream","port","network ms","server ms","transfer ms"
    for(i=1;i<=k;i++){s=n[i]; if(s in seen)continue; seen[s]=1
      if(!(s in sa)){printf "%-7s %-6s no answer to the connection attempt\n",s,port[s];continue}
      if(!(s in first)){printf "%-7s %-6s %11.2f   connected, but no data came back\n",s,port[s],(sa[s]-syn[s])*1000;continue}
      printf "%-7s %-6s %11.2f %11.2f %11.2f\n",s,port[s],(sa[s]-syn[s])*1000,(first[s]-req[s])*1000,(last[s]-first[s])*1000}}'
```

Run it on the capture from Part B and read each column:

```console
$ bash gaps.sh web.pcap
stream  port     network ms   server ms  transfer ms
0       80             0.03        1.40         0.02
```

Read the script and explain aloud what each `awk` condition selects: the SYN-without-ACK line starts a stream, the SYN+ACK records the reply, the first data toward the server is the request, and data back from the server is the answer. Note its honest limit: "server ms" includes one trip across the network, because the client cannot see the exact instant the server's program replied — only when the reply reached it.

## Common mistakes

- Using a display filter in the capture box. `ip.addr ==` as a capture filter is a syntax error (the box turns red) — capture filters are BPF.
- Panicking at black and red lines. A few retransmissions are normal on Wi-Fi; count them as a *share* of all packets before calling it a problem.
- Believing "TCP checksum incorrect" on your own outgoing packets. The network card fills the checksum in after the capture point (checksum offload) — harmless. The same feature makes you see "packets" far larger than 1,500 bytes.
- Capturing everything for an hour. Decide the question first, then the filter. A focused 2 MB capture beats a 2 GB one you cannot open.

## Go deeper

Capture on a busy server can itself lose packets; `tcpdump` prints "dropped by kernel" at the end — read that line. Use `-s 96` to keep only headers, `-w` to write instead of print, and `-C`/`-W` to rotate files so a long capture never fills the disk.

You can decrypt your **own** TLS sessions for debugging: set `SSLKEYLOGFILE` to a file before starting a browser or curl, and point Wireshark's TLS settings at it. It works because the client hands over its session keys voluntarily — a powerful learning tool. Delete the file afterwards.

**Think it through:** the client's capture shows a request sent and no answer; the server's capture shows the request arriving and an answer leaving. Who is at fault? *(Neither end — the answer was lost on the way back, perhaps because the return path crosses a different firewall that never saw the start of the connection and so dropped the reply as "unsolicited".)*

## Check yourself

1. You see `SYN` three times, at 0, 1 and 3 seconds, and nothing else. What does it mean?
2. The first gap is 180 ms and the third is 5 ms. Where should you spend your effort?
3. Can you prove, from the client's capture alone, that a packet was lost?
4. A display filter `tcp.analysis.retransmission` lights up 200 packets in a capture that is missing its first few seconds. How much do you trust that count?
5. Over HTTPS, which of these can an observer still see: the domain, the URL path, the size of the response?

**Answers.**
1. Silence — the SYNs are being dropped (a firewall or a wrong address). A refusal would have come back as a RST; nothing came back at all.
2. The distance/network is fine (180 ms is just a far server over few round trips if it is one RTT; if it is genuinely 180 ms per RTT, reduce round trips or move closer). The server at 5 ms is not your problem. Spend effort on round-trip count, not the server.
3. No — only that *no answer was seen at this point*. The packet could have been lost on the way there or the way back; one capture cannot distinguish them. You need the other end.
4. Not much. `tcp.analysis.*` is computed by comparing frames; a capture missing the start can invent "retransmissions" that are really just the first frames it ever saw. Treat it as a hint, then confirm against sequence numbers.
5. The domain (from the TLS SNI) and the response size/timing are visible; the URL path and body are encrypted and not.

## Your variation

Capture the first minute after you open your phone's browser on Wi-Fi **that you own**. List the companies contacted before you typed anything — analytics, ad networks, push services. It is a quiet lesson in how much a device says on its own.

## Workplace note

When you hand over a capture, send three lines with it: the question, the packet numbers that answer it, and your conclusion. Nobody opens a 200-megabyte file without a map, and the analyst who provides the map is the one whose findings get believed.
