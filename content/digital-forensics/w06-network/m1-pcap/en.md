---
id: m1-pcap
lang: en
title: "Analysing network captures"
minutes: 150
outcomes:
  - "Analyse a packet capture forensically."
  - "Reconstruct network activity."
  - "Extract evidence from traffic."
kit: "lil-digital-forensics@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Fatmata Koroma
**Subject:** Read what crossed the network

Network captures record what actually crossed the wire — a powerful forensic source. Learn to analyse a packet capture (pcap) forensically: reconstruct conversations, identify what happened, and extract evidence from the traffic of a simulated incident.

## Concept

A **packet capture (pcap)** is a recording of network traffic — forensically, a direct record of what communicated with what. Using Wireshark (and the analysis skills from networking, applied investigatively), you **reconstruct conversations** (follow a TCP stream to see an exchange), **identify activity** (what connected where, what protocols, what was transferred), and **extract evidence** (files transferred, credentials sent in the clear, commands, data exfiltration). You read it critically: an unexpected connection, a large outbound transfer (possible exfiltration), traffic to a known-bad address, or unencrypted data that shouldn't be. Network forensics shows the communication that disk and memory can only hint at — it's the record of what actually went over the wire.

## Watch it done

Fatmata analyses a pcap from the incident: she follows a stream to reconstruct an exchange, spots a large outbound transfer to an unfamiliar address (possible exfiltration), and extracts a file that was transferred. 'The pcap is the wire's own record,' she says. 'It shows exactly what communicated and what moved — including data leaving that shouldn't.'

## Lab

1. Analyse a practice pcap from a simulated incident in Wireshark.
2. Reconstruct conversations (follow streams) and identify what happened.
3. Extract evidence from the traffic (transferred files, suspicious connections, exfiltration signs).
4. Commit the analysis and extracted evidence.

## Your variation

Identify one sign of data exfiltration in the capture and explain what made it suspicious.

## Workplace note

Network forensics reconstructs what actually crossed the wire — connections, transfers, exfiltration — evidence disk and memory only hint at. Being able to analyse a pcap investigatively is a core DFIR skill for understanding how an attack communicated and what left the network.
