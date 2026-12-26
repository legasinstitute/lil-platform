---
id: m1-models-encapsulation
lang: en
title: "The TCP/IP model and encapsulation"
minutes: 90
outcomes:
  - "Explain the TCP/IP layers."
  - "Describe encapsulation."
  - "Trace data through the layers."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Build the mental model everything rests on

Before touching a cable or a config, build the model: how the TCP/IP layers stack, and how your data gets wrapped at each layer on the way out and unwrapped on the way in. Explain it so a KFL colleague could follow.

## Concept

Networking makes sense through the **TCP/IP model**: link (Ethernet/Wi-Fi), internet (IP), transport (TCP/UDP), application (HTTP, DNS...). Each layer adds its own header as data goes down the stack to be sent (**encapsulation**) and strips it on the way back up — like putting a letter in an envelope, in a mailbag, on a truck. This layering is why the internet works: each layer does one job and trusts the others. Get this model straight and every later topic (addressing, routing, ports, firewalls) has an obvious place to live.

## Watch it done

Aminata draws a web request going down the stack: HTTP data wrapped in a TCP segment (ports), wrapped in an IP packet (addresses), wrapped in an Ethernet frame (MACs), onto the wire — and unwrapped in reverse at the server. 'Every problem you'll ever debug lives at one of these layers,' she says. 'Knowing which is half the fix.'

## Lab

1. Write a clear explainer of the TCP/IP layers and what each does.
2. Show encapsulation: trace a web request down the stack and back up, naming each header.
3. Use an everyday analogy that actually holds.
4. Commit the explainer with a diagram.

## Your variation

Map a few familiar things (a web page, a DNS lookup, a Wi-Fi connection) to the layer each lives at.

## Workplace note

A solid layered mental model is what lets a network engineer localise any problem to a layer in seconds. Without it, troubleshooting is random guessing across the whole stack.
