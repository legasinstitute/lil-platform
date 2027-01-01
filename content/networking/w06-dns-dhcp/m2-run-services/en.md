---
id: m2-run-services
lang: en
title: "Run your own DNS and DHCP"
minutes: 210
outcomes:
  - "Configure DNS and DHCP together and explain every line."
  - "Follow the four messages that give a machine its address."
  - "Use reservations, leases and logs to answer real questions."
  - "Recognise and prevent a rogue DHCP server."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Give the office its addresses and names

Freetown's addresses are still typed by hand into each machine. Every month two people end up with the same one. And everyone reaches the file server by its number, so we can never move it.

Build the server that hands out addresses and names. Then show me which laptop had `10.20.1.185` yesterday afternoon — the security team will ask, and "I don't know" is not an answer.

## Before you begin

You need root, the `lab.sh` library, and `dnsmasq-base`, `busybox` and `bind9-dnsutils`. The `-base` package gives you the program without starting a system service that would clash with the lab.

```console
$ mkdir -p ~/lil/net/w06-dns && cd ~/lil/net/w06-dns
$ ls lab.sh >/dev/null 2>&1 && echo "lab.sh present" || echo "copy lab.sh from w04"
$ command -v dnsmasq dig busybox >/dev/null 2>&1 && echo "tools present" || echo "run: sudo apt install dnsmasq-base busybox bind9-dnsutils"
```

The one idea to hold: **test the answers, not the service status.** A DNS/DHCP server can start cleanly, log nothing alarming, and still hand customers a broken name — as you will see with the `www` alias that resolves to a name and no address. "`systemctl status` is green" proves the process is running, not that it gives correct answers. Everything in this lesson builds toward a script that asks real questions and checks real replies, because that is the only test that catches the faults that actually take a site down.

## Concept

### Four messages (DORA)

A new machine has no address, so it must shout. The exchange is four messages, remembered as **DORA**:

| # | Message | Cast as | Why |
|---|---|---|---|
| 1 | Discover | broadcast | "is there a DHCP server?" |
| 2 | Offer | server → client | "you could have 10.20.1.185" |
| 3 | Request | broadcast | "I accept *this* server's offer" — broadcast so other servers know they lost |
| 4 | Acknowledge | server → client | "yours for 8 hours; here are router, DNS, domain" |

Halfway through the lease the machine quietly asks to renew. If nobody answers it keeps trying until the lease ends, then must stop using the address. That is why a dead DHCP server is not noticed at once: people fall off one by one over hours, and it looks like many small faults rather than one big one.

### Broadcasts stop at routers

One server can serve every site only if each router is a **relay**: it catches the broadcast, stamps it with its own address (so the server knows which subnet is asking), and forwards it directly to the server. Forgetting the relay on a new VLAN is one of the most common faults after adding a network — DHCP "just stops working" on the new subnet only.

### Choosing lease time and range

| Setting | Guidance |
|---|---|
| office with fixed desks | 8 hours to a few days |
| guest Wi-Fi | 1–2 hours, so addresses return quickly |
| range size | larger than the peak number of *distinct devices within one lease time* — not just at one instant |
| fixed devices | keep outside the range, or give a **reservation** (this MAC always gets this IP), recorded in one place |

### Why DNS and DHCP belong together

The DHCP server already knows each machine's name and address, so when it also runs local DNS, `pc1.ftn.kfl.example` works with nobody typing it. We use **dnsmasq** — the small server in millions of home routers and many virtualisation platforms. Large organisations use BIND, Unbound, Kea or Windows Server, but every idea here transfers.

## Watch it done

```text
kfl-files got 10.20.1.10/24, router 10.20.1.1, dns 10.20.1.2, lease 4294967295 s
kfl-pc1 got 10.20.1.185/24, router 10.20.1.1, dns 10.20.1.2, lease 28800 s

== Leases
0 02:00:00:00:00:f1 10.20.1.10 files 01:02:00:00:00:00:f1

== Answers
portal.kfl.example         A   10.20.2.20
www.kfl.example            A   portal.kfl.example.
nothere.kfl.example        A
```

