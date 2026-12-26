---
id: m4-troubleshooting
lang: en
title: "Network troubleshooting"
minutes: 150
outcomes:
  - "Troubleshoot layer by layer: link, address, gateway, DNS, service."
  - "Use ping, tracert/traceroute, nslookup, Test-NetConnection, nc and curl to isolate faults."
  - "Write a clear incident note with evidence."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** Kissy depot: "no internet"

Kissy depot reports "no internet" on the delivery tablet and the office PC. Abu is there and can run commands if you tell him exactly what to type. Work out where the fault is, remotely, step by step, and write it up so the next technician learns from it.

## Concept

**Work from the bottom up**, and change one thing at a time:

| Step | Question | Windows | Linux |
|---|---|---|---|
| 1 Link | Is it connected? (cable, Wi-Fi) | `ipconfig` | `ip link`, `ip a` |
| 2 Address | Did it get a valid address? A `169.254.x.x` address means DHCP failed. | `ipconfig /all` | `ip a` |
| 3 Gateway | Can it reach the router? | `ping 192.168.10.1` | `ping -c 4 192.168.10.1` |
| 4 Internet by IP | Can it reach beyond? | `ping 1.1.1.1` | `ping -c 4 1.1.1.1` |
| 5 DNS | Do names resolve? | `nslookup www.kfl.example` | `dig +short www.kfl.example` |
| 6 Path | Where does traffic stop? | `tracert 1.1.1.1` | `traceroute 1.1.1.1` (or `tracepath`) |
| 7 Service | Is the port open and answering? | `Test-NetConnection host -Port 443` | `nc -vz host 443`, `curl -I https://host` |

**Read the result:** if step 3 fails, the problem is local (cable, Wi-Fi, router, VLAN). If 3 works but 4 fails, it is the router's internet link or the provider. If 4 works but 5 fails, it is DNS. If everything works but one website fails, check that service (step 7) and its status page.

**Note:** some servers block ping (ICMP). A failed ping alone does not prove a host is down; test the service port.

**Incident note:** what was reported, when; what you tested and the exact results; the cause; the fix; how to prevent it. Short, factual, timestamped.

**Interactive:** Where is the fault?. Abu's PC in Bo has no internet. Climb the ladder from the cable to the website and stop where it breaks.

## Watch it done

Kwame, by phone with Abu:

1. `ipconfig` on the PC: `169.254.33.10`. No DHCP lease.
2. Tablet: also no address. Two devices, same symptom: shared cause.
3. Abu checks the router: power light on, but the "LAN" cable from the switch is in a different port than the label. The switch was moved yesterday.
4. Cable moved back; `ipconfig /renew`; address `192.168.10.57`; `ping 192.168.10.1` OK; `ping 1.1.1.1` OK; `nslookup www.kfl.example` OK.
5. Incident note written in 6 lines, with the lesson: label both ends of uplink cables.

## Lab

1. Run steps 1–7 on your own connection and save commands and output in `CC/W04/troubleshoot-own.md`.
2. Work through the five remote cases in `CC/W04/net-cases/` (Lab Kit). Each case gives you the output of the commands you "ask" for in order; record which commands you would run, what the output tells you, the fault layer and the fix in `CC/W04/net-cases-answers.md`, one `## Case N` section per case.
3. Write one full incident note for case 3 using `CC/W04/incident-note-template.md`; save it as `CC/W04/incident-note-case3.md`.
4. Run `lil-check cc-w04-m4`.

## Your variation

A manager says "just restart the router" for every network problem. When is that reasonable, and what do you lose by always doing it first?

## Check

Answer the questions in this Mission's check.

## Workplace note

Support and network teams follow exactly this layered method (based on the OSI and TCP/IP models), often remotely, guiding non-technical staff. Clear incident notes build a knowledge base and are required in ITIL-style service management.
