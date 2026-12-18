---
id: m2-wireshark-small-captures
lang: en
title: "Wireshark on small captures"
minutes: 180
outcomes:
  - "Open, filter and follow streams in Wireshark and tshark."
  - "Use display filters for hosts, protocols, DNS, HTTP and TLS handshakes."
  - "Extract evidence from a capture: requests, credentials sent in clear text, transferred files."
kit: "lil-soc@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Wanjiru Kamau
**Subject:** Full packets for ten minutes

For the suspicious HR laptop, the firewall team captured ten minutes of full packets. Zeek told us *that* something happened; the capture shows *exactly* what. Learn to find evidence in a PCAP quickly, without drowning in it.

## Concept

A **PCAP** holds full packets: every header and, for unencrypted protocols, the content. Captures are large, so SOCs take them selectively (a host, a time window).

**Wireshark display filters** (applied after capture):

| Filter | Shows |
|---|---|
| `ip.addr == 10.40.12.33` | traffic to or from a host |
| `ip.src == 10.40.12.33 && tcp.dstport == 443` | outbound HTTPS from it |
| `dns` / `dns.qry.name contains "cloudsync"` | DNS / specific queries |
| `http.request` / `http.request.method == "POST"` | HTTP requests / uploads |
| `tls.handshake.type == 1` | TLS Client Hello |
| `tls.handshake.extensions_server_name` | SNI values (add as a column) |
| `tcp.flags.syn == 1 && tcp.flags.ack == 0` | connection attempts |
| `frame contains "password"` | raw search (clear text only) |

**Useful features**: **Statistics > Conversations** (who talked to whom, bytes), **Statistics > Protocol Hierarchy**, **Follow > TCP Stream** (reconstruct a conversation), **File > Export Objects > HTTP** (files transferred over HTTP), right-click a field to **Apply as Filter** or **Apply as Column**.

**tshark** is the command-line version, good for repeatable answers:

```bash
tshark -r hr-laptop.pcapng -Y "dns.qry.name" -T fields -e frame.time -e ip.src -e dns.qry.name | sort | uniq -c | sort -rn | head
tshark -r hr-laptop.pcapng -Y "tls.handshake.type == 1" -T fields -e ip.dst -e tls.handshake.extensions_server_name
```

**Evidence handling**: work on a copy, record the file's SHA-256 before and after, and note frame numbers for everything you report.

**Visual:** the step-through "Ten minutes of packets" narrows 48,000 frames to the 30 that matter with four filters.

## Watch it done

Wanjiru opens `hr-laptop.pcapng`: 48,000 frames. **Statistics > Conversations** shows most bytes to Microsoft 365 and one steady flow to `198.51.100.199`. Filter `tls.handshake.extensions_server_name`: the SNI is `updates.cloudsync-cdn.example`. Then `http.request`: one clear-text `GET /stage2/cfg.bin` to a different IP, User-Agent `Microsoft BITS/7.8`. **Export Objects > HTTP**: `cfg.bin`, 2 KB; she hashes it and records it as evidence (never runs it). Frame numbers go in her note.

## Lab

The kit provides three small captures in `SOC/S2/pcaps/` (each under 20 MB, synthetic, documentation IPs): `hr-laptop.pcapng`, `branch-login.pcapng` (a legacy FTP and HTTP login), `printer.pcapng`.

1. For `hr-laptop.pcapng`: top conversations by bytes, all SNI values, all clear-text HTTP requests, and any objects exported over HTTP (hash them; do not open them).
2. For `branch-login.pcapng`: find credentials sent in clear text (FTP and HTTP Basic), the server, and frame numbers. Write why this matters and what should replace it.
3. For `printer.pcapng`: what is the printer talking to, and is it expected?
4. Record SHA-256 of each capture before and after analysis.
5. Write `SOC/S2/m2/notes.md` with the frame number on the same line as every claim; record the capture hashes; never copy a password into the notes. Run `lil-check soc-s2-m2`.

## Your variation

Write the single tshark command that lists every DNS query name and how many times it was asked, most frequent first, for `hr-laptop.pcapng`.

## Check

Answer the questions in this Mission's check.

## Workplace note

Packet analysis is slower than log analysis, so SOCs use it to confirm and to extract detail. Clear-text credentials found in captures are a common audit finding; handle them as sensitive evidence (do not paste them into tickets or chats).
