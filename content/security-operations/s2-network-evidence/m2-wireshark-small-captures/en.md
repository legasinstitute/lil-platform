---
id: m2-wireshark-small-captures
lang: en
title: "Wireshark on small captures"
minutes: 180
outcomes:
  - "Open, filter and follow streams in Wireshark and tshark."
  - "Use display filters for hosts, protocols, DNS, HTTP and TLS handshakes."
  - "Extract evidence from a capture: requests, clear-text credentials, transferred files."
  - "Handle a capture as evidence: hash it, work on a copy, cite frame numbers."
kit: "lil-soc@0.1.0"
signoff: {expert: pending, date: pending}
book: complete
---
## Ticket

**From:** Wanjiru Kamau
**Subject:** Full packets for ten minutes

For the suspicious HR laptop, the firewall team captured ten minutes of full packets while the beacon was active. Zeek told us *that* something happened; the capture shows *exactly* what — the server name it asked for, the files it moved, any clear text. Learn to find that evidence in a PCAP quickly, without drowning in forty-eight thousand frames.

## Before you begin

The lab gives you three small captures under `SOC/S2/pcaps/`, all synthetic and using documentation IP ranges. You work with `tshark` (the command-line Wireshark) here so your steps are repeatable and citable; the same display filters work in the Wireshark GUI if you have it.

```console
$ ls -la SOC/S2/pcaps/
hr-laptop.pcapng   branch-login.pcapng   printer.pcapng
$ tshark -r SOC/S2/pcaps/hr-laptop.pcapng -q -z io,stat,0 2>/dev/null | tail -3
```

The one idea to hold: **a packet capture is the ground truth, but it is huge, so your skill is not reading it — it is narrowing it.** A log told you a host misbehaved; the PCAP proves precisely what it did, but only if you can go from 48,000 frames to the handful that matter with three or four display filters. The workflow is always the same: survey the conversations, filter to the suspect flow, follow or export the content, and cite every claim by frame number — all while treating the file as evidence you must not alter. Master that narrowing and a capture becomes the most convincing artifact in any investigation; skip it and you drown.

## Concept

A **PCAP** holds full packets: every header and, for unencrypted protocols, the payload. Captures are large, so SOCs take them selectively — one host, one time window — rather than continuously.

### Display filters (applied after capture)

| Filter | Shows |
|---|---|
| `ip.addr == 10.40.12.33` | all traffic to or from a host |
| `ip.src == 10.40.12.33 && tcp.dstport == 443` | outbound HTTPS from it |
| `dns` / `dns.qry.name contains "cloudsync"` | DNS / a specific query |
| `http.request` / `http.request.method == "POST"` | HTTP requests / uploads |
| `tls.handshake.type == 1` | TLS Client Hello |
| `tls.handshake.extensions_server_name` | SNI values (add as a column) |
| `tcp.flags.syn == 1 && tcp.flags.ack == 0` | connection attempts |
| `frame contains "password"` | raw byte search (clear text only) |

### GUI features worth knowing

**Statistics > Conversations** (who talked to whom, with byte totals); **Statistics > Protocol Hierarchy** (what protocols are present); **Follow > TCP Stream** (reconstruct one conversation as text); **File > Export Objects > HTTP** (pull files transferred over HTTP); and right-click any field to **Apply as Filter** or **Apply as Column**.

### tshark for repeatable answers

```bash
# every DNS query, most-asked first
tshark -r hr-laptop.pcapng -Y "dns.flags.response==0" -T fields -e dns.qry.name \
  | sort | uniq -c | sort -rn | head
# every TLS Client Hello with the destination and the SNI it asked for
tshark -r hr-laptop.pcapng -Y "tls.handshake.type == 1" \
  -T fields -e ip.dst -e tls.handshake.extensions_server_name
# the conversation table, by bytes
tshark -r hr-laptop.pcapng -q -z conv,tcp
```

`Follow > TCP Stream` reassembles a clear-text conversation into something readable — here, a branch login crossing in the clear (the password field is shown by position, never copied into a note):

```text
USER deploy
331 Password required for deploy
PASS ********            <- frame 214: ftp.request.arg, clear-text password sent
230 Login successful
```

### Evidence handling

Work on a **copy**. Record the file's **SHA-256 before and after** your analysis to prove you did not change it. Cite the **frame number** for everything you report. Never paste a captured password into a ticket or chat — note where it is, not what it is.

```bash
sha256sum SOC/S2/pcaps/hr-laptop.pcapng          # record before
# ... analysis ...
sha256sum SOC/S2/pcaps/hr-laptop.pcapng          # must be identical
```

**Interactive:** Ten minutes of packets — 48,000 frames, and one of them is the evidence. Narrow it with four filters and watch the haystack become a needle.

## Watch it done

Wanjiru opens `hr-laptop.pcapng` — 48,000 frames. **Statistics > Conversations**: most bytes go to Microsoft 365, and one steady flow goes to `198.51.100.199` (the beacon from Mission 1). She filters TLS Client Hellos and reads the SNI: `updates.cloudsync-cdn.example` — a name dressed up to look like a content-delivery network. She filters `http.request` and finds one clear-text `GET /stage2/cfg.bin` to a *different* IP, with User-Agent `Microsoft BITS/7.8` — a real Windows component being impersonated. The Conversations view is where she started — one flow stands out from the Microsoft 365 bulk:

