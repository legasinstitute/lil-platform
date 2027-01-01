---
id: m3-remote-access-project
lang: en
title: "Project: secure remote access for KFL"
minutes: 240
outcomes:
  - "Design remote access around people, devices and needs."
  - "Limit each person to what the job requires, and prove it."
  - "Practise joining, losing a device and leaving."
  - "Write a policy and a user guide that people will follow."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Forty people, one stolen laptop

Forty staff will work remotely two days a week. Yesterday a laptop was taken from a car in Lumley. It took us six hours to find out what it could reach and another two to cut it off.

Design it so that next time each answer takes one minute: what could it reach, and is it out now?

## Before you begin

This is the week-eight capstone. It builds on `wg-lab.sh` from m2 and the `lab.sh` library. You need root and `wireguard-tools`.

```console
$ mkdir -p ~/lil/net/w08-project && cd ~/lil/net/w08-project
$ ls lab.sh wg-lab.sh >/dev/null 2>&1 && echo "prereqs present" || echo "bring lab.sh + wg-lab.sh here"
```

The one idea to hold: **building the tunnel is a tenth of the work; the lifecycle of people and devices is the other nine tenths.** A VPN that cannot answer "what could the stolen laptop reach?" and "is it out now?" within a minute has failed at the only job that matters in an incident. The tunnel identifies the *device* (its key); the firewall behind it decides what that device may *reach*; and the join/change/lose/leave process decides how fast access appears and disappears. You will make access data-driven (two CSV files), prove every allowed and forbidden flow, and run the theft drill with a stopwatch — because security here is something people *do*, not something they buy.

## Concept

### The lifecycle is the design

| Event | What must happen | How fast |
|---|---|---|
| Joins | identity checked, device registered, key made *on the device*, access by role | same day |
| Changes job | old access removed as well as new added | same day |
| Loses a device | key removed, sessions ended, device data protected | minutes |
| Leaves | everything removed, checked by a second person | the same hour |
| Idle 60 days | access suspended automatically | automatic |

### Least privilege for a tunnel

The VPN identifies the device; the **firewall behind it** decides what it may reach. Give access to *roles*, not people one by one: finance reaches the order and finance systems, warehouse managers the dashboard, administrators the management zone *only* from managed devices with a second factor.

### The device matters as much as the person

A perfect tunnel from an infected laptop is a perfect tunnel for the attacker. Minimum conditions — and state how each is *checked*, not merely required:

| Condition | Checked by |
|---|---|
| company-managed | device appears in the management inventory |
| disk encrypted | management attestation |
| updated within 14 days | posture check at connect |
| screen lock + malware protection | management policy |

### Evidence

Record who connected, when, from where, and what was denied; keep it long enough to investigate (say 90 days online, a year archived) and tell staff you do — in most countries this is personal data needing a stated purpose.

## Watch it done

Aminata limits Ama to the order system on 443, tests, then practises the theft:

```console
$ bash remote-access.sh policy
policy loaded
$ bash remote-access.sh test
ama -> 443 open
ama -> 22 closed
$ bash remote-access.sh revoke ama
2026-12-26T11:55:55+00:00 revoked ama
$ sudo ip netns exec kfl-ama ping -c2 -W1 10.20.1.10
2 packets transmitted, 0 received, 100% packet loss
$ sudo ip netns exec kfl-pc-bo ping -c1 -W1 10.20.1.10
64 bytes from 10.20.1.10: icmp_seq=1 ttl=62
```

"One command, Ama is out, and Bo did not notice. The log has the time. What could she reach until then? One port on one server. *That* is the one-minute answer."

## Lab

### Part A. Needs and policy

1. **Gather needs.** Invent six realistic staff in four roles; for each: what they need, from where, how often, and what must *never* be possible.
2. Type the controller and run its policy/test on top of `wg-lab.sh up`.

Save this as `remote-access.sh`:

```bash
# file: remote-access.sh
# Remote access with an access list per person and proof that a revoked laptop is out. Run after: bash wg-lab.sh up
source ./lab.sh
D=/tmp/kfl-wg
case "${1:-}" in
  policy)                                            # Ama may use the order system on 443 only
    run ftn nft -f - <<'N'
table inet vpn { chain forward { type filter hook forward priority filter; policy accept;
  ct state established,related accept
  iifname "wg0" ip saddr 10.99.0.50 ip daddr 10.20.1.10 tcp dport 443 counter accept comment "ama: order system"
  iifname "wg0" ip saddr 10.99.0.50 counter drop comment "ama: nothing else"
  }
}
N
    echo "policy loaded";;
  revoke) run ftn wg set wg0 peer "$(cat $D/$2.pub)" remove; echo "$(date -Is) revoked $2" | tee -a $D/audit.log;;
  test)
    run pc-ftn timeout 6 python3 -c "import socket
a=[socket.create_server(('',p)) for p in (443,22)]
import time; time.sleep(5)" & sleep 1
    for p in 443 22; do run ama nc -z -w1 10.20.1.10 $p && echo "ama -> $p open" || echo "ama -> $p closed"; done; wait;;
  show) run ftn wg show wg0 | sed -E 's/(peer|public key): (.{8}).*/\1: \2.../';;
  *) echo "usage: remote-access.sh policy|revoke NAME|test|show";;
esac
```

