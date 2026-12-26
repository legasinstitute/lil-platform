---
id: m1-tcp-udp-ports
lang: en
title: "TCP, UDP and ports"
minutes: 120
outcomes:
  - "Contrast TCP and UDP."
  - "Explain ports and sockets."
  - "Reason about when to use each."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Understand how apps talk

Applications talk through the transport layer. Learn how TCP and UDP differ, what ports and sockets are, and why a given application chooses one protocol — so you understand what's actually happening when two programs communicate.

## Concept

The transport layer gets data to the right **application** on a host via **ports** (a socket = IP + port). **TCP** is connection-oriented and reliable: a handshake, ordered delivery, retransmission of lost data, flow control — at the cost of overhead and latency; it's used where correctness matters (web, email, file transfer). **UDP** is connectionless and fire-and-forget: no handshake, no guarantees, minimal overhead — used where speed beats perfect delivery (DNS, voice, video, games). Understanding this choice explains a huge amount of network behaviour and is essential before you read packets.

## Watch it done

Aminata explains the TCP three-way handshake (SYN, SYN-ACK, ACK) that sets up a reliable connection, versus UDP just sending. She maps common services to ports (80/443, 53, 22) and to their protocol, and explains why a video call uses UDP (a dropped frame beats a stalled call) but a web page uses TCP. 'The protocol choice tells you what to expect,' she says.

## Lab

1. Write an explainer contrasting TCP and UDP (reliability, ordering, overhead, use cases).
2. Explain ports and sockets, with common service-to-port mappings.
3. For several applications, say which transport protocol they use and why.
4. Commit the explainer.

## Your variation

Describe the TCP three-way handshake and what each step establishes — you'll watch it happen next mission.

## Workplace note

Understanding TCP vs UDP and ports is essential for everything from reading packet captures to writing firewall rules to diagnosing why an app behaves as it does. It's the vocabulary of the transport layer.
