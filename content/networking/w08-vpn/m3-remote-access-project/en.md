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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Forty people, one stolen laptop

Forty staff will work remotely two days a week. Yesterday a laptop was taken from a car in Lumley. It took us six hours to find out what it could reach and another two to cut it off.

Design it so that next time the answers take one minute each.

## Concept

### The lifecycle is the design

Building the tunnel is the easy tenth. The rest is people:

| Event | What must happen | How fast |
|---|---|---|
| Joins | identity checked, device registered, key created *on the device*, access by role | same day |
| Changes job | old access removed as well as new added | same day |
| Loses a device | key removed, sessions ended, data on the device protected | minutes |
| Leaves | everything removed, checked by someone else | the same hour |
| Nothing for 60 days | access suspended | automatic |

### Least privilege for a tunnel

The VPN identifies the device. The **firewall behind it** decides what it may reach. Access is given to roles, not to people one by one: finance reaches the order system and the finance application, warehouse managers reach the dashboard, administrators reach the management zone *only* from managed devices and with a second factor.

### The device matters as much as the person

A perfect tunnel from an infected laptop is a perfect tunnel for the attacker. Minimum conditions: company-managed, disk encrypted, updated within 14 days, screen lock, malware protection. State how each is *checked*, not only required.

### Evidence

Record who connected, when, from where, and what was denied. Keep it long enough to investigate, for example 90 days online and a year in the archive, and tell staff that you do. In most countries this is personal data and needs a stated purpose.

## Watch it done

Aminata limits Ama to the order system on port 443, tests, and then practises the theft:

```text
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

**1. Gather needs.** Invent six realistic staff in four roles. For each: what they need, from where, how often, and what must never be possible.

**2. Build on `wg-lab.sh`.**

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

**3. Make it data-driven.** Replace the fixed rules with a file `people.csv` (name, role, public key, inner address, status, approved by, date) and a `roles.csv` (role, destination, protocol, port, reason). Generate the peers and the firewall from both. Changing `status` to `revoked` must remove both the peer and the rules.

**4. Prove it.** For each person, test every allowed flow and at least as many forbidden ones.

**5. Run three drills with a stopwatch.** Theft: from the phone call to proven removal. Job change: finance to warehouse. Leaver: with a second person checking. Record times, what slowed you, and what you changed.

**6. Handle the key problem.** The administrator should never see private keys. Design the joining process: the user creates the key pair, sends the public key, and you verify over a second channel that it is really theirs. Why is that verification necessary?

**7. Plan for the gateway.** It is a single point of failure and an attractive target. Describe updates, monitoring, a second gateway, and how people work if the VPN is down for a day.

**8. Write two documents**: a one-page policy with reasons, and a user guide for someone who is not technical: joining, what to do when it does not work (three checks), and what to do when a device is lost, with a phone number at the top.

## Common mistakes

- One shared configuration for a whole team. You cannot remove one person, nor know who did what.
- Removing the peer but leaving other access, such as webmail or cloud services, open. A leaver process covers *everything*.
- A policy of twelve pages that nobody has read.
- Punishing people who report a lost device late. Next time they will not report it at all.

## Go deeper

**Zero trust access** goes one step further. Instead of joining a network, each request to each application is checked: who, on which device, in what condition, for what. The network position gives no trust at all. In practice that is an identity-aware proxy in front of each application. It suits web applications well, and older protocols badly, so most organisations run both for years.

A useful measure of maturity: can you answer "who can reach the payroll database right now, and how do you know?" within one minute? With your two CSV files, you can.

**Think it through:** the director wants access from his private tablet, to everything, without a second factor, "because I own the company". What do you do? (Explain the risk in his terms: his account is the most attractive one. Offer something easy: a managed tablet with fingerprint login and access to what he uses. If he still refuses, record the accepted risk in writing with his name. Do not quietly comply or quietly refuse.)

## Check yourself

1. Why verify the public key over a second channel?
2. What does deleting the peer *not* do on a stolen laptop?

**Answers.** 1: an attacker who can alter the first message would send you their own key. 2: it does not remove files, saved passwords or other sessions from the device.

## Your variation

Connect it to monitoring: raise an alarm when a person connects from two far-apart places within an hour, or when a peer has been silent for 60 days.

## Workplace note

Bring the drill times to interviews: "theft to proven removal, four minutes, here is the log". It shows that you understand security as something people do, not something people buy.
