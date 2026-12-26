---
id: m2-wireshark
lang: en
title: "Packet analysis with Wireshark"
minutes: 150
outcomes:
  - "Capture traffic."
  - "Read and filter packets."
  - "See protocols in action."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** See the actual packets

Stop taking the network on faith — look at it. Capture live traffic with Wireshark, filter to what matters, and watch real protocols work: a TCP handshake, a DNS query, an HTTP request — seeing the theory from W1-W3 as actual packets.

## Concept

**Wireshark** captures and dissects packets so you can see exactly what crosses the wire. Core skills: **capture** on an interface, **filter** (by protocol, host, port) so you can find the needle, and **read** a packet's layers (the encapsulation from W1, now visible: Ethernet, IP, TCP/UDP, application). Watching a **TCP handshake** (SYN/SYN-ACK/ACK), a **DNS** query and response, and an **HTTP** request as real captured packets turns abstract theory into something concrete you can verify. Packet analysis is the ground truth of networking — when docs and theory disagree, the capture is right.

## Watch it done

Aminata captures while loading a page: she filters to the server's IP and watches the DNS lookup, then the TCP handshake, then the HTTP GET and response — the whole conversation, layer by layer. 'Everything we've talked about is right here in the packets,' she says. 'When you're unsure what's happening, capture it. The packets don't lie.'

## Lab

1. Capture live traffic with Wireshark while doing something (loading a page, a DNS lookup).
2. Filter to find a TCP handshake, a DNS query/response and an HTTP request.
3. Read each packet's layers and relate them to the encapsulation model.
4. Commit a short annotated report of what you captured.

## Your variation

Capture a UDP exchange (DNS) and a TCP one and point out the concrete difference (handshake vs none) in the packets.

## Workplace note

Packet analysis is the ground truth of networking and a core, widely-valued skill (networking, security, dev). An engineer who can capture and read packets can diagnose problems no amount of guessing would solve.