Aminata points at three things. "The file server's lease is 4,294,967,295 seconds — the largest 32-bit number, meaning *for ever*: a reservation. The lease file answers the security team: address, MAC, name, expiry." Then the `www` line: "it returned a *name* and no address. A client asking for `www` gets the alias and then nothing." dnsmasq follows a CNAME only to names it already knows, and `portal` was defined with `address=`, not a `host-record`. "The server started without error, the logs look clean, and customers cannot open the site. *That* is why we test answers, not service status." You fix it in step 3.

## Lab

### Part A. Build the server

1. Install the parts: `sudo apt install dnsmasq-base busybox bind9-dnsutils`.
2. Type the lab. One namespace runs dnsmasq for both DNS and DHCP; three clients ask for addresses via `busybox udhcpc`; then the script queries a set of names and prints the answers.

Save this as `services-lab.sh`:

```bash
# file: services-lab.sh
# One server gives the office its addresses and names. Usage: bash services-lab.sh up|down
source ./lab.sh
clean; rm -rf /tmp/kfl-dns; [ "${1:-up}" = down ] && exit 0
mkdir -p /tmp/kfl-dns
switch sw; for h in infra files pc1 pc2; do node $h; wire $h eth0 sw $h; port sw $h; done
ip -n ${P}files link set eth0 address 02:00:00:00:00:f1        # so the reservation below can match it
addr infra eth0 10.20.1.2/24
cat > /tmp/kfl-dns/dnsmasq.conf <<'C'
# --- DNS ---
domain=ftn.kfl.example
local=/kfl.example/                 # we answer for this zone ourselves, never ask outside
expand-hosts
no-resolv                           # do not copy the machine's own upstream servers
no-hosts
address=/portal.kfl.example/10.20.2.20
cname=www.kfl.example,portal.kfl.example
host-record=infra.ftn.kfl.example,10.20.1.2
mx-host=kfl.example,mail.kfl.example,10
txt-record=kfl.example,"v=spf1 mx -all"
ptr-record=2.1.20.10.in-addr.arpa,infra.ftn.kfl.example
# --- DHCP ---
interface=eth0
dhcp-authoritative
dhcp-range=10.20.1.100,10.20.1.199,255.255.255.0,8h
dhcp-option=option:router,10.20.1.1
dhcp-option=option:dns-server,10.20.1.2
dhcp-host=02:00:00:00:00:f1,files,10.20.1.10,infinite
dhcp-leasefile=/tmp/kfl-dns/leases
log-dhcp
log-queries
log-facility=/tmp/kfl-dns/log
C
run infra dnsmasq --conf-file=/tmp/kfl-dns/dnsmasq.conf --pid-file=/tmp/kfl-dns/pid --user=root
cat > /tmp/kfl-dns/lease.sh <<'H'
#!/bin/sh
[ "$1" = bound ] && { ip addr replace "$ip/$mask" dev "$interface"; ip route replace default via "$router"
  mkdir -p "/etc/netns/$NS"; echo "nameserver $dns" > "/etc/netns/$NS/resolv.conf"; echo "$NS got $ip/$mask, router $router, dns $dns, lease $lease s"; }
exit 0
H
chmod +x /tmp/kfl-dns/lease.sh
for h in files pc1 pc2; do NS=$P$h run $h busybox udhcpc -i eth0 -q -n -x hostname:$h -s /tmp/kfl-dns/lease.sh 2>/dev/null; done
say "Leases"; cat /tmp/kfl-dns/leases
say "Answers"; for q in "portal.kfl.example A" "www.kfl.example A" "files.ftn.kfl.example A" "pc1.ftn.kfl.example A" "kfl.example MX" "nothere.kfl.example A"; do set -- $q
  printf '%-26s %-3s %s\n' $1 $2 "$(run pc1 dig +short @10.20.1.2 $1 $2 | tr '\n' ' ')"; done
```

3. **Fix `www`.** Replace the `address=` line with `host-record=portal.kfl.example,10.20.2.20`, run again, and show `www` now ends in an address. Then add a test to the script that fails if any name returns no address. **Try it yourself:** before re-running, predict whether `files` and `pc1` were ever broken or only `www`, and say why the difference is about how dnsmasq follows a CNAME.

### Part B. Watch the messages, exhaust the pool

4. **Watch DORA.** In one terminal capture on pc1, in another ask again, and match each packet to the log:

