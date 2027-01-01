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
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** A front door with a lock

Freetown gets a public web server next month. The public must reach the site and nothing else. Staff must reach the internet. And if someone breaks into the web server, they must *not* be able to walk from there into our office.

That last sentence is the one most designs forget — and the one I will test first.

## Before you begin

You need root, the `lab.sh` library, and `nftables` with `curl`. Everything runs in namespaces on one machine.

```console
$ mkdir -p ~/lil/net/w07-security && cd ~/lil/net/w07-security
$ ls lab.sh >/dev/null 2>&1 && echo "lab.sh present" || echo "copy lab.sh from w04"
$ command -v nft curl >/dev/null && echo "tools present"
tools present
```

The one idea to hold: **a firewall's value is in what it denies, and the important chain is `forward`.** Two habits carry the whole lesson — *default deny* (a forgotten service breaks and someone calls, instead of standing open with nobody calling) and *state* (allow a connection's first packet, and one rule lets every reply back). The sentence designs forget is "DMZ to inside: nothing": a hacked public server that cannot reach the office or call out is a contained incident, not a disaster. You will prove that by testing from the web server's side, not only your own — because a firewall tested from one seat is a firewall tested for one seat.

## Concept

### What a firewall decides

For each packet: **accept**, **drop** (silently), or **reject** (with an answer). Two foundations make a policy good:

| Foundation | Why it matters |
|---|---|
| Default deny | a forgotten service breaks and gets reported; default-allow leaves it silently open |
| State (connection tracking) | allow the first packet of a wanted connection; one rule accepts all its replies — no need to open every high port |

### Three paths through a Linux machine

| Chain | Traffic |
|---|---|
| `input` | to this machine itself |
| `forward` | through it, network to network |
| `output` | from this machine |

A router's most important chain is `forward`. Beginners protect `input` beautifully and leave `forward` wide open — exactly the gap the ticket is about.

### Reading nftables

Rules live in chains, chains in tables; a rule is read left to right and every clause must match:

```text
iifname "wan" oifname "dmz" ip daddr 10.20.8.10 tcp dport { 80, 443 } counter accept comment "public to web"
```

"Came in from wan, leaves by dmz, to the web server, TCP 80 or 443: count and accept." Rules run top to bottom until one decides; if none does, the chain's policy applies.

### The three-legged (DMZ) design

Put public servers in their own network — the **DMZ** — separate from the inside:

| Flow | Allowed? |
|---|---|
| internet → DMZ | only the published service (80/443) |
| inside → DMZ | only what staff need |
| DMZ → inside | **nothing** |
| DMZ → internet | nothing, except named needs (updates via a proxy) |

The last two lines stop a break-in becoming a catastrophe: a hacked server that cannot call out cannot easily pull tools in or push your data away.

### NAT: a translation, not a guard

**Source NAT** (masquerade) lets many private machines share one public address; the firewall rewrites the source and remembers how to reverse it. **Destination NAT** (port forwarding) sends a connection arriving at the public address to an inside machine. NAT hides addresses *by accident* — it checks nothing. With IPv6 there is usually no NAT at all, and security rests entirely on the rules, where it always belonged.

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

"Seven lines, four of them *shut*," says Aminata, "and I ran them from three places: staff, the public, and the web server itself. If you only test from your own desk, you have tested your own desk."

## Lab

### Part A. Build and understand

1. Type the lab. A firewall router sits between inside (`lan`), a DMZ (`dmz`) and the outside (`wan`), with a default-deny stateful policy, destination NAT to publish the site, and source NAT for staff — then it tests seven flows from three vantage points.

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

2. **Explain every rule** in your own words, paying attention to `ct state vmap`, the rate limits, and why `invalid` is dropped.
3. **Read the counters.** `sudo ip netns exec kfl-fw nft list ruleset` shows how many packets each rule matched; run the tests again and see which grow. A rule stuck at zero for months is a question: why is it here?

### Part B. Break it to understand it

