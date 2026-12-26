---
id: m1-firewalls
lang: en
title: "Firewalls and NAT with nftables"
minutes: 180
outcomes:
  - "Write a stateful, default-deny firewall and explain each rule."
  - "Use source and destination address translation and say what they are not."
  - "Load rules safely without locking yourself out."
  - "Test a firewall from every side."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-26}
---
## Ticket

**From:** Aminata Bangura
**Subject:** A front door with a lock

Freetown gets a public web server next month. The public must reach the site and nothing else. Staff must reach the internet. And if someone breaks into the web server, they must *not* be able to walk from there into our office.

That last sentence is the one most designs forget.

## Concept

### What a firewall decides

For each packet: accept, drop (silently) or reject (with an answer). The two foundations of a good policy are:

- **Default deny.** Everything is dropped unless a rule allows it. A forgotten service is then broken, and someone calls. With default allow, a forgotten service is *open*, and nobody calls.
- **State.** The firewall remembers connections. You allow the first packet of a wanted connection, and one rule accepts all replies. Without state you would have to open every high port for replies.

### Three paths through a Linux machine

| Chain | Traffic |
|---|---|
| `input` | to this machine itself |
| `forward` | through it, from one network to another |
| `output` | from this machine |

A router's most important chain is `forward`. Beginners often protect `input` beautifully and leave `forward` open.

### Reading nftables

nftables is the current Linux firewall. Rules live in chains, chains in tables. A rule is read from left to right, and every part must match:

```text
iifname "wan" oifname "dmz" ip daddr 10.20.8.10 tcp dport { 80, 443 } counter accept comment "public to web"
```

"Came in from wan, leaves by dmz, goes to the web server, to TCP port 80 or 443: count it and accept." Rules run from top to bottom until one decides. If none does, the chain's policy applies.

### The three-legged design

Put public servers in their own network, the **DMZ**, separate from the inside:

- internet to DMZ: only the published service;
- inside to DMZ: only what staff need;
- **DMZ to inside: nothing.** DMZ to internet: nothing, except named needs such as updates.

The last line stops a break-in from becoming a disaster. A hacked web server that cannot call out also cannot easily download tools or send your data away.

### NAT: a translation, not a guard

**Source NAT** (masquerade) lets many private machines share one public address. The firewall rewrites the source and remembers how to reverse it. **Destination NAT**, or port forwarding, sends a connection arriving at the public address to an inside machine.

NAT hides addresses by accident. It does not check anything. With IPv6 there is usually no NAT at all, and security rests entirely on the rules, where it always belonged.

## Watch it done

```text
ok  pc -> 203.0.113.9  open (wanted open)  staff browse the internet
ok  pc -> 10.20.8.10  open (wanted open)  staff reach the web server
ok  pc -> 10.20.8.10:22  shut (wanted shut)  but not its admin port
ok  inet -> 203.0.113.1  open (wanted open)  the public reach the site through the public address
ok  inet -> 203.0.113.1:22  shut (wanted shut)  but nothing else
ok  web -> 10.20.1.10  shut (wanted shut)  a hacked web server cannot reach staff
ok  web -> 203.0.113.9  shut (wanted shut)  or call out
```

"Seven lines, four of them *shut*," says Aminata. "And I ran them from three places: staff, the public, and the web server itself. If you only test from your own desk, you have tested your own desk."

## Lab

**1. Build and test.**

Save this as `firewall-lab.sh`:

```bash
# file: firewall-lab.sh
# Inside, a public web server, and an outside world, with one firewall between them. Usage: bash firewall-lab.sh up|down
source ./lab.sh
clean; [ "${1:-up}" = down ] && exit 0
router fw; node pc; node web; node inet
wire pc   eth0 fw lan; addr pc   eth0 10.20.1.10/24;  addr fw lan 10.20.1.1/24;  gw pc 10.20.1.1
wire web  eth0 fw dmz; addr web  eth0 10.20.8.10/24;  addr fw dmz 10.20.8.1/24;  gw web 10.20.8.1
wire inet eth0 fw wan; addr inet eth0 203.0.113.9/24; addr fw wan 203.0.113.1/24         # the outside has no route to 10.x
for h in web inet; do (cd /tmp; run $h python3 -m http.server 80 >/dev/null 2>&1 &) ; done
run web python3 -m http.server 22 >/dev/null 2>&1 &
cat > /tmp/kfl.nft <<'N'
flush ruleset
define LAN = 10.20.1.0/24
define WEB = 10.20.8.10
table inet kfl {
  chain input {                                     # to the firewall itself
    type filter hook input priority filter; policy drop;
    ct state vmap { established : accept, related : accept, invalid : drop }
    iifname "lo" accept
    iifname "lan" ip saddr $LAN icmp type echo-request limit rate 5/second accept
    limit rate 6/minute log prefix "kfl-in-drop "
  }
  chain forward {                                   # through the firewall
    type filter hook forward priority filter; policy drop;
    ct state vmap { established : accept, related : accept, invalid : drop }
    iifname "lan" oifname "wan" ip saddr $LAN counter accept comment "staff to internet"
    iifname "lan" oifname "dmz" ip daddr $WEB tcp dport { 80, 443 } counter accept comment "staff to web"
    iifname "wan" oifname "dmz" ip daddr $WEB tcp dport { 80, 443 } counter accept comment "public to web"
    counter comment "dropped by policy"
  }
}
table ip nat {
  chain prerouting  { type nat hook prerouting  priority dstnat; iifname "wan" ip daddr 203.0.113.1 tcp dport 80 dnat to $WEB; }
  chain postrouting { type nat hook postrouting priority srcnat; oifname "wan" ip saddr 10.20.0.0/16 masquerade; }
}
N
run fw nft -c -f /tmp/kfl.nft && run fw nft -f /tmp/kfl.nft; sleep 1
web() { if run "$1" curl -s -m 2 -o /dev/null "http://$2/"; then r=open; else r=shut; fi; [ $r = "$3" ] && s=ok || s=FAIL; echo "$s  $1 -> $2  $r (wanted $3)  $4"; }
web pc   203.0.113.9    open "staff browse the internet"
web pc   10.20.8.10     open "staff reach the web server"
web pc   10.20.8.10:22  shut "but not its admin port"
web inet 203.0.113.1    open "the public reach the site through the public address"
web inet 203.0.113.1:22 shut "but nothing else"
web web  10.20.1.10     shut "a hacked web server cannot reach staff"
web web  203.0.113.9    shut "or call out"
```

