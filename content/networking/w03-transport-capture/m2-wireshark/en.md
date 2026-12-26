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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Learn to read what really happened

Users tell you what they felt. Logs tell you what a program thought. Packets tell you what happened. When the application team and the network team disagree, the capture decides.

Learn to take one properly and to read it without drowning. Start with a single web request that you understand completely.

## Concept

### Before you capture: permission

A capture can contain passwords, messages and personal data. Capture only on networks you own or are authorised to test, only the traffic you need, and store it like any other sensitive file. At KFL that means a ticket number, a filter, an end time and a deletion date. In many countries capturing other people's traffic without authority is a crime.

### Where to stand

A capture shows what passed *that point*. Capture at the client, and you see what the client sent and received. Whether the server got it is a guess. For hard problems capture at **both ends** and compare: a packet present on the left and missing on the right was lost between them. On a switch, your machine normally sees only its own traffic, so you need a mirror port or a capture on the device itself.

### Two kinds of filter

**Capture filters** decide what is recorded. They use the BPF language: `host 10.20.2.20 and tcp port 443`. What you exclude is gone for ever, so be generous.

**Display filters** decide what is shown. They use Wireshark's own language: `ip.addr == 10.20.2.20 && tcp.port == 443`. You can change them freely.

| You want | Display filter |
|---|---|
| one conversation | `tcp.stream == 3` (or right click, Follow) |
| connection attempts | `tcp.flags.syn == 1 && tcp.flags.ack == 0` |
| refused or cut connections | `tcp.flags.reset == 1` |
| packets sent again | `tcp.analysis.retransmission` |
| receiver cannot keep up | `tcp.analysis.zero_window` |
| slow web replies | `http.time > 1` |
| DNS failures | `dns.flags.rcode != 0` |
| the site name in a TLS connection | `tls.handshake.extensions_server_name` |

`tcp.analysis` fields do not exist in the packets. Wireshark works them out by comparing packets, so they can be wrong if the capture missed something.

### Reading a conversation as a timeline

Four gaps tell you where time went:

1. `SYN` to `SYN-ACK`: one round trip. This is the **network**.
2. request to first `ACK`: another round trip. Still the network.
3. that `ACK` to the first byte of the answer: the **server thinking**.
4. first byte to last byte: **transfer**, limited by bandwidth, window and loss.

If gap 1 is 20 ms and gap 3 is 4 seconds, the network is innocent, and you can prove it with two numbers.

### What encryption hides

With HTTPS you cannot read the request or the answer. You still see the addresses, the ports, the amount and timing of data, and usually the server's name in the first TLS message. That is enough to diagnose most performance problems. It is also why "encrypted" does not mean "invisible".

## Watch it done

Aminata opens a small capture of one page request:

```text
1  0.000000  10.20.9.10 → 10.20.9.20  TCP   74  44156 → 80 [SYN] Seq=0 Win=64240 MSS=1460
2  0.000034  10.20.9.20 → 10.20.9.10  TCP   74  80 → 44156 [SYN, ACK] Seq=0 Ack=1 Win=65160
3  0.000045  10.20.9.10 → 10.20.9.20  TCP   66  44156 → 80 [ACK] Seq=1 Ack=1
4  0.000119  10.20.9.10 → 10.20.9.20  HTTP 139  GET / HTTP/1.1
5  0.000123  10.20.9.20 → 10.20.9.10  TCP   66  80 → 44156 [ACK] Seq=1 Ack=74
6  0.001542  10.20.9.20 → 10.20.9.10  HTTP 223  HTTP/1.0 200 OK
```

"Lines 1 to 3, the handshake: 34 microseconds, so this is a very near machine. Line 4 is the request: 73 bytes of data, because the reply acknowledges 74, the next byte expected. Line 5, the server's *kernel* has it. Line 6, the server's *program* answers 1.4 milliseconds later. So the network took 0.03 ms and the program 1.4. If someone says the network is slow, I show them lines 5 and 6."

## Lab

**1. Capture your own.** Start Wireshark on your active interface with the capture filter `tcp port 80`. Run `curl http://example.com/`. Stop. Follow the stream.

**2. Annotate it.** Copy the packet list into your notes and write beside each line what it is and why it is there. Calculate the four gaps.

**3. Compare HTTP with HTTPS.** Capture `curl https://example.com/`. Find the server's name in the Client Hello. List everything an observer on the Wi-Fi could learn from each capture.

**4. Read DNS.** Capture `udp port 53` while you look up a name that exists and one that does not. Find the response code of each.

**5. Use the command line.** Servers have no screen. Repeat step 1 with `sudo tcpdump -i any -w web.pcap 'tcp port 80'`, then read it with:

```bash
tshark -r web.pcap -Y 'tcp.flags.syn==1' -T fields -e frame.time_relative -e ip.src -e tcp.srcport -e ip.dst -e tcp.dstport
tshark -r web.pcap -q -z conv,tcp
```

**6. Write a timing tool.** Turn the four gaps into a script that reads a capture and prints network time, server time and transfer time for each connection:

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

Read the script and explain what each condition selects. Note its limit: "server ms" includes one trip across the network.

## Common mistakes

- Using a display filter as a capture filter. `ip.addr ==` in the capture box gives a syntax error, shown in red.
- Panicking at black and red lines. A few retransmissions are normal on Wi-Fi. Count them as a share of all packets.
- Believing "TCP checksum incorrect" on your own outgoing packets. The network card fills in the checksum after the capture point. It is called offloading and is harmless. The same feature makes you see "packets" far larger than 1,500 bytes.
- Capturing everything for an hour. Decide the question first, then the filter.

## Go deeper

Capture on a busy server can itself lose packets. Tcpdump reports "dropped by kernel" at the end: read that line. Use `-s 96` to keep only headers, `-w` to avoid printing, and `-C` with `-W` to rotate files, so a long capture never fills the disk.

You can decrypt your **own** TLS sessions for debugging. Set the variable `SSLKEYLOGFILE` to a file before starting a browser or curl, and point Wireshark's TLS settings at it. This works because the client hands over its session keys voluntarily. It is a powerful learning tool. Delete the file afterwards.

**Think it through:** the client's capture shows a request sent and no answer. The server's capture shows the request arriving and an answer leaving. Who is at fault? (Neither end. The answer was lost on the way back, perhaps because the return path passes a different firewall that never saw the start of the connection.)

## Check yourself

1. You see `SYN` three times, after 0, 1 and 3 seconds, and nothing else. What does it mean?
2. The first gap is 180 ms, the third is 5 ms. Where should you work?
3. Can you prove from the client's capture alone that a packet was lost?

**Answers.** 1: silence: a firewall drops it, or the address is wrong. 2: distance: bring the content closer or make fewer round trips. 3: only that no answer was seen.

## Your variation

Capture the first minute after you open your phone's browser on Wi-Fi that you own. List the companies contacted before you typed anything.

## Workplace note

When you hand over a capture, send three lines with it: the question, the packet numbers that answer it, and your conclusion. Nobody opens a 200-megabyte file without a map.