4. **Remove state.** Delete the `ct state` line from `forward`, reload, and test. Which flows fail? Capture on the staff machine and explain what happens to the TCP handshake with no reply rule.
5. **Order matters.** Put an "accept everything from lan" rule at the top, then try to block one address below it, and show the block never fires. **Try it yourself:** predict which of the seven tests flip when the accept-all rule is on top, then confirm.

### Part C. Change rules without locking yourself out

6. On a remote machine a wrong rule locks you out. Practise the safe pattern: check, apply, and auto-revert unless you confirm.

Save this as `safe-apply.sh`:

```bash
# file: safe-apply.sh
# Check, apply, and undo by itself unless you confirm within 30 seconds. Usage: bash safe-apply.sh new.nft
[ "$(id -u)" = 0 ] || exec sudo bash "$0" "$@"
nft -c -f "$1" || { echo "syntax error, nothing changed"; exit 1; }
old=$(mktemp); { echo "flush ruleset"; nft list ruleset; } > "$old"
nft -f "$1"; echo "Applied. Type yes within 30 seconds to keep it."
if read -r -t 30 a && [ "$a" = yes ]; then echo "kept"; else nft -f "$old"; echo "rolled back"; fi
```

Load a ruleset that would lock you out, wait, and watch the old one return. This single habit has saved more careers than any firewall feature.

7. **Add HTTPS and logging.** Publish 443 too, then read the drops (`journalctl -k | grep kfl-`; inside a namespace set `net.netfilter.nf_log_all_netns=1` first).

## Common mistakes

- Forgetting that Docker and other tools insert their own rules — read the *whole* ruleset.
- Blocking all ICMP. "Fragmentation needed" is ICMP; without it large transfers hang. Allow the error types.
- Writing IPv4 rules and leaving IPv6 open. The `inet` table covers both at once.
- Testing the public address from *inside* — that needs hairpin NAT; use the internal address via internal DNS instead.

## Go deeper

**The state table is a finite resource.** Each tracked connection costs memory up to `net.netfilter.nf_conntrack_max`; when it fills, *new* connections fail at random while old ones keep working — a baffling fault until you have seen it, and one attackers cause on purpose. Defences: SYN cookies, per-source new-connection limits, and not tracking traffic that does not need it.

**Next-generation firewalls** add application and user identity and content inspection. They are useful and costly, most of what they see is encrypted, and they do **not** replace zones and default-deny — they sit on top of them.

**Think it through:** the web server needs security updates but you block it from calling out. How do you allow updates without opening the internet to it? *(A local mirror or an update proxy in its own zone with an allow-list of destinations; the web server may reach only that proxy, so a break-in still cannot call arbitrary hosts.)*

## Check yourself

1. The policy is `drop` and one rule accepts lan→wan. Why do replies come back at all?
2. Which chain protects the router's own SSH port?
3. True or false: NAT blocks incoming attacks.
4. You delete the `ct state` line from `forward`. Staff can send the first packet to the internet but get nothing back. Why?
5. A rule "accept all from lan" sits above "drop lan→10.20.8.10:22". Does the drop ever work?

**Answers.**
1. The `ct state established/related accept` line — the reply belongs to an already-allowed connection, so it is accepted without a rule of its own.
2. `input` — traffic addressed to the firewall itself.
3. False. NAT has no mapping for unexpected inbound packets, which often *looks* like protection, but filtering is the rules' job; relying on NAT for security fails the day you add IPv6.
4. Replies are a separate direction; with no state rule and a default-deny policy, the returning packets match nothing and are dropped. State is what lets one allow-rule cover both directions.
5. No. Rules run top to bottom until one decides; the accept-all matches first and the packet is accepted before the drop is ever reached. Order is policy.

## Your variation

Add rate limiting: no source may open more than 20 new connections per second to the web server. Use a dynamic set in nftables, drive it with a loop, and show a normal user is unaffected while a flood is throttled.

## Workplace note

Every rule should have an owner, a reason and a date — the `comment` field is a start. Firewalls grow for years because nobody dares delete a rule nobody understands; the counter that has read zero for a year is where you begin.
