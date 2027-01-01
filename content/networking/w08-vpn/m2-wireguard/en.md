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
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Replace the provider's tunnel

We will run our own. Freetown and Bo, joined across the public internet, plus Ama from finance who works from home on Fridays. When it is done, show me what the provider sees — I want to look at it with my own eyes.

## Before you begin

You need root, the `lab.sh` library, and `wireguard-tools` (`sudo apt install wireguard-tools`; the encryption itself is in the kernel).

```console
$ mkdir -p ~/lil/net/w08-vpn && cd ~/lil/net/w08-vpn
$ ls lab.sh >/dev/null 2>&1 && echo "lab.sh present" || echo "copy lab.sh from w04"
$ command -v wg >/dev/null && echo "wireguard-tools present" || echo "run: sudo apt install wireguard-tools"
```

The one idea to hold: **in WireGuard a peer *is* its public key, and `AllowedIPs` is both the route and the access rule.** There are no users and no passwords; a device's private key is its identity, made on the device and never sent anywhere. The single setting `AllowedIPs` does two jobs at once — it decides which packets get encrypted for a peer (a route) and which decrypted packets are accepted from it (an access rule) — and almost every WireGuard confusion is really a confusion about those two jobs. You will build two offices and a remote worker, then capture the same ping outside and inside the tunnel so you can see, with your own eyes, exactly what the provider learns: that you talk, when, and how much — never what.

## Concept

### Keys are identities

Each device makes a **private key** (never leaves it) and derives a **public key** (give to anyone). A peer *is* its public key — lose a laptop and you delete one line. Create the private key **on the device that uses it**: if an administrator generates everyone's keys and mails them, the administrator, the mail server and every backup now hold everyone's identity.

### Two addresses per device

| Address | Used by | Example |
|---|---|---|
| outer | the internet | 198.51.1.2 |
| inner (on `wg0`) | the tunnel | 10.99.0.1 |

### AllowedIPs: one setting, two jobs

This is the heart of WireGuard and the source of most confusion. For each peer you list networks:

| When | AllowedIPs acts as | Meaning |
|---|---|---|
| sending | a route | a packet for one of these networks is encrypted for *this* peer |
| receiving | an access rule | a decrypted packet is accepted only if its *source* is in the list |

So Freetown lists Bo's tunnel address *and* Bo's office network for peer Bo; for Ama it lists exactly `10.99.0.50/32`, so she cannot impersonate anyone — packets with another source are dropped. WireGuard calls this cryptokey routing. If two peers list the same network, the last configured wins — a common, silent mistake.

### Silence by design

WireGuard does not answer strangers: a port scan shows nothing. It also says little to *you* — a wrong key gives no error, only no handshake — so diagnosis rests on one line: `latest handshake`.

### Endpoints and roaming

Only one side needs a known public address. Ama's laptop calls Freetown, which learns her current address from the first authenticated packet; moving from Wi-Fi to a phone network, the tunnel follows. Behind a home router she sends a small packet every 25 s (`PersistentKeepalive`) so the router keeps the path open.

## Watch it done

```text
== Tests
ok  pc-ftn -> 10.20.2.10  reach (wanted reach)
ok  ama -> 10.20.1.10  reach (wanted reach)
ok  isp -> 10.20.1.10  block (wanted block)

== What the provider sees while the offices talk
IP 198.51.1.2.51820 > 198.51.2.2.51820: UDP, length 128

== What travels inside the tunnel
IP 10.20.1.10 > 10.20.2.10: ICMP echo request, id 4320, seq 1, length 64
```

Aminata reads the two captures side by side. "Same moment, same ping. Outside: two public addresses, a port, a size. Inside: everything. The inner packet is 84 bytes; the outer data is 128 — 84 rounded up to 96 (a multiple of 16) plus 32 for WireGuard's header and seal. So the provider learns that we talk, when and how much. Not what."

## Lab

### Part A. Build it

1. Install `wireguard-tools`, then type the lab. It builds an "internet" with a router in the middle, two offices and a remote worker, generates a key pair per device, writes three configs, brings up `wg0` on each, and tests reachability — then captures the same ping outside and inside.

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

