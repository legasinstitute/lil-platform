---
id: m3-vlan-project
lang: en
title: "Project: a segmented virtual network with VLANs"
minutes: 240
outcomes:
  - "Explain access ports, trunks and 802.1Q tags, and see a tag on the wire."
  - "Build two switches that carry several isolated networks over one cable."
  - "Route between VLANs under control and prove what is blocked."
  - "Avoid the common VLAN security mistakes."
kit: "lil-networking@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
---
## Ticket

**From:** Aminata Bangura
**Subject:** Separate the people from the scanners from the guests

Kenema has two switches at opposite ends of the warehouse and one cable between them. Staff, scanners and guests are all on one flat network. Last month a visitor's laptop scanned every device in the building.

I need three separate networks, at both ends, over that one cable. Staff may use the scanners' system. Guests may use the internet and nothing of ours. Prove **both** halves of that sentence — that guests are blocked *and* that everything that should still work does.

## Before you begin

This is the week-four capstone. It builds on the `lab.sh` library from m2 and the switching ideas from m1. You need root, the `bridge` command with VLAN filtering (standard on modern kernels), and `tcpdump`. Keep `lab.sh` in this folder — the project sources it.

```console
$ mkdir -p ~/lil/net/w04-project && cd ~/lil/net/w04-project
$ ls lab.sh >/dev/null 2>&1 && echo "lab.sh present" || echo "copy lab.sh from m2 first"
lab.sh present
$ command -v bridge tcpdump >/dev/null && echo "tools present"
tools present
```

The one idea to hold: **a VLAN separates; it does not decide.** Cutting one switch into three isolated networks is the easy half and feels like security. But the moment you add a router so staff can reach the scanners, *every* VLAN can reach every other again — unless a filter on that router says otherwise. The project's real lesson is that "we have VLANs" is not an answer to "are guests blocked?"; only a tested filter is. So you will prove both directions: what is blocked stays blocked, and what must work still works.

## Concept

### A VLAN is a switch cut into pieces by configuration

Give each port a **VLAN number** and one switch behaves as several separate switches. A broadcast in VLAN 10 never appears in VLAN 20; machines in different VLANs cannot talk at layer 2 at all, even sitting side by side on the same box. To cross between them they need a router — and a router is a place you can apply rules.

### Access ports and trunks

| Port type | Carries | On the wire |
|---|---|---|
| access | exactly one VLAN | ordinary untagged frames — the computer knows nothing of VLANs |
| trunk | many VLANs over one cable | each frame gets a 4-byte 802.1Q **tag** after the source MAC |

The tag (type `0x8100`, a 3-bit priority, and the 12-bit VLAN id, 1–4094) is added when a frame enters a trunk and stripped before it leaves by an access port. That is why the laptop never sees a tag and the cable between switches always does.

### Getting from one VLAN to another

| Design | How | Trade-off |
|---|---|---|
| Router on a stick | one trunk cable to a router, one virtual sub-interface per VLAN (`eth0.10`, `eth0.20`) | simple; all inter-VLAN traffic crosses that one cable twice |
| Layer-3 switch | the switch itself routes between VLANs in hardware | fast; what larger sites use — same logic |

### A VLAN is not a security policy

VLANs separate; they do not decide. Add a router with forwarding on and every VLAN reaches every other again, just with one more hop. The **policy is the filter** on that router. Rules that keep VLANs honest:

| Rule | Why |
|---|---|
| unused ports → an unused VLAN, shut down | a live port in VLAN 1 is an open door |
| never use VLAN 1 (the factory default) for anything | it is the first thing an attacker tries |
| on every trunk, list the VLANs allowed — never "all" | limits a compromise to the VLANs that belong there |
| native (untagged) VLAN = an unused number; access ports cannot become trunks | both defend against *VLAN hopping* |

## Watch it done

Aminata captures on the cable between the switches while staff1 pings staff2, and there is the tag:

```text
$ sudo ip netns exec kfl-sw1 tcpdump -nn -e -i trunk icmp
96:97:5a:4b:ba:29 > 3a:c7:cf:c2:2a:43, ethertype 802.1Q (0x8100), length 102: vlan 10, p 0,
  ethertype IPv4 (0x0800), 10.20.10.11 > 10.20.10.12: ICMP echo request
```

