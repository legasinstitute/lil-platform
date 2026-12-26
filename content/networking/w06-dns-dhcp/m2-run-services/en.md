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
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** Give the office its addresses and names

Freetown's addresses are still typed by hand into each machine. Every month two people end up with the same one. And everyone reaches the file server by its number, so we can never move it.

Build the server that gives out addresses and names. Then show me which laptop had 10.20.1.185 yesterday afternoon, because the security team will ask.

## Concept

### Four messages

A new machine has no address, so it must shout:

1. **Discover** (broadcast): "Is there a DHCP server?"
2. **Offer**: "You could have 10.20.1.185."
3. **Request** (broadcast): "I accept the offer from *this* server." It is a broadcast so that other servers know they were not chosen.
4. **Acknowledge**: "It is yours for 8 hours. Router, DNS server and domain are as follows."

Halfway through the lease, the machine quietly asks to renew. If nobody answers, it keeps asking until the lease ends and then must stop using the address. This is why a dead DHCP server is not noticed at once. People fall off one by one over the next hours, and it looks like many small faults.

### Broadcasts stop at routers

One DHCP server can serve every site only if each router acts as a **relay**: it catches the broadcast, adds its own address so the server knows which subnet is asking, and forwards it directly to the server. Forgetting the relay on a new VLAN is one of the most common faults after adding a network.

### Choosing lease time and range

- Offices with fixed desks: 8 hours to a few days.
- Guest Wi-Fi: 1 to 2 hours, so that addresses return quickly.
- The range must be larger than the peak number of devices *within one lease time*, not just at one moment.
- Keep fixed devices outside the range, or better, give them a **reservation**: DHCP always gives this MAC address this IP. Everything is then recorded in one place.

### Why DNS and DHCP belong together

The DHCP server knows which name and address each machine has. When it also runs local DNS, `pc1.ftn.kfl.example` works without anyone typing it. We use **dnsmasq**, a small program found in millions of home routers and in many virtualisation platforms. Large organisations use separate products (BIND, Unbound, Kea, or Windows Server), but every idea here transfers.

## Watch it done

```text
kfl-files got 10.20.1.10/24, router 10.20.1.1, dns 10.20.1.2, lease 4294967295 s
kfl-pc1 got 10.20.1.185/24, router 10.20.1.1, dns 10.20.1.2, lease 28800 s
kfl-pc2 got 10.20.1.142/24, router 10.20.1.1, dns 10.20.1.2, lease 28800 s

== Leases
1798314947 42:e4:ad:72:44:57 10.20.1.142 pc2 01:42:e4:ad:72:44:57
1798314944 ea:c8:27:ab:85:1c 10.20.1.185 pc1 01:ea:c8:27:ab:85:1c
0 02:00:00:00:00:f1 10.20.1.10 files 01:02:00:00:00:00:f1

== Answers
portal.kfl.example         A   10.20.2.20
www.kfl.example            A   portal.kfl.example.
files.ftn.kfl.example      A   10.20.1.10
pc1.ftn.kfl.example        A   10.20.1.185
kfl.example                MX  10 mail.kfl.example.
nothere.kfl.example        A
```

Aminata points at three things. "The file server's lease is 4,294,967,295 seconds. That is the largest 32-bit number, and it means for ever: a reservation. The lease file answers the security team: address, MAC, name, and the time it expires." Then the third line of answers. "And look at `www`. It returned a *name* and no address. A client asking for `www` gets the alias and then nothing."

She checks the manual. dnsmasq follows an alias only to names it knows from a hosts file, a DHCP lease or a `host-record`, and `portal` was defined with `address=`. "The server started without an error, the logs look clean, and customers cannot open the site. **That** is why we test answers and not the service status." You will fix it in step 3.

## Lab

**1. Install the parts:** `sudo apt install dnsmasq-base busybox bind9-dnsutils`. The `-base` package gives you the program without starting a system service.

**2. Build it.**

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

**3. Fix `www`.** Replace the `address=` line with `host-record=portal.kfl.example,10.20.2.20`, run again, and show that `www` now ends in an address. Then add a test to the script that fails if any name returns no address.

**4. Watch the four messages.** In one terminal: `sudo ip netns exec kfl-pc1 tcpdump -n -v -i eth0 port 67 or port 68`. In another, ask again: `sudo ip netns exec kfl-pc1 busybox udhcpc -i eth0 -q -n -s /bin/true`. Match each packet with the log in `/tmp/kfl-dns/log`.

**5. Run out of addresses.** Change the range to two addresses, clear the lease file and start all machines. What does the third one report, and what does the server log say? On a real laptop, which address would the user see? (Week 2 told you.)

**6. Plant a rogue.** On pc2, start a second dnsmasq that offers 10.66.0.100 to 10.66.0.150 with itself as router. Ask for an address on pc1 several times. Which server wins? Explain what an attacker gains by being your router and DNS server. Then write the defence: DHCP snooping on switches, which allows offers only from trusted ports, and an alarm for unknown servers.

**7. Answer the security question.** Write `who-had.sh ADDRESS TIME`, which searches the log and prints the MAC and name that held an address at that time. State how long KFL should keep these logs, and why not for ever.

## Common mistakes

- Two DHCP servers with overlapping ranges, both well-meant.
- Forgetting the relay on a new VLAN.
- A reservation for an address inside the dynamic range on a server that does not exclude it. dnsmasq handles this, some others do not.
- Using an invented top-level domain such as `.local`, which belongs to another protocol (multicast DNS). Use a domain you own, or `home.arpa` at home.
- Checking `systemctl status` and calling it tested.

## Go deeper

**High availability.** One server is one failure. For DHCP, Kea offers a hot-standby pair that share leases; the simple alternative is two servers that each give out half of the range. For DNS it is easy: give clients two resolver addresses. But most clients try the second only after a time-out of several seconds, so users report "slow", not "down".

**IPv6 differs.** Machines can create their own address from the router's announcement (SLAAC). Those addresses change for privacy, so "who had this address" needs data from the router's neighbour table, not from DHCP. Plan this before the first incident.

**Names as evidence.** Malware needs DNS too. The query log is one of the best detection sources a small organisation has: strange long names, names created yesterday, one machine asking for thousands. It also shows what staff read, so it is personal data. Decide who may see it, and write that down.

**Think it through:** at 8:30 every morning, 300 laptops arrive and some fail to get an address, although the range has 400. The lease time is 7 days. Why? (Last week's visitors and replaced laptops still hold leases. Count *distinct devices per lease time*, shorten the lease or enlarge the range.)

## Check yourself

1. The DHCP server dies at 9:00. Leases are 8 hours and were all granted at 8:00. When does the first user lose the network?
2. Why does the client broadcast its Request, although it already knows the server?

**Answers.** 1: at 16:00, after failed attempts to renew from 12:00. 2: so that other servers withdraw their offers.

## Your variation

Add a guest VLAN to the lab with a relay on the router (dnsmasq has `--dhcp-relay`) and a different range, lease time and DNS policy for guests.

## Workplace note

Address and name services are invisible until they fail, and then everything fails. Teams that monitor one real lookup and one real lease every minute hear about it before the phones ring.