```bash
sudo ip netns exec kfl-pc1 tcpdump -n -v -i eth0 port 67 or port 68
```

5. **Run out of addresses.** Shrink the range to two addresses, clear the lease file, start all three clients. What does the third report, and what does the log say? On a real laptop, which address would the user self-assign (recall week 1's 169.254)?

### Part C. Rogue server, and the security answer

6. **Plant a rogue.** On pc2 start a second dnsmasq offering `10.66.0.100–150` with itself as router, and ask for an address on pc1 several times. Which server wins (it is a race)? Explain what an attacker gains by being your router *and* DNS server (they see and can redirect everything). Then write the defence: DHCP snooping on switches (offers only from trusted ports) plus an alarm for unknown servers.
7. **Answer the security question.** Write `who-had.sh ADDRESS TIME` that searches the log and prints the MAC and name holding an address at that time. State how long KFL should keep these logs and why *not* for ever (they are personal data — they reveal what staff read).

## Common mistakes

- Two DHCP servers with overlapping ranges, both well-meant.
- Forgetting the relay on a new VLAN — DHCP fails only on the new subnet.
- A reservation for an address inside the dynamic range on a server that does not exclude it (dnsmasq copes; some others hand it out twice).
- Using an invented TLD like `.local` (it belongs to multicast DNS) — use a domain you own, or `home.arpa` at home.
- Checking `systemctl status` and calling it tested.

## Go deeper

**High availability.** One server is one failure. For DHCP, Kea offers a hot-standby pair sharing leases; the simple alternative is two servers each handing out half the range. For DNS, give clients two resolver addresses — but most clients try the second only after a multi-second timeout, so a dead primary reads as "slow", not "down".

**IPv6 differs.** Machines can build their own address from the router's announcement (SLAAC), and those addresses rotate for privacy — so "who had this address?" needs the router's neighbour table, not the DHCP lease file. Plan that data source *before* the first incident, not during it.

**Names as evidence.** Malware needs DNS too, so the query log is one of the best detection sources a small organisation has: suddenly-created names, one machine asking for thousands, long random names. It is also personal data, since it shows what staff read — decide who may see it and write that down.

**Think it through:** at 8:30 every morning 300 laptops arrive and some fail to get an address, though the range holds 400 and the lease is 7 days. Why? *(Last week's visitors and replaced laptops still hold leases, so distinct devices per lease time exceed 400. Shorten the lease or enlarge the range — count devices per lease time, not per moment.)*

## Check yourself

1. The DHCP server dies at 9:00; leases are 8 hours, all granted at 8:00. When does the first user lose the network?
2. Why does the client *broadcast* its Request even though it already knows which server it wants?
3. `www` (a CNAME to `portal`) returns a name and no address, while `portal` returns an address. What rule explains it?
4. DHCP works everywhere except a newly added VLAN, where nothing gets an address. What one thing is almost certainly missing?
5. You need to tell the security team which device held `10.20.1.185` at 14:30 yesterday. Which file answers, and what must have been configured for it to?

**Answers.**
1. 16:00 — renewals start failing at 12:00 (half the 8-hour lease) but the address is usable until the full lease expires at 16:00.
2. So every other DHCP server sees it was not chosen and withdraws its offer, returning that address to its pool.
3. dnsmasq follows a CNAME only to a name it already knows (hosts file, lease, or `host-record`); `portal` was defined with `address=`, which is not such a name, so the alias ends with no address. Defining `portal` as a `host-record` fixes it.
4. The DHCP relay on that VLAN's router — broadcasts do not cross the router, so without a relay the Discover never reaches the server.
5. The lease file (plus the query/DHCP log for timing). It answers only because `dhcp-leasefile` and logging were configured and retained — which is why you set them up before the incident.

## Your variation

Add a guest VLAN to the lab with a DHCP relay on the router (`dnsmasq --dhcp-relay`) and a different range, lease time and DNS policy for guests — the real shape of "one server, many subnets".

## Workplace note

Address and name services are invisible until they fail, and then *everything* fails at once. Teams that monitor one real lookup and one real lease every minute hear about it before the phones ring — and "test the answer, not the status" is the habit that makes that monitoring worth anything.