"There is the tag — VLAN 10. A normal ping frame is 98 bytes; this is 102, four bytes more. Capture on staff1's own interface and the tag is gone, because the laptop never knows it is in a VLAN." Then the test that actually matters:

```text
ok  staff1   -> 10.20.10.12  reach (wanted reach)
ok  scanner1 -> 10.20.20.14  reach (wanted reach)
ok  staff1   -> 10.20.20.13  reach (wanted reach)
ok  guest1   -> 10.20.10.11  block (wanted block)
ok  guest1   -> 10.20.30.1   reach (wanted reach)
```

"Two of those lines are the visitor's laptop: one says it cannot reach staff, the other says its own internet still works. Test both, always — a network that blocks everything is also 'secure', and useless."

## Lab

### Part A. Design and build

1. **Design on paper:** ports, VLANs, the trunk's allowed list, and addresses drawn from your week-2 plan (VLAN 10 staff, 20 warehouse, 30 guest).
2. Type the lab. It builds two VLAN-filtering bridges, a tagged trunk between them, and a router-on-a-stick with one sub-interface per VLAN — then tests five flows.

Save this as `vlan-lab.sh`:

```bash
# file: vlan-lab.sh
# Two switches, three VLANs, one tagged trunk, and a router on a stick. Usage: bash vlan-lab.sh up|down
source ./lab.sh
clean; [ "${1:-up}" = down ] && exit 0
vswitch() { node "$1"; ip -n "$P$1" link add br0 type bridge vlan_filtering 1 vlan_default_pvid 0; ip -n "$P$1" link set br0 up; }
access()  { port "$1" "$2"; run "$1" bridge vlan add dev "$2" vid "$3" pvid untagged; }   # one VLAN, no tag on the wire
trunk()   { local s=$1 d=$2; shift 2; port $s $d; for v in "$@"; do run $s bridge vlan add dev $d vid $v; done; }           # tagged
vswitch sw1; vswitch sw2; router r1
wire sw1 trunk sw2 trunk; trunk sw1 trunk 10 20 30; trunk sw2 trunk 10 20 30
wire r1 eth0 sw1 router;  trunk sw1 router 10 20 30
for v in 10 20 30; do ip -n ${P}r1 link add link eth0 name eth0.$v type vlan id $v; ip -n ${P}r1 link set eth0.$v up; addr r1 eth0.$v 10.20.$v.1/24; done
i=10
for h in "staff1 sw1 10" "staff2 sw2 10" "scanner1 sw1 20" "scanner2 sw2 20" "guest1 sw2 30"; do set -- $h; i=$((i+1))
  node "$1"; wire "$1" eth0 "$2" "$1"; access "$2" "$1" "$3"; addr "$1" eth0 "10.20.$3.$i/24"; gw "$1" "10.20.$3.1"; done
# Guests may not reach staff or warehouse. Everything else may route.
run r1 nft -f - <<'N'
table inet seg { chain forward { type filter hook forward priority 0; policy accept;
  iifname "eth0.30" oifname { "eth0.10", "eth0.20" } counter drop
  }
}
N
check() { if can "$1" "$2"; then r=reach; else r=block; fi; [ $r = "$3" ] && s=ok || s=FAIL; echo "$s  $1 -> $2  $r (wanted $3)"; }
check staff1   10.20.10.12 reach      # same VLAN, across the trunk
check scanner1 10.20.20.14 reach
check staff1   10.20.20.13 reach      # different VLAN, through the router
check guest1   10.20.10.11 block
check guest1   10.20.30.1  reach
```

3. **Read the configuration back.** `sudo ip netns exec kfl-sw1 bridge vlan show` lists each port, its VLANs and which is untagged. Match it against your paper design.

### Part B. See it, then prove isolation is a policy

4. **See the tag.** Capture on the trunk and on staff1's own interface for the same ping; show the difference in length (102 vs 98) and that the tag is present on one and absent on the other.
5. **Prove isolation is the filter, not the VLAN.** Remove the router's rules and re-run the guest test:

```console
$ sudo ip netns exec kfl-r1 nft flush ruleset
$ sudo ip netns exec kfl-guest1 ping -c1 -W1 10.20.10.11
```