```console
$ bash remote-access.sh test
ama -> 443 open
ama -> 22 closed
```

### Part B. Make it data-driven and prove it

3. **Make it data-driven.** Replace the fixed rules with `people.csv` (name, role, public key, inner address, status, approved-by, date) and `roles.csv` (role, destination, protocol, port, reason), and generate both the WireGuard peers and the firewall from them. Setting `status=revoked` must remove the peer *and* its rules.
4. **Prove it.** For each person, test every allowed flow and at least as many forbidden ones. **Try it yourself:** before running the theft drill, predict whether revoking Ama affects Bo's site-to-site tunnel at all, and why.

### Part C. Drills, keys, gateway, documents

5. **Run three drills with a stopwatch.** Theft (phone call → proven removal), job change (finance → warehouse), leaver (with a second checker). Record the times, what slowed you, and what you changed.
6. **Handle the key problem.** The administrator must never see private keys: the user creates the pair, sends the public key, and you verify over a *second* channel that it is really theirs. Explain why that verification is necessary (an attacker who tampers with the first message would enrol their own key).
7. **Plan for the gateway** — a single point of failure and a prime target: updates, monitoring, a second gateway, and how people work if the VPN is down for a day.
8. **Write two documents:** a one-page policy with reasons, and a non-technical user guide (joining, three checks when it fails, what to do when a device is lost, phone number at the top).

## Common mistakes

- One shared config for a whole team — you cannot remove one person, nor tell who did what.
- Removing the VPN peer but leaving webmail and cloud access open — a leaver process covers *everything*.
- A twelve-page policy nobody has read.
- Punishing people who report a lost device late — next time they will not report it at all.

## Go deeper

**Zero-trust access** goes further: instead of joining a network, each request to each application is checked — who, on which device, in what condition, for what — and network position grants no trust. In practice that is an identity-aware proxy in front of each application; it suits web apps well and old protocols badly, so most organisations run both for years. A useful maturity test: can you answer "who can reach the payroll database right now, and how do you know?" in one minute? With the two CSVs, you can.

**Think it through:** the director wants access from a personal tablet, to everything, with no second factor, "because I own the company". What do you do? *(Explain the risk in his terms — his account is the most valuable target — and offer something easy: a managed tablet with fingerprint login to what he actually uses. If he still refuses, record the accepted risk in writing with his name. Do not quietly comply, and do not quietly refuse.)*

## Check yourself

1. Why verify the new public key over a second channel during joining?
2. What does deleting the VPN peer *not* do on a stolen laptop?
3. Revoking Ama cuts her off but Bo's office tunnel keeps working. Why are they independent?
4. The theft drill took six hours last time. Name the two pieces that, once in place, make it one minute.
5. A laptop passes the tunnel but fails the posture check (not updated in 40 days). Should it connect?

**Answers.**
1. An attacker who can alter the first message would substitute *their* public key for the user's, enrolling their own device under the user's name; the second channel confirms the key really belongs to the person.
2. It removes network access via the VPN, but not the files, saved passwords, or other sessions (webmail, cloud) on the device itself — which is why disk encryption and a full leaver process matter.
3. Each peer is identified by its own key with its own AllowedIPs; removing Ama's peer touches only her entry. Bo is a separate peer with a separate key, untouched.
4. A per-person revoke command (one line removes one key) and a per-person access list you can read at a glance (the CSVs/firewall rules that say exactly what each key could reach).
5. No — or only into a restricted remediation zone. A tunnel from an out-of-date device is a tunnel for whatever infected it; the posture check is part of the access decision, not a formality.

## Your variation

Connect it to monitoring: raise an alarm when a person connects from two far-apart places within an hour (impossible travel), or when a peer has been silent for 60 days (a candidate for automatic suspension).

## Workplace note

Bring the drill times to interviews: "theft to proven removal, four minutes, here is the log." It shows you understand security as something people *do* under pressure, with evidence — not a product you switched on and hoped about.