2. **Read all three configs** in `/tmp/kfl-wg` and draw a table: for each device, its peers and their AllowedIPs, and what each entry does when *sending* and when *receiving*.

### Part B. Prove it, break it

3. **Check the arithmetic.** Send a 1,000-byte ping and predict the outer size the provider sees *before* you look.
4. **Break it four ways** and record what `wg show` says each time: wrong public key; blocked port on the provider; Bo's office network missing from Freetown's AllowedIPs; a missing route to the remote office. **Try it yourself:** two of the four still show a *recent handshake* yet nothing works — predict which two and why before you test.
5. **Test the access rule.** On Ama's machine add `10.99.0.77` and ping from it (`ping -I 10.99.0.77`); nothing arrives. Find the counter or capture that shows where it was dropped (the receive-side AllowedIPs check).

### Part C. Make it real

6. **Turn it into real configuration:** write `/etc/wireguard/wg0.conf` files for `wg-quick`, adding `Address`, `DNS`, `MTU`; permissions 600. Say which part of each file is secret and how you would store it.

## Common mistakes

- `AllowedIPs = 0.0.0.0/0` on a *server* for a client — it routes the server's whole traffic to that client. On the *client* it means full tunnel and is correct.
- The same key on two devices — they steal the session from each other endlessly.
- Forgetting to enable forwarding on the gateway.
- Committing a config with a private key to Git — treat it as leaked and rotate the key at once.

## Go deeper

WireGuard is about 4,000 lines in the kernel (against hundreds of thousands for older VPN software), which made it analysable. Its handshake follows the Noise framework (pattern IK) in one round trip, uses Curve25519 for key exchange and ChaCha20-Poly1305 for encryption, and rotates session keys every two minutes; its main properties have machine-checked proofs. An optional `PresharedKey` per pair is mixed into the handshake and guards against record-now-decrypt-later with a future quantum computer, provided that key travelled by another safe path.

What it leaves out is deliberate — no user database, no address handout, no login page. Larger deployments add a management layer that ties keys to people and expires them; judge such products by how they answer one question: *who can add a key?*

**Think it through:** an auditor says "WireGuard has no second factor, so it is unacceptable for remote access." Your answer? *(The key is something the device *has*; add something the person *knows* or *is* — unlock the key with the device's secure chip plus login, require a second factor at the applications, or use a management layer that needs a fresh login before it activates the key. The concern is fair; the blanket conclusion is not.)*

## Check yourself

1. `latest handshake: 12 seconds ago`, but no ping gets through. Is the key wrong?
2. Ama moves from home Wi-Fi to a phone network. What must the administrator do?
3. `AllowedIPs` appears on both a sending and a receiving device. State its job in each direction.
4. A port scan of the VPN server's UDP port shows nothing. Is the server down?
5. You set `AllowedIPs = 0.0.0.0/0` for a client in the *server's* config. What breaks?

**Answers.**
1. No — a recent handshake proves the keys, endpoint and port are correct. The fault is in AllowedIPs, routing or the firewall, not the key.
2. Nothing — WireGuard learns her new outer address from the first authenticated packet; roaming is automatic.
3. Sending: it is a route — traffic for those networks is encrypted for that peer. Receiving: it is an access rule — a decrypted packet is kept only if its source falls in the list.
4. Not necessarily — WireGuard is silent to unauthenticated packets by design, so a scan seeing nothing is expected, not evidence of a down server.
5. The server now routes *all* its outbound traffic to that one client (and only accepts any-source packets from it) — a classic footgun; `0.0.0.0/0` belongs on the *client* (full tunnel), not the server.

## Your variation

Add a third site and connect all three directly (a mesh). Write a generator that takes a list of sites and emits every config, and count how many peer entries ten sites need in a full mesh — the number that pushes real deployments toward a hub or a management layer.

## Workplace note

Keep a register: which key belongs to which person and device, since when, and who approved it. Without it, "remove the people who left" is impossible — and that is the first thing an auditor asks to see.