The guest now reaches staff. Write the one sentence you would give a manager explaining why "we have VLANs" was never the answer — the VLANs were always separated, and the router always re-joined them; only the filter decided.

### Part C. Break a VLAN, extend, document

6. **Make the classic mistake.** Remove VLAN 20 from one end of the trunk and see which tests break:

```console
$ sudo ip netns exec kfl-sw2 bridge vlan del dev trunk vid 20
$ sudo ip netns exec kfl-scanner1 ping -c1 -W1 10.20.20.14
```

The scanners are cut across the building while staff and guests are unaffected — one of the most common real faults: "some VLANs work across the building and one does not." **Try it yourself:** before running it, predict exactly which of the five checks flip to FAIL and which stay `ok`, then confirm.
7. **Extend.** Add a management VLAN 99 with one administrator machine: administrators may reach every VLAN; nobody else may reach VLAN 99. Add tests for both directions. Then add a voice VLAN to your design document with the 802.1p priority value it would carry.
8. **Document:** a one-page port map per switch, the VLAN table, the access rules in plain language, and your dated test results.

## Common mistakes

- Testing only what *should* work, never what should be blocked — half the requirement, and the half auditors care about.
- Setting an address in the wrong subnet for its VLAN: the link is up and nothing works, which looks like a trunk fault.
- Forgetting the gateway: machines reach their own VLAN and nothing else, which also looks like a trunk fault.
- Blocking guests from "10.20.10.0/24 and 10.20.20.0/24" by listing networks, then forgetting the VLAN added next year. Prefer a default of *deny* (week 7).

## Go deeper

Twelve bits allow 4,094 VLANs — plenty for a company, far too few for a cloud provider with a million tenants. **VXLAN** answers with a 24-bit number (16 million networks) by carrying whole Ethernet frames inside UDP between machines. The price is ~50 bytes of overhead, so the MTU underneath must rise or the inside MTU must fall — remember that when a large transfer mysteriously hangs on a VXLAN network.

Inside one VLAN, machines can still attack each other. **Private VLANs** (port isolation; "client isolation" on Wi-Fi) stop guests from reaching other guests while all of them still reach the gateway. For Kenema's guest VLAN it should be on.

**Think it through:** a colleague puts phones and laptops in one VLAN "because the phone has a port for the laptop". How is it done properly? *(The phone tags its own traffic with the voice VLAN and passes the laptop's traffic untagged; the switch port is an access port for the data VLAN with an added voice VLAN, so one cable carries two VLANs cleanly.)*

## Check yourself

1. How long is the 802.1Q tag, and where in the frame does it sit?
2. staff1 reaches staff2 on the other switch, but scanner1 cannot reach scanner2. Where do you look first?
3. You remove the router's filter and guests can suddenly reach staff. Were the VLANs "not working" before?
4. A guest can reach `10.20.30.1` (its gateway) but the rule blocks `eth0.30 → eth0.10`. Why is reaching the gateway still allowed?
5. A port map shows an access port in VLAN 1. Why is that worth a comment in the audit?

**Answers.**
1. 4 bytes, immediately after the source MAC address (before the EtherType).
2. Whether VLAN 20 is allowed on *both* ends of the trunk — a VLAN missing from one end cuts that VLAN across the link while others keep working.
3. No — the VLANs were always separating layer-2 traffic. The router re-joined them at layer 3, and only the filter decided what could cross. Removing the filter exposed that the separation was never the policy.
4. The rule blocks forwarding *between sub-interfaces* (`eth0.30 → eth0.10`). Reaching `10.20.30.1` is traffic to the router's own VLAN-30 interface, not forwarding to another VLAN, so the filter does not apply.
5. VLAN 1 is the factory default and a common target for VLAN-hopping and misconfiguration; live access ports should be in a purpose-assigned VLAN, never 1.

## Your variation

Replace the router-on-a-stick with addresses directly on the bridges (a layer-3 switch at each end) and a routed link between them. Compare the two designs for what happens when the cable between the switches is cut — which one keeps each end working locally?

## Workplace note

Segmentation is among the first things an auditor asks about and among the cheapest protections against ransomware spreading across a site. Keep the test output: "here are the flows we proved are blocked, dated last week" ends that conversation well — and it is a sentence only someone who tested *both* directions can say.