**2. Explain every rule** in your own words. Pay attention to `ct state vmap`, the rate limits, and why `invalid` is dropped.

**3. Read the counters.** `sudo ip netns exec kfl-fw nft list ruleset` shows how many packets each rule matched. Run the tests again and see which grow. A rule that stays at zero for months is a question: why do we have it?

**4. Remove state.** Delete the `ct state` line from the forward chain, reload and test. Which tests fail? Capture on the staff machine and explain what happens to the handshake.

**5. Order matters.** Put a rule that accepts everything from lan at the top, then try to block one address below it. Show that the block never works.

**6. Change rules like a professional.** On a remote machine a wrong rule locks you out. Practise this pattern in the lab:

```bash
# file: safe-apply.sh
# Check, apply, and undo by itself unless you confirm within 30 seconds. Usage: bash safe-apply.sh new.nft
[ "$(id -u)" = 0 ] || exec sudo bash "$0" "$@"
nft -c -f "$1" || { echo "syntax error, nothing changed"; exit 1; }
old=$(mktemp); { echo "flush ruleset"; nft list ruleset; } > "$old"
nft -f "$1"; echo "Applied. Type yes within 30 seconds to keep it."
if read -r -t 30 a && [ "$a" = yes ]; then echo "kept"; else nft -f "$old"; echo "rolled back"; fi
```

Load a rule set that would lock you out, wait, and see the old one return.

**7. Add HTTPS and logging.** Publish port 443 as well. Then read the drops: in the main system `journalctl -k | grep kfl-`. (Inside a namespace the kernel does not log unless `net.netfilter.nf_log_all_netns=1` is set; do that in the lab.)

## Common mistakes

- Forgetting that Docker and other tools add their own rules. Look at the *whole* rule set.
- Blocking all ICMP. "Fragmentation needed" messages are ICMP, and without them large transfers hang. Allow the error types.
- Writing rules for IPv4 and leaving IPv6 open. The `inet` table covers both.
- Testing the public address from *inside*. Traffic from staff to the public address needs an extra rule (hairpin NAT). Use the internal address through internal DNS instead.

## Go deeper

**The state table is a resource.** Each connection takes memory and there is a maximum (`net.netfilter.nf_conntrack_max`). When it fills, new connections fail at random while old ones work: a strange fault until you know it. Attackers fill it on purpose. Protections include SYN cookies, limits on new connections from each source, and avoiding tracking for traffic that does not need it.

**Next-generation firewalls** also identify applications and users and inspect content. They are useful and costly, and most traffic they see is encrypted. They do not replace the simple zones and default deny that you built. They sit on top.

**Think it through:** the web server needs security updates, but you block it from calling out. How do you solve it without opening the internet to it? (A local mirror or an update proxy in a separate zone with a list of allowed destinations. The web server may talk to that proxy only.)

## Check yourself

1. The policy is drop and one rule accepts lan to wan. Why do replies come back?
2. Which chain protects the router's own SSH port?
3. True or false: NAT blocks incoming attacks.

**Answers.** 1: the established state rule. 2: input. 3: false. It has no mapping for unexpected packets, which often has that effect, but filtering is the job of rules.

## Your variation

Add rate limiting: no source may open more than 20 new connections per second to the web server. Use a dynamic set in nftables, test it with a loop, and show that a normal user is not affected.

## Workplace note

Every rule should have an owner, a reason and a date. The `comment` field is a start. Firewalls grow for years because nobody dares to delete a rule that nobody understands.