```text
Address A        Address B          Bytes A→B   Bytes B→A
10.40.12.33      52.x (Microsoft)      1.2 MB      4.8 MB   normal
10.40.12.33      198.51.100.199        48 KB       9 KB     steady, small, odd
```

**Export Objects > HTTP** gives her `cfg.bin`, 2 KB; she records its SHA-256 and files it as evidence without ever opening it. Every claim in her note carries a frame number, and the capture's hash is unchanged at the end.

## Lab

The kit provides three captures in `SOC/S2/pcaps/` (each under 20 MB).

1. **`hr-laptop.pcapng`** — top conversations by bytes; all SNI values; all clear-text HTTP requests; and any objects transferred over HTTP (hash them, do not open them).
2. **`branch-login.pcapng`** — a legacy FTP and an HTTP Basic login. Find the credentials that cross in clear text, the server, and the frame numbers. Explain why this is a finding and what should replace it. Record where the password is, not the password itself:

```bash
tshark -r branch-login.pcapng -Y "ftp.request.command in {USER PASS}" \
  -T fields -e frame.number -e ftp.request.command -e ftp.request.arg
```

3. **`printer.pcapng`** — what is the printer talking to, and is that expected?
4. Record the **SHA-256 of each capture before and after** your analysis.
5. Write `SOC/S2/m2/notes.md` with the frame number on the same line as every claim, the capture hashes recorded, and no password copied in. Run `lil-check soc-s2-m2`.

**Try it yourself:** run the FTP filter above on `branch-login.pcapng`. You will see the `USER` argument but you are asked *not* to record the `PASS` argument in your notes. Write the one line you *would* put in the note that proves a clear-text password was sent, without reproducing it (hint: cite the frame number and the field name).

## Common mistakes

- Scrolling the packet list instead of filtering. With 48,000 frames, the display filter is the tool; reading top to bottom is not analysis.
- Opening an exported object to "see what it is". Exported objects can be malware; you hash and store them, you do not run or open them.
- Pasting a recovered password into the ticket. It is sensitive evidence — cite its location (frame and field), never its value.
- Trusting `Follow > TCP Stream` on TLS. It reconstructs the bytes, but on an encrypted stream those bytes are ciphertext; the stream view is readable only for clear-text protocols.
- Skipping the before/after hash. Without it you cannot prove the capture is unaltered, and an unverifiable capture is weak evidence.

## Go deeper

Packet analysis is slower than log analysis, which is exactly why SOCs use it the way Wanjiru did — to *confirm and detail* a lead that logs surfaced, not to go fishing. A good instinct is: Zeek/logs tell you *where* to look and *which ten minutes* to capture; the PCAP tells you *what precisely* happened in those ten minutes. Capturing continuously on a busy link produces terabytes nobody can store or search, so selective capture (by host, by time, triggered by an alert) is the norm.

The User-Agent trick in the worked example — malware announcing itself as `Microsoft BITS/7.8` — is worth remembering: attackers impersonate legitimate components to blend in, so a User-Agent is a clue, never proof. The strong evidence is the combination (the look-alike SNI *and* the staging download *and* the beacon timing), which is why this mission feeds the Mission 5 investigation note rather than standing alone.

**Think it through:** you filter `http.request` and find nothing at all, yet Conversations shows megabytes leaving the host. Does "no HTTP requests" mean nothing was uploaded? *(No — the traffic is almost certainly HTTPS, so the requests are encrypted and invisible to an `http` filter. You pivot to `tls.handshake.extensions_server_name` for the destination name and to the byte counts for volume; absence of clear-text HTTP is the normal case, not evidence of innocence.)*

## Check yourself

1. Which display filter shows only TLS Client Hello packets, and what do you then add to see the requested server name?
2. What does `Follow > TCP Stream` do, and when is its output readable?
3. What two things must you do before analysing a capture, to keep it sound as evidence?
4. You find megabytes leaving a host but zero clear-text HTTP requests. What is the most likely explanation?
5. You recover a clear-text password in a capture. How do you record it in the ticket?

**Answers.**
1. `tls.handshake.type == 1`; then add `tls.handshake.extensions_server_name` (the SNI) as a column.
2. It reassembles the full conversation between two endpoints into one view; it is readable only when the protocol is not encrypted.
3. Work on a copy, and record the file's SHA-256 (so you can show it is unchanged afterwards).
4. The traffic is HTTPS (encrypted), so the uploads are there but invisible to an `http` filter — pivot to SNI and byte counts.
5. Cite its location — the frame number and the field (e.g. `ftp.request.arg` in frame N) — and state that a clear-text password was sent; never paste the password value itself.

## Your variation

Write the single `tshark` command that lists every DNS query name in `hr-laptop.pcapng` with how many times it was asked, most frequent first, and say in one line why you filtered to queries (responses excluded).

## Workplace note

Clear-text credentials found in a capture are a common and serious audit finding, and how you handle them is itself assessed: they are sensitive evidence, so they are cited by location and never pasted into tickets or chats. An analyst who can go from an alert to a frame-numbered, hash-verified account of what a host actually did — without mishandling the evidence along the way — is doing exactly the work a world-class SOC expects.
