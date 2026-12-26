---
id: m2-wireguard
lang: en
title: "Build a working WireGuard VPN"
minutes: 210
outcomes:
  - "Create keys and configuration for a site-to-site VPN and a remote worker."
  - "Explain how AllowedIPs acts as both route and access rule."
  - "Prove what the provider can and cannot see."
  - "Diagnose a tunnel that does not come up."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Replace the provider's tunnel

We will run our own. Freetown and Bo, joined across the public internet, plus Ama from finance who works from home on Fridays. When it is done, show me what the provider sees. I want to look at it with my own eyes.

## Concept

### Keys are identities

Each device makes a **private key**, which never leaves it, and derives a **public key**, which you may give to anyone. WireGuard has no users and no passwords. A peer *is* its public key. Lose the laptop and you delete one line.

Create the private key **on the device that uses it**. If an administrator creates everyone's keys and mails them out, the administrator, the mail server and every backup now hold everyone's identity.

### Two addresses for each device

- the **outer** address, which the internet uses, such as 198.51.1.2;
- the **inner** address on the new interface `wg0`, such as 10.99.0.1.

### AllowedIPs: one setting, two jobs

This is the heart of WireGuard and the source of most confusion. For each peer you list networks:

- **Sending:** a packet for one of these networks is encrypted for *this* peer. It works like a route.
- **Receiving:** after decryption, a packet is accepted only if its *source* is in this list. It works like an access rule.

So Freetown lists Bo's tunnel address *and* Bo's office network for the peer Bo. For Ama it lists exactly one address, `10.99.0.50/32`. She cannot pretend to be anyone else, because packets with another source are thrown away. WireGuard calls this cryptokey routing.

If two peers list the same network, the last one configured takes it. That is a common and silent mistake.

### Silence by design

WireGuard does not answer strangers. A scan of the port shows nothing. It also says little to *you*. A wrong key produces no error, only no handshake. So diagnosis relies on one line: `latest handshake`.

### Endpoints and roaming

Only one side needs a known public address. Ama's laptop calls Freetown, and Freetown learns her present address from the first authenticated packet. If she moves from Wi-Fi to a phone network, the tunnel follows. Behind a home router she sends a small packet every 25 seconds (`PersistentKeepalive`), so that the router keeps the path open.

## Watch it done

```text
== Tests
ok  pc-ftn -> 10.20.2.10  reach (wanted reach)
ok  pc-bo -> 10.20.1.10  reach (wanted reach)
ok  ama -> 10.20.1.10  reach (wanted reach)
ok  isp -> 10.20.1.10  block (wanted block)

== What the provider sees while the offices talk
IP 198.51.1.2.51820 > 198.51.2.2.51820: UDP, length 128
IP 198.51.2.2.51820 > 198.51.1.2.51820: UDP, length 128

== What travels inside the tunnel
IP 10.20.1.10 > 10.20.2.10: ICMP echo request, id 4320, seq 1, length 64
IP 10.20.2.10 > 10.20.1.10: ICMP echo reply, id 4320, seq 1, length 64
```

Aminata studies the two captures side by side. "Same moment, same ping. Outside: two public addresses, a port, a size. Inside: everything. The inner packet is 84 bytes. The outer data is 128. That is 84 filled up to 96, a multiple of 16, plus 32 bytes for WireGuard's header and seal. So the provider learns that we talk, when, and how much. Not what."

## Lab

**1. Install the tools:** `sudo apt install wireguard-tools`. The encryption itself is in the Linux kernel.

**2. Build it.**

Save this as `wg-lab.sh`:

```bash
# file: wg-lab.sh
# Two offices joined across an untrusted network, and one remote worker. Usage: bash wg-lab.sh up|down
source ./lab.sh
D=/tmp/kfl-wg; clean; rm -rf $D; [ "${1:-up}" = down ] && exit 0
mkdir -m 700 $D; umask 077
router isp; run isp sysctl -qw net.ipv4.ip_forward=1
i=0; for s in ftn bo ama; do i=$((i+1)); router $s; wire $s wan isp $s; addr $s wan 198.51.$i.2/24; addr isp $s 198.51.$i.1/24; gw $s 198.51.$i.1; done
i=0; for s in ftn bo; do i=$((i+1)); node pc-$s; wire pc-$s eth0 $s lan; addr $s lan 10.20.$i.1/24; addr pc-$s eth0 10.20.$i.10/24; gw pc-$s 10.20.$i.1; done
for s in ftn bo ama; do wg genkey > $D/$s.key; wg pubkey < $D/$s.key > $D/$s.pub; done
peer() { echo "[Peer]"; echo "PublicKey = $(cat $D/$1.pub)"; echo "AllowedIPs = $2"; shift 2; printf '%s\n' "$@"; }
{ printf '[Interface]\nPrivateKey = %s\nListenPort = 51820\n' "$(cat $D/ftn.key)"
  peer bo "10.99.0.2/32, 10.20.2.0/24" "Endpoint = 198.51.2.2:51820"
  peer ama "10.99.0.50/32"; } > $D/ftn.conf
{ printf '[Interface]\nPrivateKey = %s\nListenPort = 51820\n' "$(cat $D/bo.key)"
  peer ftn "10.99.0.0/24, 10.20.1.0/24" "Endpoint = 198.51.1.2:51820"; } > $D/bo.conf
{ printf '[Interface]\nPrivateKey = %s\n' "$(cat $D/ama.key)"
  peer ftn "10.99.0.0/24, 10.20.1.0/24" "Endpoint = 198.51.1.2:51820" "PersistentKeepalive = 25"; } > $D/ama.conf
up() { ip -n $P$1 link add wg0 type wireguard; run $1 wg setconf wg0 $D/$1.conf; addr $1 wg0 $2; ip -n $P$1 link set wg0 mtu 1420 up; shift 2
       for r in "$@"; do ip -n $P$S route add $r dev wg0; done; }
S=ftn; up ftn 10.99.0.1/24 10.20.2.0/24
S=bo;  up bo  10.99.0.2/24 10.20.1.0/24
S=ama; up ama 10.99.0.50/24 10.20.1.0/24
say "Tests"
t() { if can "$1" "$2"; then r=reach; else r=block; fi; [ $r = $3 ] && s=ok || s=FAIL; echo "$s  $1 -> $2  $r (wanted $3)"; }
t pc-ftn 10.20.2.10 reach; t pc-bo 10.20.1.10 reach; t ama 10.20.1.10 reach; t isp 10.20.1.10 block
say "What the provider sees while the offices talk"
run isp timeout 3 tcpdump -nn -c 4 -i ftn udp port 51820 2>/dev/null & sleep 1; can pc-ftn 10.20.2.10; can pc-ftn 10.20.2.10; wait $! || true
say "What travels inside the tunnel"
run ftn timeout 3 tcpdump -nn -c 2 -i wg0 icmp 2>/dev/null & sleep 1; can pc-ftn 10.20.2.10; wait $! || true
```

**3. Read all three configurations** in `/tmp/kfl-wg`. Draw a table: for each device, its peers and AllowedIPs. For each entry say what it does when sending and when receiving.

**4. Check the arithmetic.** Send a ping with 1,000 bytes of data and predict the size the provider sees before you look.

**5. Break it four ways**, and record what `wg show` says each time: wrong public key; port blocked on the provider's side; Bo's office network missing from Freetown's AllowedIPs; missing route to the remote office. Two of them show a recent handshake and still do not work. Which, and why?

**6. Test the access rule.** On Ama's machine add a second address, 10.99.0.77, and send a ping from it (`ping -I 10.99.0.77`). Nothing arrives. Which counter or capture shows where it was dropped?

**7. Turn it into real configuration.** Write the same as `/etc/wireguard/wg0.conf` files for `wg-quick`, adding `Address`, `DNS` and `MTU`. File permissions must be 600. Explain which part of each file is secret and how you would store it.

## Common mistakes

- `AllowedIPs = 0.0.0.0/0` on a server for a client. It sends the server's *whole* traffic to that client. On the client it means full tunnel and is correct.
- The same key on two devices. They take the connection from each other again and again.
- Forgetting to allow forwarding on the gateway.
- Committing a configuration with a private key to Git. Treat it as leaked: make a new key at once.

## Go deeper

WireGuard is about 4,000 lines in the Linux kernel, against hundreds of thousands for older VPN software, which made it possible to analyse. Its handshake follows the Noise framework (pattern IK) and takes one round trip. It uses Curve25519 for key exchange and ChaCha20-Poly1305 for encryption, and changes session keys every two minutes. The protocol has been studied with formal methods, including machine-checked proofs of its main properties.

An optional shared key for each pair (`PresharedKey`) is mixed into the handshake. It gives protection against someone recording today to decrypt with a quantum computer later, as long as that key travelled by another safe way.

What it leaves out is deliberate: no user database, no address handout, no login page. Larger deployments add a management layer that connects keys to people and expires them. Judge those products by how they handle one question: who can add a key?

**Think it through:** the auditor says, "WireGuard has no second factor, so it is not acceptable for remote access." How do you answer? (The key is something the device has. Add something the person knows or is: unlock the key with the device's security chip and login, or require a second factor at the applications, or use a management layer that needs a fresh login before it activates the key. The concern is fair. The conclusion is not.)

## Check yourself

1. `latest handshake: 12 seconds ago`, but no ping. Is the key wrong?
2. Ama changes from home Wi-Fi to a phone. What must the administrator do?

**Answers.** 1: no. Keys, address and port are proven; look at AllowedIPs, routes and firewall. 2: nothing.

## Your variation

Add a third site and connect all three directly (a mesh). Write a generator that takes a list of sites and produces every configuration. Count how many peer entries ten sites need.

## Workplace note

Keep a register: which key belongs to which person and device, since when, and who approved it. Without it, "remove the people who left" is impossible, and that is the first thing an auditor will ask.
